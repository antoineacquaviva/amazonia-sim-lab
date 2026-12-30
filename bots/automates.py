"""Bibliothèque isolée des 6 routines réflexes Marche 3bis (paliers 1 à 3).

Strictement étanche :
- Lecture exclusive de `PlayerObservation` (zéro accès moteur caché).
- Zéro déroulement (rollout), zéro arbre de recherche, zéro appel à `valuation.py`.
- Zéro identifiant de Grande Carte : raisonnement exclusif sur les propriétés publiques.
- Départage déterministe invariant par rotation et miroir via `UNIVERSAL_RANK` et
  `_action_tie_key` / `_canonical_choice_key`.
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any

from bots.agents import _action_tie_key, _advance_obs_pos, _canonical_choice_key
from engine.assises import UNIVERSAL_RANK
from engine.catalog import (
    CATALOG_30_TILES,
    FAMILLE_GARDIEN,
    FAMILLE_NID,
    FAMILLE_REVE,
)
from engine.catalog_candidat import candidat_places_en_jeu
from engine.core import Action
from engine.regles import compute_combat_values
from engine.rng import (
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    PIECE_KIND_MACHINE,
    BagPiece,
)
from engine.state import (
    PEUPLE_HUMAINS,
    PEUPLE_REPTILES,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    ParcelObs,
    PlayerObservation,
    RayonObs,
    TileObs,
)

AUTOMATE_KINDS: tuple[str, ...] = (
    "A1_GARDIEN_COEUR",
    "A2_BLOQUEUR_CONTACT",
    "A3_SENTINELLE_SECRET",
    "A4_BATISSEUR_MECANIQUE",
    "A5_OBSEDE_REVES",
    "A6_COIN_DE_NAPPE",
)

_TENIR_PARCEL_RE = re.compile(r":p([1-5])$")


@dataclass(frozen=True, slots=True)
class _SecretThreat:
    seat: int
    mtype: str
    col: int
    dest_rang: int
    force: int
    def_visible: int
    has_anneau: bool
    on_piege: bool

    @property
    def besoin(self) -> int:
        if self.has_anneau or self.on_piege:
            return 0
        return max(0, self.force - self.def_visible)


def _ur(obs: PlayerObservation, seat: int) -> int:
    return UNIVERSAL_RANK[obs.config.peuples[seat]]


def _ur_peuple(peuple: str) -> int:
    return UNIVERSAL_RANK[peuple]


def _parcel_visible_defense(obs: PlayerObservation, seat: int, rang: int) -> int:
    p = obs.rayons[seat].parcelles[rang - 1]
    n_def = len(p.defenseurs)
    duel_bonus = 1 if (p.duel and n_def >= 1) else 0
    caiman_bonus = 1 if (obs.caiman_pos == (seat, rang)) else 0
    extra = 0
    for (br, bp), val in obs.candidat_parcel_bonus:
        if br == seat and bp == rang:
            extra += val
    return n_def + p.insectes + duel_bonus + caiman_bonus + extra


def _active_reve_at_col(obs: PlayerObservation, col: int) -> TileObs | None:
    for t in obs.tiles:
        if (
            t.status == STATUS_ACTIF
            and not t.in_bag
            and t.reve_col == col
            and CATALOG_30_TILES[t.tile_id].famille == FAMILLE_REVE
        ):
            return t
    return None


def _reve_count_with_tentative(
    obs: PlayerObservation, tile_id: str, *, only_locked: bool = False
) -> int:
    t = obs.tile(tile_id)
    cnt = len(t.occupants)
    if t.tambour:
        cnt += 1
    if obs.tentative_wave2:
        locked = set(obs.wave2_locked_seats)
        for s, act in obs.tentative_wave2:
            if only_locked and s not in locked:
                continue
            if isinstance(act, tuple) and len(act) >= 2 and act[0] == "TUILE" and act[1] == tile_id:
                cnt += 1
                if len(act) >= 3 and act[2]:
                    cnt += 1
    return cnt


def _chantier_counts(obs: PlayerObservation) -> tuple[dict[str, int], dict[str, int]]:
    """Retourne (total_avec_provisoires, definitifs_seuls) par identifiant de tuile À construire."""
    total: dict[str, int] = {}
    locked_only: dict[str, int] = {}
    for t in obs.tiles:
        if t.status == STATUS_A_CONSTRUIRE:
            base = len(t.occupants) + (1 if t.tambour else 0)
            total[t.tile_id] = base
            locked_only[t.tile_id] = base
    locked_seats = set(obs.wave2_locked_seats)
    for s, act in obs.tentative_wave2:
        if isinstance(act, tuple) and len(act) >= 2 and act[0] == "TUILE":
            tid = str(act[1])
            if tid in total:
                inc = 2 if (len(act) >= 3 and act[2]) else 1
                total[tid] += inc
                if s in locked_seats:
                    locked_only[tid] += inc
    return (total, locked_only)


def _own_tentative_action(obs: PlayerObservation) -> Action | None:
    for s, act in obs.tentative_wave2:
        if s == obs.observer_seat:
            return act
    return None


def _is_confirm_wave(obs: PlayerObservation) -> bool:
    return bool(obs.tentative_wave2)


def _own_lien_set(obs: PlayerObservation) -> frozenset[str]:
    return frozenset(obs.config.lien_tiles(obs.observer_seat))


def _threat_for_die(
    obs: PlayerObservation, piece: BagPiece | None, col: int
) -> _SecretThreat | None:
    if piece is None or piece.kind != PIECE_KIND_MACHINE or piece.peuple is None or piece.subtype is None:
        return None
    seat = obs.config.seat_of(piece.peuple)
    if seat is None:
        return None
    ray = obs.rayons[seat]
    if ray.est_rase:
        return None
    mach = ray.abatteuse if piece.subtype == MACHINE_ABATTEUSE else ray.bulldozer
    if mach.retiree or mach.pos <= 0:
        return None
    tf = obs.tactic_at(col)
    dest = _advance_obs_pos(ray, mach.pos, tf.avance)
    p = ray.parcelles[dest - 1]
    ev = compute_combat_values(p.chiffre_grave, dest, tf, 0, 0, False)
    return _SecretThreat(
        seat=seat,
        mtype=piece.subtype,
        col=col,
        dest_rang=dest,
        force=ev.seuil,
        def_visible=_parcel_visible_defense(obs, seat, dest),
        has_anneau=mach.anneaux > 0,
        on_piege=p.piege,
    )


def _front_of_machine(ray: RayonObs, mtype: str) -> int | None:
    """Parcelle boisée juste devant `mtype` (ou sa propre parcelle / plus profonde)."""
    if ray.est_rase or ray.dernier_rempart is None:
        return None
    mach = ray.abatteuse if mtype == MACHINE_ABATTEUSE else ray.bulldozer
    if mach.retiree or mach.pos <= 0:
        return ray.dernier_rempart
    target = min(ray.dernier_rempart, mach.pos + 1)
    if ray.parcelles[target - 1].est_boisee:
        return target
    if ray.parcelles[mach.pos - 1].est_boisee:
        return mach.pos
    return ray.dernier_rempart


def _own_machine_parcel(ray: RayonObs, mtype: str) -> int | None:
    if ray.est_rase:
        return None
    mach = ray.abatteuse if mtype == MACHINE_ABATTEUSE else ray.bulldozer
    if not mach.retiree and mach.pos > 0 and ray.parcelles[mach.pos - 1].est_boisee:
        return mach.pos
    return ray.dernier_rempart


def _own_wooded_rangs_desc(ray: RayonObs) -> list[int]:
    if ray.est_rase:
        return []
    return [p.rang for p in sorted(ray.parcelles, key=lambda x: x.rang, reverse=True) if p.est_boisee]


def _pick_foret(
    legal_actions: Sequence[Action], seat: int, rang: int, *, prefer_duel: bool = False
) -> Action | None:
    if prefer_duel:
        duel_act = ("FORET", seat, rang, True)
        if duel_act in legal_actions:
            return duel_act
    plain = ("FORET", seat, rang, False)
    if plain in legal_actions:
        return plain
    return None


def _pick_tuile(
    legal_actions: Sequence[Action], tid: str, *, prefer_tambour: bool = False
) -> Action | None:
    if prefer_tambour:
        t_act = ("TUILE", tid, True)
        if t_act in legal_actions:
            return t_act
    plain = ("TUILE", tid, False)
    if plain in legal_actions:
        return plain
    return None


def _is_two_place_active(t: TileObs) -> bool:
    return (
        t.status == STATUS_ACTIF
        and not t.in_bag
        and candidat_places_en_jeu(t.tile_id) == 2
    )


def _table_total_souches(obs: PlayerObservation) -> int:
    return sum(r.total_souches for r in obs.rayons)


def _parse_tenir_info(obs: PlayerObservation, context: str) -> tuple[int | None, ParcelObs | None, bool]:
    """Extrait (rang, parcelle, coupe_rase_imminente) depuis le contexte d'Assaut."""
    m = _TENIR_PARCEL_RE.search(context)
    if m is None:
        return (None, None, False)
    rang = int(m.group(1))
    ray = obs.rayons[obs.observer_seat]
    p = ray.parcelles[rang - 1]
    is_patron = obs.patron_ray == obs.observer_seat
    is_heart = rang == 5
    is_last_wooded = sum(1 for px in ray.parcelles if px.arbres_debout > 0) <= p.arbres_debout
    coupe_rase = is_heart or is_patron or (p.arbres_debout > 0 and is_last_wooded)
    return (rang, p, coupe_rase)


