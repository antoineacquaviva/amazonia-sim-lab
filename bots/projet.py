"""Joueur à projet : le meilleur joueur simulé, avec un plan de table tenu d'un tour à l'autre (1er janvier 2027)."""

from __future__ import annotations

from functools import lru_cache
from typing import Any

from bots.famille3 import (
    M_APPROCHE,
    M_FORET,
    M_GARDE,
    M_PARADE,
    M_RESTE,
    M_SOUTIEN,
    PRIME_EQUILIBRE_PCT,
    RolloutAgent,
    _apparier,
    _cacher,
    _Croyance,
    _derouler_candidat,
    _est_ouverture,
    _Hasard,
    _pieces_possibles,
    _Politique,
    _Table,
)
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.core import Action
from engine.regles import compute_advance_dest
from engine.rng import MACHINE_TYPES, PIECE_KIND_MACHINE, PIECE_KIND_MINI_TUILE, GameScenario
from engine.state import (
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    TRACK_LEN,
    GameConfig,
    GameState,
    PlayerObservation,
    SeatDrawState,
    TurnCursor,
)

PLAN_NEUTRE = "NEUTRE"
PLAN_SOMMEIL = "SOMMEIL"
PLAN_EVEIL = "EVEIL"


def _par_lien(famille: str, gouverneur: str, voisin: str) -> str | None:
    return next(
        (t for t, d in CATALOG_30_TILES.items() if d.famille == famille and d.gouverneur == gouverneur and d.voisin == voisin),
        None,
    )


_ATTIRE = _par_lien(FAMILLE_REVE, "HUMAINS", "ENTITES")
_GLISSE = _par_lien(FAMILLE_REVE, "ENTITES", "OISEAUX")
_GARDIEN_OUBLI = _par_lien(FAMILLE_GARDIEN, "OISEAUX", "MAMMIFERES")
_NIDS_OUBLI = tuple(t for t in (_par_lien(FAMILLE_NID, "INSECTES", "HUMAINS"), _par_lien(FAMILLE_NID, "INSECTES", "REPTILES")) if t)


def _num(t: str) -> int:
    return int(t[1:])


_REVES = tuple(
    dict.fromkeys(
        [t for t in (_ATTIRE, _GLISSE, _par_lien(FAMILLE_REVE, "ENTITES", "HUMAINS"), _par_lien(FAMILLE_REVE, "HUMAINS", "OISEAUX")) if t]
        + sorted((t for t, d in CATALOG_30_TILES.items() if d.famille == FAMILLE_REVE), key=_num)
    )
)
DEFAUT: dict[str, Any] = dict(
    D=0, d_utile=0, B=0, W=0, P=0, H=0, N=0, ordre="HNB", max_tuiles=9, dernier_chantier=5,
    g=0, k=0, m=0, gmax=2, g_dernier=2, k_dernier=5, k_v1=0,
    soutien=2, assurance=1, garde_v1=0, parade_avant=0, renoncer=6, acc=None, approche_avant=0, garde_v2=0, j=0, k_tous=0, g_paires=0, g_harpie=0, X=0, Y=0, appr=0, perte=0,
)


