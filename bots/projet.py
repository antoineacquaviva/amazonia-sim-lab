"""Joueurs à projet : le joueur par anticipation, dont la table tient un plan d'un tour à l'autre (1er janvier 2027).

Pourquoi. `B6_ROLLOUT` juge chaque coup en déroulant la partie jusqu'au bout, mais la politique qui joue ces parties
imaginées ne poursuit rien : elle pose au hasard pondéré, croit encore qu'un Rêve Oublie sur une case sans pion, et ne
bâtit pas en vue d'une fin. À ses yeux, le premier pas vers une fin anticipée ne rapporte donc jamais rien.

Ici, la politique de déroulement suit une `Conduite` : des habitudes de table, toutes à la portée d'un groupe de
joueurs qui s'est entendu avant la partie. Le joueur par anticipation garde son principe (essayer chaque coup dans des
mondes possibles, aller jusqu'au score final), mais les parties qu'il imagine sont celles d'une table qui tient son plan.

Les habitudes communes à tous les plans :

- en 2e vague, parer d'abord la machine que je suis seul à connaître, si mon pion y suffit ;
- sans menace connue, garder la parcelle où un pion évite le plus de pertes, en moyenne des dés ;
- pendant la confirmation, les pions sans engagement complètent la Parade d'un partenaire déjà posé ;
- bâtir à deux, selon des paires fixes dans l'ordre des Peuples, les Humains seuls avec leur Tambour.

Deux plans :

- `SOMMEIL` : des Rêves tôt, des Nids, et mes deux pions sur le Rêve de la case où ira ma machine secrète ;
- `EVEIL` : la même chose, plus deux Gardiens bâtis aux premiers tours, un pion en consigne dès qu'une Carte est libre
  (chaque Peuple à son tour), et le jeton spécial joué là où une Parade est la plus sûre.

`B7_CHOIX` compare les plans au début de chaque tour, en déroulant les mêmes mondes sous chacun, à partir de ce que
toute la table voit : tous les sièges arrivent donc au même choix sans se parler. `B7_SOMMEIL` et `B7_EVEIL` gardent le
même plan du premier au dernier tour : ce sont les tables qui visent une fin coûte que coûte.

Loyauté : comme `B6_ROLLOUT`, rien n'est lu hors de la `PlayerObservation` et des actions légales. Les Cartes sont
reconnues par leur famille et leur lien, jamais par leur numéro. Hors du jeu candidat, ces joueurs jouent exactement
comme `B6_ROLLOUT`. Poids et réglages : recherche locale sur le score de parties jouées par la politique seule, graines
d'exploration réservées à cet usage (répétitions 10 à 17, vérification sur 30 à 35).
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Any

from bots.famille3 import (
    M_APPROCHE,
    M_GARDE,
    M_PARADE,
    M_RESTE,
    PRIME_EQUILIBRE_PCT,
    TOUR_BASCULE,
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
from bots.presages import geste_presage
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.core import Action
from engine.essai import PRESAGE_FOSSE, presage_joue, valeur_jeton
from engine.fin_alternative import PEUPLES_ONIRIQUES, PEUPLES_SAUVAGES
from engine.regles import compute_advance_dest
from engine.rng import (
    MACHINE_ABATTEUSE,
    MACHINE_TYPES,
    PIECE_KIND_MACHINE,
    PIECE_KIND_MINI_TUILE,
    GameScenario,
)
from engine.state import (
    PRESAGE_ALLIANCE,
    RULESET_PROFILE_CANDIDAT,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    TRACK_LEN,
    DecisionRequest,
    GameConfig,
    GameState,
    PlayerObservation,
    SeatDrawState,
    TileState,
    TurnCursor,
)

PLAN_SOMMEIL: str = "SOMMEIL"
PLAN_EVEIL: str = "EVEIL"

PoidsPose = tuple[tuple[tuple[int, ...], tuple[int, ...]], tuple[tuple[int, ...], tuple[int, ...]]]


@dataclass(frozen=True)
class Conduite:
    """Les habitudes d'une table qui tient un plan. Les tours sont comptés de 1 à 7."""

    poids: PoidsPose  # tirage entre familles de coups, quand aucune habitude ne décide
    # Accalmie : passer, Enraciner, S'infiltrer, Tendre un Piège, avant puis après la bascule du Tour 4
    accalmie: tuple[tuple[int, int, int, int], tuple[int, int, int, int]]
    # Chantier de 2e vague, dans l'ordre : NIDS (sans Oubli), REVES, NIDS_OUBLI, GARDIEN_OUBLI
    chantier: tuple[str, ...]
    dernier_chantier: int
    soutien: int  # manque au plus comblé par des pions libres sur la Parade d'un partenaire
    approche_des: int  # à partir de ce tour, un pion va sur ma machine même s'il en manque un second
    renoncer_sur: int = 20  # un pouvoir facultatif est refusé une fois sur N
    # Éveil
    gardiens: int = 0  # Gardiens à bâtir par les Peuples de leur lien
    dernier_gardien: int = 0
    gardien_oubli_dabord: bool = False
    derniere_consigne: int = 0  # 0 : jamais de consigne
    jeton_partout: bool = False  # jouer le jeton là où la politique aurait posé un pion
    jeton_vise: bool = False  # le jeton va d'abord sur ma machine, sinon sur la Parade d'un partenaire