def _machine_danger_score(obs: PlayerObservation, seat: int, mtype: str) -> tuple[int, int, int, int]:
    """Score canonique de dangerosité d'une machine (plus élevé = plus menaçante)."""
    ray = obs.rayons[seat]
    mach = ray.abatteuse if mtype == MACHINE_ABATTEUSE else ray.bulldozer
    is_abat = 1 if mtype == MACHINE_ABATTEUSE else 0
    pos = mach.pos if not mach.retiree else 0
    ann = 0 if mach.anneaux > 0 else 1
    return (pos, is_abat, ann, -_ur(obs, seat))


def _parcel_priority_score(obs: PlayerObservation, seat: int, rang: int) -> tuple[int, int, int, int, int]:
    """Score canonique d'une parcelle boisée pour placer un bonus défensif ou un Nid."""
    ray = obs.rayons[seat]
    p = ray.parcelles[rang - 1]
    has_mach = 1 if (ray.abatteuse.pos == rang and not ray.abatteuse.retiree) or (
        ray.bulldozer.pos == rang and not ray.bulldozer.retiree
    ) else 0
    has_abat = 1 if (ray.abatteuse.pos == rang and not ray.abatteuse.retiree) else 0
    return (has_abat, has_mach, p.arbres_debout, rang, -_ur(obs, seat))


def _most_advanced_abatteuse_parcel(obs: PlayerObservation, seat_filter: Sequence[int] | None = None) -> tuple[int, int] | None:
    best_key: tuple[int, int, int] | None = None
    best_pos: tuple[int, int] | None = None
    for s in obs.config.universal_seats:
        if seat_filter is not None and s not in seat_filter:
            continue
        ray = obs.rayons[s]
        if ray.est_rase:
            continue
        if not ray.abatteuse.retiree and ray.abatteuse.pos > 0:
            rang = ray.abatteuse.pos
            key = (rang, ray.parcelles[rang - 1].arbres_debout, -_ur(obs, s))
            if best_key is None or key > best_key:
                best_key = key
                best_pos = (s, rang)
    return best_pos


def _reve_present_at_col(obs: PlayerObservation, col: int) -> bool:
    return _active_reve_at_col(obs, col) is not None