class TableProjet(_Table):
    __slots__ = ("gardiens", "gardiens_h", "humains", "ordre_s", "pions", "vraie_perte")

    def __init__(self, cfg: GameConfig) -> None:
        super().__init__(cfg)
        self.pions = cfg.pions_oubli is not None
        self.vraie_perte = False
        actives = set(cfg.active_tiles)
        self.humains = cfg.seat_of("HUMAINS")
        self.gardiens = tuple(sorted((t for t in actives if self.famille[t] == FAMILLE_GARDIEN), key=_num))
        self.gardiens_h = tuple(sorted(self.gardiens, key=lambda t: (t != _GARDIEN_OUBLI, _num(t))))
        self.ordre_s = {
            "H": tuple(t for t in (_GARDIEN_OUBLI,) if t in actives),
            "N": tuple(t for t in _NIDS_OUBLI if t in actives),
            "B": tuple(t for t in _REVES if t in actives),
            "X": tuple(sorted((t for t in actives if self.famille[t] == FAMILLE_NID and t not in _NIDS_OUBLI), key=_num)),
            "Y": self.gardiens_h,
        }

    def perte(self, sim: GameState, ms: int, mt: str, rang: int) -> int:
        """Ce que coûte vraiment une Percée, en quarts d'Arbre : un Arbre abattu laisse une Souche que la Repousse peut relever."""
        p = sim.rayons[ms].parcelles[rang - 1]
        if rang == 5 or sim.patron_ray == ms:
            return 4 * p.arbres_debout + p.souches
        if mt == "ABATTEUSE":
            return 3 * p.arbres_debout if p.arbres_debout else 1
        return p.souches if p.souches else 4

    def degat(self, sim: GameState, ms: int, mt: str, rang: int) -> int:
        return self.perte(sim, ms, mt, rang) if self.vraie_perte else super().degat(sim, ms, mt, rang)

    def oublie(self, sim: GameState, col: int) -> bool:
        if self.pions and sim.fins is not None:
            return 1 <= col <= TRACK_LEN and sim.fins.pions_oubli[col - 1] > 0
        return 1 <= col <= 5

    def combat(self, sim: GameState, ms: int, mt: str, col: int) -> tuple[int, int] | None:
        if self.pions and not self.oublie(sim, col):
            m = self.oubli_max
            self.oubli_max = 0
            try:
                return super().combat(sim, ms, mt, col)
            finally:
                self.oubli_max = m
        return super().combat(sim, ms, mt, col)