def _numero(tile_id: str) -> int:
    return int(tile_id[1:])


def _par_lien(famille: str, gouverneur: str, voisin: str) -> str | None:
    return next(
        (
            tid
            for tid, td in CATALOG_30_TILES.items()
            if td.famille == famille and td.gouverneur == gouverneur and td.voisin == voisin
        ),
        None,
    )


# Deux Rêves « chercheurs » : l'un attire un jeton Machine sur sa case, l'autre change de case
_REVE_QUI_ATTIRE: str | None = _par_lien(FAMILLE_REVE, "HUMAINS", "ENTITES")
_REVE_QUI_GLISSE: str | None = _par_lien(FAMILLE_REVE, "ENTITES", "OISEAUX")
_GARDIEN_A_OUBLIS: str | None = _par_lien(FAMILLE_GARDIEN, "OISEAUX", "MAMMIFERES")
_NIDS_A_OUBLIS: tuple[str, ...] = tuple(
    t for t in (_par_lien(FAMILLE_NID, "INSECTES", "HUMAINS"), _par_lien(FAMILLE_NID, "INSECTES", "REPTILES")) if t is not None
)
_ORDRE_REVES: tuple[str, ...] = tuple(
    dict.fromkeys(
        [
            t
            for t in (
                _REVE_QUI_ATTIRE,
                _REVE_QUI_GLISSE,
                _par_lien(FAMILLE_REVE, "ENTITES", "HUMAINS"),
                _par_lien(FAMILLE_REVE, "HUMAINS", "OISEAUX"),
            )
            if t is not None
        ]
        + sorted((t for t, td in CATALOG_30_TILES.items() if td.famille == FAMILLE_REVE), key=_numero)
    )
)


class TableProjet(_Table):
    """La table du joueur par anticipation, qui lit les pions Oubli et compte les pertes au plus juste."""

    __slots__ = ("gardiens", "humains", "listes", "pions")

    def __init__(self, cfg: GameConfig) -> None:
        super().__init__(cfg)
        self.pions: bool = cfg.pions_oubli is not None
        self.humains: int | None = cfg.seat_of("HUMAINS")
        actives = set(cfg.active_tiles)
        self.gardiens: tuple[str, ...] = tuple(sorted((t for t in actives if self.famille[t] == FAMILLE_GARDIEN), key=_numero))
        autres_nids = [t for t in actives if self.famille[t] == FAMILLE_NID and t not in _NIDS_A_OUBLIS]
        self.listes: dict[str, tuple[str, ...]] = {
            "NIDS": tuple(sorted(autres_nids, key=_numero)),
            "REVES": tuple(t for t in _ORDRE_REVES if t in actives),
            "NIDS_OUBLI": tuple(t for t in _NIDS_A_OUBLIS if t in actives),
            "GARDIEN_OUBLI": tuple(t for t in (_GARDIEN_A_OUBLIS,) if t in actives),
        }

    def case_d_oubli(self, sim: GameState, col: int) -> bool:
        """Cases 1 à 5 sans pions Oubli ; avec eux, toute case qui porte encore un pion."""
        if self.pions and sim.fins is not None:
            return 1 <= col <= TRACK_LEN and sim.fins.pions_oubli[col - 1] > 0
        return col <= self.oubli_max

    def degat(self, sim: GameState, ms: int, mt: str, rang: int) -> int:
        """Ce que coûte une Percée, en quarts d'Arbre : un Arbre abattu laisse une Souche que la Repousse peut relever."""
        p = sim.rayons[ms].parcelles[rang - 1]
        if rang == 5 or sim.patron_ray == ms:
            return 4 * p.arbres_debout + p.souches
        if mt == MACHINE_ABATTEUSE:
            return 3 * p.arbres_debout if p.arbres_debout else 1
        return p.souches if p.souches else 4