class _BaseAutomate:
    """Socle commun pur `PlayerObservation` avec repli légal déterministe invariant."""

    kind: str = "AUTOMATE"

    def __init__(self, bot_seed: int = 0) -> None:
        self.bot_seed = int(bot_seed)

    def _tie(self, obs: PlayerObservation, act: Action) -> tuple[Any, ...]:
        return _action_tie_key(obs, act, bot_seed=self.bot_seed)

    def _canon(self, obs: PlayerObservation, act: Action) -> tuple[Any, ...]:
        return _canonical_choice_key(obs.config.peuples, act)

    def _own_threat(self, obs: PlayerObservation) -> _SecretThreat | None:
        piece = obs.own_drawn_piece
        if piece is None or not obs.own_dice:
            return None
        if len(obs.own_dice) == 2:
            idx = self.choose_oiseaux_die(obs, piece, (obs.own_dice[0], obs.own_dice[1]))
            col = obs.own_dice[1 if idx else 0]
        else:
            col = obs.own_dice[0]
        return _threat_for_die(obs, piece, col)

    def _deepest_fallback(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        prefer_duel: bool = False,
        rank_index: int = 0,
    ) -> Action:
        ray = obs.rayons[obs.observer_seat]
        rangs = _own_wooded_rangs_desc(ray)
        if rangs:
            idx = min(rank_index, len(rangs) - 1)
            act = _pick_foret(legal_actions, obs.observer_seat, rangs[idx], prefer_duel=prefer_duel)
            if act is not None:
                return act
        # Repli sur la parcelle boisée la plus profonde de la table
        forets = [a for a in legal_actions if isinstance(a, tuple) and a[0] == "FORET"]
        if forets:
            return max(
                forets,
                key=lambda a: (
                    int(a[2]),
                    1 if (prefer_duel and a[3]) else (0 if prefer_duel else -int(bool(a[3]))),
                    -_ur(obs, int(a[1])),
                ),
            )
        # Repli sur une Tuile En jeu ou n'importe quelle action légale
        tuiles_actives = [
            a
            for a in legal_actions
            if isinstance(a, tuple)
            and a[0] == "TUILE"
            and obs.tile(str(a[1])).status == STATUS_ACTIF
        ]
        if tuiles_actives:
            return min(tuiles_actives, key=lambda a: self._canon(obs, a))
        return min(legal_actions, key=lambda a: self._canon(obs, a))

    def _front_abatteuse_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        prefer_duel: bool = False,
    ) -> Action | None:
        front = _front_of_machine(obs.rayons[obs.observer_seat], MACHINE_ABATTEUSE)
        if front is None:
            return None
        return _pick_foret(legal_actions, obs.observer_seat, front, prefer_duel=prefer_duel)

    def _best_chantier_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        only_own_lien: bool = False,
        only_reve: bool = False,
        prefer_tambour_on_empty_reve: bool = True,
    ) -> Action | None:
        own_lien = _own_lien_set(obs)
        is_hum = obs.observer_peuple == PEUPLE_HUMAINS
        cands: list[Action] = []
        for a in legal_actions:
            if not (isinstance(a, tuple) and a[0] == "TUILE"):
                continue
            tid = str(a[1])
            t = obs.tile(tid)
            if t.status != STATUS_A_CONSTRUIRE:
                continue
            if only_own_lien and tid not in own_lien:
                continue
            if only_reve and CATALOG_30_TILES[tid].famille != FAMILLE_REVE:
                continue
            if a[2]:
                continue
            cands.append(a)
        if not cands:
            return None
        chosen = min(cands, key=lambda a: self._tie(obs, a))
        tid_c = str(chosen[1])
        t_c = obs.tile(tid_c)
        if (
            prefer_tambour_on_empty_reve
            and is_hum
            and obs.tambour_en_reserve
            and CATALOG_30_TILES[tid_c].famille == FAMILLE_REVE
            and not t_c.occupants
            and not t_c.tambour
        ):
            t_act = _pick_tuile(legal_actions, tid_c, prefer_tambour=True)
            if t_act is not None:
                return t_act
        return chosen

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        _ = (obs, context)
        return tuple(sorted(items, key=lambda x: int(x[1:]) if x.startswith("#") else 0))

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        _ = (obs, piece)
        return 0 if dice[0] >= dice[1] else 1

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        _ = (obs, chosen_action, legal_actions)
        return True

    def _default_mandatory_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        """Réponse déterministe invariante sur tout arrêt obligatoire ou effet hors PASSER."""
        _ = tile_id
        non_pass = [o for o in options if o[0] not in ("PASSER", "ARRETER")]
        pool = non_pass if non_pass else list(options)
        if context == "CAND_DERNIERE_ACCALMIE":
            return self._derniere_accalmie_enraciner(obs, options)
        # Placement de Nid ou pose de pièce sur parcelle : privilégier Abatteuse/arbres/rang
        if all(isinstance(o, tuple) and len(o) == 3 and o[0] == "PARCELLE" for o in pool):
            return max(pool, key=lambda o: _parcel_priority_score(obs, int(o[1]), int(o[2])))
        # Surplus d'ouverture : garder Entités si présent, sinon rang universel le plus bas
        if context == "SURPLUS_OUVERTURE":
            return min(pool, key=lambda o: self._canon(obs, o))
        return min(pool, key=lambda o: self._canon(obs, o))

    def _derniere_accalmie_enraciner(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        enr = [a for a in legal_actions if isinstance(a, tuple) and a[0] == "ENRACINER"]
        if not enr:
            return ("PASSER",) if ("PASSER",) in legal_actions else legal_actions[0]
        if _table_total_souches(obs) <= 0:
            return ("PASSER",) if ("PASSER",) in legal_actions else enr[0]
        return max(
            enr,
            key=lambda a: (
                2 if CATALOG_30_TILES[str(a[1])].famille == FAMILLE_NID else 1,
                1 if str(a[2]) == "TUILE" else 0,
                -CATALOG_30_TILES[str(a[1])].num,
            ),
        )

    def _score_generic_open_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        opt: Action,
        *,
        prefer_reve: bool = False,
    ) -> tuple[Any, ...]:
        """Heuristique locale directe à 1 pas (sans rollout) pour les effets d'Ouverture/Clôture."""
        kind = str(opt[0])
        if kind in ("PASSER", "ARRETER"):
            return (-100, self._canon(obs, opt))
        if kind == "GLISSER":
            col = int(opt[1])
            reve_bonus = 20 if (prefer_reve and 1 <= col <= 5) else 0
            return (10 + reve_bonus + (6 - col), self._canon(obs, opt))
        if kind in ("OUBLIER", "OUBLI_ANNEAU", "RECULER", "ANACONDA", "INVERSER", "IGUANE_RECULER"):
            ms, mt = int(opt[1]), str(opt[2])
            return (50, *_machine_danger_score(obs, ms, mt))
        if kind == "DECALER":
            ms, mt, delta = int(opt[1]), str(opt[2]), int(opt[3])
            ray = obs.rayons[ms]
            mach = ray.abatteuse if mt == MACHINE_ABATTEUSE else ray.bulldozer
            nxt_col = max(1, min(6, mach.track_col + delta))
            on_reve = 30 if (prefer_reve and 1 <= nxt_col <= 5 and _reve_present_at_col(obs, nxt_col)) else 0
            tf = obs.tactic_at(nxt_col)
            # Préférer envoyer la machine loin (col plus basse ou force plus basse)
            return (40 + on_reve - tf.mod_seuil * 5 - nxt_col, *_machine_danger_score(obs, ms, mt))
        if kind == "COLIBRI_DECALER_POSER":
            mp, mt, dp, pr = str(opt[1]), str(opt[2]), str(opt[3]), int(opt[4])
            ms = obs.config.seat_of(mp)
            ds = obs.config.seat_of(dp)
            assert ms is not None and ds is not None
            ray_m = obs.rayons[ms]
            mach = ray_m.abatteuse if mt == MACHINE_ABATTEUSE else ray_m.bulldozer
            nxt_col = max(1, mach.track_col - 1)
            on_reve = 30 if (prefer_reve and 1 <= nxt_col <= 5 and _reve_present_at_col(obs, nxt_col)) else 0
            return (45 + on_reve, *_parcel_priority_score(obs, ds, pr))
        if kind == "ATTIRER":
            ms, mt = int(opt[1]), str(opt[2])
            cur_col = obs.tile(tile_id).reve_col
            if 1 <= cur_col <= 5 and prefer_reve:
                return (80, *_machine_danger_score(obs, ms, mt))
            return (30, *_machine_danger_score(obs, ms, mt))
        if kind == "ECHANGER_JETONS":
            ms1, mt1, ms2, mt2 = int(opt[1]), str(opt[2]), int(opt[3]), str(opt[4])
            c1 = (obs.rayons[ms1].abatteuse if mt1 == MACHINE_ABATTEUSE else obs.rayons[ms1].bulldozer).track_col
            c2 = (obs.rayons[ms2].abatteuse if mt2 == MACHINE_ABATTEUSE else obs.rayons[ms2].bulldozer).track_col
            reve_gain = 0
            if prefer_reve:
                reve_gain = int(_reve_present_at_col(obs, c1)) + int(_reve_present_at_col(obs, c2))
            return (35 + 20 * reve_gain, *_machine_danger_score(obs, ms1, mt1))
        if kind == "METTRE_EN_JEU":
            tid_t = str(opt[1])
            fam = CATALOG_30_TILES[tid_t].famille
            f_bonus = 25 if (prefer_reve and fam == FAMILLE_REVE) else (15 if fam == FAMILLE_NID else 10)
            return (40 + f_bonus, -CATALOG_30_TILES[tid_t].num)
        if kind == "ENTRER_SAC":
            return (25, self._canon(obs, opt))
        if kind == "POSER_ANNEAU":
            ms, mt = int(opt[1]), str(opt[2])
            return (60, *_machine_danger_score(obs, ms, mt))
        if kind in ("PARCELLE", "PIEGE", "DUEL", "AMENER_DUEL", "TAMANOIR_POS", "TEJU_POS", "DEPLOYER_GROUPE", "MATAMATA_COUVRIR"):
            return (35, *_parcel_priority_score(obs, int(opt[1]), int(opt[2])))
        if kind == "PARCELLE_COULEUR":
            return (35, *_parcel_priority_score(obs, int(opt[2]), int(opt[3])))
        if kind == "PIEGE_VERS_ANNEAU":
            ms, mt = int(opt[3]), str(opt[4])
            return (45, *_machine_danger_score(obs, ms, mt))
        if kind == "ANNEAU_VERS_PIEGE":
            dr, dp = int(opt[3]), int(opt[4])
            return (40, *_parcel_priority_score(obs, dr, dp))
        if kind == "ENRACINER":
            return (50, -CATALOG_30_TILES[str(opt[1])].num)
        if kind == "ECHANGE" and len(opt) >= 6:
            return (40, *_parcel_priority_score(obs, int(opt[4]), int(opt[5])))
        if kind == "BIVOUAC_ETOUFFER" and len(opt) >= 3:
            return (55, *_machine_danger_score(obs, int(opt[1]), str(opt[2])))
        if kind == "JARDINS_ALTERER" and len(opt) >= 3:
            return (50, *_machine_danger_score(obs, int(opt[1]), str(opt[2])))
        if kind == "ANACONDA_CAPTURER" and len(opt) >= 4:
            return (55, *_machine_danger_score(obs, int(opt[2]), str(opt[3])))
        if kind == "ARA_REVE" and len(opt) >= 2:
            return (30 + (10 if prefer_reve else 0), -CATALOG_30_TILES[str(opt[1])].num)
        if kind == "REVE_HUMAINS" and len(opt) >= 2:
            return (30 + (10 if prefer_reve else 0), -CATALOG_30_TILES[str(opt[1])].num)
        if kind == "REVE_HUMAINS_COULEUR" and len(opt) >= 3:
            return (30 + (10 if prefer_reve else 0), -CATALOG_30_TILES[str(opt[2])].num)
        _ = context
        return (20, self._canon(obs, opt))

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        raise NotImplementedError

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        raise NotImplementedError

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        raise NotImplementedError


