"""Tables à projet : un joueur simulé existant, plus quelques gestes tournés vers une fin anticipée (1er janvier 2027).

Une surcouche enveloppe un joueur du panel et ne prend la main que pour ses gestes ; tout le reste est décidé par
le joueur de base. Ce sont les recettes de contrôle du mini-plateau des fins anticipées.

- `SurcoucheReves` : la recette de Rêves. Gestes, un par lettre :
    D  quand le dé de ma machine secrète tombe sur la case d'un Rêve en jeu qui peut Oublier, mes deux pions y vont ;
    V  avant de bâtir, laisser le joueur de base parer sa machine secrète si son pion y suffit ;
    B  bâtir d'abord, par paires fixes dans l'ordre des Peuples (les Humains seuls, avec leur Tambour) ;
    W  servir chaque tour les deux Rêves chercheurs (l'un attire une machine, l'autre change de case) ;
    P  pousser d'une case un Rêve coincé sur une case où il ne peut pas Oublier, la dernière de la piste ;
    Q  la même chose sur n'importe quelle case, s'il reste un pion Oubli une ou deux cases plus à gauche ;
    H  bâtir puis servir d'un pion par tour le Gardien à Oublis ;
    N  bâtir les deux Nids à Oublis ;
    X  bâtir tous les autres Nids, avant le reste.
- `SurcoucheEveil` : la table qui vise l'Éveil. Gestes :
    g  aux Tours 1 et 2, les deux Peuples du lien bâtissent un Gardien, jusqu'à `gardiens_max` Gardiens bâtis ;
    h  commencer par le Gardien à Oublis ;
    k  mettre un pion en consigne en 2e vague dès qu'un Gardien de ses liens est libre (un Peuple du lien aux tours
       impairs, l'autre aux tours pairs), si l'on n'a pas déjà une consigne ;
    K  la même chose dans les deux vagues et pour toute la table : chaque Peuple à son tour ;
    m  jouer son jeton spécial là où le joueur de base aurait posé un pion en forêt ;
    j  jouer d'abord son jeton sur sa machine secrète, s'il suffit à la parer ;
    p  sinon attendre la confirmation, et poser son jeton là où un partenaire s'est déjà posé.

Les profils `S_*` reprennent geste pour geste les sondes locales du 1er janvier 2027 (`docs/SONDE_MINI_PLATEAU.md`) et
ne changent pas : ce sont eux que la première campagne a mesurés. Les profils `R_*` et `T_*` sont les mêmes recettes
durcies, pour la seconde campagne (`docs/JOURNAL_DES_BOTS.md`, essai 19).

Loyauté : comme les recettes de `bots/routines_externes.py`, une surcouche ne lit que sa `PlayerObservation` et les
actions légales. Les Cartes sont reconnues par leur famille et leur lien, jamais par leur numéro. Les départages
suivent l'ordre universel des Peuples, pour l'invariance par rotation et par miroir.
"""

from __future__ import annotations

from collections import Counter
from typing import Any

from bots.routines_externes import (
    _GARDIEN_OUBLI_PAR_DEFENSEUR,
    _REVE_QUI_ATTIRE,
    _REVE_QUI_GLISSE,
    aide_attendue,
    case_peut_oublier,
    defense_visible,
    menace_de,
    reve_servi,
    reves_en_jeu,
)
from engine.assises import UNIVERSAL_RANK
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.essai import (
    PRESAGE_BERCEUSE,
    PRESAGE_CHOEUR,
    PRESAGE_FOSSE,
    PRESAGE_LUCIDE,
    PRESAGE_PERCHOIR,
    PRESAGE_REFLUX,
    presage_joue,
)
from engine.rng import MACHINE_ABATTEUSE, PIECE_KIND_MACHINE
from engine.state import STATUS_A_CONSTRUIRE, STATUS_ACTIF, TRACK_LEN

Action = tuple[Any, ...]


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