class PolitiqueProjet(_Politique):
    """Politique de déroulement d'une table qui tient un plan."""

    __slots__ = ("_gains", "_gains_cle", "conduite")

    def __init__(self, table: TableProjet, conduite: Conduite, *, convention_entraide: bool = True, tie_seed: int = 0) -> None:
        super().__init__(table, convention_entraide=convention_entraide, tie_seed=tie_seed)
        self.conduite: Conduite = conduite
        self._gains: dict[tuple[int, int], int] = {}
        self._gains_cle: int = -1

    def semer(self, graine: int) -> None:
        super().semer(graine)
        self._gains_cle = -1

    # --- Habitudes de pose ---

    def pose(self, sim: GameState, s: int, vague: int, legal: tuple[Action, ...]) -> Action:
        self.famille = M_RESTE
        if len(legal) == 1:
            return legal[0]
        co = self.conduite
        a = self._geste_presage(sim, s, vague, legal) if sim.fins is not None and sim.fins.essai is not None else None
        if a is None and co.jeton_vise:
            a = self._jeton_sur_ma_machine(sim, s, legal)
        if a is None:
            a = self._servir(sim, s, vague, legal)
        if a is None and vague == 2:
            a = self._batir_un_gardien(sim, s, legal)
        if a is None:
            a = self._consigner(sim, s, legal)
        if a is not None:
            return a
        seaux = self.classer(sim, s, legal)
        if vague == 2:
            if seaux[M_PARADE]:
                return seaux[M_PARADE][0]
            if seaux[M_APPROCHE] and sim.tour >= co.approche_des:
                m = self.menace(sim, s)
                if m is not None and m[2] - self.t.defense(sim, m[0], m[1]) == 2:
                    return seaux[M_APPROCHE][0]
            a = self._chantier(sim, s, legal)
            if a is not None:
                return a
        if not seaux[M_PARADE] and not seaux[M_APPROCHE]:
            a = self._garder(sim, s, vague, legal)
            if a is not None:
                self.famille = M_GARDE
                return a
        a = self.tirer(seaux, legal, co.poids[vague - 1][sim.tour >= TOUR_BASCULE], sim.tour, s, vague, premier=False)
        if co.jeton_partout and a[0] == "FORET" and len(a) == 4 and not a[3]:
            for x in legal:
                if x[0] == "FORET" and len(x) >= 5 and x[1] == a[1] and x[2] == a[2]:
                    return x
        return a

    def pose_par_defaut(
        self,
        vue: GameState,
        s: int,
        vague: int,
        legal: tuple[Action, ...],
        seaux: list[list[Action]],
        poids: tuple[int, ...],
    ) -> Action:
        return self.pose(vue, s, vague, legal)

    def _geste_presage(self, sim: GameState, s: int, vague: int, legal: tuple[Action, ...]) -> Action | None:
        """Présages à l'essai : percher mon jeton, ou bercer ma machine, quand cela rapporte à coup sûr."""
        sd = sim.seat_draws[s]
        piece = sd.drawn_piece
        if piece is None or piece.kind != PIECE_KIND_MACHINE or not sd.dice:
            return None
        ms = sim.config.seat_of(piece.peuple or "")
        if ms is None or sim.rayons[ms].est_rase:
            return None
        t = self.t
        mt = piece.subtype or ""
        col = sd.kept_die or (sd.dice[0] if len(sd.dice) == 1 else sd.dice[self.de_prefere(sim, ms, mt, sd.dice)])
        return geste_presage(
            sim,
            s,
            (ms, mt, col),
            legal,
            vague=vague,
            combat=lambda r, m, c: t.combat(sim, r, m, c),
            defense=lambda r, rg: t.defense(sim, r, rg),
        )

    def _jeton_dans_la_fosse(self, sim: GameState, s: int, legal: tuple[Action, ...]) -> Action | None:
        """La Fosse : ma machine va s'arrêter sur un Piège, mon jeton l'y attend si sa Parade est sûre."""
        fins = sim.fins
        sd = sim.seat_draws[s]
        piece = sd.drawn_piece
        if (
            fins is None
            or not presage_joue(sim.config, fins.essai, PRESAGE_FOSSE)
            or piece is None
            or piece.kind != PIECE_KIND_MACHINE
            or not sd.dice
        ):
            return None
        ms = sim.config.seat_of(piece.peuple or "")
        if ms is None or sim.rayons[ms].est_rase:
            return None
        ray = sim.rayons[ms]
        mach = ray.machine(piece.subtype or "")
        if mach.anneaux:
            return None
        tac = sim.tactic_at(sd.kept_die or sd.dice[0])
        rg = compute_advance_dest(ray, mach.pos, max(0, tac.avance))
        p = ray.parcelles[rg - 1]
        if not p.piege or max(1, p.chiffre_grave + tac.mod_seuil - 2) - self.t.defense(sim, ms, rg) > 2:
            return None
        return next((a for a in legal if a[0] == "FORET" and len(a) >= 5 and a[1] == ms and a[2] == rg), None)

    def _jeton_sur_ma_machine(self, sim: GameState, s: int, legal: tuple[Action, ...]) -> Action | None:
        """Un jeton spécial en main va d'abord parer la machine dont je connais seul la cible."""
        if sim.fins is None or not sim.jetons_speciaux_en_main(s):
            return None
        fosse = self._jeton_dans_la_fosse(sim, s, legal) if sim.fins.essai is not None else None
        if fosse is not None:
            return fosse
        m = self.menace(sim, s)
        if m is None:
            return None
        r, rg, seuil, _col = m
        valeur = valeur_jeton(sim.config, sim.fins, sim.rayons[r].parcelles[rg - 1])
        if seuil - self.t.defense(sim, r, rg) > valeur + (1 if sim.hands[s] else 0):
            return None
        for a in legal:
            if a[0] == "FORET" and len(a) >= 5 and a[1] == r and a[2] == rg:
                return a
        return None

    def _servir(self, sim: GameState, s: int, vague: int, legal: tuple[Action, ...]) -> Action | None:
        """Rêves et Gardien à Oublis : ma case secrète d'abord, puis les Cartes que mon Peuple a la charge de servir."""
        t = self.t
        assert isinstance(t, TableProjet)
        cfg = sim.config
        reves = [(tid, sim.tiles[tid]) for tid in t.reves if sim.tiles[tid].status == STATUS_ACTIF]
        sd = sim.seat_draws[s]
        piece = sd.drawn_piece
        if reves and piece is not None and piece.kind == PIECE_KIND_MACHINE and sd.dice:
            ms = cfg.seat_of(piece.peuple or "")
            if ms is not None and not sim.rayons[ms].est_rase:
                for de in (sd.kept_die,) if sd.kept_die else sd.dice:
                    for tid, ts in reves:
                        a: Action = ("TUILE", tid, False)
                        if cfg.oubli_deux_peuples and s in ts.occupants:
                            continue  # mon second pion n'y servirait à rien : il faut un autre Peuple
                        if ts.reve_col == de and t.case_d_oubli(sim, de) and len(ts.occupants) < 2 and a in legal:
                            return a
        if cfg.oubli_deux_peuples and vague == 2:
            tid_aide = self._aide_attendue(sim, [x for x in reves if x[1].occupants]).get(s)
            if tid_aide is not None and ("TUILE", tid_aide, False) in legal:
                return ("TUILE", tid_aide, False)
        for tid, ts in reves:
            if tid not in (_REVE_QUI_ATTIRE, _REVE_QUI_GLISSE) or len(ts.occupants) >= 2 or s in ts.occupants:
                continue
            if s not in cfg.tile_lien_seats(tid):
                continue
            utile = ts.reve_col > 1 if tid == _REVE_QUI_GLISSE else t.case_d_oubli(sim, ts.reve_col)
            a = ("TUILE", tid, False)
            if utile and a in legal:
                return a
        for tid in t.listes["GARDIEN_OUBLI"]:
            ts = sim.tiles[tid]
            a = ("TUILE", tid, False)
            if ts.status == STATUS_ACTIF and not ts.occupants and s == cfg.tile_lien_seats(tid)[sim.tour % 2] and a in legal:
                return a
        if vague == 2:
            for tid, ts in reves:  # un Rêve coincé sur une case sans Oubli : un pion le fait glisser d'une case
                a = ("TUILE", tid, False)
                if (
                    not ts.occupants
                    and tid != _REVE_QUI_GLISSE
                    and self._reve_coince(sim, ts.reve_col)
                    and s == cfg.tile_lien_seats(tid)[sim.tour % 2]
                    and a in legal
                ):
                    return a
        return None

    def _aide_attendue(self, sim: GameState, servis: list[tuple[str, TileState]]) -> dict[int, str]:
        """Essai `oubli_deux_peuples` : un pion seul sur un Rêve qui peut Oublier est un signal, le Peuple suivant le complète."""
        t = self.t
        signaleurs = {x for _tid, ts in servis for x in ts.occupants}
        pris: dict[int, str] = {}
        for tid, ts in sorted(servis, key=lambda x: x[1].reve_col):
            if len(ts.occupants) != 1 or ts.tambour or not t.case_d_oubli(sim, ts.reve_col):
                continue
            i = t.sieges.index(ts.occupants[0])
            suivants = [x for x in t.sieges[i + 1 :] + t.sieges[:i] if x not in pris]
            aide = next((x for x in suivants if x not in signaleurs), suivants[0] if suivants else None)
            if aide is not None:
                pris[aide] = tid
        return pris

    def _reve_coince(self, sim: GameState, col: int) -> bool:
        """Ce Rêve ne peut pas Oublier là où il est, et pourrait le faire une ou deux cases plus à gauche."""
        t = self.t
        if t.case_d_oubli(sim, col):
            return False
        return any(t.case_d_oubli(sim, c) for c in range(max(1, col - 2), col))

    def _batir_un_gardien(self, sim: GameState, s: int, legal: tuple[Action, ...]) -> Action | None:
        co = self.conduite
        t = self.t
        assert isinstance(t, TableProjet)
        if not co.gardiens or sim.tour > co.dernier_gardien:
            return None
        if sum(1 for tid in t.gardiens if sim.tiles[tid].status != STATUS_A_CONSTRUIRE) >= co.gardiens:
            return None
        libres = [tid for tid in t.gardiens if sim.tiles[tid].status == STATUS_A_CONSTRUIRE and not sim.tiles[tid].in_bag]
        if not libres:
            return None
        tid = min(libres, key=lambda x: (not co.gardien_oubli_dabord or x != _GARDIEN_A_OUBLIS, _numero(x)))
        a: Action = ("TUILE", tid, False)
        return a if s in sim.config.tile_lien_seats(tid) and a in legal else None

    def _consigner(self, sim: GameState, s: int, legal: tuple[Action, ...]) -> Action | None:
        """Le i-ième Gardien libre revient au i-ième Peuple sans consigne, en tournant à chaque tour."""
        if sim.tour > self.conduite.derniere_consigne:
            return None
        tenus = {siege for siege, _marque in sim.protection.values()}
        if s in tenus:
            return None
        libres = sorted((a for a in legal if a[0] == "PROTEGER"), key=lambda a: _numero(a[1]))
        if not libres:
            return None
        file = [x for x in self.t.sieges if x not in tenus]
        i = (file.index(s) - sim.tour) % len(file)
        return libres[i] if i < len(libres) else None

    def _chantier(self, sim: GameState, s: int, legal: tuple[Action, ...]) -> Action | None:
        """Paires fixes dans l'ordre des Peuples ; les Humains bâtissent seuls un Rêve avec leur Tambour."""
        co = self.conduite
        t = self.t
        assert isinstance(t, TableProjet)
        if sim.tour > co.dernier_chantier:
            return None
        cibles = [
            tid
            for nom in co.chantier
            for tid in t.listes[nom]
            if sim.tiles[tid].status == STATUS_A_CONSTRUIRE and not sim.tiles[tid].in_bag
        ]
        if not cibles:
            return None
        batisseur = t.humains if sim.tambour_en_reserve else None
        if batisseur is not None:
            reve = next((c for c in cibles if t.famille[c] == FAMILLE_REVE), None)
            if reve is None:
                batisseur = None
            else:
                a: Action = ("TUILE", reve, True)
                if s == batisseur:
                    return a if a in legal else None
                cibles.remove(reve)
        rangs = [x for x in t.sieges if x != batisseur]
        i = rangs.index(s) // 2
        if i >= len(cibles):
            return None
        a = ("TUILE", cibles[i], False)
        return a if a in legal else None

    def _garder(self, sim: GameState, s: int, vague: int, legal: tuple[Action, ...]) -> Action | None:
        """Sans menace connue : la parcelle où un pion de plus évite le plus de pertes, en moyenne des dés."""
        if vague == 1:
            gains = self._pertes_evitables(sim, (s,), 5)
        else:
            if self._gains_cle != sim.tour:
                self._gains = self._pertes_evitables(sim, tuple(range(self.t.n)), 4)
                self._gains_cle = sim.tour
            gains = self._gains
        meilleur: Action | None = None
        val = 0
        for a in legal:
            if a[0] == "FORET" and len(a) == 4 and not a[3]:
                v = gains.get((a[1], a[2]), 0)
                if v > val:
                    val, meilleur = v, a
        return meilleur

    def _pertes_evitables(self, sim: GameState, secteurs: tuple[int, ...], a_deux: int) -> dict[tuple[int, int], int]:
        """Pour chaque parcelle : pertes qu'un pion évite (poids 12), ou aide à éviter à deux (`a_deux`) ou à plus (1)."""
        t = self.t
        out: dict[tuple[int, int], int] = {}
        for r in secteurs:
            ray = sim.rayons[r]
            if ray.est_rase:
                continue
            for mach in (ray.abatteuse, ray.bulldozer):
                if mach.retiree or mach.anneaux >= 1:
                    continue
                for col in range(1, TRACK_LEN + 1):
                    c = t.combat(sim, r, mach.mtype, col)
                    if c is None:
                        continue
                    rg, seuil = c
                    manque = seuil - t.defense(sim, r, rg)
                    if manque > 0:
                        w = 12 if manque == 1 else a_deux if manque == 2 else 1
                        out[(r, rg)] = out.get((r, rg), 0) + w * t.degat(sim, r, mach.mtype, rg)
        return out

    # --- Confirmation : les pions sans engagement rejoignent les partenaires ---

    def convenir(self, base: GameState, provisoires: dict[int, Action], verrous: frozenset[int]) -> dict[int, Action]:
        """Les pions libres complètent une Parade, puis une tuile ouverte seule, puis doublent une Parade à peine atteinte."""
        t = self.t
        attendues = {s: provisoires[s] for s in t.sieges if s in provisoires}
        ouvreurs = {s for s, a in attendues.items() if _est_ouverture(base, a)}
        libres = [s for s in attendues if s not in verrous and s not in ouvreurs]
        self._soutenir(base, attendues, libres, 1, self.conduite.soutien)
        _apparier(base, attendues, libres, verrous, tie_seed=self.tie_seed)
        self._soutenir(base, attendues, libres, 0, 0)
        return attendues

    def _soutenir(
        self, base: GameState, attendues: dict[int, Action], libres: list[int], manque_min: int, manque_max: int
    ) -> None:
        if not libres:
            return
        t = self.t
        vise = self.conduite.jeton_vise
        apports: dict[tuple[int, int], int] = {}
        for s, pose in attendues.items():
            a: Any = pose
            if a[0] == "FORET" and s not in libres:
                cle = (a[1], a[2])
                apports[cle] = apports.get(cle, 0) + (2 if len(a) >= 5 or a[3] else 1)
        besoins: list[tuple[int, int, int, int, int]] = []
        for (r, rg), n in apports.items():
            p = base.rayons[r].parcelles[rg - 1]
            manque = p.chiffre_grave - t.defense(base, r, rg) - n
            if manque_min <= manque <= manque_max or (manque_max == 0 and manque < 0 and vise):
                besoins.append((manque, -p.arbres_debout, t.rang[r], rg, r))
        besoins.sort()
        if manque_min == 0 and base.fins is not None and presage_joue(base.config, base.fins.essai, PRESAGE_ALLIANCE):
            self._allier(base, attendues, libres)
        for manque, _arbres, _rang, rg, r in besoins:
            nb = max(1, manque)
            if len(libres) < nb:
                continue
            if vise:
                porteur = next((x for x in libres if base.jetons_speciaux_en_main(x)), None)
                if porteur is not None:  # un jeton vaut deux, et toute Parade réussie le fait compter
                    libres.remove(porteur)
                    attendues[porteur] = ("FORET", r, rg, False, base.jetons_speciaux_en_main(porteur)[0])
                    continue
            for _ in range(nb):
                attendues[libres.pop(0)] = ("FORET", r, rg, False)

    def _allier(self, base: GameState, attendues: dict[int, Action], libres: list[int]) -> None:
        """L'Alliance des Deux Mondes : compléter autour d'un jeton le Peuple sauvage ou onirique qui manque."""
        cfg = base.config
        assert base.fins is not None
        cibles = {k for k, v in base.fins.jetons_foret.items() if v}
        cibles |= {(a[1], a[2]) for a in attendues.values() if a[0] == "FORET" and len(a) >= 5}
        for r, rg in sorted(cibles, key=lambda x: (self.t.rang[x[0]], x[1])):
            la = {cfg.peuples[x] for x in base.rayons[r].parcelles[rg - 1].defenseurs}
            la |= {
                cfg.peuples[x]
                for x, a in attendues.items()
                if x not in libres and a[0] == "FORET" and len(a) == 4 and (a[1], a[2]) == (r, rg)
            }
            manquants = [f for f in (PEUPLES_SAUVAGES, PEUPLES_ONIRIQUES) if not la & set(f)]
            venus = []
            for f in manquants:
                x = next((y for y in libres if cfg.peuples[y] in f and y not in venus), None)
                if x is not None:
                    venus.append(x)
            if manquants and len(venus) == len(manquants):
                for x in venus:
                    libres.remove(x)
                    attendues[x] = ("FORET", r, rg, False)

    def choix_req(self, sim: GameState, req: DecisionRequest) -> Any:
        if req.kind == "WAVE2_CONFIRM" and len(req.options) > 1 and self.convention_entraide:
            voulue = self.convenir(sim, dict(req.tentative_wave2), frozenset(req.wave2_locked_seats)).get(req.seat)
            if voulue is not None and voulue in req.options:
                return voulue
            return self.pose(sim, req.seat, 2, req.options)
        return super().choix_req(sim, req)

    # --- Dé des Oiseaux, pouvoirs, Accalmie ---

    def de_prefere(self, sim: GameState, ms: int, mt: str, des: tuple[int, ...]) -> int:
        """Le dé qui envoie la machine sur la case d'un Rêve qui Oublie, sinon celui dont le Combat coûte le moins."""
        t = self.t
        cases = {sim.tiles[tid].reve_col for tid in t.reves if sim.tiles[tid].status == STATUS_ACTIF}
        for i, de in enumerate(des):
            if de in cases and t.case_d_oubli(sim, de):
                return i
        return super().de_prefere(sim, ms, mt, des)

    def _pouvoir(self, sim: GameState, options: tuple[Action, ...], u: int) -> Action:
        t = self.t
        couvertes = {
            sim.tiles[tid].reve_col
            for tid in t.reves
            if sim.tiles[tid].status == STATUS_ACTIF
            and t.reve_servi(sim.tiles[tid])
            and t.case_d_oubli(sim, sim.tiles[tid].reve_col)
        }
        for verbe in ("OUBLIER", "OUBLI_ANNEAU", "ATTIRER"):
            hors = [a for a in options if a[0] == verbe and sim.rayons[a[1]].machine(a[2]).track_col not in couvertes]
            if hors:  # la machine la plus avancée qu'aucun Rêve servi ne va déjà Oublier
                return min(hors, key=lambda a: (-sim.rayons[a[1]].machine(a[2]).pos, t.rang[a[1]], str(a[2])))
        glisser = [a for a in options if a[0] == "COL"]
        if glisser and _REVE_QUI_GLISSE in sim.tiles:
            ts = sim.tiles[_REVE_QUI_GLISSE]
            if len(ts.occupants) >= 2:
                par_case = [0] * (TRACK_LEN + 1)
                for ray in sim.rayons:
                    for mt in MACHINE_TYPES:
                        c = ray.machine(mt).track_col
                        if c and c not in couvertes and t.case_d_oubli(sim, c):
                            par_case[c] += 1
                meilleure = max(glisser, key=lambda a: (par_case[a[1]], a[1]))
                if par_case[meilleure[1]] > (par_case[ts.reve_col] if t.case_d_oubli(sim, ts.reve_col) else 0):
                    return meilleure
                if ("PASSER",) in options:
                    return ("PASSER",)
        actifs = tuple(o for o in options if o[0] not in ("PASSER", "ARRETER"))
        if actifs and u % self.conduite.renoncer_sur:
            return super()._pouvoir(sim, actifs, u >> 3)
        return super()._pouvoir(sim, options, u)

    def _accalmie(self, sim: GameState, options: tuple[Action, ...], u: int) -> Action:
        poids = self.conduite.accalmie[sim.tour >= TOUR_BASCULE]
        groupes: dict[str, list[Action]] = {}
        for a in options:
            groupes.setdefault(a[0], []).append(a)
        tirage = [(nom, w) for nom, w in zip(("PASSER", "ENRACINER", "INFILTRER", "TENDRE_PIEGE"), poids, strict=True) if w and nom in groupes]
        total = sum(w for _nom, w in tirage)
        if not total:
            return options[0]
        x = u % total
        for nom, w in tirage:
            x -= w
            if x < 0:
                if nom == "TENDRE_PIEGE":
                    return self._piege(sim, groupes[nom], u >> 8)
                if nom == "ENRACINER":
                    sym = self.t.symboles
                    return max(groupes[nom], key=lambda a: sym[a[1]])
                return groupes[nom][(u >> 8) % len(groupes[nom])]
        return options[0]


