"""Tables à projet : un joueur simulé existant, plus quelques gestes tournés vers une fin anticipée (1er janvier 2027).

Une surcouche enveloppe un joueur du panel et ne prend la main que pour ses gestes ; tout le reste est décidé par
le joueur de base. Ce sont les recettes de contrôle du mini-plateau des fins anticipées, reprises geste pour geste
des sondes locales du 1er janvier 2027 (`docs/SONDE_MINI_PLATEAU.md`), où elles étaient jouées par-dessus le moteur.

- `SurcoucheReves` : la recette de Rêves. Gestes, un par lettre :
    D  quand le dé de ma machine secrète tombe sur la case d'un Rêve en jeu qui peut Oublier, mes deux pions y vont ;
    B  bâtir d'abord, par paires fixes dans l'ordre des Peuples (les Humains seuls, avec leur Tambour) ;
    W  servir chaque tour les deux Rêves chercheurs (l'un attire une machine, l'autre change de case) ;
    P  pousser d'une case un Rêve coincé sur une case où il ne peut pas Oublier, la dernière de la piste ;
    H  bâtir puis servir d'un pion par tour le Gardien à Oublis ;
    N  bâtir les deux Nids à Oublis.
- `SurcoucheEveil` : la table qui vise l'Éveil. Gestes :
    g  aux Tours 1 et 2, les deux Peuples du lien bâtissent un Gardien, jusqu'à `gardiens_max` Gardiens bâtis ;
    k  mettre un pion en consigne dès qu'un Gardien de ses liens est libre (un Peuple du lien aux tours impairs,
       l'autre aux tours pairs), si l'on n'a pas déjà une consigne ;
    m  jouer son jeton spécial là où le joueur de base aurait posé un pion en forêt.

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
    case_peut_oublier,
    reves_en_jeu,
)
from engine.assises import UNIVERSAL_RANK
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.rng import PIECE_KIND_MACHINE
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

    def __init__(self, base: Any, gestes: str) -> None:
        super().__init__(base)
        self.gestes = frozenset(gestes)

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
        if not cibles or obs.tour >= 6:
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
                    if t.reve_col == case and len(t.occupants) < 2 and a in legal:
                        return a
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
        if wave == 2 and "P" in self.gestes:
            for t in reves:
                a = ("TUILE", t.tile_id, False)
                if (
                    t.reve_col == TRACK_LEN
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
            a = self._chantier(obs, legal)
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
            if len(t.occupants) >= 2 and case_peut_oublier(obs, t.reve_col) and t.tile_id != tile_id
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

    def choose_wave_action(self, obs: Any, legal_actions: tuple[Action, ...], *, wave: int) -> Action:
        legal = tuple(legal_actions)
        base = self.base.choose_wave_action(obs, legal_actions, wave=wave)
        me = obs.observer_seat
        if len(legal) == 1:
            return base
        if obs.tentative_wave2 or obs.wave2_locked_seats:
            pris = self._mem_get(obs, "pris")
            return pris if (pris is not None and pris in legal) else base
        cfg = obs.config
        a: Action | None = None
        if wave == 2 and "g" in self.gestes and obs.tour <= 2:
            gardiens = [t for t in obs.tiles if CATALOG_30_TILES[t.tile_id].famille == FAMILLE_GARDIEN]
            if sum(1 for t in gardiens if t.status != STATUS_A_CONSTRUIRE) < self.gardiens_max:
                a_batir = sorted(
                    (t.tile_id for t in gardiens if t.status == STATUS_A_CONSTRUIRE and not t.in_bag), key=_numero
                )
                if a_batir and me in cfg.tile_lien_seats(a_batir[0]) and ("TUILE", a_batir[0], False) in legal:
                    a = ("TUILE", a_batir[0], False)
        sans_consigne = not any(int(siege) == me for _t, siege, _m in obs.protection)
        if a is None and wave == 2 and "k" in self.gestes and obs.tour <= 5 and sans_consigne:
            consignes = [
                x for x in legal if x[0] == "PROTEGER" and cfg.tile_lien_seats(str(x[1]))[(int(obs.tour) + 1) % 2] == me
            ]
            if consignes:
                a = min(consignes, key=lambda x: _numero(str(x[1])))
        if a is None and "m" in self.gestes and base[0] == "FORET" and len(base) == 4 and not base[3]:
            jetons = [x for x in legal if x[0] == "FORET" and len(x) >= 5 and tuple(x[1:4]) == tuple(base[1:4])]
            if jetons:
                a = min(jetons, key=lambda x: _numero(str(x[4])))
        if wave == 2:
            self._mem_set(obs, "pris", a)
        return base if a is None else a

    def choose_wave2_lock(self, obs: Any, chosen_action: Action, legal_actions: tuple[Action, ...]) -> bool:
        if self._mem_get(obs, "pris") is not None:
            return True
        return self._verrou_de_base(obs, chosen_action, legal_actions)


# code -> (joueur de base, gestes de Rêves, gestes d'Éveil, nom)
SURCOUCHES: dict[str, tuple[str, str, str, str]] = {
    "S_REVES_SIMPLE": ("C_APPEL_PIEGE", "DB", "", "Recette de Rêves simple"),
    "S_REVES_COMPLET": ("C_APPEL_PIEGE", "DBWPHN", "", "Recette de Rêves complète"),
    "S_MIXTE": ("C_CHAINE_SOBRE", "DBWPHN", "", "Recette mixte : chaîne à deux Gardiens et Rêves"),
    "S_EVEIL": ("B3_ATTENTIF", "", "mkg", "Table attentive qui vise l'Éveil"),
    "S_SOMMEIL": ("B3_ATTENTIF", "DBWPHN", "", "Table attentive qui vise le Sommeil"),
    "X_B6_REVES": ("B6_ROLLOUT", "DBWPHN", "", "Essai : meilleur joueur, gestes de Reves complets"),
    "X_B6_REVES_DB": ("B6_ROLLOUT", "DB", "", "Essai : meilleur joueur, gestes de Reves simples"),
    "X_B6_D": ("B6_ROLLOUT", "D", "", "Essai : meilleur joueur, sert le Reve de sa case secrete"),
    "X_B6_EVEIL": ("B6_ROLLOUT", "", "mkg", "Essai : meilleur joueur, gestes d'Eveil"),
    "X_B6_EVEIL_KM": ("B6_ROLLOUT", "", "mk", "Essai : meilleur joueur, consigne et jeton"),
}
SURCOUCHE_KINDS: tuple[str, ...] = tuple(SURCOUCHES)


def envelopper(code: str, base: Any) -> Any:
    """Pose sur `base` (un joueur du profil `SURCOUCHES[code][0]`) les gestes de la table à projet `code`."""
    _base, reves, eveil, _nom = SURCOUCHES[code]
    agent = base
    if reves:
        agent = SurcoucheReves(agent, reves)
    if eveil:
        agent = SurcoucheEveil(agent, eveil, gardiens_max=2)
    return agent