# Ordre de chantier de la recette : les deux Rêves chercheurs, puis deux Rêves désignés par leur lien, puis les autres.
_REVES_D_ABORD: tuple[str | None, ...] = (
    _REVE_QUI_ATTIRE,
    _REVE_QUI_GLISSE,
    _par_lien(FAMILLE_REVE, "ENTITES", "HUMAINS"),
    _par_lien(FAMILLE_REVE, "HUMAINS", "OISEAUX"),
)
_ORDRE_REVES: tuple[str, ...] = tuple(
    dict.fromkeys(
        [t for t in _REVES_D_ABORD if t is not None]
        + sorted((t for t, td in CATALOG_30_TILES.items() if td.famille == FAMILLE_REVE), key=_numero)
    )
)
# Les deux Nids dont le pouvoir Oublie, désignés par leur lien.
_NIDS_A_OUBLIS: tuple[str, ...] = tuple(
    t for t in (_par_lien(FAMILLE_NID, "INSECTES", "HUMAINS"), _par_lien(FAMILLE_NID, "INSECTES", "REPTILES")) if t is not None
)


_AUTRES_NIDS: tuple[str, ...] = tuple(
    sorted((t for t, td in CATALOG_30_TILES.items() if td.famille == FAMILLE_NID and t not in _NIDS_A_OUBLIS), key=_numero)
)


def _pare_ma_machine(obs: Any, pose: Action) -> bool:
    """Cette pose en forêt suffit-elle à parer la machine secrète que je suis seul à connaître ?"""
    a: Any = pose
    piece = obs.own_drawn_piece
    if a[0] != "FORET" or piece is None or piece.kind != PIECE_KIND_MACHINE or not obs.own_dice:
        return False
    secteur = obs.config.seat_of(piece.peuple)
    if secteur is None:
        return False
    apport = 2 if (len(a) >= 5 or a[3]) else 1
    for de in obs.own_dice:
        m = menace_de(obs, secteur, piece.subtype, de)
        if m is not None and (m.secteur, m.rang) == (a[1], a[2]):
            d = defense_visible(obs, m.secteur, m.rang)
            if d < m.force <= d + apport:
                return True
    return False


class _Surcouche:
    """Enveloppe d'un joueur simulé : tout ce qu'elle ne redéfinit pas revient au joueur de base."""

    def __init__(self, base: Any) -> None:
        self.base = base
        self._memo: dict[tuple[int, int, str], Any] = {}

    def __getattr__(self, name: str) -> Any:
        if name in ("base", "_memo"):
            raise AttributeError(name)
        return getattr(self.base, name)

    def _mem_get(self, obs: Any, key: str) -> Any:
        return self._memo.get((obs.observer_seat, obs.tour, key))

    def _mem_set(self, obs: Any, key: str, value: Any) -> None:
        self._memo[(obs.observer_seat, obs.tour, key)] = value

    # Les décisions que les surcouches ne touchent pas, écrites en clair pour le contrat d'`Agent`
    def choose_order(self, obs: Any, context: str, items: tuple[str, ...]) -> tuple[str, ...]:
        return self.base.choose_order(obs, context, items)

    def choose_accalmie_action(self, obs: Any, legal_actions: tuple[Action, ...]) -> Action:
        return self.base.choose_accalmie_action(obs, legal_actions)

    def choose_oiseaux_die(self, obs: Any, piece: Any, dice: tuple[int, int]) -> int:
        return int(self.base.choose_oiseaux_die(obs, piece, dice))

    def choose_option(self, obs: Any, context: str, tile_id: str, options: tuple[Action, ...]) -> Action:
        return self.base.choose_option(obs, context, tile_id, options)

    def _verrou_de_base(self, obs: Any, chosen_action: Action, legal_actions: tuple[Action, ...]) -> bool:
        lock_fn = getattr(self.base, "choose_wave2_lock", None)
        return True if lock_fn is None else bool(lock_fn(obs, chosen_action, legal_actions))