class PolitiqueProjet(_Politique):
    __slots__ = ("R", "plan", "poids")

    def __init__(self, table: TableProjet, *, plan: str = PLAN_NEUTRE, R: dict[str, Any] | None = None, poids: Any = None, tie_seed: int = 0) -> None:
        super().__init__(table, convention_entraide=True, tie_seed=tie_seed)
        self.plan = plan
        self.R = {**DEFAUT, **(R or {})}
        table.vraie_perte = bool(self.R["perte"])
        self.poids = poids

    # ---- gestes
    def geste(self, sim: GameState, s: int, vague: int, legal: tuple[Action, ...]) -> Action | None:
        R = self.R
        if R["j"]:
            a = self._jeton_sur_ma_menace(sim, s, legal)
            if a is not None:
                return a
        if R["D"] or R["W"] or R["H"] or R["P"]:
            a = self._servir(sim, s, vague, legal)
            if a is not None:
                return a
        if R["g"] or R["k"]:
            a = self._eveil(sim, s, vague, legal)
            if a is not None:
                return a
        if vague == 2 and (R["B"] or R["H"] or R["N"] or R["X"] or R["Y"]):
            if R["parade_avant"] or R["approche_avant"]:
                seaux = self.classer(sim, s, legal)
                if R["parade_avant"] and seaux[M_PARADE]:
                    return seaux[M_PARADE][0]
                if R["approche_avant"] and seaux[M_APPROCHE]:
                    return seaux[M_APPROCHE][0]
                if R["appr"] and seaux[M_APPROCHE] and sim.tour >= R["appr"]:
                    m = self.menace(sim, s)
                    if m is not None and m[2] - self.t.defense(sim, m[0], m[1]) == 2:
                        return seaux[M_APPROCHE][0]
            return self._chantier(sim, s, legal)
        return None

    def _jeton_sur_ma_menace(self, sim: GameState, s: int, legal: tuple[Action, ...]) -> Action | None:
        """Un jeton spécial en main va d'abord parer la machine dont je connais la cible."""
        if sim.fins is None or not sim.jetons_speciaux_en_main(s):
            return None
        m = self.menace(sim, s)
        if m is None:
            return None
        r, rg, seuil, _col = m
        manque = seuil - self.t.defense(sim, r, rg)
        if manque > 2 + (1 if sim.hands[s] else 0):
            return None
        for a in legal:
            if a[0] == "FORET" and len(a) >= 5 and a[1] == r and a[2] == rg:
                return a
        return None

    def _servir(self, sim: GameState, s: int, vague: int, legal: tuple[Action, ...]) -> Action | None:
        t: TableProjet = self.t  # type: ignore[assignment]
        R = self.R
        cfg = sim.config
        tuiles = sim.tiles
        reves = [(tid, tuiles[tid]) for tid in t.reves if tuiles[tid].status == STATUS_ACTIF]
        if R["D"]:
            sd = sim.seat_draws[s]
            piece = sd.drawn_piece
            if piece is not None and piece.kind == PIECE_KIND_MACHINE and sd.dice:
                ms = cfg.seat_of(piece.peuple or "")
                if ms is not None and not sim.rayons[ms].est_rase:
                    des = (sd.kept_die,) if sd.kept_die else sd.dice
                    for d in des:
                        for tid, ts in reves:
                            if ts.reve_col == d and t.oublie(sim, d) and len(ts.occupants) < 2:
                                if R["d_utile"] and not ts.occupants:
                                    c = t.combat(sim, ms, piece.subtype or "", d)
                                    if c is None or t.defense(sim, ms, c[0]) >= c[1]:
                                        continue
                                a = ("TUILE", tid, False)
                                if a in legal:
                                    return a
        if R["W"]:
            for tid, ts in reves:
                if tid not in (_ATTIRE, _GLISSE) or len(ts.occupants) >= 2 or s in ts.occupants:
                    continue
                if s not in cfg.tile_lien_seats(tid):
                    continue
                if (ts.reve_col > 1) if tid == _GLISSE else t.oublie(sim, ts.reve_col):
                    a = ("TUILE", tid, False)
                    if a in legal:
                        return a
        if R["H"]:
            for tid in t.ordre_s["H"]:
                ts = tuiles[tid]
                if ts.status == STATUS_ACTIF and not ts.occupants and s == cfg.tile_lien_seats(tid)[sim.tour % 2]:
                    a = ("TUILE", tid, False)
                    if a in legal:
                        return a
        if vague == 2 and R["P"]:
            for tid, ts in reves:
                if ts.reve_col == TRACK_LEN and not t.oublie(sim, TRACK_LEN) and not ts.occupants and tid != _GLISSE and s == cfg.tile_lien_seats(tid)[sim.tour % 2]:
                    a = ("TUILE", tid, False)
                    if a in legal:
                        return a
        return None

    def _chantier(self, sim: GameState, s: int, legal: tuple[Action, ...]) -> Action | None:
        t: TableProjet = self.t  # type: ignore[assignment]
        R = self.R
        if sim.tour > R["dernier_chantier"]:
            return None
        cibles = [tid for k in R["ordre"] if R[k] for tid in t.ordre_s[k] if sim.tiles[tid].status == STATUS_A_CONSTRUIRE and not sim.tiles[tid].in_bag]
        if not cibles:
            return None
        hum = t.humains
        reste = R["max_tuiles"]
        if hum is not None and sim.tambour_en_reserve:
            reves = [c for c in cibles if t.famille[c] == FAMILLE_REVE]
            if reves:
                if s == hum:
                    a = ("TUILE", reves[0], True)
                    return a if a in legal else None
                cibles = [c for c in cibles if c != reves[0]]
                reste -= 1
        else:
            hum = None
        rangs = [x for x in t.sieges if x != hum]
        if R["g_paires"] and R["g"]:
            pris = self._gardien_a_batir(sim)
            if pris is not None:
                lien = sim.config.tile_lien_seats(pris)
                rangs = [x for x in rangs if x not in lien]
                cibles = [c for c in cibles if c != pris]
        if s not in rangs:
            return None
        i = rangs.index(s) // 2
        if i >= min(len(cibles), reste):
            return None
        a = ("TUILE", cibles[i], False)
        return a if a in legal else None

    def _gardien_a_batir(self, sim: GameState) -> str | None:
        t: TableProjet = self.t  # type: ignore[assignment]
        R = self.R
        if sim.tour > R["g_dernier"]:
            return None
        if sum(1 for tid in t.gardiens if sim.tiles[tid].status != STATUS_A_CONSTRUIRE) >= R["gmax"]:
            return None
        for tid in t.gardiens_h if R["g_harpie"] else t.gardiens:
            if sim.tiles[tid].status == STATUS_A_CONSTRUIRE and not sim.tiles[tid].in_bag:
                return tid
        return None

    def _eveil(self, sim: GameState, s: int, vague: int, legal: tuple[Action, ...]) -> Action | None:
        t: TableProjet = self.t  # type: ignore[assignment]
        R = self.R
        cfg = sim.config
        if vague == 2 and R["g"]:
            tid_g = self._gardien_a_batir(sim)
            if tid_g is not None and s in cfg.tile_lien_seats(tid_g):
                a = ("TUILE", tid_g, False)
                if a in legal:
                    return a
        if (vague == 2 or R["k_v1"]) and R["k"] and sim.tour <= R["k_dernier"] and not any(siege == s for siege, _m in sim.protection.values()):
            libres = [a for a in legal if a[0] == "PROTEGER"]
            if R["k_tous"]:
                # Convention : le i-ième Gardien libre revient au i-ième Peuple sans consigne, en tournant à chaque tour
                tenus = {siege for siege, _m in sim.protection.values()}
                file = [x for x in t.sieges if x not in tenus]
                if libres and s in file:
                    i = (file.index(s) - sim.tour) % len(file)
                    libres.sort(key=lambda a: _num(a[1]))
                    if i < len(libres):
                        return libres[i]
            else:
                c = [a for a in libres if cfg.tile_lien_seats(a[1])[(sim.tour + 1) % 2] == s]
                if c:
                    return min(c, key=lambda a: _num(a[1]))
        return None

    def pose(self, sim: GameState, s: int, vague: int, legal: tuple[Action, ...]) -> Action:
        if len(legal) == 1:
            self.famille = M_RESTE
            return legal[0]
        a = self.geste(sim, s, vague, legal)
        if a is not None:
            self.famille = -1
            return a
        R = self.R
        if (R["garde_v1"] and vague == 1) or (R["garde_v2"] and vague == 2):
            seaux = self.classer(sim, s, legal)
            if not seaux[M_PARADE] and not seaux[M_APPROCHE]:
                b = self._garde_calculee(sim, s, legal) if vague == 1 else self._garde_table(sim, s, legal)
                if b is not None:
                    self.famille = M_GARDE
                    return b
        poids = self.poids
        if poids is None:
            a = super().pose(sim, s, vague, legal)
        else:
            a = self.tirer(self.classer(sim, s, legal), legal, poids[vague - 1][sim.tour >= 4], sim.tour, s, vague, premier=False)
        if R["m"] and a[0] == "FORET" and len(a) == 4 and not a[3]:
            j = [x for x in legal if x[0] == "FORET" and len(x) >= 5 and x[1] == a[1] and x[2] == a[2]]
            if j:
                return j[0]
        return a

    def _garde_calculee(self, sim: GameState, s: int, legal: tuple[Action, ...]) -> Action | None:
        """1re vague sans menace connue chez moi : la parcelle où un pion évite le plus de pertes, en moyenne des dés."""
        t = self.t
        ray = sim.rayons[s]
        gain: dict[int, int] = {}
        for mach in (ray.abatteuse, ray.bulldozer):
            if mach.retiree or mach.anneaux >= 1:
                continue
            for col in range(1, TRACK_LEN + 1):
                c = t.combat(sim, s, mach.mtype, col)
                if c is None:
                    continue
                rg, seuil = c
                manque = seuil - t.defense(sim, s, rg)
                if manque <= 0:
                    continue
                gain[rg] = gain.get(rg, 0) + (12 if manque == 1 else 5 if manque == 2 else 1) * t.degat(sim, s, mach.mtype, rg)
        best = None
        val = 0
        for a in legal:
            if a[0] == "FORET" and len(a) == 4 and not a[3] and a[1] == s:
                v = gain.get(a[2], 0)
                if v > val:
                    val, best = v, a
        return best

    def _garde_table(self, sim: GameState, s: int, legal: tuple[Action, ...]) -> Action | None:
        """2e vague sans menace connue : la parcelle de la table où un pion de plus évite le plus de pertes."""
        t = self.t
        gain: dict[tuple[int, int], int] = {}
        for ray in sim.rayons:
            if ray.est_rase:
                continue
            r = ray.seat
            for mach in (ray.abatteuse, ray.bulldozer):
                if mach.retiree or mach.anneaux >= 1:
                    continue
                for col in range(1, TRACK_LEN + 1):
                    c = t.combat(sim, r, mach.mtype, col)
                    if c is None:
                        continue
                    rg, seuil = c
                    manque = seuil - t.defense(sim, r, rg)
                    if manque <= 0:
                        continue
                    gain[(r, rg)] = gain.get((r, rg), 0) + (12 if manque == 1 else 4 if manque == 2 else 1) * t.degat(sim, r, mach.mtype, rg)
        best = None
        val = 0
        for a in legal:
            if a[0] == "FORET" and len(a) == 4 and not a[3]:
                v = gain.get((a[1], a[2]), 0)
                if v > val:
                    val, best = v, a
        return best

    def _accalmie(self, sim: GameState, options: tuple[Action, ...], u: int) -> Action:
        acc = self.R["acc"]
        if acc is None:
            return super()._accalmie(sim, options, u)
        w = acc[0 if sim.tour < 4 else 1]
        groupes: dict[str, list[Action]] = {}
        for a in options:
            groupes.setdefault(a[0], []).append(a)
        cles = [("PASSER", w[0]), ("ENRACINER", w[1]), ("INFILTRER", w[2]), ("TENDRE_PIEGE", w[3])]
        total = sum(p for k, p in cles if k in groupes and p)
        if not total:
            return options[0]
        x = u % total
        for k, p in cles:
            if k in groupes and p:
                x -= p
                if x < 0:
                    if k == "TENDRE_PIEGE":
                        return self._piege(sim, groupes[k], u >> 8)
                    if k == "ENRACINER":
                        sym = self.t.symboles
                        return max(groupes[k], key=lambda a: sym[a[1]])
                    return groupes[k][(u >> 8) % len(groupes[k])]
        return options[0]

    def choix_req(self, sim: GameState, req: Any) -> Any:
        if req.kind == "WAVE2_CONFIRM" and len(req.options) > 1 and self.R["soutien"]:
            attendues = self.repartir(sim, dict(req.tentative_wave2), frozenset(req.wave2_locked_seats))
            voulue = attendues.get(req.seat)
            if voulue is not None and voulue in req.options:
                return voulue
            return self.pose(sim, req.seat, 2, req.options)
        return super().choix_req(sim, req)

    def repartir(self, sim: GameState, connues: dict[int, Action], verrous: frozenset[int]) -> dict[int, Action]:
        """Poses attendues après la confirmation : les pions libres complètent une Parade, puis une tuile ouverte seule."""
        t = self.t
        attendues = {s: connues[s] for s in t.sieges if s in connues}
        ouvreurs = {s for s, a in attendues.items() if _est_ouverture(sim, a)}
        libres = [s for s in attendues if s not in verrous and s not in ouvreurs]
        self._soutiens(sim, attendues, libres, 1, self.R["soutien"])
        _apparier(sim, attendues, libres, verrous, tie_seed=self.tie_seed)
        if self.R["assurance"]:
            self._soutiens(sim, attendues, libres, 0, 0)
        return attendues

    def _soutiens(self, sim: GameState, attendues: dict[int, Action], libres: list[int], manque_min: int, manque_max: int) -> None:
        """Envoie les pions libres là où un partenaire s'est posé, choix fait, sans suffire à la Parade."""
        if not libres:
            return
        t = self.t
        apport: dict[tuple[int, int], int] = {}
        for s2, a in attendues.items():
            if a[0] != "FORET" or s2 in libres:
                continue
            k = (a[1], a[2])
            apport[k] = apport.get(k, 0) + (2 if len(a) >= 5 or a[3] else 1)
        besoins = []
        for (r, rg), n in apport.items():
            p = sim.rayons[r].parcelles[rg - 1]
            manque = p.chiffre_grave - t.defense(sim, r, rg) - n
            if manque_min <= manque <= manque_max or (manque_max == 0 and manque < 0 and self.R["j"]):
                besoins.append(((manque, -p.arbres_debout, t.rang[r], rg), (r, rg), manque))
        besoins.sort()
        for _cle, (r, rg), manque in besoins:
            if len(libres) < max(1, manque):
                continue
            if self.R["j"]:
                porteurs = [x for x in libres if sim.jetons_speciaux_en_main(x)]
                if porteurs:  # un jeton vaut deux, et toute Parade réussie le fait compter
                    x = porteurs[0]
                    libres.remove(x)
                    attendues[x] = ("FORET", r, rg, False, sim.jetons_speciaux_en_main(x)[0])
                    continue
            for _ in range(max(1, manque)):
                attendues[libres.pop(0)] = ("FORET", r, rg, False)

    def de_prefere(self, sim: GameState, ms: int, mt: str, des: tuple[int, ...]) -> int:
        if self.R["D"]:
            t: TableProjet = self.t  # type: ignore[assignment]
            cases = {sim.tiles[tid].reve_col for tid in t.reves if sim.tiles[tid].status == STATUS_ACTIF}
            for i, d in enumerate(des):
                if d in cases and t.oublie(sim, d):
                    return i
        return super().de_prefere(sim, ms, mt, des)

    def _pouvoir(self, sim: GameState, options: tuple[Action, ...], u: int) -> Action:
        if self.R["D"]:
            t: TableProjet = self.t  # type: ignore[assignment]
            couvertes = {ts.reve_col for tid in t.reves for ts in (sim.tiles[tid],) if ts.status == STATUS_ACTIF and len(ts.occupants) >= 2 and t.oublie(sim, ts.reve_col)}
            for verbe in ("OUBLIER", "OUBLI_ANNEAU", "ATTIRER"):
                hors = [a for a in options if a[0] == verbe and sim.rayons[a[1]].machine(a[2]).track_col not in couvertes]
                if hors:
                    return min(hors, key=lambda a: (-sim.rayons[a[1]].machine(a[2]).pos, self.t.rang[a[1]], str(a[2])))
            glisser = [a for a in options if a[0] == "COL"]
            if glisser and _GLISSE in sim.tiles:
                ts = sim.tiles[_GLISSE]
                if len(ts.occupants) >= 2:
                    par_case: dict[int, int] = {}
                    for ray in sim.rayons:
                        for mt in MACHINE_TYPES:
                            c = ray.machine(mt).track_col
                            if c and c not in couvertes and t.oublie(sim, c):
                                par_case[c] = par_case.get(c, 0) + 1
                    best = max(glisser, key=lambda a: (par_case.get(a[1], 0), a[1]))
                    ici = par_case.get(ts.reve_col, 0) if t.oublie(sim, ts.reve_col) else 0
                    if par_case.get(best[1], 0) > ici:
                        return best
                    if ("PASSER",) in options:
                        return ("PASSER",)
        if self.R["renoncer"] != 6:
            actifs = tuple(o for o in options if o[0] not in ("PASSER", "ARRETER"))
            if actifs and (self.R["renoncer"] == 0 or u % self.R["renoncer"]):
                return super()._pouvoir(sim, actifs, u >> 3)
        return super()._pouvoir(sim, options, u)

    # ---- points d'extension de la vraie décision
    def pose_par_defaut(self, vue: GameState, s: int, vague: int, legal: tuple[Action, ...], seaux: list[list[Action]], poids: tuple[int, ...]) -> Action:
        return self.pose(vue, s, vague, legal)

    def convenir(self, base: GameState, provisoires: dict[int, Action], verrous: frozenset[int]) -> dict[int, Action]:
        return self.repartir(base, provisoires, verrous)