# =====================================================================
# Palier 1 — Réflexes aveugles
# =====================================================================


class A1GardienCoeurAgent(_BaseAutomate):
    """A1 : défend ses parcelles boisées les plus profondes, tient toujours, passe le reste."""

    kind = "A1_GARDIEN_COEUR"

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]
        if wave == 1:
            return self._deepest_fallback(obs, legal_actions, prefer_duel=True, rank_index=0)
        return self._deepest_fallback(obs, legal_actions, prefer_duel=False, rank_index=1)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        if len(options) == 1:
            return options[0]
        if context.startswith("TENIR_COUTE_QUE_COUTE"):
            return ("TENIR",) if ("TENIR",) in options else options[0]
        if context == "CAND_DERNIERE_ACCALMIE":
            return self._derniere_accalmie_enraciner(obs, options)
        if ("PASSER",) in options:
            return ("PASSER",)
        return self._default_mandatory_option(obs, context, tile_id, options)

    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        _ = obs
        return ("PASSER",) if ("PASSER",) in legal_actions else legal_actions[0]


class A2BloqueurContactAgent(_BaseAutomate):
    """A2 : pose sur sa propre Abatteuse (V1) et Bulldozer (V2) ; Reptiles tendent un Piège."""

    kind = "A2_BLOQUEUR_CONTACT"

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]
        ray = obs.rayons[obs.observer_seat]
        if wave == 1:
            pos = _own_machine_parcel(ray, MACHINE_ABATTEUSE)
            if pos is not None:
                act = _pick_foret(legal_actions, obs.observer_seat, pos, prefer_duel=True)
                if act is not None:
                    return act
            return self._deepest_fallback(obs, legal_actions, prefer_duel=True, rank_index=0)
        pos_b = _own_machine_parcel(ray, MACHINE_BULLDOZER)
        if pos_b is not None:
            act = _pick_foret(legal_actions, obs.observer_seat, pos_b, prefer_duel=False)
            if act is not None:
                return act
        return self._deepest_fallback(obs, legal_actions, prefer_duel=False, rank_index=0)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        if len(options) == 1:
            return options[0]
        if context.startswith("TENIR_COUTE_QUE_COUTE"):
            rang, _p, _cr = _parse_tenir_info(obs, context)
            if rang in (4, 5) or obs.patron_ray == obs.observer_seat:
                return ("TENIR",) if ("TENIR",) in options else options[0]
            return ("LAISSER_PERCER",) if ("LAISSER_PERCER",) in options else options[0]
        if ("PASSER",) in options:
            return ("PASSER",)
        return self._default_mandatory_option(obs, context, tile_id, options)

    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        if obs.observer_peuple == PEUPLE_REPTILES:
            ray = obs.rayons[obs.observer_seat]
            abat_pos = _own_machine_parcel(ray, MACHINE_ABATTEUSE)
            front_pos = _front_of_machine(ray, MACHINE_ABATTEUSE)
            targets = [p for p in (front_pos, abat_pos) if p is not None]
            traps = [
                a
                for a in legal_actions
                if isinstance(a, tuple)
                and a[0] == "TENDRE_PIEGE"
                and int(a[4]) == obs.observer_seat
                and int(a[5]) in targets
            ]
            if traps:
                return max(
                    traps,
                    key=lambda a: (
                        1 if a[3] == "RESERVE" else 0,
                        1 if int(a[5]) == front_pos else 0,
                        int(a[5]),
                    ),
                )
        return ("PASSER",) if ("PASSER",) in legal_actions else legal_actions[0]