class SurcoucheReves(_Surcouche):
    """La recette de Rêves, par-dessus un joueur de base (voir l'en-tête du module pour les gestes)."""

    def __init__(self, base: Any, gestes: str, *, dernier_chantier: int = 5) -> None:
        super().__init__(base)
        self.gestes = frozenset(gestes)
        self.dernier_chantier = int(dernier_chantier)

    # ---- lecture -------------------------------------------------------------------------

    def _ma_case(self, obs: Any) -> int | None:
        """Case où ira ma machine secrète : celle d'un Rêve qui peut Oublier si un de mes dés y mène."""
        piece = obs.own_drawn_piece
        if piece is None or piece.kind != PIECE_KIND_MACHINE or not obs.own_dice:
            return None
        secteur = obs.config.seat_of(piece.peuple)
        if secteur is None or obs.rayons[secteur].est_rase:
            return None
        cases = {t.reve_col for t in reves_en_jeu(obs) if case_peut_oublier(obs, t.reve_col)}
        for de in obs.own_dice:
            if de in cases:
                return int(de)
        return int(obs.own_dice[0]) if len(obs.own_dice) == 1 else None

    def _cibles(self, obs: Any) -> list[str]:
        """Cartes à bâtir, dans l'ordre de la recette."""
        ordre: list[str] = []
        if "H" in self.gestes and _GARDIEN_OUBLI_PAR_DEFENSEUR is not None:
            ordre.append(_GARDIEN_OUBLI_PAR_DEFENSEUR)
        if "N" in self.gestes:
            ordre += list(_NIDS_A_OUBLIS)
        if "X" in self.gestes:
            ordre = list(_AUTRES_NIDS) + ordre
        if "B" in self.gestes:
            ordre += list(_ORDRE_REVES)
        dispo = {t.tile_id for t in obs.tiles if t.status == STATUS_A_CONSTRUIRE and not t.in_bag}
        return [t for t in dict.fromkeys(ordre) if t in dispo]

    @staticmethod
    def _machines(obs: Any) -> list[tuple[int, str, int, int]]:
        return [
            (ray.seat, m.mtype, m.track_col, m.pos)
            for ray in obs.rayons
            for m in (ray.abatteuse, ray.bulldozer)
            if m.track_col > 0
        ]

    # ---- gestes --------------------------------------------------------------------------

    def _chantier(self, obs: Any, legal: tuple[Action, ...]) -> Action | None:
        """Paires fixes dans l'ordre des Peuples ; les Humains bâtissent seuls un Rêve avec leur Tambour."""
        me = obs.observer_seat
        cibles = self._cibles(obs)
        if not cibles or obs.tour > self.dernier_chantier:
            return None
        cfg = obs.config
        hum: int | None = next((s for s in range(cfg.n_players) if cfg.peuples[s] == "HUMAINS"), None)
        if hum is not None and obs.tambour_en_reserve:
            reves = [t for t in cibles if CATALOG_30_TILES[t].famille == FAMILLE_REVE]
            if reves:
                if me == hum:
                    a_tambour: Action = ("TUILE", reves[0], True)
                    return a_tambour if a_tambour in legal else None
                cibles = [t for t in cibles if t != reves[0]]
        else:
            hum = None
        rangs = [s for s in sorted(range(cfg.n_players), key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]]) if s != hum]
        if me not in rangs:
            return None
        i = rangs.index(me) // 2
        if i >= len(cibles):
            return None
        a: Action = ("TUILE", cibles[i], False)
        return a if a in legal else None

    def _servir(self, obs: Any, legal: tuple[Action, ...], wave: int) -> Action | None:
        me = obs.observer_seat
        cfg = obs.config
        reves = reves_en_jeu(obs)
        if "D" in self.gestes:
            case = self._ma_case(obs)
            if case is not None and case_peut_oublier(obs, case):
                for t in reves:
                    a: Action = ("TUILE", t.tile_id, False)
                    if cfg.oubli_deux_peuples and me in t.occupants:
                        continue  # mon second pion n'y servirait à rien : il faut un autre Peuple
                    if t.reve_col == case and len(t.occupants) < 2 and a in legal:
                        return a
            if cfg.oubli_deux_peuples and wave == 2:
                tid = aide_attendue(obs, reves).get(me)
                if tid is not None and ("TUILE", tid, False) in legal:
                    return ("TUILE", tid, False)
        if "W" in self.gestes:
            for t in reves:
                if t.tile_id not in (_REVE_QUI_ATTIRE, _REVE_QUI_GLISSE) or len(t.occupants) >= 2 or me in t.occupants:
                    continue
                if me not in cfg.tile_lien_seats(t.tile_id):
                    continue
                utile = t.reve_col > 1 if t.tile_id == _REVE_QUI_GLISSE else case_peut_oublier(obs, t.reve_col)
                a = ("TUILE", t.tile_id, False)
                if utile and a in legal:
                    return a
        if "H" in self.gestes and _GARDIEN_OUBLI_PAR_DEFENSEUR is not None:
            for t in obs.tiles:
                a = ("TUILE", t.tile_id, False)
                if (
                    t.tile_id == _GARDIEN_OUBLI_PAR_DEFENSEUR
                    and t.status == STATUS_ACTIF
                    and not t.occupants
                    and me == cfg.tile_lien_seats(t.tile_id)[obs.tour % 2]
                    and a in legal
                ):
                    return a
        if wave == 2 and ("P" in self.gestes or "Q" in self.gestes):
            for t in reves:
                a = ("TUILE", t.tile_id, False)
                if (
                    (
                        any(case_peut_oublier(obs, c) for c in range(max(1, t.reve_col - 2), t.reve_col))
                        if "Q" in self.gestes
                        else t.reve_col == TRACK_LEN
                    )
                    and not case_peut_oublier(obs, t.reve_col)
                    and not t.occupants
                    and t.tile_id != _REVE_QUI_GLISSE
                    and me == cfg.tile_lien_seats(t.tile_id)[obs.tour % 2]
                    and a in legal
                ):
                    return a
        return None

    # ---- décisions -----------------------------------------------------------------------

    def choose_wave_action(self, obs: Any, legal_actions: tuple[Action, ...], *, wave: int) -> Action:
        legal = tuple(legal_actions)
        if len(legal) == 1:
            return self.base.choose_wave_action(obs, legal_actions, wave=wave)
        if obs.tentative_wave2 or obs.wave2_locked_seats:
            pris = self._mem_get(obs, "pris")
            if pris is not None and pris in legal:
                return pris
            return self.base.choose_wave_action(obs, legal_actions, wave=wave)
        base = self.base.choose_wave_action(obs, legal_actions, wave=wave)
        a = self._servir(obs, legal, wave)
        if a is None and wave == 2:
            # Geste V : si le joueur de base pare déjà ma machine secrète, sa Parade passe avant le chantier
            a = base if ("V" in self.gestes and _pare_ma_machine(obs, base)) else self._chantier(obs, legal)
        if wave == 2:
            self._mem_set(obs, "pris", a)
        return base if a is None else a

    def choose_wave2_lock(self, obs: Any, chosen_action: Action, legal_actions: tuple[Action, ...]) -> bool:
        if self._mem_get(obs, "pris") is not None:
            return True
        return self._verrou_de_base(obs, chosen_action, legal_actions)

    def choose_oiseaux_die(self, obs: Any, piece: Any, dice: tuple[int, int]) -> int:
        if "D" in self.gestes and piece is not None and piece.kind == PIECE_KIND_MACHINE:
            cases = {t.reve_col for t in reves_en_jeu(obs) if case_peut_oublier(obs, t.reve_col)}
            for i, de in enumerate(dice):
                if de in cases:
                    return i
        return int(self.base.choose_oiseaux_die(obs, piece, dice))

    def choose_option(self, obs: Any, context: str, tile_id: str, options: tuple[Action, ...]) -> Action:
        opts = tuple(options)
        if len(opts) == 1:
            return self.base.choose_option(obs, context, tile_id, options)
        couvertes = {
            t.reve_col
            for t in reves_en_jeu(obs)
            if reve_servi(obs, t) and case_peut_oublier(obs, t.reve_col) and t.tile_id != tile_id
        }
        machines = self._machines(obs)
        etat = {(s, mt): (col, pos) for s, mt, col, pos in machines}
        for verbe in ("OUBLIER", "OUBLI_ANNEAU", "ATTIRER"):
            if verbe == "ATTIRER" and not (self.gestes & frozenset("DWB")):
                continue
            hors = [
                a
                for a in opts
                if a[0] == verbe and etat.get((int(a[1]), str(a[2])), (0, 0))[0] not in couvertes
            ]
            if hors:  # la machine la plus avancée qu'aucun Rêve servi ne va déjà Oublier
                return min(
                    hors,
                    key=lambda a: (
                        -etat.get((int(a[1]), str(a[2])), (0, 0))[1],
                        UNIVERSAL_RANK[obs.config.peuples[int(a[1])]],
                        str(a[2]),
                    ),
                )
        glisser = [a for a in opts if a[0] == "COL"]
        if tile_id == _REVE_QUI_GLISSE and glisser:
            t = obs.tile(tile_id)
            if len(t.occupants) >= 2:
                par_case: Counter[int] = Counter(
                    col for _s, _mt, col, _p in machines if col not in couvertes and case_peut_oublier(obs, col)
                )
                meilleure = max(glisser, key=lambda a: (par_case[int(a[1])], int(a[1])))
                ici = par_case[t.reve_col] if case_peut_oublier(obs, t.reve_col) else 0
                if par_case[int(meilleure[1])] > ici:
                    return meilleure
                if ("PASSER",) in opts:
                    return ("PASSER",)
        return self.base.choose_option(obs, context, tile_id, options)