# --- Les deux plans ---

CONDUITES: dict[str, Conduite] = {
    PLAN_SOMMEIL: Conduite(
        poids=(
            (
                (100, 30, 30, 4, 2, 30, 35, 12, 20, 8, 80, 10, 15, 0),
                (200, 60, 30, 4, 2, 30, 35, 12, 20, 32, 10, 10, 8, 0),
            ),
            (
                (100, 30, 30, 8, 2, 480, 35, 48, 20, 8, 10, 10, 15, 0),
                (1600, 960, 30, 8, 2, 60, 35, 12, 20, 8, 10, 10, 8, 0),
            ),
        ),
        accalmie=((2, 0, 40, 400), (2, 0, 40, 400)),
        chantier=("NIDS", "REVES", "NIDS_OUBLI", "GARDIEN_OUBLI"),
        dernier_chantier=5,
        soutien=3,
        approche_des=6,
    ),
    PLAN_EVEIL: Conduite(
        poids=(
            (
                (100, 30, 30, 4, 2, 30, 35, 12, 20, 8, 10, 10, 15, 0),
                (200, 60, 30, 4, 2, 30, 35, 12, 160, 32, 10, 10, 8, 0),
            ),
            (
                (100, 30, 30, 8, 2, 480, 35, 48, 20, 8, 10, 10, 15, 0),
                (1600, 120, 30, 8, 2, 60, 35, 12, 20, 8, 10, 10, 8, 200),
            ),
        ),
        accalmie=((2, 0, 40, 400), (2, 0, 0, 400)),
        chantier=("NIDS", "NIDS_OUBLI", "REVES", "GARDIEN_OUBLI"),
        dernier_chantier=2,
        soutien=2,
        approche_des=99,
        gardiens=2,
        dernier_gardien=3,
        gardien_oubli_dabord=True,
        derniere_consigne=5,
        jeton_partout=True,
        jeton_vise=True,
    ),
}