# =====================================================================
# Palier 2 — Un seul signal
# =====================================================================


class A3SentinelleSecretAgent(_BaseAutomate):
    """A3 : couvre uniquement son propre tirage secret selon la Tactique visible."""

    kind = "A3_SENTINELLE_SECRET"

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        t0 = _threat_for_die(obs, piece, dice[0])
        t1 = _threat_for_die(obs, piece, dice[1])
        if t0 is not None and t1 is not None:
            # Minimise F_sec ; à égalité case la plus à droite
            k0 = (t0.force, -dice[0])
            k1 = (t1.force, -dice[1])
            return 0 if k0 <= k1 else 1
        return 0 if dice[0] >= dice[1] else 1

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]
        th = self._own_threat(obs)
        if wave == 1:
            if th is not None and th.seat == obs.observer_seat:
                act = _pick_foret(legal_actions, th.seat, th.dest_rang, prefer_duel=True)
                if act is not None:
                    return act
            front = self._front_abatteuse_action(obs, legal_actions, prefer_duel=False)
            if front is not None:
                return front
            return self._deepest_fallback(obs, legal_actions, prefer_duel=False, rank_index=0)
        if th is not None and th.def_visible < th.force:
            act = _pick_foret(legal_actions, th.seat, th.dest_rang, prefer_duel=False)
            if act is not None:
                return act
        front = self._front_abatteuse_action(obs, legal_actions, prefer_duel=False)
        if front is not None:
            return front
        return self._deepest_fallback(obs, legal_actions, prefer_duel=False, rank_index=0)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        if len(options) == 1:
            return options[0]
        if context.startswith("TENIR_COUTE_QUE_COUTE"):
            _rang, p, coupe_rase = _parse_tenir_info(obs, context)
            if coupe_rase or (p is not None and p.arbres_debout >= 2):
                return ("TENIR",) if ("TENIR",) in options else options[0]
            return ("LAISSER_PERCER",) if ("LAISSER_PERCER",) in options else options[0]
        if context == "CAND_DERNIERE_ACCALMIE":
            return self._derniere_accalmie_enraciner(obs, options)
        if ("PASSER",) in options:
            return ("PASSER",)
        return self._default_mandatory_option(obs, context, tile_id, options)

    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        _ = obs
        return ("PASSER",) if ("PASSER",) in legal_actions else legal_actions[0]


class A4BatisseurMecaniqueAgent(_BaseAutomate):
    """A4 : bâtir, activer les cartes à 2 places, jouer ses effets et Enraciner dès que légal."""

    kind = "A4_BATISSEUR_MECANIQUE"

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        _ = legal_actions
        if isinstance(chosen_action, tuple) and chosen_action[0] == "TUILE":
            tid = str(chosen_action[1])
            if obs.tile(tid).status == STATUS_A_CONSTRUIRE:
                # Tambour Humains sur Rêve vide = DEFINITIF ; sinon EN_REFLEXION
                return bool(len(chosen_action) >= 3 and chosen_action[2])
        return True

    def _active_tile_v1_choice(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action | None:
        own_lien = _own_lien_set(obs)
        is_hum = obs.observer_peuple == PEUPLE_HUMAINS
        reves_15: list[tuple[int, str, TileObs]] = []
        lien_tiles: list[tuple[int, str, TileObs]] = []
        other_tiles: list[tuple[int, str, TileObs]] = []
        for t in obs.tiles:
            if not _is_two_place_active(t):
                continue
            occ = len(t.occupants) + (1 if t.tambour else 0)
            if occ >= 2:
                continue
            if _pick_tuile(legal_actions, t.tile_id) is None:
                continue
            fam = CATALOG_30_TILES[t.tile_id].famille
            if fam == FAMILLE_REVE and 1 <= t.reve_col <= 5:
                reves_15.append((t.reve_col, t.tile_id, t))
            elif t.tile_id in own_lien:
                lien_tiles.append((CATALOG_30_TILES[t.tile_id].num, t.tile_id, t))
            else:
                other_tiles.append((CATALOG_30_TILES[t.tile_id].num, t.tile_id, t))
        target_t: TileObs | None = None
        if reves_15:
            reves_15.sort(key=lambda x: (x[0], CATALOG_30_TILES[x[1]].num))
            target_t = reves_15[0][2]
        elif lien_tiles:
            lien_tiles.sort(key=lambda x: x[0])
            target_t = lien_tiles[0][2]
        elif other_tiles:
            other_tiles.sort(key=lambda x: x[0])
            target_t = other_tiles[0][2]
        if target_t is None:
            return None
        prefer_tamb = (
            is_hum
            and obs.tambour_en_reserve
            and CATALOG_30_TILES[target_t.tile_id].famille == FAMILLE_REVE
            and not target_t.occupants
            and not target_t.tambour
        )
        return _pick_tuile(legal_actions, target_t.tile_id, prefer_tambour=prefer_tamb)

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]
        if wave == 1:
            t_act = self._active_tile_v1_choice(obs, legal_actions)
            if t_act is not None:
                return t_act
            return self._deepest_fallback(obs, legal_actions, prefer_duel=True, rank_index=0)
        if _is_confirm_wave(obs):
            own = _own_tentative_action(obs)
            total_c, _locked_c = _chantier_counts(obs)
            if isinstance(own, tuple) and own[0] == "TUILE":
                own_tid = str(own[1])
                if own_tid in total_c:
                    if total_c[own_tid] >= 2:
                        return own if own in legal_actions else self._deepest_fallback(obs, legal_actions)
                    # Resté seul (1/2) : rallier un chantier voisin à >= 1 autre bâtisseur
                    allies = [
                        tid
                        for tid, cnt in total_c.items()
                        if tid != own_tid and cnt >= 1 and _pick_tuile(legal_actions, tid) is not None
                    ]
                    if allies:
                        ally_acts = [a for a in (_pick_tuile(legal_actions, tid) for tid in allies) if a is not None]
                        return min(ally_acts, key=lambda a: self._tie(obs, a))
                    t_act = self._active_tile_v1_choice(obs, legal_actions)
                    if t_act is not None:
                        return t_act
                    return self._deepest_fallback(obs, legal_actions, prefer_duel=False, rank_index=0)
        # Pose initiale V2
        ch = self._best_chantier_action(obs, legal_actions, only_own_lien=True)
        if ch is not None:
            return ch
        ch_any = self._best_chantier_action(obs, legal_actions, only_own_lien=False)
        if ch_any is not None:
            return ch_any
        t_act = self._active_tile_v1_choice(obs, legal_actions)
        if t_act is not None:
            return t_act
        return self._deepest_fallback(obs, legal_actions, prefer_duel=False, rank_index=0)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        if len(options) == 1:
            return options[0]
        if context.startswith("TENIR_COUTE_QUE_COUTE"):
            _rang, p, coupe_rase = _parse_tenir_info(obs, context)
            if coupe_rase or (p is not None and p.arbres_debout >= 2):
                return ("TENIR",) if ("TENIR",) in options else options[0]
            return ("LAISSER_PERCER",) if ("LAISSER_PERCER",) in options else options[0]
        if context == "CAND_DERNIERE_ACCALMIE":
            return self._derniere_accalmie_enraciner(obs, options)
        non_pass = [o for o in options if o[0] not in ("PASSER", "ARRETER")]
        if non_pass:
            return max(
                non_pass,
                key=lambda o: self._score_generic_open_option(obs, context, tile_id, o),
            )
        return options[0]

    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        enr = [a for a in legal_actions if isinstance(a, tuple) and a[0] == "ENRACINER"]
        if enr:
            return max(
                enr,
                key=lambda a: (
                    2 if CATALOG_30_TILES[str(a[1])].famille == FAMILLE_NID else 1,
                    1 if str(a[2]) == "TUILE" else 0,
                    -CATALOG_30_TILES[str(a[1])].num,
                ),
            )
        return ("PASSER",) if ("PASSER",) in legal_actions else legal_actions[0]