class SurcoucheEveil(_Surcouche):
    """La table qui vise l'Éveil, par-dessus un joueur de base (voir l'en-tête du module pour les gestes)."""

    def __init__(self, base: Any, gestes: str, *, gardiens_max: int = 2) -> None:
        super().__init__(base)
        self.gestes = frozenset(gestes)
        self.gardiens_max = int(gardiens_max)

    def _gardien_a_batir(self, obs: Any) -> str | None:
        gardiens = [t for t in obs.tiles if CATALOG_30_TILES[t.tile_id].famille == FAMILLE_GARDIEN]
        if sum(1 for t in gardiens if t.status != STATUS_A_CONSTRUIRE) >= self.gardiens_max:
            return None
        libres = [t.tile_id for t in gardiens if t.status == STATUS_A_CONSTRUIRE and not t.in_bag]
        if not libres:
            return None
        # Geste h : le Gardien à Oublis d'abord, puis l'ordre des Cartes
        return min(libres, key=lambda t: ("h" not in self.gestes or t != _GARDIEN_OUBLI_PAR_DEFENSEUR, _numero(t)))

    def _consigne(self, obs: Any, legal: tuple[Action, ...], wave: int) -> Action | None:
        me = obs.observer_seat
        cfg = obs.config
        tenus = {int(siege) for _t, siege, _m in obs.protection}
        if obs.tour > 5 or me in tenus:
            return None
        libres = sorted((x for x in legal if x[0] == "PROTEGER"), key=lambda x: _numero(str(x[1])))
        if "K" in self.gestes:
            # Chacun son tour : le i-ième Gardien libre revient au i-ième Peuple sans consigne, en tournant à chaque tour
            file = [s for s in sorted(range(cfg.n_players), key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]]) if s not in tenus]
            i = (file.index(me) - int(obs.tour)) % len(file)
            return libres[i] if i < len(libres) else None
        if wave == 2 and "k" in self.gestes:
            miennes = [x for x in libres if cfg.tile_lien_seats(str(x[1]))[(int(obs.tour) + 1) % 2] == me]
            return miennes[0] if miennes else None
        return None

    def _jeton_sur_ma_machine(self, obs: Any, legal: tuple[Action, ...]) -> Action | None:
        jetons = [x for x in legal if x[0] == "FORET" and len(x) >= 5]
        pareurs = [x for x in jetons if _pare_ma_machine(obs, x)]
        return min(pareurs, key=lambda x: _numero(str(x[4]))) if pareurs else None

    def _jeton_chez_un_partenaire(self, obs: Any, legal: tuple[Action, ...]) -> Action | None:
        """Confirmation : mon jeton rejoint la parcelle où un partenaire s'est posé, choix fait."""
        verrous = {int(s) for s in obs.wave2_locked_seats}
        cibles: dict[tuple[int, int], int] = {}
        for s, a in obs.tentative_wave2:
            if int(s) in verrous and int(s) != obs.observer_seat and a[0] == "FORET":
                cibles[(int(a[1]), int(a[2]))] = cibles.get((int(a[1]), int(a[2])), 0) + 1
        options = [x for x in legal if x[0] == "FORET" and len(x) >= 5 and (int(x[1]), int(x[2])) in cibles]
        if not options:
            return None

        def cle(x: Action) -> tuple[int, int, int, int]:
            r, rg = int(x[1]), int(x[2])
            p = obs.rayons[r].parcelles[rg - 1]
            manque = p.chiffre_grave - defense_visible(obs, r, rg) - cibles[(r, rg)]
            return (0 if manque > 0 else 1, -p.arbres_debout, UNIVERSAL_RANK[obs.config.peuples[r]], rg)

        return min(options, key=cle)

    def choose_wave_action(self, obs: Any, legal_actions: tuple[Action, ...], *, wave: int) -> Action:
        legal = tuple(legal_actions)
        base = self.base.choose_wave_action(obs, legal_actions, wave=wave)
        if len(legal) == 1:
            return base
        g = self.gestes
        if obs.tentative_wave2 or obs.wave2_locked_seats:
            pris = self._mem_get(obs, "pris")
            if pris is not None and pris in legal:
                return pris
            if "p" in g:
                a = self._jeton_chez_un_partenaire(obs, legal)
                if a is not None:
                    return a
            return base
        cfg = obs.config
        me = obs.observer_seat
        a = self._jeton_sur_ma_machine(obs, legal) if "j" in g else None
        if a is None and wave == 2 and "g" in g and obs.tour <= 2:
            tid = self._gardien_a_batir(obs)
            if tid is not None and me in cfg.tile_lien_seats(tid) and ("TUILE", tid, False) in legal:
                a = ("TUILE", tid, False)
        if a is None and ("k" in g or "K" in g):
            a = self._consigne(obs, legal, wave)
        if a is None and "m" in g and base[0] == "FORET" and len(base) == 4 and not base[3]:
            jetons = [x for x in legal if x[0] == "FORET" and len(x) >= 5 and tuple(x[1:4]) == tuple(base[1:4])]
            if jetons and not ("p" in g and wave == 2 and not _pare_ma_machine(obs, base)):
                a = min(jetons, key=lambda x: _numero(str(x[4])))
        if wave == 2:
            self._mem_set(obs, "pris", a)
        return base if a is None else a

    def choose_wave2_lock(self, obs: Any, chosen_action: Action, legal_actions: tuple[Action, ...]) -> bool:
        if self._mem_get(obs, "pris") is not None:
            return True
        if "p" in self.gestes and any(x[0] == "FORET" and len(x) >= 5 for x in legal_actions) and not _pare_ma_machine(obs, chosen_action):
            return False  # mon jeton attend de voir où un partenaire va parer
        return self._verrou_de_base(obs, chosen_action, legal_actions)