# Mondes déroulés sous chaque plan, au début de chaque tour, pour choisir entre eux
BUDGET_PLAN: int = 24

PROFILS_PROJET: dict[str, tuple[tuple[str, ...], int]] = {
    "B7_CHOIX": ((PLAN_SOMMEIL, PLAN_EVEIL), 1),
    "B7_CHOIX_X2": ((PLAN_SOMMEIL, PLAN_EVEIL), 2),
    "B7_SOMMEIL": ((PLAN_SOMMEIL,), 1),
    "B7_EVEIL": ((PLAN_EVEIL,), 1),
    # La conduite seule, sans anticipation : ce que vaut le plan, joué par habitude
    "B7_SOMMEIL_SEC": ((PLAN_SOMMEIL,), 0),
    "B7_EVEIL_SEC": ((PLAN_EVEIL,), 0),
}
PROJET_KINDS: tuple[str, ...] = tuple(PROFILS_PROJET)


@lru_cache(maxsize=64)
def _table_projet(cfg: GameConfig) -> TableProjet:
    return TableProjet(cfg)


class JoueurProjet(RolloutAgent):
    """Le joueur par anticipation, dont les parties imaginées sont celles d'une table qui tient un plan."""

    def __init__(
        self,
        bot_seed: int = 0,
        *,
        plans: tuple[str, ...] = (PLAN_SOMMEIL, PLAN_EVEIL),
        budget: int = 1,
        objective: object = None,
        target_ratio: float = 0.65,
        convention_entraide: bool = True,
        prime_equilibre_pct: int = PRIME_EQUILIBRE_PCT,
    ) -> None:
        super().__init__(
            bot_seed,
            budget=budget,
            objective=objective,
            target_ratio=target_ratio,
            convention_entraide=convention_entraide,
            prime_equilibre_pct=prime_equilibre_pct,
        )
        if not plans or any(p not in CONDUITES for p in plans):
            raise ValueError(f"Plans inconnus : {plans!r} (attendu dans {tuple(CONDUITES)!r})")
        self.plans: tuple[str, ...] = tuple(plans)
        self._conduites: dict[tuple[int, str], PolitiqueProjet] = {}
        self._plan_du_tour: dict[int, str] = {}
        self._plans_choisis: dict[tuple[Any, ...], str] = {}

    def _table_de(self, cfg: GameConfig) -> _Table:
        return _table_projet(cfg) if cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT else super()._table_de(cfg)

    def _politique_de(self, obs: PlayerObservation, table: _Table, base: GameState) -> _Politique:
        if not isinstance(table, TableProjet):
            return super()._politique_de(obs, table, base)
        return self.politique_du_plan(table, self.plan_du_tour(obs, table, base))

    def politique_du_plan(self, table: TableProjet, plan: str) -> PolitiqueProjet:
        cle = (id(table), plan)
        pol = self._conduites.get(cle)
        if pol is None:
            pol = PolitiqueProjet(
                table, CONDUITES[plan], convention_entraide=self.convention_entraide, tie_seed=self.bot_seed
            )
            self._conduites[cle] = pol
        return pol

    def plan_du_tour(self, obs: PlayerObservation, table: TableProjet, base: GameState) -> str:
        """Plan de la table pour ce tour, choisi en 1re vague sur ce que tout le monde voit, gardé jusqu'au Ménage."""
        if len(self.plans) == 1:
            return self.plans[0]
        debut = obs.wave == 1 and not obs.paravents_ouverts
        connu = self._plan_du_tour.get(obs.tour)
        if not debut and connu is not None:
            return connu
        # L'état public : mon propre tirage retourne au sac, comme le voient mes partenaires
        pub = base.clone_fast()
        moi = obs.observer_seat
        caches: list[int] = []
        if not obs.paravents_ouverts:
            piece = pub.seat_draws[moi].drawn_piece
            if piece is not None:
                if piece.kind == PIECE_KIND_MINI_TUILE:
                    pub.tiles[table.tuile_du_sac[str(piece.subtype)]].drawn_by_seat = None
                pub.bag.append(piece)
                pub.seat_draws[moi] = SeatDrawState()
            caches = [s for s in table.sieges if (piece is not None if s == moi else obs.seat_draws[s].has_secret_draw)]
        pub.bag.sort(key=lambda bp: (str(bp.kind), str(bp.peuple), str(bp.subtype)))
        cle = (
            obs.tour,
            tuple((p.arbres_debout, p.souches, p.insectes) for s in table.sieges for p in pub.rayons[s].parcelles),
            tuple((tid, ts.status, ts.reve_col) for tid, ts in sorted(pub.tiles.items())),
            tuple((str(bp.kind), str(bp.peuple), str(bp.subtype)) for bp in pub.bag),
            tuple(caches),
        )
        plan = self._plans_choisis.get(cle) if debut else None
        if plan is None:
            plan = self._comparer_les_plans(pub, table, caches, obs.tour)
            if debut:
                if len(self._plans_choisis) > 256:
                    self._plans_choisis.clear()
                self._plans_choisis[cle] = plan
        self._plan_du_tour[obs.tour] = plan
        return plan

    def _comparer_les_plans(self, pub: GameState, table: TableProjet, caches: list[int], tour: int) -> str:
        """Déroule les mêmes mondes sous chaque plan et garde celui du meilleur score moyen (le premier, à égalité)."""
        h = _Hasard(sum(self._graines.values()) + tour * 0x100000001B3 + 0x5D1)
        croyance = (
            _Croyance(pub, table, caches, _pieces_possibles(pub, table), {}, avec_indices=False) if caches else None
        )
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
                pol = self.politique_du_plan(table, plan)
                pol.semer(graine)
                self.parties_deroulees += 1
                res = _derouler_candidat(sim, avenir, pol)
                totaux[i] += table.utilite(res, self.objectif, self.target_ratio, self.prime_equilibre_pct)
        return self.plans[max(range(len(totaux)), key=lambda i: (totaux[i], -i))]


def make_joueur_projet(
    kind: str,
    *,
    bot_seed: int = 0,
    objective: object = None,
    target_ratio: float = 0.65,
    convention_entraide: bool = True,
    prime_equilibre_pct: int = PRIME_EQUILIBRE_PCT,
) -> JoueurProjet:
    """Instancie un joueur à projet par son nom canonique."""
    if kind not in PROFILS_PROJET:
        raise ValueError(f"Joueur à projet inconnu : {kind!r}")
    plans, budget = PROFILS_PROJET[kind]
    return JoueurProjet(
        bot_seed,
        plans=plans,
        budget=budget,
        objective=objective,
        target_ratio=target_ratio,
        convention_entraide=convention_entraide,
        prime_equilibre_pct=prime_equilibre_pct,
    )


__all__ = (
    "CONDUITES",
    "PLAN_EVEIL",
    "PLAN_SOMMEIL",
    "PROFILS_PROJET",
    "PROJET_KINDS",
    "Conduite",
    "JoueurProjet",
    "PolitiqueProjet",
    "TableProjet",
    "make_joueur_projet",
)