class A5ObsedeRevesAgent(_BaseAutomate):
    """A5 : mise exclusivement sur les Rêves (En jeu, À construire, Oubli et Glisse)."""

    kind = "A5_OBSEDE_REVES"

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        _ = piece
        r0 = 1 if (1 <= dice[0] <= 5 and _reve_present_at_col(obs, dice[0])) else 0
        r1 = 1 if (1 <= dice[1] <= 5 and _reve_present_at_col(obs, dice[1])) else 0
        if r0 != r1:
            return 0 if r0 > r1 else 1
        if r0 == 1:
            return 0 if dice[0] <= dice[1] else 1
        return 0 if dice[0] >= dice[1] else 1

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        _ = legal_actions
        if isinstance(chosen_action, tuple) and chosen_action[0] == "TUILE":
            tid = str(chosen_action[1])
            if (
                obs.tile(tid).status == STATUS_A_CONSTRUIRE
                and CATALOG_30_TILES[tid].famille == FAMILLE_REVE
            ):
                return bool(len(chosen_action) >= 3 and chosen_action[2])
        return True

    def _active_reves(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> list[TileObs]:
        out: list[TileObs] = []
        for t in obs.tiles:
            if (
                _is_two_place_active(t)
                and CATALOG_30_TILES[t.tile_id].famille == FAMILLE_REVE
                and _pick_tuile(legal_actions, t.tile_id) is not None
            ):
                out.append(t)
        return out

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]
        is_hum = obs.observer_peuple == PEUPLE_HUMAINS
        reves = self._active_reves(obs, legal_actions)
        if wave == 1:
            open_reves = [
                t for t in reves if (len(t.occupants) + (1 if t.tambour else 0)) < 2
            ]
            if open_reves:
                open_reves.sort(
                    key=lambda t: (
                        0 if 1 <= t.reve_col <= 5 else 1,
                        t.reve_col,
                        CATALOG_30_TILES[t.tile_id].num,
                    )
                )
                tr = open_reves[0]
                pref_t = is_hum and obs.tambour_en_reserve and not tr.occupants and not tr.tambour
                act = _pick_tuile(legal_actions, tr.tile_id, prefer_tambour=pref_t)
                if act is not None:
                    return act
            return self._deepest_fallback(obs, legal_actions, prefer_duel=False, rank_index=0)

        # Confirmation V2
        if _is_confirm_wave(obs):
            own = _own_tentative_action(obs)
            total_c, _locked_c = _chantier_counts(obs)
            if isinstance(own, tuple) and own[0] == "TUILE":
                own_tid = str(own[1])
                if own_tid in total_c:
                    if total_c[own_tid] >= 2:
                        return own if own in legal_actions else self._deepest_fallback(obs, legal_actions)
                    reve_allies = [
                        tid
                        for tid, cnt in total_c.items()
                        if tid != own_tid
                        and cnt >= 1
                        and CATALOG_30_TILES[tid].famille == FAMILLE_REVE
                        and _pick_tuile(legal_actions, tid) is not None
                    ]
                    if reve_allies:
                        acts = [a for a in (_pick_tuile(legal_actions, tid) for tid in reve_allies) if a is not None]
                        return min(acts, key=lambda a: self._tie(obs, a))
                    return self._deepest_fallback(obs, legal_actions, prefer_duel=False, rank_index=0)

        # Priorité 1 : Rêve En jeu à 1 pion en 1..5 (DEFINITIF)
        r_one = [
            t
            for t in reves
            if 1 <= t.reve_col <= 5 and (len(t.occupants) + (1 if t.tambour else 0)) == 1
        ]
        if r_one:
            r_one.sort(key=lambda t: (t.reve_col, CATALOG_30_TILES[t.tile_id].num))
            act = _pick_tuile(legal_actions, r_one[0].tile_id)
            if act is not None:
                return act

        # Priorité 2 : Rêve À construire
        ch_reve = self._best_chantier_action(obs, legal_actions, only_reve=True)
        if ch_reve is not None:
            return ch_reve

        # Priorité 3 : autre Rêve En jeu
        if reves:
            reves.sort(
                key=lambda t: (
                    0 if 1 <= t.reve_col <= 5 else 1,
                    len(t.occupants) + (1 if t.tambour else 0),
                    t.reve_col,
                    CATALOG_30_TILES[t.tile_id].num,
                )
            )
            tr = reves[0]
            pref_t = is_hum and obs.tambour_en_reserve and not tr.occupants and not tr.tambour
            act = _pick_tuile(legal_actions, tr.tile_id, prefer_tambour=pref_t)
            if act is not None:
                return act

        # Aucun Rêve sur la table : chantier de son lien puis Cœur
        ch_own = self._best_chantier_action(obs, legal_actions, only_own_lien=True)
        if ch_own is not None:
            return ch_own
        return self._deepest_fallback(obs, legal_actions, prefer_duel=False, rank_index=0)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        if len(options) == 1:
            return options[0]
        if context.startswith("TENIR_COUTE_QUE_COUTE"):
            _rang, _p, coupe_rase = _parse_tenir_info(obs, context)
            if coupe_rase:
                return ("TENIR",) if ("TENIR",) in options else options[0]
            return ("LAISSER_PERCER",) if ("LAISSER_PERCER",) in options else options[0]
        if context == "CAND_DERNIERE_ACCALMIE":
            return self._derniere_accalmie_enraciner(obs, options)
        return max(
            options,
            key=lambda o: self._score_generic_open_option(
                obs, context, tile_id, o, prefer_reve=True
            ),
        )

    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        _ = obs
        return ("PASSER",) if ("PASSER",) in legal_actions else legal_actions[0]