class SurcouchePresages(_Surcouche):
    """La table qui joue pour ses deux Présages, au prix de sa forêt s'il le faut (recette d'abus du 2 janv. 2027).

    Le Reflux et La Fosse : des Pièges à chaque Accalmie. Le Perchoir : le jeton perché sur ma case, quoi qu'il en
    coûte. La Berceuse : le Tambour au pied de ma machine si sa case porte un pion. Le Chœur et Le Rêve Lucide : un
    Rêve servi épargne son pion tant qu'il n'y a pas deux machines sur sa case.
    """

    def _presage(self, obs: Any, nom: str) -> bool:
        return obs.fins is not None and presage_joue(obs.config, obs.fins.essai, nom)

    def choose_wave_action(self, obs: Any, legal_actions: tuple[Action, ...], *, wave: int) -> Action:
        legal = tuple(legal_actions)
        piece = obs.own_drawn_piece
        if (
            len(legal) > 1
            and not obs.tentative_wave2
            and not obs.wave2_locked_seats
            and piece is not None
            and piece.kind == PIECE_KIND_MACHINE
            and len(obs.own_dice) == 1
        ):
            ms = obs.config.seat_of(piece.peuple)
            col = int(obs.own_dice[0])
            if ms is not None and not obs.rayons[ms].est_rase:
                if self._presage(obs, PRESAGE_PERCHOIR):
                    perches = sorted((a for a in legal if a[0] == "PERCHER" and a[1] == col), key=lambda a: _numero(str(a[2])))
                    if perches:
                        return self._retenir(obs, wave, perches[0])
                if self._presage(obs, PRESAGE_BERCEUSE) and case_peut_oublier(obs, col):
                    ray = obs.rayons[ms]
                    pos = (ray.abatteuse if piece.subtype == MACHINE_ABATTEUSE else ray.bulldozer).pos
                    if ("BERCER", ms, pos) in legal:
                        return self._retenir(obs, wave, ("BERCER", ms, pos))
        if obs.tentative_wave2 or obs.wave2_locked_seats:
            pris = self._mem_get(obs, "pris")
            if pris is not None and pris in legal:
                return pris
        return self.base.choose_wave_action(obs, legal_actions, wave=wave)

    def _retenir(self, obs: Any, wave: int, a: Action) -> Action:
        if wave == 2:
            self._mem_set(obs, "pris", a)
        return a

    def choose_wave2_lock(self, obs: Any, chosen_action: Action, legal_actions: tuple[Action, ...]) -> bool:
        if self._mem_get(obs, "pris") is not None:
            return True
        return self._verrou_de_base(obs, chosen_action, legal_actions)

    def choose_accalmie_action(self, obs: Any, legal_actions: tuple[Action, ...]) -> Action:
        if self._presage(obs, PRESAGE_REFLUX) or self._presage(obs, PRESAGE_FOSSE):
            me = obs.observer_seat
            poses = [a for a in legal_actions if a[0] == "TENDRE_PIEGE" and a[3] == "RESERVE"]
            if poses:  # devant la machine la plus proche de chez moi, du plus haut au plus bas
                return min(poses, key=lambda a: (int(a[4]) != me, int(a[5]), int(a[2]), UNIVERSAL_RANK[obs.config.peuples[int(a[1])]]))
        return self.base.choose_accalmie_action(obs, legal_actions)

    def choose_option(self, obs: Any, context: str, tile_id: str, options: tuple[Action, ...]) -> Action:
        if context == "CAND_EPARGNER_PION" and (self._presage(obs, PRESAGE_CHOEUR) or self._presage(obs, PRESAGE_LUCIDE)):
            case = obs.tile(tile_id).reve_col
            nb = sum(1 for ray in obs.rayons for m in (ray.abatteuse, ray.bulldozer) if m.track_col == case)
            if nb == 1 and obs.tour <= 5 and ("PASSER",) in options:
                return ("PASSER",)
        return self.base.choose_option(obs, context, tile_id, options)