@lru_cache(maxsize=64)
def _table_projet(cfg: GameConfig) -> TableProjet:
    return TableProjet(cfg)


_SOCLE: dict[str, Any] = dict(D=1, B=1, W=1, P=1, H=1, N=1, ordre="BNH", garde_v1=1, garde_v2=1, parade_avant=1, renoncer=20, acc=[[2, 0, 40, 400], [2, 0, 40, 400]])
PLANS: dict[str, dict[str, Any]] = {
    PLAN_SOMMEIL: _SOCLE,
    PLAN_EVEIL: {**_SOCLE, "g": 1, "k": 1, "m": 1, "k_v1": 1, "j": 1, "k_tous": 1, "g_harpie": 1},
}
BUDGET_PLAN = 12


class RolloutProjetAgent(RolloutAgent):
    """Le joueur par anticipation, dont la politique de déroulement suit un plan de table."""

    def __init__(self, bot_seed: int = 0, *, plans: tuple[str, ...] = (PLAN_SOMMEIL,), budget: int = 1, objective: object = None, target_ratio: float = 0.65,
                 convention_entraide: bool = True, prime_equilibre_pct: int = PRIME_EQUILIBRE_PCT) -> None:
        super().__init__(bot_seed, budget=budget, objective=objective, target_ratio=target_ratio, convention_entraide=convention_entraide, prime_equilibre_pct=prime_equilibre_pct)
        self.plans = plans
        self._pols: dict[tuple[int, str], PolitiqueProjet] = {}
        self._plan_du_tour: dict[int, str] = {}
        self._plans_vus: dict[Any, str] = {}
        self.choix_de_plan: dict[tuple[int, str], int] = {}

    def _table_de(self, cfg: GameConfig) -> _Table:
        return _table_projet(cfg)

    def _pol(self, table: TableProjet, plan: str) -> PolitiqueProjet:
        cle = (id(table), plan)
        pol = self._pols.get(cle)
        if pol is None:
            pol = PolitiqueProjet(table, plan=plan, R=PLANS[plan], poids=PLANS[plan].get("poids"), tie_seed=self.bot_seed)
            self._pols[cle] = pol
        return pol

    def _politique_de(self, obs: PlayerObservation, table: _Table, base: GameState) -> _Politique:
        assert isinstance(table, TableProjet)
        return self._pol(table, self._plan(obs, table, base))

    def _plan(self, obs: PlayerObservation, table: TableProjet, base: GameState) -> str:
        if len(self.plans) == 1:
            return self.plans[0]
        tour = obs.tour
        debut = obs.wave == 1 and not obs.paravents_ouverts
        if not debut and tour in self._plan_du_tour:
            return self._plan_du_tour[tour]
        pub = base.clone_fast()
        moi = obs.observer_seat
        sd = pub.seat_draws[moi]
        if not obs.paravents_ouverts and sd.drawn_piece is not None:
            if sd.drawn_piece.kind == PIECE_KIND_MINI_TUILE:
                pub.tiles[table.tuile_du_sac[str(sd.drawn_piece.subtype)]].drawn_by_seat = None
            pub.bag.append(sd.drawn_piece)
            pub.seat_draws[moi] = SeatDrawState()
        pub.bag.sort(key=lambda bp: (str(bp.kind), str(bp.peuple), str(bp.subtype)))
        caches = [s for s in table.sieges if obs.seat_draws[s].has_secret_draw or s == moi and base.seat_draws[moi].drawn_piece is not None] if not obs.paravents_ouverts else []
        cle = (tour, tuple(tuple((p.arbres_debout, p.souches) for p in r.parcelles) for r in pub.rayons), tuple((t, ts.status, ts.reve_col) for t, ts in sorted(pub.tiles.items())), len(pub.bag), tuple(caches))
        plan = self._plans_vus.get(cle) if debut else None
        if plan is None:
            plan = self._evaluer_plans(pub, table, caches, tour)
            if debut:
                self._plans_vus[cle] = plan
        self._plan_du_tour[tour] = plan
        return plan

    def _evaluer_plans(self, pub: GameState, table: TableProjet, caches: list[int], tour: int) -> str:
        h = _Hasard(self._graines["HUMAINS"] * 31 + tour * 0x100000001B3 + 0x5D1)
        pieces = _pieces_possibles(pub, table) if caches else []
        croyance = _Croyance(pub, table, caches, pieces, {}, avec_indices=False) if caches else None
        totaux = [0] * len(self.plans)
        for _ in range(BUDGET_PLAN * max(1, self.budget)):
            monde = croyance.tirer(h) if croyance is not None else []
            avenir = GameScenario.generate(h.suivant())
            graine = h.suivant()
            for i, plan in enumerate(self.plans):
                sim = pub.clone_fast()
                _cacher(sim, table, monde)
                if sim.turn_cursor is None:
                    sim.turn_cursor = TurnCursor(stage="CAND_STEP2_INIT")
                pol = self._pol(table, plan)
                pol.semer(graine)
                res = _derouler_candidat(sim, avenir, pol)
                self.parties_deroulees += 1
                totaux[i] += table.utilite(res, self.objectif, self.target_ratio, self.prime_equilibre_pct)
        m = max(range(len(totaux)), key=lambda i: (totaux[i], -i))
        plan = self.plans[m]
        self.choix_de_plan[(tour, plan)] = self.choix_de_plan.get((tour, plan), 0) + 1
        return plan