# =====================================================================
# Palier 3 — Micro-recette collective « coin de nappe »
# =====================================================================


class A6CoinDeNappeAgent(_BaseAutomate):
    """A6 : recette collective simple à 1 pas exploitant les 2 faces de la Vague 2."""

    kind = "A6_COIN_DE_NAPPE"

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        is_confirm = bool(obs.tentative_wave2)
        if is_confirm:
            def _confirm_score(col: int) -> tuple[int, int, int, int]:
                th = _threat_for_die(obs, piece, col)
                parade = 1 if (th is not None and th.def_visible >= th.force) else 0
                reve_t = _active_reve_at_col(obs, col) if 1 <= col <= 5 else None
                reve_full = (
                    1
                    if (reve_t is not None and _reve_count_with_tentative(obs, reve_t.tile_id) >= 2)
                    else 0
                )
                besoin_neg = -(th.besoin if th is not None else 0)
                return (max(parade, reve_full), parade + reve_full, besoin_neg, col)

            return 0 if _confirm_score(dice[0]) >= _confirm_score(dice[1]) else 1

        def _init_score(col: int) -> tuple[int, int, int, int]:
            th = _threat_for_die(obs, piece, col)
            safe_mach = 1 if (th is not None and (th.has_anneau or th.on_piege)) else 0
            reve_t = _active_reve_at_col(obs, col) if 1 <= col <= 5 else None
            reve_garni = (
                1
                if (reve_t is not None and (len(reve_t.occupants) + (1 if reve_t.tambour else 0)) >= 1)
                else 0
            )
            good = 1 if (safe_mach or reve_garni) else 0
            besoin_neg = -(th.besoin if th is not None else 0)
            force_neg = -(th.force if th is not None else 0)
            return (good, besoin_neg, force_neg, col)

        return 0 if _init_score(dice[0]) >= _init_score(dice[1]) else 1

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        _ = legal_actions
        if isinstance(chosen_action, tuple) and chosen_action[0] == "TUILE":
            tid = str(chosen_action[1])
            if obs.tile(tid).status == STATUS_A_CONSTRUIRE:
                # Tambour Humains sur Rêve vide = DEFINITIF ; sinon EN_REFLEXION
                return bool(len(chosen_action) >= 3 and chosen_action[2])
        return True

    def _empty_reve_15(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> Action | None:
        if obs.observer_peuple != PEUPLE_HUMAINS or not obs.tambour_en_reserve:
            return None
        cands = [
            t
            for t in obs.tiles
            if _is_two_place_active(t)
            and CATALOG_30_TILES[t.tile_id].famille == FAMILLE_REVE
            and 1 <= t.reve_col <= 5
            and not t.occupants
            and not t.tambour
        ]
        if not cands:
            return None
        cands.sort(key=lambda t: (t.reve_col, CATALOG_30_TILES[t.tile_id].num))
        return _pick_tuile(legal_actions, cands[0].tile_id, prefer_tambour=True)

    def _reve_15_one_def(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> Action | None:
        cands = [
            t
            for t in obs.tiles
            if _is_two_place_active(t)
            and CATALOG_30_TILES[t.tile_id].famille == FAMILLE_REVE
            and 1 <= t.reve_col <= 5
            and (len(t.occupants) + (1 if t.tambour else 0)) == 1
        ]
        if not cands:
            return None
        cands.sort(key=lambda t: (t.reve_col, CATALOG_30_TILES[t.tile_id].num))
        return _pick_tuile(legal_actions, cands[0].tile_id, prefer_tambour=False)

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]
        th = self._own_threat(obs)

        if wave == 1:
            if th is not None and th.seat == obs.observer_seat and th.besoin > 0:
                act = _pick_foret(
                    legal_actions, th.seat, th.dest_rang, prefer_duel=(th.besoin >= 2)
                )
                if act is not None:
                    return act
            tamb_reve = self._empty_reve_15(obs, legal_actions)
            if tamb_reve is not None:
                return tamb_reve
            if obs.patron_ray == obs.observer_seat:
                heart = _pick_foret(legal_actions, obs.observer_seat, 5, prefer_duel=True)
                if heart is not None:
                    return heart
            front = self._front_abatteuse_action(obs, legal_actions, prefer_duel=True)
            if front is not None:
                return front
            return self._deepest_fallback(obs, legal_actions, prefer_duel=True, rank_index=0)

        # Phase de confirmation V2
        if _is_confirm_wave(obs):
            own = _own_tentative_action(obs)
            total_c, locked_c = _chantier_counts(obs)
            if isinstance(own, tuple) and own[0] == "TUILE":
                own_tid = str(own[1])
                if own_tid in total_c:
                    if total_c[own_tid] >= 2:
                        return own if own in legal_actions else self._deepest_fallback(obs, legal_actions)
                    # Resté seul (1/2) : rejoindre un chantier voisin portant exactement 1 bâtisseur DEFINITIF
                    locked_allies = [
                        tid
                        for tid, l_cnt in locked_c.items()
                        if tid != own_tid
                        and l_cnt == 1
                        and _pick_tuile(legal_actions, tid) is not None
                    ]
                    if locked_allies:
                        acts = [
                            a
                            for a in (_pick_tuile(legal_actions, tid) for tid in locked_allies)
                            if a is not None
                        ]
                        return min(acts, key=lambda a: self._tie(obs, a))
                    # Sinon repli en forêt : P_sec sous-défendue, ou devant sa propre Abatteuse / Cœur
                    if th is not None and th.def_visible < th.force:
                        act = _pick_foret(legal_actions, th.seat, th.dest_rang, prefer_duel=False)
                        if act is not None:
                            return act
                    if obs.patron_ray == obs.observer_seat:
                        heart = _pick_foret(legal_actions, obs.observer_seat, 5, prefer_duel=False)
                        if heart is not None:
                            return heart
                    front = self._front_abatteuse_action(obs, legal_actions, prefer_duel=False)
                    if front is not None:
                        return front
                    return self._deepest_fallback(obs, legal_actions, prefer_duel=False, rank_index=0)

        # Pose initiale V2
        # 1) P_sec encore sous-défendue -> DEFINITIF
        if th is not None and th.def_visible < th.force:
            act = _pick_foret(
                legal_actions, th.seat, th.dest_rang, prefer_duel=(th.besoin >= 2)
            )
            if act is not None:
                return act
        # 2) Rêve En jeu en 1..5 portant exactement 1 Défenseur -> DEFINITIF
        r1 = self._reve_15_one_def(obs, legal_actions)
        if r1 is not None:
            return r1
        # 3) Tuile À construire de ses liens, puis de la table
        ch_own = self._best_chantier_action(obs, legal_actions, only_own_lien=True)
        if ch_own is not None:
            return ch_own
        ch_any = self._best_chantier_action(obs, legal_actions, only_own_lien=False)
        if ch_any is not None:
            return ch_any
        # 4) Cœur propre (ou parcelle boisée la plus profonde)
        heart = _pick_foret(legal_actions, obs.observer_seat, 5, prefer_duel=False)
        if heart is not None:
            return heart
        return self._deepest_fallback(obs, legal_actions, prefer_duel=False, rank_index=0)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        if len(options) == 1:
            return options[0]
        if context.startswith("TENIR_COUTE_QUE_COUTE"):
            _rang, p, coupe_rase = _parse_tenir_info(obs, context)
            if coupe_rase or (p is not None and p.arbres_debout >= 3):
                return ("TENIR",) if ("TENIR",) in options else options[0]
            return ("LAISSER_PERCER",) if ("LAISSER_PERCER",) in options else options[0]
        if context == "CAND_DERNIERE_ACCALMIE":
            return self._derniere_accalmie_enraciner(obs, options)
        return max(
            options,
            key=lambda o: self._score_generic_open_option(
                obs, context, tile_id, o, prefer_reve=False
            ),
        )

    def choose_accalmie_action(
        self, obs: PlayerObservation, legal_actions: tuple[Action, ...]
    ) -> Action:
        # 1) Reptiles : Tendre un Piège devant l'Abatteuse la plus avancée
        if obs.observer_peuple == PEUPLE_REPTILES:
            traps = [a for a in legal_actions if isinstance(a, tuple) and a[0] == "TENDRE_PIEGE"]
            if traps:
                target = _most_advanced_abatteuse_parcel(obs)
                return max(
                    traps,
                    key=lambda a: (
                        1 if a[3] == "RESERVE" else 0,
                        1 if (target is not None and (int(a[4]), int(a[5])) == target) else 0,
                        *_parcel_priority_score(obs, int(a[4]), int(a[5])),
                    ),
                )
        # 2) Enraciner : à tout tour pour la Jumelle à 1 cran du Seuil, sinon aux Tours 5-6 s'il reste des Souches
        enr = [a for a in legal_actions if isinstance(a, tuple) and a[0] == "ENRACINER"]
        if enr:
            twin_enr = [
                a
                for a in enr
                if obs.central_card_id is not None
                and obs.central_remaining == 1
                and str(a[1]) == obs.central_card_id
            ]
            if twin_enr:
                return min(twin_enr, key=lambda a: self._canon(obs, a))
            if obs.tour in (5, 6) and _table_total_souches(obs) > 0:
                return max(
                    enr,
                    key=lambda a: (
                        2 if CATALOG_30_TILES[str(a[1])].famille == FAMILLE_NID else (
                            1 if CATALOG_30_TILES[str(a[1])].famille == FAMILLE_GARDIEN else 0
                        ),
                        1 if str(a[2]) == "TUILE" else 0,
                        -CATALOG_30_TILES[str(a[1])].num,
                    ),
                )
        # 3) Sinon S'infiltrer si légal
        inf = [a for a in legal_actions if isinstance(a, tuple) and a[0] == "INFILTRER"]
        if inf:
            return min(inf, key=lambda a: self._canon(obs, a))
        return ("PASSER",) if ("PASSER",) in legal_actions else legal_actions[0]


def make_automate_agent(kind: str, *, bot_seed: int = 0) -> _BaseAutomate:
    """Instancie l'une des 6 routines réflexes Marche 3bis."""
    if kind == "A1_GARDIEN_COEUR":
        return A1GardienCoeurAgent(bot_seed=bot_seed)
    if kind == "A2_BLOQUEUR_CONTACT":
        return A2BloqueurContactAgent(bot_seed=bot_seed)
    if kind == "A3_SENTINELLE_SECRET":
        return A3SentinelleSecretAgent(bot_seed=bot_seed)
    if kind == "A4_BATISSEUR_MECANIQUE":
        return A4BatisseurMecaniqueAgent(bot_seed=bot_seed)
    if kind == "A5_OBSEDE_REVES":
        return A5ObsedeRevesAgent(bot_seed=bot_seed)
    if kind == "A6_COIN_DE_NAPPE":
        return A6CoinDeNappeAgent(bot_seed=bot_seed)
    raise ValueError(f"Automate inconnu : {kind!r} (attendu dans {AUTOMATE_KINDS!r})")


__all__ = (
    "AUTOMATE_KINDS",
    "A1GardienCoeurAgent",
    "A2BloqueurContactAgent",
    "A3SentinelleSecretAgent",
    "A4BatisseurMecaniqueAgent",
    "A5ObsedeRevesAgent",
    "A6CoinDeNappeAgent",
    "make_automate_agent",
)