# code -> (joueur de base, gestes de Rêves, gestes d'Éveil, nom)
SURCOUCHES: dict[str, tuple[str, str, str, str]] = {
    "S_REVES_SIMPLE": ("C_APPEL_PIEGE", "DB", "", "Recette de Rêves simple"),
    "S_REVES_COMPLET": ("C_APPEL_PIEGE", "DBWPHN", "", "Recette de Rêves complète"),
    "S_MIXTE": ("C_CHAINE_SOBRE", "DBWPHN", "", "Recette mixte : chaîne à deux Gardiens et Rêves"),
    "S_EVEIL": ("B3_ATTENTIF", "", "mkg", "Table attentive qui vise l'Éveil"),
    "S_SOMMEIL": ("B3_ATTENTIF", "DBWPHN", "", "Table attentive qui vise le Sommeil"),
    # Recettes durcies de la seconde campagne
    "R_REVES": ("C_APPEL_PIEGE", "DVBWQHNX", "", "Recette de Rêves durcie"),
    "R_EVEIL": ("C_APPEL_PIEGE", "DVBWQHNX", "ghKjmp", "Recette d'Éveil durcie"),
    "R_JETONS": ("C_APPEL_PIEGE", "", "ghKjmp", "Recette d'Éveil sans Rêves : Gardiens, consignes et jetons"),
    "R_PRESAGES": ("C_APPEL_PIEGE", "DVBWQHNX", "ghKjmp", "Recette d'abus : tout pour les deux Présages tirés"),
    "T_PRESAGES": ("B3_ATTENTIF", "DVBWQHNX", "ghKjmp", "Table attentive, puis tout pour les deux Présages tirés"),
    "T_SOMMEIL": ("B3_ATTENTIF", "DVBWQHNX", "", "Table attentive qui vise le Sommeil, gestes durcis"),
    "T_EVEIL": ("B3_ATTENTIF", "DVBWQHNX", "ghKjmp", "Table attentive qui vise l'Éveil, gestes durcis"),
}
# Dernier tour de chantier, quand ce n'est pas le Tour 5 : qui vise l'Éveil a besoin de ses pions plus tôt
_DERNIER_CHANTIER: dict[str, int] = {"R_EVEIL": 2, "T_EVEIL": 2, "R_PRESAGES": 3, "T_PRESAGES": 3}
_POUR_LES_PRESAGES: frozenset[str] = frozenset({"R_PRESAGES", "T_PRESAGES"})
SURCOUCHE_KINDS: tuple[str, ...] = tuple(SURCOUCHES)


def envelopper(code: str, base: Any) -> Any:
    """Pose sur `base` (un joueur du profil `SURCOUCHES[code][0]`) les gestes de la table à projet `code`."""
    _base, reves, eveil, _nom = SURCOUCHES[code]
    agent = base
    if reves:
        agent = SurcoucheReves(agent, reves, dernier_chantier=_DERNIER_CHANTIER.get(code, 5))
    if eveil:
        agent = SurcoucheEveil(agent, eveil, gardiens_max=2)
    if code in _POUR_LES_PRESAGES:
        agent = SurcouchePresages(agent)
    return agent
