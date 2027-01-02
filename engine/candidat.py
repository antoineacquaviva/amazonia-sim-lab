"""Châssis officiel candidat v1_0_candidat : tour en 4 étapes, 6 Fiches-Paravents, Volet 0 & Tenir coûte que coûte.

Ce module est strictement isolé du profil historique `v1_0_rc` : aucune Clairière, aucun Veilleur,
aucun Bilan, aucun Dernier Enracinement automatique, aucune machine couchée, aucun prêt de
Mini-Tuile du Tapir, aucun jeton de Percée.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace as dataclass_replace
from itertools import combinations
from typing import Any

from engine.assises import (
    PEUPLE_ENTITES,
    PEUPLE_HUMAINS,
    PEUPLE_INSECTES,
    PEUPLE_MAMMIFERES,
    PEUPLE_OISEAUX,
    PEUPLE_REPTILES,
    UNIVERSAL_RANK,
)
from engine.catalog import (
    CATALOG_30_TILES,
    FAMILLE_GARDIEN,
    FAMILLE_NID,
    FAMILLE_REVE,
)
from engine.catalog_candidat import (
    CATALOG_CANDIDAT_30_TILES,
    candidat_places_en_jeu,
    candidat_ralliement_sans_plafond,
)
from engine.essai import (
    LARGEUR_PATRON,
    ajouter_marqueurs,
    berceuse_sur,
    bonus_parade,
    defenseur_de_la_carapace,
    essai_de,
    presage_joue,
    remodelee,
    rendre_tambour,
    tirer_presages,
    valeur_jeton,
)
from engine.fin_alternative import (
    FAMILLE_EVEIL,
    FAMILLE_SOMMEIL,
    advance_eligible_presages_oubli,
    advance_eligible_presages_parade,
    check_central_stop,
    consommer_pion_oubli,
    derived_seed,
    eligible_central_cards,
    init_central_tracks,
    mini_plateau_fin_assaut,
    pion_oubli_disponible,
    record_central_oubli,
    record_central_parade,
    track_of_famille,
    tracks_of,
    update_palets_retires,
    verser_jeton_zone_eveil,
)
from engine.regles import (
    compute_advance_dest,
    compute_combat_values,
    compute_recul_dest,
    next_wooded_toward_border,
    next_wooded_toward_heart,
)
from engine.rng import (
    BOTO_BAG_PIECE,
    JAGUAR_BAG_PIECE,
    MACHINE_ABATTEUSE,
    MACHINE_TYPES,
    PATRON_PIECE,
    PIECE_KIND_INFILTRE,
    PIECE_KIND_MACHINE,
    PIECE_KIND_MINI_TUILE,
    PIECE_KIND_PATRON,
    GameScenario,
    infiltre_piece,
    machine_piece,
)
from engine.state import (
    OUTCOME_DECOMPTE_FINAL,
    PRESAGE_PATRON,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    TRACK_LEN,
    DecisionRequest,
    EssaiState,
    GameConfig,
    GameResult,
    GameState,
    MachineState,
    TurnCursor,
    audit_invariants,
)

Action = tuple[Any, ...]

# Étiquettes officielles du registre d'effets (ordre d'exécution strict 01 -> 30)
ETIQ_ECOUTE: str = "ECOUTE"
ETIQ_OUVERTURE: str = "OUVERTURE"
ETIQ_ASSAUT: str = "ASSAUT"
ETIQ_CLOTURE: str = "CLOTURE"
ETIQ_DECOMPTE: str = "DECOMPTE"
ETIQUETTES_EFFETS: tuple[str, ...] = (
    ETIQ_ECOUTE,
    ETIQ_OUVERTURE,
    ETIQ_ASSAUT,
    ETIQ_CLOTURE,
    ETIQ_DECOMPTE,
)

EffectHandler = Callable[[GameState, str], DecisionRequest | None]
EffectApplier = Callable[[GameState, DecisionRequest, Any], None]
_EFFECT_REGISTRY: dict[str, dict[str, EffectHandler]] = {
    et: {} for et in ETIQUETTES_EFFETS
}
_EFFECT_APPLY_REGISTRY: dict[str, EffectApplier] = {}


def register_card_effect(
    etiquette: str, tile_id: str, handler: EffectHandler
) -> None:
    """Enregistre un effet de Grande Carte sous une étiquette du châssis candidat."""
    if etiquette not in _EFFECT_REGISTRY:
        raise ValueError(f"Étiquette inconnue : {etiquette!r}")
    _EFFECT_REGISTRY[etiquette][tile_id] = handler


def register_effect_applier(context: str, applier: EffectApplier) -> None:
    """Enregistre le résolveur d'un `DecisionRequest` émis par un effet de Grande Carte."""
    _EFFECT_APPLY_REGISTRY[context] = applier


def get_registered_effects(etiquette: str) -> tuple[str, ...]:
    """Retourne les tuiles enregistrées pour `etiquette`, triées strictement 01 -> 30."""
    return tuple(sorted(_EFFECT_REGISTRY[etiquette].keys(), key=lambda t: int(t[1:])))


def group_consecutive_protector_effects(
    cfg: GameConfig, tile_ids: tuple[str, ...]
) -> tuple[tuple[int, tuple[str, ...]], ...]:
    """Regroupe les cartes consécutives d'un même Protecteur en préservant l'ordre 01 -> 30."""
    ordered = tuple(sorted(tile_ids, key=lambda t: int(t[1:])))
    groups: list[tuple[int, list[str]]] = []
    for tid in ordered:
        prot, _ = cfg.tile_lien_seats(tid)
        if groups and groups[-1][0] == prot:
            groups[-1][1].append(tid)
        else:
            groups.append((prot, [tid]))
    return tuple((prot, tuple(tids)) for prot, tids in groups)


def _handle_effect_request(
    state: GameState, cur: TurnCursor, req: DecisionRequest
) -> DecisionRequest | None:
    """Auto-résout à 0 arrêt une demande obligatoire à 1 seule cible légale si son applier existe."""
    if (
        req.kind == "CONCERTATION_OPTION"
        and len(req.options) == 1
        and req.context in _EFFECT_APPLY_REGISTRY
    ):
        prev_idx = cur.cand_effect_idx
        _EFFECT_APPLY_REGISTRY[req.context](state, req, req.options[0])
        if cur.cand_effect_idx == prev_idx and not cur.cand_effect_sub:
            cur.cand_effect_idx += 1
        return None
    return _issue_cand_req(state, cur, req)


def _run_effect_step(
    state: GameState, cur: TurnCursor, etiquette: str
) -> DecisionRequest | None:
    """Exécute le gestionnaire courant de `cur.cand_effect_queue` sans jamais sauter de carte."""
    tid = cur.cand_effect_queue[cur.cand_effect_idx]
    cfg = state.config
    if not cur.cand_effect_sub and cfg.is_tile_power_disabled(tid, etiquette=etiquette):
        cur.cand_effect_idx += 1
        return None
    if (
        not cur.cand_effect_sub
        and etiquette == ETIQ_CLOTURE
        and not cfg.neutralize_nid_ponte
        and (tid in cfg.neutralized_tiles or tid in cfg.hidden_neutralized_tiles)
    ):
        td = CATALOG_30_TILES.get(tid)
        if td is not None and td.famille == FAMILLE_NID:
            ts = state.tiles.get(tid)
            if (
                ts is not None
                and ts.status == STATUS_ACTIF
                and ts.nid_pos is not None
                and state.reserve_insectes >= 1
            ):
                nr, np = ts.nid_pos
                parcel = state.rayons[nr].parcel(np)
                if parcel.est_boisee:
                    parcel.insectes += 1
                    state.reserve_insectes -= 1
                    _j_op(
                        state,
                        "P3_CARTE",
                        tid,
                        "rangement_arbitre",
                        "PONTE_NID_BASE",
                        detail=f"ray={nr};parcelle={np}",
                    )
            cur.cand_effect_idx += 1
            return None
    prev_idx = cur.cand_effect_idx
    req = _EFFECT_REGISTRY[etiquette][tid](state, tid)
    if req is None:
        if cur.cand_effect_idx == prev_idx and not cur.cand_effect_sub:
            cur.cand_effect_idx += 1
        return None
    return _handle_effect_request(state, cur, req)


# --- Helpers de journalisation factuelle (no-op si fact_journal is None ou _fast_sim) ---


def _j_op(
    state: GameState,
    porteur: str,
    source: str,
    categorie: str,
    action: str,
    *,
    col: int = 0,
    detail: str = "",
) -> None:
    fj = state.fact_journal
    if fj is not None and not state._fast_sim:
        fj.record_operation(
            tour=state.tour,
            etape=state.etape,
            col=col,
            porteur=porteur,
            source=source,
            categorie_geste=categorie,
            action=action,
            detail=detail,
        )


def candidat_jeton_id(state: GameState, ms: int, mt: str) -> str:
    """Identifiant nominatif stable d'un jeton Machine : `<secteur_seat>:<peuple>:<type>`."""
    return f"{ms}:{state.config.peuples[ms]}:{mt}"


def candidat_col_str(mach: MachineState) -> str:
    """Case courante d'un jeton Machine (`1..6` ou `SAC`)."""
    return str(mach.track_col) if mach.track_col > 0 else "SAC"


def _j_dec(
    state: GameState,
    req: DecisionRequest,
    choice: Any,
    *,
    fenetre_simultanee: bool,
) -> None:
    fj = state.fact_journal
    if fj is not None and not state._fast_sim:
        if req.kind == "WAVE2_LOCK":
            n_opts = 2
        elif req.kind == "CONCERTATION_ORDER":
            n_opts = len(req.order_items)
        else:
            n_opts = len(req.options)
        if req.kind == "OISEAUX_DIE" or req.context == "ENTITES_ANNEAU_PENURIE":
            porteur = "P2_PARAVENT"
        elif req.tile_id and req.context not in (
            "SURPLUS_OUVERTURE",
            "CAND_PLACEMENT_NID",
            "ENTITES_ANNEAU_PENURIE",
        ):
            porteur = "P3_CARTE"
        else:
            porteur = "P1_COEUR"
        fj.record_decision(
            tour=state.tour,
            etape=req.etape,
            moment=req.moment or req.context,
            acteur=state.config.peuples[req.seat],
            seat=req.seat,
            source=req.tile_id or req.context,
            nb_options_legales=n_opts,
            option_choisie=choice,
            fenetre_simultanee=fenetre_simultanee,
            context=req.context,
            porteur=porteur,
        )


def _j_summary(state: GameState, kind: str, motif: str = "") -> None:
    fj = state.fact_journal
    if fj is not None and not state._fast_sim:
        fj.record_summary(state, kind=kind, motif=motif)


def _j_turn(state: GameState) -> None:
    fj = state.fact_journal
    if fj is not None and not state._fast_sim:
        fj.record_turn(state)


# --- Helpers d'invariants & dictionnaires de curseur ---


def _dict_put(
    items: tuple[tuple[int, Any], ...], key: int, value: Any
) -> tuple[tuple[int, Any], ...]:
    d = dict(items)
    d[key] = value
    return tuple(sorted(d.items()))


def _assert_inv(
    state: GameState,
    invariant_hook: Callable[[str, GameState], None] | None,
    label: str,
) -> None:
    if invariant_hook is not None:
        invariant_hook(label, state)


def _issue_cand_req(
    state: GameState, cur: TurnCursor, req: DecisionRequest
) -> DecisionRequest:
    stamped = dataclass_replace(req, request_id=cur.next_request_id)
    cur.next_request_id += 1
    cur.pending_decision = stamped
    return stamped


# --- Installation des 30 Grandes Cartes (engine/candidat_cards.py) ---


def _install_baseline_effects() -> None:
    from engine.candidat_cards import install_all_candidat_card_effects

    install_all_candidat_card_effects()


_install_baseline_effects()


# --- Helpers d'accès aux cartes « Fin alternative » (4A.2D) ---


def _init_central_track_if_available(state: GameState, scenario_seed: int) -> None:
    if state.tour == 1 and not state._fast_sim and not state.candidat_elig_presages_counters:
        state.candidat_elig_presages_counters = {
            cid: 0 for cid in eligible_central_cards(state.config.active_tiles)
        }
    if state.tour != 1 or state.central_track is not None:
        return
    if state._fast_sim and state.config.sans_arret_presage:
        return
    if not state.config.mini_plateau:
        # Avec le mini-plateau des fins anticipées, les Présages et leurs Jumelles sont hors jeu
        state.central_track, state.central_track_bis = init_central_tracks(state.config, scenario_seed)
    if state.fact_journal is not None and not state._fast_sim:
        state.fact_journal.sync_state_meta(state, scenario_seed=scenario_seed)
    for ct_init in tracks_of(state):
        _j_op(
            state,
            "P3_PRESAGE",
            ct_init.card_id,
            "rangement_arbitre",
            "TIRAGE_CENTRALE",
            detail=f"initial={ct_init.initial_steps}",
        )


def _central_record_parade(
    state: GameState,
    *,
    tactic_name: str,
    parcel_rang: int,
    mtype: str,
    jeton_id: str = "",
    n_proteges: int = 0,
    n_insectes: int = 0,
) -> None:
    if state.candidat_suppress_central_stop:
        return
    if not state._fast_sim and state.candidat_elig_presages_counters:
        advance_eligible_presages_parade(
            state.candidat_elig_presages_counters,
            tactic_name=tactic_name,
            parcel_rang=parcel_rang,
            mtype=mtype,
            eclats=state.config.coups_d_eclat,
        )
    ct = track_of_famille(state, FAMILLE_EVEIL)
    if ct is None:
        return
    delta = record_central_parade(
        state,
        tactic_name=tactic_name,
        parcel_rang=parcel_rang,
        mtype=mtype,
        n_proteges=n_proteges,
        n_insectes=n_insectes,
    )
    if delta > 0:
        det = f"delta={delta};reste={ct.remaining}"
        if jeton_id:
            det = f"{det};jeton={jeton_id}"
        _j_op(
            state,
            "P3_PRESAGE",
            ct.card_id,
            "rangement_arbitre",
            "AVANCE_PISTE_EVEIL",
            detail=det,
        )


def _central_record_oubli(
    state: GameState,
    *,
    mtype: str,
    was_alone_on_col: bool,
    jeton_id: str = "",
    col: int = 0,
) -> None:
    if state.candidat_suppress_central_stop:
        return
    if not state._fast_sim and state.candidat_elig_presages_counters:
        advance_eligible_presages_oubli(
            state.candidat_elig_presages_counters,
            mtype=mtype,
            was_alone_on_col=was_alone_on_col,
            eclats=state.config.coups_d_eclat,
        )
    ct = track_of_famille(state, FAMILLE_SOMMEIL)
    if ct is None:
        return
    delta = record_central_oubli(
        state, mtype=mtype, was_alone_on_col=was_alone_on_col
    )
    if delta > 0:
        det = f"delta={delta};reste={ct.remaining}"
        if jeton_id:
            det = f"{det};jeton={jeton_id}"
        _j_op(
            state,
            "P3_PRESAGE",
            ct.card_id,
            "rangement_arbitre",
            "AVANCE_PISTE_SOMMEIL",
            col=col,
            detail=det,
        )


def _mini_plateau_fin_assaut(state: GameState) -> None:
    """Mini-plateau : à la fin de l'Assaut, on regarde la zone A, on pose l'Arbre du tour, on vide A."""
    fins = state.fins
    if fins is None:
        return
    a_avant = fins.zone_a
    for geste in mini_plateau_fin_assaut(state):
        _j_op(
            state,
            "P3_PRESAGE",
            "MINI_PLATEAU",
            "rangement_arbitre",
            geste,
            detail=(
                f"zone_a={a_avant};zone_b={fins.zone_b};zone_eveil={fins.zone_eveil};"
                f"zone_sommeil={fins.zone_sommeil}"
            ),
        )


def _central_check_stop(state: GameState) -> tuple[bool, str, str]:
    if (
        state.candidat_suppress_central_stop
        or state.config.sans_arret_presage
        or (state.central_track is None and not state.config.mini_plateau)
    ):
        return (False, "", "")
    if state.config.eveil_seuil_palets is not None:
        update_palets_retires(state)
    return check_central_stop(state)


# --- Helpers de secteurs, tuiles et collisions (1.4A) ---


def _can_place_defender_on_tile(state: GameState, tile_id: str, wave: int) -> bool:
    ts = state.tiles[tile_id]
    if ts.in_bag:
        return False
    if ts.status == STATUS_ACTIF:
        return candidat_places_en_jeu(tile_id, state.config) == 2
    return ts.status == STATUS_A_CONSTRUIRE and wave == 2


def _distinct_keep_pairs(
    state: GameState, occupants: list[int]
) -> tuple[tuple[str, str], ...]:
    """Paires triées de couleurs distinctes (peuple_a, peuple_b) extractibles d'`occupants`."""
    peuples = state.config.peuples
    pairs: set[tuple[str, str]] = set()
    n = len(occupants)
    for i in range(n):
        pa = peuples[occupants[i]]
        for j in range(i + 1, n):
            pb = peuples[occupants[j]]
            if UNIVERSAL_RANK[pa] <= UNIVERSAL_RANK[pb]:
                pairs.add((pa, pb))
            else:
                pairs.add((pb, pa))
    return tuple(sorted(pairs, key=lambda pr: (UNIVERSAL_RANK[pr[0]], UNIVERSAL_RANK[pr[1]])))


def _apply_skim_pair(
    state: GameState, tile_id: str, pa: str, pb: str
) -> None:
    """Conserve 2 pions correspondant à `(pa, pb)` sur `tile_id`, envoie le reste en `surplus_debout`."""
    ts = state.tiles[tile_id]
    cfg = state.config
    target = [pa, pb]
    kept: list[int] = []
    evicted: list[int] = []
    for s in sorted(ts.occupants, key=lambda x: UNIVERSAL_RANK[cfg.peuples[x]]):
        p_s = cfg.peuples[s]
        if p_s in target:
            target.remove(p_s)
            kept.append(s)
        else:
            evicted.append(s)
    kept.sort(key=lambda x: UNIVERSAL_RANK[cfg.peuples[x]])
    ts.occupants = kept
    for s in evicted:
        state.surplus_debout[s] += 1
        _j_op(
            state,
            "P1_COEUR",
            "ECREMAGE_OUVERTURE",
            "rangement_arbitre",
            "SURPLUS_DEBOUT",
            detail=f"tile={tile_id};seat={s}",
        )


def skim_tile_or_request(
    state: GameState, tile_id: str, *, context: str = "SURPLUS_OUVERTURE"
) -> DecisionRequest | None:
    """Écrème `tile_id` à 2 Défenseurs (auto-résolu à 0 clic si choix invariant ou unique)."""
    ts = state.tiles[tile_id]
    if len(ts.occupants) <= 2:
        return None
    pairs = _distinct_keep_pairs(state, ts.occupants)
    assert pairs
    if len(pairs) == 1:
        _apply_skim_pair(state, tile_id, pairs[0][0], pairs[0][1])
        return None
    if CATALOG_30_TILES[tile_id].famille == FAMILLE_REVE:
        ent_flags = {PEUPLE_ENTITES in pr for pr in pairs}
        if len(ent_flags) == 1:
            _apply_skim_pair(state, tile_id, pairs[0][0], pairs[0][1])
            return None
    prot, _ = state.config.tile_lien_seats(tile_id)
    opts = tuple(("GARDER_PAIRE", pa, pb) for pa, pb in pairs)
    return DecisionRequest(
        request_id=0,
        seat=prot,
        kind="CONCERTATION_OPTION",
        etape="3_OUVERTURE_ASSAUT",
        context=context,
        tile_id=tile_id,
        moment="SURPLUS_OUVERTURE",
        options=opts,
    )


def _apply_wave_submissions_candidat(
    state: GameState, submissions: dict[int, Action], *, wave: int
) -> None:
    cfg = state.config
    tile_entries: dict[str, list[tuple[int, bool]]] = {}
    for seat in cfg.universal_seats:
        act = submissions.get(seat)
        if act is None or act[0] == "PASSER":
            continue
        kind = act[0]
        if kind == "FORET":
            r_seat, p_rang = int(act[1]), int(act[2])
            use_duel = bool(act[3]) if len(act) >= 4 else False
            tid_prot = str(act[4]) if len(act) >= 5 else None
            du_marqueur = tid_prot == MARQUEUR_EN_MAIN
            if cfg.jeton_special and tid_prot is not None:
                # Jeton spécial : il se pose seul ; son Défenseur attend en consigne sur le Gardien nommé
                fins_j = state.fins
                p_j = state.rayons[r_seat].parcel(p_rang)
                if (
                    fins_j is None
                    or state.protection.get(tid_prot) != (seat, True)
                    or tid_prot in fins_j.jetons_poses()
                    or not p_j.est_boisee
                ):
                    continue
                fins_j.jetons_foret.setdefault((r_seat, p_rang), []).append(tid_prot)
                _j_op(
                    state,
                    "P3_CARTE",
                    tid_prot,
                    "rituel_joueur",
                    f"POSE_VAGUE{wave}_JETON",
                    detail=f"seat={seat};tile={tid_prot};secteur={r_seat};parcelle={p_rang}",
                )
                continue
            if tid_prot is None:
                if state.hands[seat] <= 0:
                    continue
            elif du_marqueur:
                if state.hands[seat] <= 0 or state.marqueurs_libres(seat) <= 0:
                    continue
            elif state.protection.get(tid_prot) != (seat, True):
                continue
            p = state.rayons[r_seat].parcel(p_rang)
            if not p.est_boisee:
                continue
            if tid_prot is None:
                state.hands[seat] -= 1
            elif du_marqueur:
                # Variante : le Défenseur vient de la main et porte un marqueur détenu par son joueur
                state.hands[seat] -= 1
                cle_m = (r_seat, p_rang)
                state.proteges_foret[cle_m] = state.proteges_foret.get(cle_m, 0) + 1
                state.proteges_sieges.setdefault(cle_m, []).append(seat)
                _j_op(
                    state,
                    "P1_COEUR",
                    "POSE_MUETTE",
                    "rituel_joueur",
                    "SORTIE_PROTEGE",
                    detail=f"seat={seat};tile={MARQUEUR_EN_MAIN};secteur={r_seat};parcelle={p_rang};vague={wave}",
                )
            else:
                # Sortie d'un Défenseur marqué « protégé » : il garde son marqueur et compte double ce tour-ci
                del state.protection[tid_prot]
                cle_p = (r_seat, p_rang)
                state.proteges_foret[cle_p] = state.proteges_foret.get(cle_p, 0) + 1
                _j_op(
                    state,
                    "P3_CARTE",
                    tid_prot,
                    "rituel_joueur",
                    "SORTIE_PROTEGE",
                    detail=f"seat={seat};tile={tid_prot};secteur={r_seat};parcelle={p_rang};vague={wave}",
                )
            p.defenseurs.append(seat)
            p.defenseurs.sort(key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]])
            if use_duel and state.duel_en_reserve and cfg.peuples[seat] == PEUPLE_MAMMIFERES:
                p.duel = True
                state.duel_en_reserve = False
                _j_op(
                    state,
                    "P2_PARAVENT",
                    PEUPLE_MAMMIFERES,
                    "rituel_joueur",
                    "POSE_DUEL",
                    detail=f"secteur={r_seat};parcelle={p_rang}",
                )
            _j_op(
                state,
                "P1_COEUR",
                "POSE_MUETTE",
                "rituel_joueur",
                f"POSE_VAGUE{wave}_FORET",
                detail=f"seat={seat};secteur={r_seat};parcelle={p_rang}",
            )
        elif kind == "PERCHER":
            # Le Perchoir (#05) : un jeton spécial se pose sur une case de la Piste, sans rien défendre
            fins_p = state.fins
            tid_p = str(act[2])
            if (
                fins_p is None
                or fins_p.essai is None
                or state.protection.get(tid_p) != (seat, True)
                or tid_p in fins_p.jetons_poses()
            ):
                continue
            fins_p.essai.perches = tuple(sorted((*fins_p.essai.perches, (int(act[1]), tid_p))))
            _j_op(
                state,
                "P3_CARTE",
                tid_p,
                "rituel_joueur",
                f"POSE_VAGUE{wave}_JETON_PERCHE",
                detail=f"seat={seat};tile={tid_p};case={int(act[1])}",
            )
        elif kind == "BERCER":
            # La Berceuse (#19) : un Défenseur des Humains et le Tambour au pied d'une machine
            r_b, p_b = int(act[1]), int(act[2])
            essai_b = essai_de(state)
            parc_b = state.rayons[r_b].parcel(p_b)
            if state.hands[seat] <= 0 or not parc_b.est_boisee or essai_b is None:
                continue
            state.hands[seat] -= 1
            parc_b.defenseurs.append(seat)
            parc_b.defenseurs.sort(key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]])
            if state.tambour_en_reserve:
                state.tambour_en_reserve = False
                essai_b.tambour_parcelle = (r_b, p_b)
            _j_op(
                state,
                "P1_COEUR",
                "POSE_MUETTE",
                "rituel_joueur",
                f"POSE_VAGUE{wave}_BERCEUSE",
                detail=f"seat={seat};secteur={r_b};parcelle={p_b}",
            )
        elif kind == "PROTEGER":
            tid = str(act[1])
            if state.hands[seat] <= 0 or not cfg.protection_gardien:
                continue
            state.hands[seat] -= 1
            if protection_emplacement_libre(state, tid):
                state.protection[tid] = (seat, False)
                _j_op(
                    state,
                    "P3_CARTE",
                    tid,
                    "rituel_joueur",
                    f"POSE_VAGUE{wave}_PROTECTION",
                    detail=f"seat={seat};tile={tid}",
                )
            else:
                # Emplacement pris dans la même vague par un Peuple placé avant : la pose est perdue ce tour-ci
                state.surplus_debout[seat] += 1
                _j_op(
                    state,
                    "P3_CARTE",
                    tid,
                    "rangement_arbitre",
                    "PROTECTION_MANQUEE",
                    detail=f"seat={seat};tile={tid}",
                )
        elif kind == "TUILE":
            tid = str(act[1])
            use_tamb = bool(act[2]) if len(act) >= 3 else False
            state.hands[seat] -= 1
            tile_entries.setdefault(tid, []).append((seat, use_tamb))
            _j_op(
                state,
                "P1_COEUR",
                "POSE_MUETTE",
                "rituel_joueur",
                f"POSE_VAGUE{wave}_TUILE",
                detail=f"seat={seat};tile={tid};tambour={1 if use_tamb else 0}",
            )

    for tid in sorted(tile_entries.keys(), key=lambda t: int(t[1:])):
        entries = tile_entries[tid]
        ts = state.tiles[tid]
        had_no_real_defs = not ts.occupants
        ts.occupants.extend(s for s, _ in entries)
        ts.occupants.sort(key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]])
        if ts.tambour and len(ts.occupants) >= 2:
            ts.tambour = False
            state.tambour_en_reserve = True
            _j_op(
                state,
                "P2_PARAVENT",
                PEUPLE_HUMAINS,
                "rangement_arbitre",
                "RETOUR_TAMBOUR_RESERVE",
                detail=f"tile={tid}",
            )
        elif (
            had_no_real_defs
            and any(use_t for _, use_t in entries)
            and len(ts.occupants) == 1
            and not ts.tambour
            and state.tambour_en_reserve
            and CATALOG_30_TILES[tid].famille == FAMILLE_REVE
        ):
            ts.tambour = True
            state.tambour_en_reserve = False
            _j_op(
                state,
                "P2_PARAVENT",
                PEUPLE_HUMAINS,
                "rituel_joueur",
                "POSE_TAMBOUR",
                detail=f"tile={tid}",
            )


MARQUEUR_EN_MAIN: str = "MARQUEUR"  # cinquième élément d'une pose en forêt jouée avec un marqueur détenu


def protection_emplacement_libre(state: GameState, tile_id: str) -> bool:
    """Option `protection_gardien` : l'emplacement de protection de ce Gardien bâti est-il libre ?"""
    ts = state.tiles[tile_id]
    return (
        CATALOG_30_TILES[tile_id].famille == FAMILLE_GARDIEN
        and ts.status in (STATUS_ACTIF, STATUS_EN_REPOUSSE)
        and not ts.in_bag
        and tile_id not in state.protection
    )


def candidat_list_legal_wave_actions(
    state: GameState, seat: int, *, wave: int
) -> tuple[Action, ...]:
    """Liste canonique des actions légales en Pose muette (v1_0_candidat, C.1B sans plafond)."""
    cfg = state.config
    if cfg.protection_gardien:
        return _legal_wave_actions_protection(state, seat, wave=wave)
    if state.hands[seat] <= 0:
        return (("PASSER",),)
    return _legal_wave_actions_main(state, seat, wave=wave)


def _legal_wave_actions_protection(
    state: GameState, seat: int, *, wave: int
) -> tuple[Action, ...]:
    """Poses légales avec la protection du Gardien.

    - Un Défenseur en main se pose comme d'habitude, ou sur un emplacement de protection libre (`PROTEGER`).
    - Un Défenseur marqué « protégé » peut sortir en forêt (`FORET` à cinq éléments, le dernier nommant son
      Gardien) ou rester (`PASSER`). Il sort en 1re vague, ou en 2e si son joueur n'a plus de pion en main.
    """
    cfg = state.config
    if cfg.jeton_special:
        return _legal_wave_actions_jeton(state, seat, wave=wave)
    marques = state.proteges_marques(seat)
    en_main = state.hands[seat] > 0
    if not en_main and not marques:
        return (("PASSER",),)
    actions: list[Action] = list(_legal_wave_actions_main(state, seat, wave=wave)) if en_main else []
    if actions == [("PASSER",)]:
        actions = []
    if cfg.marqueur_jusqu_a_parade and en_main and state.marqueurs_libres(seat) > 0:
        # Variante : un marqueur détenu se joue avec n'importe quelle pose en forêt (sans le Duel)
        actions.extend(
            ("FORET", a[1], a[2], False, MARQUEUR_EN_MAIN) for a in tuple(actions) if a[0] == "FORET" and not a[3]
        )
    if en_main:
        for tid in cfg.active_tiles:
            if protection_emplacement_libre(state, tid):
                actions.append(("PROTEGER", tid))
    if marques and (wave == 1 or not en_main):
        sector_range = (seat,) if wave == 1 else cfg.universal_seats
        for r_seat in sector_range:
            ray = state.rayons[r_seat]
            if ray.est_rase:
                continue
            for p in ray.parcelles:
                if p.est_boisee:
                    for tid in marques:
                        actions.append(("FORET", r_seat, p.rang, False, tid))
        actions.append(("PASSER",))
    if not actions:
        return (("PASSER",),)
    return tuple(actions)


def _legal_wave_actions_jeton(
    state: GameState, seat: int, *, wave: int
) -> tuple[Action, ...]:
    """Poses légales avec le jeton spécial (`jeton_special`).

    - Un Défenseur en main se pose comme d'habitude, ou en consigne sur un Gardien bâti libre (`PROTEGER`), tant
      que cette Carte porte encore un jeton (variante `jeton_reserve="PEUPLE"` : tant que son Peuple en a un).
    - Un jeton tenu en main se pose seul, en forêt seulement : chez soi en 1re vague, partout en 2e (`FORET` à
      cinq éléments, le dernier nommant le Gardien où attend son Défenseur). Il n'est jamais obligatoire : qui
      n'a plus que des jetons en main peut passer.
    """
    cfg = state.config
    fins = state.fins
    jetons = state.jetons_speciaux_en_main(seat)
    en_main = state.hands[seat] > 0
    if not en_main and not jetons:
        return (("PASSER",),)
    actions: list[Action] = list(_legal_wave_actions_main(state, seat, wave=wave)) if en_main else []
    if actions == [("PASSER",)]:
        actions = []
    if en_main and fins is not None:
        for tid in cfg.active_tiles:
            if protection_emplacement_libre(state, tid) and state.jeton_special_disponible(seat, tid):
                actions.append(("PROTEGER", tid))
    if jetons:
        sector_range = (seat,) if wave == 1 else cfg.universal_seats
        for r_seat in sector_range:
            ray = state.rayons[r_seat]
            if ray.est_rase:
                continue
            for p in ray.parcelles:
                if p.est_boisee:
                    for tid in jetons:
                        actions.append(("FORET", r_seat, p.rang, False, tid))
        if fins is not None and presage_joue(cfg, fins.essai, "#05"):
            actions.extend(("PERCHER", col, tid) for col in range(1, TRACK_LEN + 1) for tid in jetons)
        if not en_main:
            actions.append(("PASSER",))
    if not actions:
        return (("PASSER",),)
    return tuple(actions)


def _legal_wave_actions_main(
    state: GameState, seat: int, *, wave: int
) -> tuple[Action, ...]:
    """Poses légales d'un Défenseur tenu en main."""
    cfg = state.config
    actions: list[Action] = []
    is_mamm = cfg.peuples[seat] == PEUPLE_MAMMIFERES
    is_hum = cfg.peuples[seat] == PEUPLE_HUMAINS

    # 1) Forêt : son propre secteur en V1 ; tous les secteurs boisés en V2
    sector_range = (seat,) if wave == 1 else cfg.universal_seats
    for r_seat in sector_range:
        ray = state.rayons[r_seat]
        if ray.est_rase:
            continue
        for p in ray.parcelles:
            if p.est_boisee:
                actions.append(("FORET", r_seat, p.rang, False))
                if is_mamm and state.duel_en_reserve:
                    actions.append(("FORET", r_seat, p.rang, True))

    if is_hum and state.tambour_en_reserve and presage_joue(cfg, essai_de(state), "#19"):
        for r_seat in sector_range:
            ray = state.rayons[r_seat]
            if not ray.est_rase:
                actions.extend(
                    ("BERCER", r_seat, rang)
                    for rang in sorted({m.pos for m in (ray.abatteuse, ray.bulldozer) if not m.retiree})
                    if ray.parcel(rang).est_boisee
                )

    # 2) Tuiles : En jeu (2 places) dès V1 ; À construire dès V2 (sans plafond)
    # Tambour d'appel (Humains) : sur Rêve (ACTIF en V1/V2 ou A_CONSTRUIRE en V2) sans vrai Défenseur
    for tid in cfg.active_tiles:
        if _can_place_defender_on_tile(state, tid, wave):
            actions.append(("TUILE", tid, False))
            td = CATALOG_30_TILES[tid]
            ts = state.tiles[tid]
            if (
                is_hum
                and state.tambour_en_reserve
                and td.famille == FAMILLE_REVE
                and not ts.occupants
                and not ts.tambour
            ):
                actions.append(("TUILE", tid, True))

    if not actions:
        return (("PASSER",),)
    return tuple(actions)


# --- Présages et Cartes à l'essai (`engine/essai.py`) ---


def _bonus_presage(state: GameState, nom: str, nb: int, sorte: str, *, col: int = 0) -> None:
    """Marqueurs gagnés par l'effet d'un Présage."""
    pose = ajouter_marqueurs(state, sorte, nb)
    _j_op(
        state,
        "P3_PRESAGE",
        nom,
        "rangement_arbitre",
        "BONUS_PRESAGE",
        col=col,
        detail=f"presage={nom};sorte={sorte};gain={nb};pose={pose}",
    )


def _perchoir_apres_parade(state: GameState, essai: EssaiState, col: int) -> None:
    """Le Perchoir (#05) : la première Parade de la case compte les jetons perchés, chaque suivante ajoute 2."""
    if any(c == col for c, _t in essai.perches_pares):
        _bonus_presage(state, "#05", 2, "EVEIL", col=col)
        return
    ici = tuple(x for x in essai.perches if x[0] == col)
    for _c, tid in ici:
        dans_zone = verser_jeton_zone_eveil(state)
        _j_op(
            state,
            "P3_CARTE",
            tid,
            "rangement_arbitre",
            "JETON_PARE",
            col=col,
            detail=f"seat={state.protection[tid][0]};tile={tid};case={col};destination={'ZONE_EVEIL' if dans_zone else 'BOITE'}",
        )
    if ici:
        essai.perches = tuple(x for x in essai.perches if x[0] != col)
        essai.perches_pares = (*essai.perches_pares, *ici)


def _demande_epargne(state: GameState) -> DecisionRequest | None:
    """Fin de l'Ouverture : le Protecteur d'un Rêve qui va Oublier peut épargner le pion de sa case (`PASSER`)."""
    cfg = state.config
    essai = essai_de(state)
    if essai is None or not cfg.epargner_pion:
        return None
    for tid in sorted(cfg.active_tiles, key=lambda t: int(t[1:])):
        ts = state.tiles[tid]
        if (
            CATALOG_30_TILES[tid].famille != FAMILLE_REVE
            or ts.status != STATUS_ACTIF
            or tid in essai.epargne_vue
            or tid in essai.reves_muets
        ):
            continue
        aieule = tid == "#29" and ts.tambour and not cfg.is_tile_power_disabled("#29", etiquette=ETIQ_ASSAUT)
        if len(ts.occupants) + (1 if aieule else 0) != 2 or not pion_oubli_disponible(state, ts.reve_col):
            continue
        if essai.patron_col != ts.reve_col and not _collect_machines_on_col(state, ts.reve_col):
            continue
        return DecisionRequest(
            request_id=0,
            seat=cfg.tile_lien_seats(tid)[0],
            kind="CONCERTATION_OPTION",
            etape="3_OUVERTURE_ASSAUT",
            context="CAND_EPARGNER_PION",
            tile_id=tid,
            moment="EPARGNER_PION",
            options=(("OUBLIER_CASE",), ("PASSER",)),
        )
    return None


def _appliquer_epargne(state: GameState, req: DecisionRequest, choice: Any) -> None:
    essai = essai_de(state)
    assert essai is not None
    essai.epargne_vue = (*essai.epargne_vue, req.tile_id)
    if choice[0] == "PASSER":
        essai.reves_muets = (*essai.reves_muets, req.tile_id)
        _j_op(state, "P3_CARTE", req.tile_id, "decision_joueur", "PION_EPARGNE", detail=f"reve={req.tile_id}")


register_effect_applier("CAND_EPARGNER_PION", _appliquer_epargne)


# --- Étape 1 : Écoute (paravents fermés, 0 arrêt joueur) ---


def candidat_run_ecoute(
    state: GameState,
    scenario: GameScenario,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    """Étape 1 candidat : 1 pièce par siège (0.3A), Patron sans repioche, Infiltré sans Recul."""
    cfg = state.config
    n = cfg.n_players
    tour = state.tour
    state.etape = "1_ECOUTE"
    state.wave = 0
    state.paravents_ouverts = False
    state.seat_draws = [type(state.seat_draws[0])() for _ in range(n)]
    state.candidat_machine_flags = {}
    state.candidat_parcel_bonus = {}

    # Initialisation indépendante de la carte centrale « Fin alternative » au Tour 1
    _init_central_track_if_available(state, scenario.scenario_seed)
    essai = essai_de(state)
    if essai is not None and not essai.tires and cfg.presages_ouvrent:
        tirer_presages(state, scenario.scenario_seed)
        _j_op(
            state,
            "P3_PRESAGE",
            "PRESAGES_ESSAI",
            "rangement_arbitre",
            "TIRAGE_PRESAGES",
            detail=f"eveil={essai.presage_eveil};sommeil={essai.presage_sommeil}",
        )

    # Vérification #30 (Le Tisseur de Lucioles) si actif au début du tour
    ts30 = state.tiles.get("#30")
    state.tisseur_actif_debut_tour = bool(
        ts30 is not None
        and ts30.status == STATUS_ACTIF
        and not cfg.is_tile_power_disabled("#30", etiquette=ETIQ_ECOUTE)
    )

    prio = scenario.bag_priorities[tour]
    jaguar_key = derived_seed(f"jaguar_bag_key:{tour}", scenario.scenario_seed) / float(
        1 << 64
    )
    boto_key = derived_seed(f"boto_bag_key:{tour}", scenario.scenario_seed) / float(
        1 << 64
    )
    seat_order_peuples = scenario.draw_seat_order[tour]
    dice_map = scenario.dice_rolls[tour]
    draw_seats = [
        s for p in seat_order_peuples if (s := cfg.seat_of(p)) is not None
    ]

    for seat in draw_seats:
        sd = state.seat_draws[seat]
        if not state.bag:
            continue
        bp = min(
            state.bag,
            key=lambda x: (
                jaguar_key
                if x == JAGUAR_BAG_PIECE
                else (boto_key if x == BOTO_BAG_PIECE else prio[x])
            ),
        )
        state.bag.remove(bp)
        if bp.kind == PIECE_KIND_MACHINE:
            assert bp.peuple is not None and bp.subtype is not None
            ms = cfg.seat_of(bp.peuple)
            assert ms is not None
            ray = state.rayons[ms]
            if ray.est_rase:
                # 3B : jeton de secteur rasé remis immédiatement dans le sac sans dé ni repioche
                state.bag.append(bp)
                sd.drawn_piece = None
                sd.dice = ()
                jid = candidat_jeton_id(state, ms, bp.subtype)
                _j_op(
                    state,
                    "P1_COEUR",
                    "ECOUTE_3B",
                    "rangement_arbitre",
                    "JETON_SECTEUR_RASE_REMIS_SAC",
                    detail=f"seat={seat};jeton={jid};col_avant=SAC;col_apres=SAC",
                )
                continue
            sd.drawn_piece = bp
            d1, d2 = dice_map[cfg.peuples[seat]]
            if cfg.peuples[seat] == PEUPLE_OISEAUX:
                sd.dice = (d1, d2)
            else:
                sd.dice = (d1,)
                sd.kept_die = d1
                sd.chosen_die_idx = 0
            jid = candidat_jeton_id(state, ms, bp.subtype)
            dice_str = ",".join(str(d) for d in sd.dice)
            pub30 = (
                1
                if (
                    state.tisseur_actif_debut_tour
                    and cfg.peuples[seat] in (PEUPLE_ENTITES, PEUPLE_INSECTES)
                )
                else 0
            )
            _j_op(
                state,
                "P1_COEUR",
                "ECOUTE_0_3A",
                "rituel_joueur",
                "PIOCHE_MACHINE_SECRETE",
                detail=f"seat={seat};jeton={jid};dice={dice_str};public_sous_30={pub30}",
            )
            continue
        if bp.kind == PIECE_KIND_PATRON:
            # 0.3A : posé publiquement devant le secteur du piocheur SANS repiocher ni dé
            state.patron_ray = seat
            sd.patron_drawn_this_turn = True
            if essai is not None and presage_joue(cfg, essai, PRESAGE_PATRON):
                # Présage du Patron : le piocheur lance son dé à découvert, Le Patron est aussi sur cette case
                essai.patron_col = int(dice_map[cfg.peuples[seat]][0])
                _j_op(
                    state,
                    "P3_PRESAGE",
                    PRESAGE_PATRON,
                    "rituel_joueur",
                    "PATRON_SUR_LA_PISTE",
                    detail=f"seat={seat};col={essai.patron_col}",
                )
            _j_op(
                state,
                "P1_COEUR",
                "ECOUTE_0_3A",
                "rangement_arbitre",
                "PATRON_EXPOSE_SANS_REPIOCHE",
                detail=f"seat={seat}",
            )
            continue
        if bp.kind == PIECE_KIND_INFILTRE:
            # 3.3A : rendu publiquement en main de son propriétaire SANS repiocher ni Recul
            assert bp.peuple is not None
            owner = cfg.seat_of(bp.peuple)
            assert owner is not None
            state.infiltre_in_bag[owner] = False
            state.hands[owner] += 1
            sd.infiltre_returned_owner = owner
            _j_op(
                state,
                "P1_COEUR",
                "INFILTRER_3_3A",
                "rangement_arbitre",
                "RETOUR_INFILTRE_SANS_REPIOCHE",
                detail=f"owner={owner}",
            )
            continue
        if bp.kind == PIECE_KIND_MINI_TUILE:
            # Mini-tuile (#02 Le Jaguar ou #08 Le Boto) : secrète sans dé (publique seulement si #30 actif)
            sd.drawn_piece = bp
            sd.dice = ()
            mini_tid = "#08" if bp == BOTO_BAG_PIECE else "#02"
            ts_m = state.tiles.get(mini_tid)
            if ts_m is not None and ts_m.in_bag:
                ts_m.drawn_by_seat = seat
            _j_op(
                state,
                "P3_CARTE",
                mini_tid,
                "rituel_joueur",
                "PIOCHE_MINI_TUILE",
                detail=f"seat={seat};public={1 if state.tisseur_actif_debut_tour else 0}",
            )
            continue
        raise RuntimeError(f"Pièce de sac inconnue : {bp!r}")

    # 1.2A : droits de pose figés juste après l'Écoute
    dispo = [
        state.hands[s] + (len(state.proteges_marques(s)) if cfg.protection_gardien else 0)
        for s in range(n)
    ]
    state.wave1_available = [dispo[s] >= 1 for s in range(n)]
    state.wave2_available = [dispo[s] >= 2 for s in range(n)]
    _j_op(
        state,
        "P1_COEUR",
        "ECOUTE_0_3A",
        "verification_pure",
        "VERIF_DROITS_POSE",
    )
    _assert_inv(state, invariant_hook, "1")


# --- Étape 3 : Ouverture & Assaut (paravents fermés -> ouverts, curseur interruptible) ---


def _candidat_ouverture(state: GameState) -> None:
    cfg = state.config
    state.etape = "3_OUVERTURE_ASSAUT"
    state.paravents_ouverts = True
    # 3.2A : redressement et retour immédiat en main de tous les Défenseurs couchés
    for s in range(cfg.n_players):
        if state.couches[s] > 0:
            n_up = state.couches[s]
            state.hands[s] += n_up
            state.couches[s] = 0
            _j_op(
                state,
                "P1_COEUR",
                "TENIR_3_2A",
                "rituel_joueur",
                "REDRESSEMENT_DEFENSEURS_COUCHES",
                detail=f"seat={s};nb={n_up}",
            )
    # Pose des jetons Machine révélés sur les cases 1..6
    for s in cfg.universal_seats:
        sd = state.seat_draws[s]
        bp = sd.drawn_piece
        if bp is not None and bp.kind == PIECE_KIND_MACHINE:
            assert bp.peuple is not None and bp.subtype is not None
            ms = cfg.seat_of(bp.peuple)
            assert ms is not None
            ray = state.rayons[ms]
            mach = ray.machine(bp.subtype)
            jid = candidat_jeton_id(state, ms, bp.subtype)
            if ray.est_rase:
                state.bag.append(bp)
                sd.drawn_piece = None
                sd.dice = ()
                _j_op(
                    state,
                    "P1_COEUR",
                    "OUVERTURE_3B",
                    "rangement_arbitre",
                    "JETON_SECTEUR_RASE_REMIS_SAC",
                    col=0,
                    detail=f"seat={s};jeton={jid};col_avant=0;col_apres=SAC",
                )
            else:
                die = sd.kept_die or (sd.dice[0] if sd.dice else 1)
                mach.track_col = die
                sd.drawn_piece = None
                _j_op(
                    state,
                    "P1_COEUR",
                    "OUVERTURE",
                    "rituel_joueur",
                    "POSE_MACHINE_PISTE",
                    col=0,
                    detail=f"seat={s};jeton={jid};col_avant=0;col_apres={die}",
                )


def _finish_reve_glide_and_return(
    state: GameState,
    reve_tid: str,
    col: int,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> None:
    cfg = state.config
    ts = state.tiles[reve_tid]
    prot_paravent = CATALOG_CANDIDAT_30_TILES[reve_tid].protecteur
    aieule_active = reve_tid == "#29" and not cfg.is_tile_power_disabled(
        "#29", etiquette=ETIQ_ASSAUT
    )
    raw_steps = len(ts.occupants) + (1 if ts.tambour else 0)
    if aieule_active and raw_steps >= 2:
        state.record_tile_activation("#29")
    n_steps = 1 if aieule_active else raw_steps
    occupied_cols = {
        other.reve_col
        for oid, other in state.tiles.items()
        if oid != reve_tid
        and CATALOG_30_TILES[oid].famille == FAMILLE_REVE
        and other.status == STATUS_ACTIF
        and other.reve_col > 0
    }
    dest = col
    for _ in range(n_steps):
        nxt = dest - 1
        while nxt >= 1 and nxt in occupied_cols:
            nxt -= 1
        dest = nxt
        if dest < 1:
            break
    if dest < 1:
        ts.status = STATUS_EN_REPOUSSE
        ts.reve_col = 0
        if not state._fast_sim and cfg.track_metrics:
            state.record_tile_rooted(reve_tid, reason="glissement")
        _j_op(
            state,
            "P2_PARAVENT",
            prot_paravent,
            "rangement_arbitre",
            "ENRACINEMENT_GLISSEMENT",
            col=col,
            detail=f"reve={reve_tid}",
        )
    else:
        ts.reve_col = dest
        _j_op(
            state,
            "P2_PARAVENT",
            prot_paravent,
            "rangement_arbitre",
            "GLISSEMENT_REVE",
            col=col,
            detail=f"reve={reve_tid};col_avant={col};col_apres={dest}",
        )
    for s in ts.occupants:
        state.hands[s] += 1
    ts.occupants.clear()
    if ts.tambour:
        ts.tambour = False
        state.tambour_en_reserve = True
    _assert_inv(state, invariant_hook, f"3B.reve.{col}")


def _step3_reve_col(
    state: GameState,
    col: int,
    *,
    cur: TurnCursor | None = None,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> DecisionRequest | None:
    cfg = state.config
    reve_tid: str | None = None
    for tid in cfg.active_tiles:
        ts = state.tiles[tid]
        if (
            CATALOG_30_TILES[tid].famille == FAMILLE_REVE
            and ts.status == STATUS_ACTIF
            and ts.reve_col == col
        ):
            reve_tid = tid
            break
    if reve_tid is None:
        return None
    ts = state.tiles[reve_tid]
    if not ts.occupants and not ts.tambour:
        return None
    essai = essai_de(state)

    prot_paravent = CATALOG_CANDIDAT_30_TILES[reve_tid].protecteur
    # (a) Oubli si 2 vrais Défenseurs sur cases 1..5 (jamais en case 6) ;
    # #29 L'Aïeule d'Écorce : le Tambour compte comme un vrai Défenseur.
    aieule_active = reve_tid == "#29" and not cfg.is_tile_power_disabled(
        "#29", etiquette=ETIQ_ASSAUT
    )
    oubli_power = len(ts.occupants) + (1 if (aieule_active and ts.tambour) else 0)
    if cfg.oubli_deux_peuples and len(ts.occupants) == 2 and ts.occupants[0] == ts.occupants[1]:
        # Essai : deux Défenseurs du même Peuple font glisser le Rêve, sans Oublier
        oubli_power = 1
    # Sans pions Oubli : jamais d'Oubli en case 6. Avec eux, la case n'a plus de règle à part : il faut un pion.
    col_permise = (1 <= col <= 5) if cfg.pions_oubli is None else pion_oubli_disponible(state, col)
    patron_ici = essai is not None and essai.patron_col == col
    if essai is not None:
        if reve_tid in essai.reves_muets:
            col_permise = False  # pion épargné, ou barricade de l'Activiste
        if oubli_power == 2 and not (col_permise and (patron_ici or _collect_machines_on_col(state, col))):
            # Un Rêve servi qui n'Oublie pas : Le Rêve Lucide guette les Parades, l'Aïeule remodelée pèse sur les machines
            essai.lucide = presage_joue(cfg, essai, "#29")
            if aieule_active and remodelee(cfg, "#29"):
                essai.force_moins = col
                state.record_tile_activation("#29")
    if oubli_power == 2 and col_permise:
        if aieule_active and ts.tambour and len(ts.occupants) == 1:
            state.record_tile_activation("#29")
        machines_here: list[tuple[int, str]] = []
        for ms in cfg.universal_seats:
            ray = state.rayons[ms]
            for mt in MACHINE_TYPES:
                if ray.machine(mt).track_col == col:
                    machines_here.append((ms, mt))
        was_alone = len(machines_here) == 1
        if (machines_here or patron_ici) and cfg.pions_oubli is not None:
            # Un seul pion Oubli par Oubli : toutes les machines de la case sont Oubliées
            dest_pion = consommer_pion_oubli(state, col)
            _j_op(
                state,
                "P2_PARAVENT",
                prot_paravent,
                "rangement_arbitre",
                "PION_OUBLI",
                col=col,
                detail=f"cause=REVE;reve={reve_tid};destination={dest_pion}",
            )
            if patron_ici and essai is not None:
                # Le Patron s'endort : il quitte le jeu et couvre trois cases de la jauge Sommeil
                essai.patron_col = 0
                essai.patron_endormi = True
                state.patron_ray = None
                _bonus_presage(state, PRESAGE_PATRON, LARGEUR_PATRON, "SOMMEIL", col=col)
            if len(machines_here) >= 2 and presage_joue(cfg, essai, "#20"):
                _bonus_presage(state, "#20", 2, "SOMMEIL", col=col)
        ent_participated = any(
            cfg.peuples[s] == PEUPLE_ENTITES for s in ts.occupants
        )
        eligibles: list[tuple[int, str]] = []
        for ms, mt in machines_here:
            ray = state.rayons[ms]
            mach = ray.machine(mt)
            jid = candidat_jeton_id(state, ms, mt)
            mach.track_col = 0
            bp = machine_piece(cfg.peuples[ms], mt)
            state.bag.append(bp)
            if essai is not None and berceuse_sur(state, ms, mach.pos):
                _bonus_presage(state, "#19", 2, "SOMMEIL", col=col)
            if ent_participated and mach.anneaux == 0:
                eligibles.append((ms, mt))
            _j_op(
                state,
                "P2_PARAVENT",
                prot_paravent,
                "rangement_arbitre",
                "OUBLI_MACHINE",
                col=col,
                detail=f"jeton={jid};cause=REVE;reve={reve_tid};col_avant={col};col_apres=SAC;seul={1 if was_alone else 0}",
            )
            _central_record_oubli(
                state, mtype=mt, was_alone_on_col=was_alone, jeton_id=jid, col=col
            )

        if ent_participated and state.reserve_anneaux > 0 and eligibles:
            if state.reserve_anneaux >= len(eligibles):
                for ms, mt in eligibles:
                    mach = state.rayons[ms].machine(mt)
                    mach.anneaux += 1
                    state.reserve_anneaux -= 1
                    jid = candidat_jeton_id(state, ms, mt)
                    _j_op(
                        state,
                        "P2_PARAVENT",
                        PEUPLE_ENTITES,
                        "rangement_arbitre",
                        "POSE_ANNEAU_OUBLI",
                        col=col,
                        detail=f"jeton={jid};secteur={ms};parcelle={mach.pos}",
                    )
            elif cur is not None:
                e_seat = cfg.seat_of(PEUPLE_ENTITES)
                assert e_seat is not None
                k = int(state.reserve_anneaux)
                opts = tuple(
                    ("ANNEAUX_OUBLI", *comb)
                    for comb in combinations(eligibles, k)
                )
                cur.assaut_sub = "T1_ANNEAU"
                cur.cand_effect_sub = (reve_tid, tuple(eligibles), k)
                stamped = _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=e_seat,
                        kind="CONCERTATION_OPTION",
                        etape="3_OUVERTURE_ASSAUT",
                        context="ENTITES_ANNEAU_PENURIE",
                        tile_id=reve_tid,
                        col=col,
                        moment="ENTITES_ANNEAU_PENURIE",
                        options=opts,
                    ),
                )
                if len(stamped.options) >= 2:
                    state.record_assaut_pause(
                        stamped.request_id,
                        stamped.seat,
                        stamped.context,
                        len(stamped.options),
                    )
                return stamped

    _finish_reve_glide_and_return(
        state, reve_tid, col, invariant_hook=invariant_hook
    )
    return None


def _collect_machines_on_col(state: GameState, col: int) -> tuple[tuple[int, str], ...]:
    out: list[tuple[int, str]] = []
    for ms in state.config.universal_seats:
        ray = state.rayons[ms]
        for mt in MACHINE_TYPES:
            if ray.machine(mt).track_col == col:
                out.append((ms, mt))
    return tuple(out)


def _return_accessories_on_parcel_clear(state: GameState, ms: int, rang: int) -> None:
    p = state.rayons[ms].parcel(rang)
    for owner in p.defenseurs:
        state.hands[owner] += 1
    p.defenseurs.clear()
    essai_v = essai_de(state)
    if essai_v is not None and essai_v.tambour_parcelle == (ms, rang):
        rendre_tambour(state)
    if p.duel:
        p.duel = False
        state.duel_en_reserve = True
    if p.piege:
        p.piege = False
        state.reserve_pieges += 1
    if p.insectes > 0:
        state.reserve_insectes += p.insectes
        p.insectes = 0
    if p.nids:
        for nid_t in list(p.nids):
            ts_n = state.tiles[nid_t]
            ts_n.status = STATUS_A_CONSTRUIRE
            ts_n.nid_pos = None
            _j_op(
                state,
                "P1_COEUR",
                "VIDAGE_PARCELLE",
                "rangement_arbitre",
                "DEMONTAGE_NID",
                detail=f"tile={ts_n.tile_id}",
            )
        p.nids.clear()
    if state.caiman_pos == (ms, rang):
        state.caiman_pos = None
        _j_op(state, "P3_CARTE", "#01", "rangement_arbitre", "RETOUR_CAIMAN_CARTE")
    if state.candidat_matamata_pos == (ms, rang):
        state.candidat_matamata_pos = None
        if "#10" in state.tiles:
            state.tiles["#10"].status = STATUS_A_CONSTRUIRE
        _j_op(state, "P3_CARTE", "#10", "rangement_arbitre", "MATAMATA_A_CONSTRUIRE")


def _box_razed_sector(state: GameState, ms: int, *, active_mt: str | None = None) -> None:
    """Règle 3B : secteur entièrement rasé, aucune mise en boîte — les jetons restants retournent au sac."""
    cfg = state.config
    ray = state.rayons[ms]
    ray.est_rase = True
    if state.candidat_anaconda_machine is not None and state.candidat_anaconda_machine[0] == ms:
        state.candidat_anaconda_machine = None
        _j_op(state, "P3_CARTE", "#09", "rangement_arbitre", "ANACONDA_RETOUR_SECTEUR_RASE")
    for mt in MACHINE_TYPES:
        mach = ray.machine(mt)
        if mach.anneaux > 0:
            state.reserve_anneaux += mach.anneaux
            mach.anneaux = 0
        if mt != active_mt and mach.track_col > 0:
            col_before = mach.track_col
            mach.track_col = 0
            bp = machine_piece(cfg.peuples[ms], mt)
            state.bag.append(bp)
            jid = candidat_jeton_id(state, ms, mt)
            _j_op(
                state,
                "P1_COEUR",
                "SECTEUR_RASE_3B",
                "rangement_arbitre",
                "RETOUR_SAC_SECTEUR_RASE",
                detail=f"jeton={jid};secteur={ms};col_avant={col_before};col_apres=SAC",
            )


def _apply_percee_damage(
    state: GameState, ms: int, mt: str, parcel_rang: int, *, col: int
) -> tuple[int, int, int, bool, bool, list[tuple[str, int, int]]]:
    del col  # L'opération unique PERCEE / COUPE_RASE est émise par l'appelant.
    ray = state.rayons[ms]
    p = ray.parcel(parcel_rang)
    a_before = p.arbres_debout
    s_before = p.souches
    coupe_rase = parcel_rang == 5 or state.patron_ray == ms
    essai = essai_de(state)
    # #07 remodelé : la Souche où un Défenseur s'est couché ne peut pas être retirée
    gardee = (
        1
        if essai is not None
        and essai.tapir_souche == (ms, parcel_rang)
        and p.souches >= 1
        and "#07" in state.protection
        and state.tiles["#07"].status == STATUS_ACTIF
        and not state.config.is_tile_power_disabled("#07", etiquette=ETIQ_ASSAUT)
        else 0
    )
    if gardee and (coupe_rase or p.arbres_debout == 0 or mt != MACHINE_ABATTEUSE):
        _j_op(state, "P3_CARTE", "#07", "verification_pure", "TAPIR_SOUCHE_GARDEE", detail=f"secteur={ms};parcelle={parcel_rang}")
    if coupe_rase:
        removed = p.arbres_debout + p.souches - gardee
        p.arbres_debout = 0
        p.souches = gardee
        state.palets_retires += removed
        state.candidat_coupes_rases += 1
        if state.patron_ray == ms:
            state.patron_ray = None
            state.bag.append(PATRON_PIECE)
            if essai is not None:
                essai.patron_col = 0
    elif mt == MACHINE_ABATTEUSE:
        if p.arbres_debout > 0:
            p.souches += p.arbres_debout
            p.arbres_debout = 0
        elif p.souches > gardee:
            p.souches -= 1
            state.palets_retires += 1
    else:
        if p.souches > 0:
            state.palets_retires += p.souches - gardee
            p.souches = gardee
        elif p.arbres_debout > 0:
            p.arbres_debout -= 1
            state.palets_retires += 1

    if state.config.mini_plateau and state.fins is not None:
        # Mini-plateau : tout palet qui quitte le secteur, Arbre ou Souche, va dans la zone A
        state.fins.zone_a += (a_before + s_before) - (p.arbres_debout + p.souches)
    arbres_perdus = max(0, a_before - p.arbres_debout)
    souches_creees = max(0, p.souches - s_before)
    souches_perdues = max(0, s_before - p.souches)
    parcelle_videe = not p.est_boisee
    moved_machines: list[tuple[str, int, int]] = []

    # Vidage éventuel de la parcelle
    if parcelle_videe:
        _return_accessories_on_parcel_clear(state, ms, parcel_rang)
        if all(not px.est_boisee for px in ray.parcelles):
            _box_razed_sector(state, ms, active_mt=mt)
        else:
            # Option M1 : première parcelle boisée vers le Cœur, sinon vers la lisière
            for other_mt in MACHINE_TYPES:
                om = ray.machine(other_mt)
                if not om.retiree and om.pos == parcel_rang:
                    nxt = next_wooded_toward_heart(ray, parcel_rang)
                    if nxt is None:
                        nxt = next_wooded_toward_border(ray, parcel_rang)
                    assert nxt is not None
                    om.pos = nxt
                    moved_machines.append((other_mt, parcel_rang, nxt))
    return (
        arbres_perdus,
        souches_creees,
        souches_perdues,
        parcelle_videe,
        coupe_rase,
        moved_machines,
    )


def _step3_process_machine_until_pause(
    state: GameState,
    cur: TurnCursor,
    col: int,
    ms: int,
    mt: str,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> DecisionRequest | None:
    cfg = state.config
    ray = state.rayons[ms]
    mach = ray.machine(mt)
    if mach.track_col != col:
        return None
    jid = candidat_jeton_id(state, ms, mt)
    if ray.est_rase:
        bp_r = machine_piece(cfg.peuples[ms], mt)
        mach.track_col = 0
        state.bag.append(bp_r)
        _j_op(
            state,
            "P1_COEUR",
            "SECTEUR_RASE_3B",
            "rangement_arbitre",
            "RETOUR_SAC_SECTEUR_RASE",
            col=col,
            detail=f"jeton={jid};secteur={ms};col_avant={col};col_apres=SAC",
        )
        return None

    bp = machine_piece(cfg.peuples[ms], mt)
    flags = state.candidat_machine_flags.get((ms, mt), set())
    essai = essai_de(state)
    reflux = presage_joue(cfg, essai, "#01")
    dans_la_fosse = False

    # (a) Anneau avant l'Avance (Fiche Entités)
    if mach.anneaux >= 1 and not cur.assaut_pending_handled:
        mach.anneaux -= 1
        state.reserve_anneaux += 1
        mach.track_col = 0
        state.bag.append(bp)
        _j_op(
            state,
            "P2_PARAVENT",
            PEUPLE_ENTITES,
            "rangement_arbitre",
            "CONSOMMATION_ANNEAU",
            col=col,
            detail=f"jeton={jid};secteur={ms};parcelle={mach.pos}",
        )
        _assert_inv(state, invariant_hook, f"3B.anneau.{col}")
        return None

    # (b) Avance (0.2B) — ne s'exécute qu'une fois (pas au retour de Tenir coûte que coûte)
    tac = state.tactic_at(col)
    if not cur.assaut_pending_handled:
        pos_before = mach.pos
        if "PAS_INVERSES" in flags:
            # #26 L'Esprit aux Pas Inversés : l'Avance devient un Recul d'autant de pas
            for _ in range(max(0, tac.avance)):
                avant_pas = mach.pos
                mach.pos = compute_recul_dest(ray, mach.pos)
                if reflux and mach.pos != avant_pas:
                    _bonus_presage(state, "#01", 1, "EVEIL", col=col)
            state.record_tile_activation("#26")
            _j_op(
                state,
                "P3_CARTE",
                "#26",
                "rangement_arbitre",
                "PAS_INVERSES_RECUL",
                col=col,
                detail=f"jeton={jid};secteur={ms};parcelle_avant={pos_before};parcelle_apres={mach.pos}",
            )
        elif "SUB_RECUL" in flags:
            mach.pos = compute_recul_dest(ray, mach.pos)
        elif "NO_AVANCE" in flags:
            pass
        else:
            mach.pos = compute_advance_dest(ray, mach.pos, max(0, tac.avance))
        _j_op(
            state,
            "P1_COEUR",
            "AVANCE_0_2B",
            "rangement_arbitre" if mach.pos != pos_before else "verification_pure",
            "AVANCE_MACHINE",
            col=col,
            detail=f"jeton={jid};secteur={ms};parcelle_avant={pos_before};parcelle_apres={mach.pos}",
        )
        p = ray.parcel(mach.pos)
        # (c) Piège après l'Avance (même Sur place, Fiche Reptiles)
        if p.piege and presage_joue(cfg, essai, "#14") and state.fins is not None and state.fins.jetons_foret.get((ms, p.rang)):
            # La Fosse : un jeton spécial attend la machine sur le Piège ; elle combat, affaiblie
            dans_la_fosse = True
            p.piege = False
            state.reserve_pieges += 1
            _j_op(
                state,
                "P3_PRESAGE",
                "#14",
                "rangement_arbitre",
                "FOSSE",
                col=col,
                detail=f"jeton={jid};secteur={ms};parcelle={p.rang}",
            )
        if p.piege:
            pos_piege = mach.pos
            p.piege = False
            state.reserve_pieges += 1
            mach.pos = compute_recul_dest(ray, mach.pos)
            if reflux and mach.pos != pos_piege:
                _bonus_presage(state, "#01", 1, "EVEIL", col=col)
            mach.track_col = 0
            state.bag.append(bp)
            if "PAS_INVERSES" in flags:
                flags.discard("PAS_INVERSES")
            _j_op(
                state,
                "P2_PARAVENT",
                PEUPLE_REPTILES,
                "rangement_arbitre",
                "DECLENCHEMENT_PIEGE",
                col=col,
                detail=f"jeton={jid};secteur={ms};parcelle_avant={pos_piege};parcelle_apres={mach.pos}",
            )
            _assert_inv(state, invariant_hook, f"3B.piege.{col}")
            return None

    p = ray.parcel(mach.pos)
    caiman_here = (
        state.caiman_pos == (ms, p.rang)
        and "#01" in state.tiles
        and state.tiles["#01"].status == STATUS_ACTIF
        and not cfg.is_tile_power_disabled("#01", etiquette=ETIQ_ASSAUT)
    )
    n_proteges = (
        min(state.proteges_foret.get((ms, p.rang), 0), len(p.defenseurs))
        if cfg.protection_gardien
        else 0
    )
    fins_c = state.fins if cfg.jeton_special else None
    n_jetons = fins_c.nb_jetons(ms, p.rang) if fins_c is not None else 0
    n_jetons_nouveaux = len(fins_c.jetons_foret.get((ms, p.rang), ())) if fins_c is not None else 0
    carapace = (
        defenseur_de_la_carapace(cfg, state.protection, state.candidat_matamata_pos, ms, p.rang)
        if not cfg.is_tile_power_disabled("#10", etiquette=ETIQ_ASSAUT)
        else None
    )
    nb_defenseurs = len(p.defenseurs) + (1 if carapace is not None else 0)
    # Un jeton spécial vaut 2, seul ou non, et ne compte pas comme un Défenseur
    bonus = (
        state.candidat_parcel_bonus.get((ms, p.rang), 0)
        + (1 if caiman_here else 0)
        + n_proteges
        + (valeur_jeton(cfg, fins_c, p) * n_jetons if n_jetons else 0)
    )
    ev = compute_combat_values(
        p.chiffre_grave,
        p.rang,
        tac,
        nb_defenseurs,
        p.insectes,
        p.duel and nb_defenseurs >= 1,
        bonus_guerriere=bonus,
    )
    force = ev.force
    if dans_la_fosse:
        force = max(1, force - 2)
    if essai is not None and essai.force_moins == col:
        force = max(1, force - 1)
    defense = ev.defense_totale

    # (d) Interruption « Tenir coûte que coûte » (3.2A + 0.4A)
    if (
        state.config.tenir_coute_que_coute
        and defense > 0
        and defense == force - 1
        and ms in p.defenseurs
        and not cur.assaut_pending_handled
    ):
        req = _issue_cand_req(
            state,
            cur,
            DecisionRequest(
                request_id=0,
                seat=ms,
                kind="ASSAUT_CHOICE",
                etape="3_OUVERTURE_ASSAUT",
                context=f"TENIR_COUTE_QUE_COUTE:{mt}:col{col}:p{p.rang}",
                col=col,
                moment="COMBAT_TENIR",
                options=(("TENIR",), ("LAISSER_PERCER",)),
            ),
        )
        state.record_assaut_pause(req.request_id, req.seat, req.context, 2)
        _j_op(
            state,
            "P1_COEUR",
            "TENIR_3_2A",
            "decision_joueur",
            "QUESTION_TENIR",
            col=col,
            detail=f"jeton={jid};seat={ms};secteur={ms};parcelle={p.rang};force={force};defense={defense}",
        )
        return req

    # Photo exacte des forces du Combat avant couchage éventuel de Tenir
    defs_combat = list(p.defenseurs) + ([carapace] if carapace is not None else [])
    defs_str = ",".join(str(s) for s in defs_combat)
    ins_before = int(p.insectes)
    duel_act = 1 if (p.duel and len(defs_combat) >= 1) else 0
    caim_act = 1 if caiman_here else 0

    # Reprise après décision éventuelle de Tenir
    if (
        cur.assaut_pending_handled
        and cur.assaut_pending_choice == ("TENIR",)
        and ms in p.defenseurs
    ):
        p.defenseurs.remove(ms)
        state.couches[ms] += 1
        defense += 1
        _j_op(
            state,
            "P1_COEUR",
            "TENIR_3_2A",
            "rituel_joueur",
            "DEFENSEUR_COUCHE_TENIR",
            col=col,
            detail=(
                f"jeton={jid};seat={ms};secteur={ms};parcelle={p.rang};"
                f"force={force};defense={defense};arbres_perdus=0;souches_creees=0;"
                f"souches_perdues=0;defenseurs_seats={defs_str};"
                f"insectes_presents={ins_before};duel_actif={duel_act};caiman_actif={caim_act}"
            ),
        )

    combat_common = (
        f"jeton={jid};secteur={ms};parcelle={p.rang};force={force};defense={defense};"
        f"defenseurs_seats={defs_str};insectes_presents={ins_before};"
        f"duel_actif={duel_act};caiman_actif={caim_act}"
    )
    if cfg.protection_gardien:
        combat_common = f"{combat_common};proteges={n_proteges}"
    if cfg.jeton_special:
        combat_common = f"{combat_common};jetons_speciaux={n_jetons}"

    # (e) Résolution de l'issue (0.1A)
    if defense >= force:
        # Parade : les Insectes retournent en réserve (sauf TOUS maintenus si #16 sur sa parcelle)
        ts16 = state.tiles.get("#16")
        keep_all_16 = (
            ts16 is not None
            and ts16.status == STATUS_ACTIF
            and ts16.nid_pos == (ms, p.rang)
            and not cfg.is_tile_power_disabled("#16", etiquette=ETIQ_ASSAUT)
        )
        if keep_all_16 and p.insectes >= 1:
            state.record_tile_activation("#16")
            _j_op(
                state,
                "P3_CARTE",
                "#16",
                "verification_pure",
                "TERMITIERE_MAINTIEN_INSECTES",
                col=col,
                detail=f"nb={p.insectes}",
            )
        elif p.insectes > 0:
            state.reserve_insectes += p.insectes
            p.insectes = 0
        _j_op(
            state,
            "P1_COEUR",
            "COMBAT_0_2B",
            "verification_pure",
            "PARADE",
            col=col,
            detail=f"{combat_common};arbres_perdus=0;souches_creees=0;souches_perdues=0",
        )
        _central_record_parade(
            state,
            tactic_name=tac.name,
            parcel_rang=p.rang,
            mtype=mt,
            jeton_id=jid,
            n_proteges=n_proteges + n_jetons_nouveaux,
            n_insectes=ins_before,
        )
        if fins_c is not None and n_jetons_nouveaux > 0:
            # Les jetons qui viennent de parer sont comptés une fois ; ils défendent la parcelle jusqu'au Ménage
            if essai is not None:
                for nom_b, nb_b in bonus_parade(
                    state,
                    parcelle=p,
                    force=force,
                    defense=defense,
                    defenseurs=defs_combat,
                    nouveaux_jetons=n_jetons_nouveaux,
                    dans_la_fosse=dans_la_fosse,
                ):
                    _bonus_presage(state, nom_b, nb_b, "EVEIL", col=col)
                    if nom_b == "#15":
                        essai.retournes += n_jetons_nouveaux  # ces jetons vaudront une Repousse chacun
            for tid_j in fins_c.jetons_foret.pop((ms, p.rang), []):
                dans_zone = verser_jeton_zone_eveil(state)
                fins_c.jetons_pares.setdefault((ms, p.rang), []).append(tid_j)
                _j_op(
                    state,
                    "P3_CARTE",
                    tid_j,
                    "rangement_arbitre",
                    "JETON_PARE",
                    col=col,
                    detail=(
                        f"seat={state.protection[tid_j][0]};tile={tid_j};secteur={ms};parcelle={p.rang};"
                        f"destination={'ZONE_EVEIL' if dans_zone else 'BOITE'}"
                    ),
                )
        if cfg.marqueur_jusqu_a_parade and n_proteges > 0:
            # Variante : les marqueurs de cette Parade sont défaussés ; un second Combat ici ne compte plus double
            for s_m in state.proteges_sieges.pop((ms, p.rang), []):
                state.marqueurs[s_m] = max(0, state.marqueurs[s_m] - 1)
            state.proteges_foret.pop((ms, p.rang), None)
        if essai is not None:
            essai.parades_case += 1
            _perchoir_apres_parade(state, essai, col)
        if caiman_here:
            old_pos = mach.pos
            mach.pos = compute_recul_dest(ray, mach.pos)
            pas_caiman = 1 if mach.pos != old_pos else 0
            if pas_caiman:
                mach.pos = compute_recul_dest(ray, pos_1 := mach.pos)
                pas_caiman += 1 if mach.pos != pos_1 else 0
            if reflux and pas_caiman:
                _bonus_presage(state, "#01", pas_caiman, "EVEIL", col=col)
            state.record_tile_activation("#01")
            _j_op(
                state,
                "P3_CARTE",
                "#01",
                "rangement_arbitre",
                "RECUL_CAIMAN",
                col=col,
                detail=f"jeton={jid};secteur={ms};parcelle_avant={old_pos};parcelle_apres={mach.pos}",
            )
    else:
        matamata_here = (
            state.candidat_matamata_pos == (ms, p.rang)
            and "#10" in state.tiles
            and state.tiles["#10"].status == STATUS_ACTIF
            and not cfg.is_tile_power_disabled("#10", etiquette=ETIQ_ASSAUT)
        )
        if matamata_here:
            # #10 La Matamata : 0 dégât, pas une Parade, Patron conservé, retourne À construire
            state.candidat_matamata_pos = None
            state.tiles["#10"].status = STATUS_A_CONSTRUIRE
            state.record_tile_activation("#10")
            if not state._fast_sim and cfg.track_metrics:
                state.metrics.tile_demount_count["#10"] = (
                    state.metrics.tile_demount_count.get("#10", 0) + 1
                )
            _j_op(
                state,
                "P3_CARTE",
                "#10",
                "rangement_arbitre",
                "BOUCLIER_MATAMATA",
                col=col,
                detail=f"{combat_common};arbres_perdus=0;souches_creees=0;souches_perdues=0",
            )
        else:
            arbres_perdus = 0
            souches_creees = 0
            souches_perdues = 0
            parcelle_videe = False
            is_coupe_rase = False
            moved_machines: list[tuple[str, int, int]] = []
            if "NO_DAMAGE" not in flags:
                (
                    arbres_perdus,
                    souches_creees,
                    souches_perdues,
                    parcelle_videe,
                    is_coupe_rase,
                    moved_machines,
                ) = _apply_percee_damage(state, ms, mt, p.rang, col=col)
            _j_op(
                state,
                "P1_COEUR",
                "PERCEE_COUPE_RASE" if is_coupe_rase else "COMBAT_0_2B",
                "rangement_arbitre",
                "COUPE_RASE" if is_coupe_rase else "PERCEE",
                col=col,
                detail=(
                    f"{combat_common};arbres_perdus={arbres_perdus};"
                    f"souches_creees={souches_creees};souches_perdues={souches_perdues};"
                    f"parcelle_videe={1 if parcelle_videe else 0}"
                ),
            )
            for other_mt, p_av, p_ap in moved_machines:
                id2 = candidat_jeton_id(state, ms, other_mt)
                _j_op(
                    state,
                    "P1_COEUR",
                    "VIDAGE_PARCELLE",
                    "rangement_arbitre",
                    "DEPLACEMENT_PARCELLE_VIDEE",
                    col=col,
                    detail=(
                        f"jeton={id2};cause_jeton={jid};jeton_deplace={id2};"
                        f"secteur={ms};parcelle_avant={p_av};parcelle_apres={p_ap}"
                    ),
                )

    # Retour immédiat au sac (règle 3B : même si le secteur vient d'être rasé)
    mach.track_col = 0
    state.bag.append(bp)
    _assert_inv(state, invariant_hook, f"3B.combat.{col}")
    return None


# --- Étape 4 : Clôture ordinaire & Dernière Accalmie ---


def candidat_list_accalmie_actions(
    state: GameState, seat: int
) -> tuple[Action, ...]:
    """Actions légales d'Accalmie ordinaire (<= 1 action/siège, pions debout, payeur canonique)."""
    cfg = state.config
    actions: list[Action] = [("PASSER",)]
    # 1) S'infiltrer (0.4A) : propre secteur uniquement, parcelle boisée portant >= 1 machine
    if not state.infiltre_in_bag[seat] and not state.rayons[seat].est_rase:
        ray = state.rayons[seat]
        m_pos = {
            m.pos
            for m in (ray.abatteuse, ray.bulldozer)
            if not m.retiree
        }
        for p in ray.parcelles:
            if p.est_boisee and seat in p.defenseurs and p.rang in m_pos:
                actions.append(("INFILTRER", seat, p.rang))
                break

    # 2) Enraciner un Gardien ou Nid En jeu dont on est le Protecteur (payeur canonique unique)
    for tid in cfg.active_tiles:
        td = CATALOG_30_TILES[tid]
        ts = state.tiles[tid]
        if ts.status != STATUS_ACTIF or ts.in_bag:
            continue
        if td.famille not in (FAMILLE_GARDIEN, FAMILLE_NID):
            continue
        prot, vois = cfg.tile_lien_seats(tid)
        if seat != prot:
            continue
        if seat in ts.occupants:
            actions.append(("ENRACINER", tid, "TUILE", 0, 0))
            continue
        found_payer = False
        for r_s in sorted((prot, vois), key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]]):
            for p in state.rayons[r_s].parcelles:
                if p.est_boisee and seat in p.defenseurs:
                    actions.append(("ENRACINER", tid, "FORET", r_s, p.rang))
                    found_payer = True
                    break
            if found_payer:
                break

    # 3) Tendre un Piège (0.4A, Fiche Reptiles uniquement) : payeur canonique unique
    if cfg.peuples[seat] == PEUPLE_REPTILES:
        src_parcels: list[tuple[int, int]] = []
        dst_no_trap: list[tuple[int, int]] = []
        existing_traps: list[tuple[int, int]] = []
        for rs in cfg.universal_seats:
            for p in state.rayons[rs].parcelles:
                if not p.est_boisee:
                    continue
                if seat in p.defenseurs:
                    src_parcels.append((rs, p.rang))
                if p.piege:
                    existing_traps.append((rs, p.rang))
                elif not cfg.piege_sur_demande or rs in p.defenseurs:
                    # Option `piege_sur_demande` : un Défenseur debout du Peuple du secteur doit se tenir sur la parcelle
                    dst_no_trap.append((rs, p.rang))
        if src_parcels:
            sr_s, sr_p = src_parcels[0]
            if state.reserve_pieges > 0:
                for dr_s, dr_p in dst_no_trap:
                    actions.append(
                        ("TENDRE_PIEGE", sr_s, sr_p, "RESERVE", dr_s, dr_p)
                    )
            for fr_s, fr_p in existing_traps:
                for dr_s, dr_p in dst_no_trap:
                    actions.append(
                        ("TENDRE_PIEGE", sr_s, sr_p, (fr_s, fr_p), dr_s, dr_p)
                    )

    return tuple(actions)


def candidat_list_last_accalmie_enraciner(
    state: GameState, seat: int
) -> tuple[Action, ...]:
    """Actions légales d'Enracinement en Dernière Accalmie (payeur canonique unique, hors surplus/couchés)."""
    cfg = state.config
    actions: list[Action] = [("PASSER",)]
    for tid in cfg.active_tiles:
        td = CATALOG_30_TILES[tid]
        ts = state.tiles[tid]
        if ts.status != STATUS_ACTIF or ts.in_bag:
            continue
        if td.famille not in (FAMILLE_GARDIEN, FAMILLE_NID):
            continue
        prot, vois = cfg.tile_lien_seats(tid)
        if seat != prot:
            continue
        if seat in ts.occupants:
            actions.append(("ENRACINER", tid, "TUILE", 0, 0))
            continue
        found_payer = False
        for r_s in sorted((prot, vois), key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]]):
            for p in state.rayons[r_s].parcelles:
                if p.est_boisee and seat in p.defenseurs:
                    actions.append(("ENRACINER", tid, "FORET", r_s, p.rang))
                    found_payer = True
                    break
            if found_payer:
                break
    return tuple(actions)


def _apply_accalmie_action_candidat(
    state: GameState, seat: int, act: Action, *, motif: str
) -> None:
    if act[0] == "PASSER":
        return
    if act[0] == "INFILTRER":
        r_s, p_rang = int(act[1]), int(act[2])
        p = state.rayons[r_s].parcel(p_rang)
        p.defenseurs.remove(seat)
        state.infiltre_in_bag[seat] = True
        state.bag.append(infiltre_piece(state.config.peuples[seat]))
        _j_op(
            state,
            "P1_COEUR",
            "INFILTRER_0_4A",
            "rituel_joueur",
            "INFILTRATION",
            detail=f"seat={seat};parcelle={p_rang}",
        )
        return
    if act[0] == "ENRACINER":
        tid = str(act[1])
        src_kind = str(act[2])
        if src_kind == "TUILE":
            state.tiles[tid].occupants.remove(seat)
        else:
            src_r, src_p = int(act[3]), int(act[4])
            state.rayons[src_r].parcel(src_p).defenseurs.remove(seat)
        state.hands[seat] += 1
        ts = state.tiles[tid]
        ts.status = STATUS_EN_REPOUSSE
        if tid == "#01":
            state.caiman_pos = None
        elif tid == "#09" and state.candidat_anaconda_machine is not None:
            am = state.candidat_anaconda_machine
            state.candidat_anaconda_machine = None
            state.candidat_machine_flags.get(am, set()).discard("NO_AVANCE")
        elif tid == "#10":
            state.candidat_matamata_pos = None
        elif tid == "#07" and (essai_t := essai_de(state)) is not None:
            essai_t.tapir_souche = None  # le Défenseur couché passe sur la Carte, toujours en consigne
        if ts.occupants:
            for owner in ts.occupants:
                state.hands[owner] += 1
            ts.occupants.clear()
        if ts.nid_pos is not None:
            nr, np = ts.nid_pos
            p_nid = state.rayons[nr].parcel(np)
            if tid in p_nid.nids:
                p_nid.nids.remove(tid)
            ts.nid_pos = None
        if not state._fast_sim and state.config.track_metrics:
            state.record_tile_rooted(tid, reason=motif)
        _j_op(
            state,
            "P1_COEUR",
            "ACCALMIE",
            "rituel_joueur",
            "ENRACINEMENT",
            detail=f"seat={seat};tile={tid};motif={motif}",
        )
        return
    if act[0] == "TENDRE_PIEGE":
        src_r, src_p = int(act[1]), int(act[2])
        src = act[3]
        dst_r, dst_p = int(act[4]), int(act[5])
        state.rayons[src_r].parcel(src_p).defenseurs.remove(seat)
        state.hands[seat] += 1
        if src == "RESERVE":
            state.reserve_pieges -= 1
            state.rayons[dst_r].parcel(dst_p).piege = True
            _j_op(
                state,
                "P2_PARAVENT",
                PEUPLE_REPTILES,
                "rituel_joueur",
                "TENDRE_PIEGE_RESERVE",
                detail=f"seat={seat};dst_secteur={dst_r};dst_parcelle={dst_p}",
            )
        else:
            fr_r, fr_p = int(src[0]), int(src[1])
            state.rayons[fr_r].parcel(fr_p).piege = False
            state.rayons[dst_r].parcel(dst_p).piege = True
            _j_op(
                state,
                "P2_PARAVENT",
                PEUPLE_REPTILES,
                "rituel_joueur",
                "TENDRE_PIEGE_DEPLACER",
                detail=f"seat={seat};from_secteur={fr_r};from_parcelle={fr_p};dst_secteur={dst_r};dst_parcelle={dst_p}",
            )
        return
    raise ValueError(f"Action d'Accalmie candidat inconnue : {act!r}")


def _build_ready_tiles(state: GameState) -> tuple[str, ...]:
    out: list[str] = []
    for tid in state.config.active_tiles:
        ts = state.tiles[tid]
        if (
            ts.status == STATUS_A_CONSTRUIRE
            and (len(ts.occupants) + (1 if ts.tambour else 0)) >= 2
        ):
            out.append(tid)
    return tuple(sorted(out, key=lambda t: int(t[1:])))


def _record_ordinaire_build(
    state: GameState, tid: str, b_seats: list[int], had_tamb: bool
) -> None:
    """Consigne une construction ordinaire de 4_CLOTURE avec la liste nominative des bâtisseurs."""
    b_str = ",".join(str(s) for s in b_seats)
    k = len(b_seats)
    t_flag = 1 if had_tamb else 0
    surplus = max(0, k + t_flag - 2)
    fj = state.fact_journal
    if fj is not None and not state._fast_sim:
        fj.record_construction(tid, tour=state.tour, mode="ORDINAIRE")
    _j_op(
        state,
        "P1_COEUR",
        "CONSTRUCTION",
        "rangement_arbitre",
        "ENTREE_EN_JEU_CONSTRUCTION",
        detail=(
            f"tile={tid};mode=ORDINAIRE;batisseurs_seats={b_str};"
            f"nb_batisseurs={k};surplus={surplus};tambour={t_flag}"
        ),
    )


def _return_builders(state: GameState, tid: str) -> None:
    ts = state.tiles[tid]
    nb_b = len(ts.occupants)
    had_tamb = ts.tambour
    surplus = max(0, nb_b + (1 if had_tamb else 0) - 2)
    for s in ts.occupants:
        state.hands[s] += 1
    ts.occupants.clear()
    if had_tamb:
        ts.tambour = False
        state.tambour_en_reserve = True
    if nb_b > 0 or had_tamb:
        _j_op(
            state,
            "P1_COEUR",
            "CONSTRUCTION",
            "rangement_arbitre",
            "RETOUR_BATISSEURS",
            detail=f"tile={tid};nb_batisseurs={nb_b};surplus={surplus}",
        )


def _compute_and_apply_final_decompte(
    state: GameState,
    cur: TurnCursor,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
) -> GameResult:
    cfg = state.config
    # Photo avant Repousse (garantit cohérence turns[-1] == result.*_avant_repousse)
    arbres_avant = [int(r.total_arbres()) for r in state.rayons]
    souches_avant = [int(sum(p.souches for p in r.parcelles)) for r in state.rayons]
    state.candidat_arbres_avant_repousse = tuple(arbres_avant)
    state.candidat_souches_avant_repousse = tuple(souches_avant)
    fj = state.fact_journal
    if (
        fj is not None
        and not state._fast_sim
        and (not fj.turns or fj.turns[-1]["tour"] != state.tour)
    ):
        _j_turn(state)

    # Symboles de Repousse : +1 Gardien/Rêve Enraciné, +2 Nid Enraciné + bonus de cartes (#07, #25)
    sym_g, sym_r, sym_n = cfg.repousse_symbols
    n_rooted = 0
    total_syms = state.candidat_decompte_bonus
    essai_d = essai_de(state)
    if essai_d is not None:
        total_syms += essai_d.retournes  # Pollinisation : une Repousse par jeton posé retourné sur la jauge
    for tid in cfg.active_tiles:
        ts = state.tiles[tid]
        if ts.status == STATUS_EN_REPOUSSE:
            n_rooted += 1
            fam = CATALOG_30_TILES[tid].famille
            if fam == FAMILLE_GARDIEN:
                total_syms += sym_g
            elif fam == FAMILLE_REVE:
                total_syms += sym_r
            elif fam == FAMILLE_NID:
                total_syms += sym_n

    # Convertit autant de Souches survivantes en Arbres debout (ordre canonique)
    rem_repousse = total_syms
    conversions_effectives = 0
    for r_s in cfg.universal_seats:
        if rem_repousse <= 0:
            break
        for p in state.rayons[r_s].parcelles:
            if rem_repousse <= 0:
                break
            if p.souches > 0:
                conv = min(p.souches, rem_repousse)
                p.souches -= conv
                p.arbres_debout += conv
                conversions_effectives += conv
                rem_repousse -= conv

    score_final = state.total_arbres()
    souches_fin = state.total_souches()
    min_arbres = min(r.total_arbres() for r in state.rayons)
    ratio = score_final / cfg.total_initial_palets if cfg.total_initial_palets else 0.0
    outcome = cur.cand_stop_outcome or OUTCOME_DECOMPTE_FINAL
    res = GameResult(
        outcome=outcome,
        tour_fin=state.tour,
        score_final=score_final,
        arbres_debout=score_final,
        souches=souches_fin,
        palets_retires=state.palets_retires,
        min_arbres_par_rayon=min_arbres,
        symboles=total_syms,
        conversions_effectives=conversions_effectives,
        symboles_excedentaires=max(0, total_syms - conversions_effectives),
        ratio_score=ratio,
    )
    state.result = res
    if outcome != OUTCOME_DECOMPTE_FINAL:
        state.triomphe_snapshot = res
        state.potential_repousse_score_at_triomphe = score_final
        state.ray_trees_at_triomphe = tuple(r.total_arbres() for r in state.rayons)
        state.ray_razed_at_triomphe = tuple(r.est_rase for r in state.rayons)
        if not state._fast_sim and cfg.track_metrics:
            state.metrics_at_triomphe = state.metrics.clone()
            state.clause_counters_at_triomphe = dict(state.clause_counters)
    _j_summary(state, "ARRET_OFFICIEL", motif=outcome)
    if fj is not None and not state._fast_sim:
        fj.sync_state_meta(state)
        fj.record_result(
            state,
            res,
            arbres_avant_repousse=arbres_avant,
            souches_avant_repousse=souches_avant,
            presage_atteint_tour7=state.candidat_presage_atteint_tour7,
        )
    _assert_inv(state, invariant_hook, "4.decompte")
    state.turn_cursor = None
    return res


def _menage_jetons_speciaux(state: GameState) -> int:
    """Ménage du jeton spécial (`jeton_special`). Rend le nombre de Défenseurs revenus de consigne.

    1. Un jeton qui a réussi une Parade quitte le jeu : son Défenseur en consigne revient en main, le Gardien est libre.
    2. Un jeton posé qui n'a pas paré revient en main. Variante `jeton_usage_unique` : il est défaussé, et son
       Défenseur revient lui aussi.
    3. Un Défenseur posé ce tour-ci sur un Gardien y reste en consigne : son joueur prend un jeton sur la Carte.
       Un Gardien retourné « À construire » rend son Défenseur, et son jeton non joué retourne sur la Carte.
       Variante `jeton_reserve="PEUPLE"` : le jeton vient de la réserve du Peuple, et y retourne.
    """
    fins = state.fins
    if fins is None:
        return 0
    revenus = 0
    par_gardien = state.config.jeton_reserve == "GARDIEN"
    for cle in sorted(fins.jetons_pares):
        for tid in fins.jetons_pares[cle]:
            if tid not in state.protection:
                continue
            seat = state.protection.pop(tid)[0]
            fins.jetons_sortis[seat] += 1
            state.hands[seat] += 1
            revenus += 1
            _j_op(state, "P3_CARTE", tid, "rangement_arbitre", "RETOUR_CONSIGNE", detail=f"seat={seat};tile={tid};sort=PARE")
    fins.jetons_pares.clear()
    for cle in sorted(fins.jetons_foret):
        for tid in fins.jetons_foret[cle]:
            if tid not in state.protection:
                continue
            seat = state.protection[tid][0]
            if state.config.jeton_usage_unique:
                del state.protection[tid]
                fins.jetons_perdus[seat] += 1
                state.hands[seat] += 1
                revenus += 1
                _j_op(state, "P3_CARTE", tid, "rangement_arbitre", "JETON_DEFAUSSE", detail=f"seat={seat};tile={tid}")
            else:
                _j_op(state, "P3_CARTE", tid, "rangement_arbitre", "JETON_REPRIS", detail=f"seat={seat};tile={tid}")
    fins.jetons_foret.clear()
    essai = fins.essai
    if essai is not None:
        for _case, tid in essai.perches_pares:
            if tid in state.protection:
                seat = state.protection.pop(tid)[0]
                fins.jetons_sortis[seat] += 1
                state.hands[seat] += 1
                revenus += 1
                _j_op(state, "P3_CARTE", tid, "rangement_arbitre", "RETOUR_CONSIGNE", detail=f"seat={seat};tile={tid};sort=PARE")
        for _case, tid in essai.perches:
            if tid not in state.protection:
                continue
            seat = state.protection[tid][0]
            if state.config.jeton_usage_unique:
                del state.protection[tid]
                fins.jetons_perdus[seat] += 1
                state.hands[seat] += 1
                revenus += 1
                _j_op(state, "P3_CARTE", tid, "rangement_arbitre", "JETON_DEFAUSSE", detail=f"seat={seat};tile={tid}")
            else:
                _j_op(state, "P3_CARTE", tid, "rangement_arbitre", "JETON_REPRIS", detail=f"seat={seat};tile={tid}")
        essai.perches = ()
        essai.perches_pares = ()
        if essai.tapir_souche is not None and "#07" not in state.protection:
            essai.tapir_souche = None
    for tid in sorted(state.protection, key=lambda t: int(t[1:])):
        seat, marque = state.protection[tid]
        if state.tiles[tid].status == STATUS_A_CONSTRUIRE:
            del state.protection[tid]
            state.hands[seat] += 1
            revenus += 1
            if marque and par_gardien:
                fins.jetons_gardien[tid] = fins.jetons_gardien.get(tid, 0) + 1
            elif marque:
                fins.jetons_reserve[seat] += 1
            _j_op(
                state,
                "P3_CARTE",
                tid,
                "rangement_arbitre",
                "RETOUR_CONSIGNE",
                detail=f"seat={seat};tile={tid};sort={'RESERVE' if marque else 'SANS_JETON'}",
            )
        elif not marque:
            if par_gardien and fins.jetons_gardien.get(tid, 0) > 0:
                fins.jetons_gardien[tid] -= 1
                state.protection[tid] = (seat, True)
                _j_op(state, "P3_CARTE", tid, "rangement_arbitre", "JETON_PRIS", detail=f"seat={seat};tile={tid}")
            elif not par_gardien and fins.jetons_reserve[seat] > 0:
                fins.jetons_reserve[seat] -= 1
                state.protection[tid] = (seat, True)
                _j_op(state, "P3_CARTE", tid, "rangement_arbitre", "JETON_PRIS", detail=f"seat={seat};tile={tid}")
            else:
                del state.protection[tid]
                state.hands[seat] += 1
                revenus += 1
    return revenus


def _candidat_menage(state: GameState) -> None:
    """Clôture 4.4 : retour en main des pions debout et du surplus (les couchés restent couchés)."""
    n_def_ret = 0
    n_surplus_ret = 0
    duel_ret = False
    tamb_ret = False
    for s in range(state.config.n_players):
        if state.surplus_debout[s] > 0:
            n_surplus_ret += state.surplus_debout[s]
            state.hands[s] += state.surplus_debout[s]
            state.surplus_debout[s] = 0
        for p in state.rayons[s].parcelles:
            for owner in p.defenseurs:
                state.hands[owner] += 1
                n_def_ret += 1
            p.defenseurs.clear()
            if p.duel:
                p.duel = False
                state.duel_en_reserve = True
                duel_ret = True
    for ts in state.tiles.values():
        for owner in ts.occupants:
            state.hands[owner] += 1
            n_def_ret += 1
        ts.occupants.clear()
        if ts.tambour:
            ts.tambour = False
            state.tambour_en_reserve = True
            tamb_ret = True
    if state.config.protection_gardien:
        # Les marqueurs des protégés sortis en forêt retournent à la réserve ; ceux qui ont passé le Ménage sur un
        # emplacement de protection reçoivent le leur. Un Gardien retourné « À construire » rend son Défenseur.
        state.proteges_foret.clear()
        state.proteges_sieges.clear()  # variante : un marqueur posé qui n'a pas paré reste à son joueur
        if state.config.jeton_special:
            n_def_ret += _menage_jetons_speciaux(state)
        for tid in ([] if state.config.jeton_special else sorted(state.protection, key=lambda t: int(t[1:]))):
            p_seat, p_marque = state.protection[tid]
            if state.config.marqueur_jusqu_a_parade:
                # Variante : le Défenseur rentre en main avec un marqueur (deux au plus par joueur)
                del state.protection[tid]
                state.hands[p_seat] += 1
                n_def_ret += 1
                if state.tiles[tid].status != STATUS_A_CONSTRUIRE:
                    state.marqueurs[p_seat] = min(2, state.marqueurs[p_seat] + 1)
                    _j_op(
                        state,
                        "P3_CARTE",
                        tid,
                        "rangement_arbitre",
                        "MARQUEUR_PROTEGE",
                        detail=f"seat={p_seat};tile={tid}",
                    )
                continue
            if state.tiles[tid].status == STATUS_A_CONSTRUIRE:
                del state.protection[tid]
                state.hands[p_seat] += 1
                n_def_ret += 1
            elif not p_marque:
                state.protection[tid] = (p_seat, True)
                _j_op(
                    state,
                    "P3_CARTE",
                    tid,
                    "rangement_arbitre",
                    "MARQUEUR_PROTEGE",
                    detail=f"seat={p_seat};tile={tid}",
                )
    essai = essai_de(state)
    if essai is not None:
        tamb_ret = tamb_ret or essai.tambour_parcelle is not None
        rendre_tambour(state)
        essai.fin_de_tour()
    if n_def_ret > 0 or n_surplus_ret > 0 or duel_ret or tamb_ret:
        _j_op(
            state,
            "P1_COEUR",
            "MENAGE",
            "rangement_arbitre",
            "MENAGE_RETOUR_DEFENSEURS",
            detail=(
                f"defenseurs={n_def_ret};surplus={n_surplus_ret};"
                f"duel={1 if duel_ret else 0};tambour={1 if tamb_ret else 0}"
            ),
        )
    if state.patron_ray is not None:
        old_patron = state.patron_ray
        state.patron_ray = None
        state.bag.append(PATRON_PIECE)
        _j_op(
            state,
            "P1_COEUR",
            "MENAGE",
            "rangement_arbitre",
            "MENAGE_RETOUR_PATRON",
            detail=f"secteur={old_patron}",
        )
    if state.candidat_anaconda_machine is not None:
        state.candidat_anaconda_machine = None
        _j_op(state, "P3_CARTE", "#09", "rangement_arbitre", "ANACONDA_RETOUR_MENAGE")
    state.candidat_machine_flags.clear()
    state.candidat_parcel_bonus.clear()
    # Retourne sur sa face sombre la case Tactique claire la plus à droite
    for i in range(TRACK_LEN - 1, -1, -1):
        if not state.col_sombre[i]:
            state.col_sombre[i] = True
            _j_op(
                state,
                "P1_COEUR",
                "MENAGE",
                "rangement_arbitre",
                "MENAGE_ASSOMBRISSEMENT_HORLOGE",
                col=i + 1,
                detail=f"col={i + 1}",
            )
            break
    _j_summary(state, "FIN_TOUR")
    _j_turn(state)
    state.tour += 1
    state.etape = "1_ECOUTE"
    state.wave = 0
    state.paravents_ouverts = False


# --- Machine à états TurnCursor du châssis candidat ---


def candidat_init_turn_cursor(state: GameState, stage: str = "TURN_START") -> None:
    state.turn_cursor = TurnCursor(stage=stage)


def candidat_advance_until_decision(
    state: GameState,
    scenario: GameScenario | None = None,
    *,
    invariant_hook: Callable[[str, GameState], None] | None = None,
    stop_at_stage: str | None = None,
    stop_after_turn: bool = False,
    assaut_hook: Callable[[GameState, int, int, str], DecisionRequest | None]
    | None = None,
) -> DecisionRequest | None:
    cfg = state.config
    if state.result is not None:
        state.turn_cursor = None
        return None
    if state.turn_cursor is None:
        state.turn_cursor = TurnCursor(stage="TURN_START")

    start_tour = state.tour
    while state.result is None:
        cur = state.turn_cursor
        assert cur is not None
        if cur.pending_decision is not None:
            return cur.pending_decision
        st = cur.stage
        if stop_at_stage is not None and st == stop_at_stage:
            return None

        if st == "TURN_START":
            if stop_after_turn and state.tour > start_tour:
                return None
            if scenario is None:
                return None
            candidat_run_ecoute(state, scenario, invariant_hook=invariant_hook)
            # Effets d'Écoute (01 -> 30)
            cur.stage = "CAND_STEP1_EFFECTS"
            cur.cand_effect_queue = get_registered_effects(ETIQ_ECOUTE)
            cur.cand_effect_idx = 0
            cur.cand_effect_sub = ()
            continue

        if st == "CAND_STEP1_EFFECTS":
            if cur.cand_effect_idx >= len(cur.cand_effect_queue):
                cur.stage = "CAND_STEP2_INIT"
                continue
            issued = _run_effect_step(state, cur, ETIQ_ECOUTE)
            if issued is not None:
                return issued
            continue

        if st == "CAND_STEP2_INIT":
            state.etape = "2_POSE"
            state.wave = 1
            cur.stage = "CAND_STEP2_V1"
            cur.w1_seats = tuple(
                s for s in cfg.universal_seats if state.wave1_available[s]
            )
            cur.w1_idx = 0
            cur.w1_subs = ()
            cur.w1_has_choice = False
            continue

        if st == "CAND_STEP2_V1":
            if cur.w1_idx < len(cur.w1_seats):
                s = cur.w1_seats[cur.w1_idx]
                legal = candidat_list_legal_wave_actions(state, s, wave=1)
                if len(legal) <= 1:
                    cur.w1_subs = _dict_put(
                        cur.w1_subs, s, legal[0] if legal else ("PASSER",)
                    )
                    cur.w1_idx += 1
                    continue
                cur.w1_has_choice = True
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=s,
                        kind="WAVE1",
                        etape="2_POSE",
                        context="CAND_VAGUE1",
                        moment="VAGUE1",
                        options=legal,
                        wave=1,
                    ),
                )
            _apply_wave_submissions_candidat(state, dict(cur.w1_subs), wave=1)
            if cur.w1_has_choice and not state._fast_sim and cfg.track_metrics:
                state.add_bga_simul_pause(1, 1)
            cur.stage = "CAND_STEP2_V2_INIT"
            continue

        if st == "CAND_STEP2_V2_INIT":
            state.wave = 2
            cur.stage = "CAND_STEP2_V2"
            cur.w2_active_seats = tuple(
                s for s in cfg.universal_seats if state.wave2_available[s]
            )
            cur.w2_idx = 0
            cur.w2_subs = ()
            cur.w2_locked = ()
            cur.w2_legal = ()
            cur.w2_awaiting_lock = False
            cur.w2_has_choice = False
            cur.ois_confirm_pending = False
            continue

        if st == "CAND_STEP2_V2":
            if cur.w2_awaiting_lock:
                s = cur.w2_active_seats[cur.w2_idx]
                chosen = dict(cur.w2_subs)[s]
                legal = dict(cur.w2_legal)[s]
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=s,
                        kind="WAVE2_LOCK",
                        etape="2_POSE",
                        context="CAND_VAGUE2_LOCK",
                        moment="VAGUE2_LOCK",
                        options=legal,
                        wave=2,
                        own_wave2_chosen=chosen,
                    ),
                )
            if cur.w2_idx < len(cur.w2_active_seats):
                s = cur.w2_active_seats[cur.w2_idx]
                legal = candidat_list_legal_wave_actions(state, s, wave=2)
                cur.w2_legal = _dict_put(cur.w2_legal, s, legal)
                if len(legal) <= 1:
                    cur.w2_subs = _dict_put(
                        cur.w2_subs, s, legal[0] if legal else ("PASSER",)
                    )
                    cur.w2_locked = _dict_put(cur.w2_locked, s, True)
                    cur.w2_idx += 1
                    continue
                cur.w2_has_choice = True
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=s,
                        kind="WAVE2",
                        etape="2_POSE",
                        context="CAND_VAGUE2",
                        moment="VAGUE2",
                        options=legal,
                        wave=2,
                    ),
                )
            # Pré-choix du dé des Oiseaux dès la 2e vague (auto-résolu sur double, sans fuite V2)
            o_seat = cfg.seat_of(PEUPLE_OISEAUX)
            if (
                o_seat is not None
                and state.seat_draws[o_seat].drawn_piece is not None
                and len(state.seat_draws[o_seat].dice) == 2
                and state.seat_draws[o_seat].kept_die == 0
            ):
                sd_o = state.seat_draws[o_seat]
                assert sd_o.drawn_piece is not None
                if sd_o.dice[0] == sd_o.dice[1]:
                    sd_o.chosen_die_idx = 0
                    sd_o.kept_die = sd_o.dice[0]
                    sd_o.discarded_die = sd_o.dice[1]
                    cur.stage = "CAND_STEP2_CONFIRM_INIT"
                    continue
                cur.stage = "CAND_STEP2_OIS_PRE"
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=o_seat,
                        kind="OISEAUX_DIE",
                        etape="2_POSE",
                        context="CAND_OISEAUX_DIE_V2",
                        moment="OISEAUX_DIE",
                        options=(0, 1),
                        wave=2,
                        tentative_wave2=(),
                        wave2_locked_seats=(),
                        piece=sd_o.drawn_piece,
                        dice=sd_o.dice,
                    ),
                )
            cur.stage = "CAND_STEP2_CONFIRM_INIT"
            continue

        if st == "CAND_STEP2_OIS_PRE":
            cur.stage = "CAND_STEP2_CONFIRM_INIT"
            continue

        if st == "CAND_STEP2_CONFIRM_INIT":
            locked_map = dict(cur.w2_locked)
            refl = tuple(
                s for s in cur.w2_active_seats if not locked_map.get(s, True)
            )
            cur.refl_seats = refl
            cur.refl_idx = 0
            cur.w2_final_subs = cur.w2_subs
            cur.stage = "CAND_STEP2_CONFIRM" if refl else "CAND_STEP2_FINISH"
            continue

        if st == "CAND_STEP2_CONFIRM":
            if cur.refl_idx < len(cur.refl_seats):
                s = cur.refl_seats[cur.refl_idx]
                legal = dict(cur.w2_legal)[s]
                locked_seats = tuple(
                    k for k, lk in cur.w2_locked if lk
                )
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=s,
                        kind="WAVE2_CONFIRM",
                        etape="2_POSE",
                        context="CAND_VAGUE2_CONFIRM",
                        moment="VAGUE2_CONFIRM",
                        options=legal,
                        wave=2,
                        tentative_wave2=cur.w2_subs,
                        wave2_locked_seats=locked_seats,
                    ),
                )
            # Ajustement éventuel du dé des Oiseaux s'il y a au moins 1 pion En réflexion à la table
            o_seat = cfg.seat_of(PEUPLE_OISEAUX)
            if (
                o_seat is not None
                and cur.refl_seats
                and state.seat_draws[o_seat].drawn_piece is not None
                and len(state.seat_draws[o_seat].dice) == 2
                and state.seat_draws[o_seat].dice[0] != state.seat_draws[o_seat].dice[1]
                and not cur.ois_confirm_pending
            ):
                sd_o = state.seat_draws[o_seat]
                assert sd_o.drawn_piece is not None
                cur.ois_confirm_pending = True
                w2_subs_d = dict(cur.w2_subs)
                w2_fin_d = dict(cur.w2_final_subs)
                locked_seats = tuple(
                    k for k, lk in cur.w2_locked if lk
                )
                ois_view = tuple(
                    (s, w2_fin_d[o_seat] if s == o_seat else w2_subs_d[s])
                    for s in cfg.universal_seats
                    if s in w2_subs_d
                )
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=o_seat,
                        kind="OISEAUX_DIE",
                        etape="2_POSE",
                        context="CAND_OISEAUX_DIE_CONFIRM",
                        moment="OISEAUX_DIE_CONFIRM",
                        options=(0, 1),
                        wave=2,
                        tentative_wave2=ois_view,
                        wave2_locked_seats=locked_seats,
                        piece=sd_o.drawn_piece,
                        dice=sd_o.dice,
                    ),
                )
            cur.stage = "CAND_STEP2_FINISH"
            continue

        if st == "CAND_STEP2_FINISH":
            _apply_wave_submissions_candidat(state, dict(cur.w2_final_subs), wave=2)
            o_seat = cfg.seat_of(PEUPLE_OISEAUX)
            if o_seat is not None and len(state.seat_draws[o_seat].dice) == 2:
                sd_o = state.seat_draws[o_seat]
                bp_o = sd_o.drawn_piece
                if bp_o is not None and bp_o.kind == PIECE_KIND_MACHINE:
                    assert bp_o.peuple is not None and bp_o.subtype is not None
                    ms_o = cfg.seat_of(bp_o.peuple)
                    assert ms_o is not None
                    jid_o = candidat_jeton_id(state, ms_o, bp_o.subtype)
                    die_kept = sd_o.kept_die or sd_o.dice[0]
                    _j_op(
                        state,
                        "P2_PARAVENT",
                        PEUPLE_OISEAUX,
                        "rituel_joueur",
                        "OISEAUX_DE_RETENU",
                        col=0,
                        detail=f"seat={o_seat};jeton={jid_o};die_kept={die_kept}",
                    )
            _assert_inv(state, invariant_hook, "2")
            cur.stage = "CAND_STEP3_OUVERTURE"
            continue

        if st == "CAND_STEP3_OUVERTURE":
            _candidat_ouverture(state)
            skim_q = tuple(
                tid
                for tid in sorted(cfg.active_tiles, key=lambda t: int(t[1:]))
                if state.tiles[tid].status == STATUS_ACTIF
                and len(state.tiles[tid].occupants) > 2
                and not (
                    candidat_ralliement_sans_plafond(tid)
                    and not cfg.is_tile_power_disabled(tid, etiquette=ETIQ_OUVERTURE)
                )
            )
            cur.cand_effect_queue = skim_q
            cur.cand_effect_idx = 0
            cur.cand_effect_sub = ()
            cur.stage = "CAND_STEP3_OUVERTURE_SURPLUS"
            continue

        if st == "CAND_STEP3_OUVERTURE_SURPLUS":
            if cur.cand_effect_idx >= len(cur.cand_effect_queue):
                cur.stage = "CAND_STEP3_OUVERTURE_EFFECTS"
                cur.cand_effect_queue = get_registered_effects(ETIQ_OUVERTURE)
                cur.cand_effect_idx = 0
                cur.cand_effect_sub = ()
                continue
            tid_s = cur.cand_effect_queue[cur.cand_effect_idx]
            req_s = skim_tile_or_request(state, tid_s)
            if req_s is None:
                cur.cand_effect_idx += 1
                continue
            return _issue_cand_req(state, cur, req_s)

        if st == "CAND_STEP3_OUVERTURE_EFFECTS":
            if cur.cand_effect_idx >= len(cur.cand_effect_queue):
                req_ep = _demande_epargne(state)
                if req_ep is not None:
                    return _issue_cand_req(state, cur, req_ep)
                cur.stage = "CAND_STEP3_ASSAUT"
                cur.assaut_col = 1
                cur.assaut_sub = "T1"
                cur.assaut_remaining = ()
                cur.assaut_machine_idx = 0
                cur.assaut_pending_handled = False
                cur.assaut_pending_choice = None
                continue
            issued = _run_effect_step(state, cur, ETIQ_OUVERTURE)
            if issued is not None:
                return issued
            continue

        if st == "CAND_STEP3_ASSAUT":
            if cur.assaut_col > TRACK_LEN:
                for mflags in state.candidat_machine_flags.values():
                    mflags.discard("PAS_INVERSES")
                _assert_inv(state, invariant_hook, "3.assaut")
                cur.stage = "CAND_STEP4_CHECK_STOP"
                continue
            col = cur.assaut_col
            if cur.assaut_sub == "T1":
                req_r = _step3_reve_col(
                    state, col, cur=cur, invariant_hook=invariant_hook
                )
                if req_r is not None:
                    return req_r
                cur.assaut_sub = "T2_INIT"
                continue
            if cur.assaut_sub == "T1_ANNEAU":
                reve_tid, elig_tup, k_ann = cur.cand_effect_sub
                e_seat = cfg.seat_of(PEUPLE_ENTITES)
                assert e_seat is not None
                opts_ann = tuple(
                    ("ANNEAUX_OUBLI", *comb)
                    for comb in combinations(elig_tup, int(k_ann))
                )
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=e_seat,
                        kind="CONCERTATION_OPTION",
                        etape="3_OUVERTURE_ASSAUT",
                        context="ENTITES_ANNEAU_PENURIE",
                        tile_id=str(reve_tid),
                        col=col,
                        moment="ENTITES_ANNEAU_PENURIE",
                        options=opts_ann,
                    ),
                )
            if cur.assaut_sub == "T2_INIT":
                cur.assaut_remaining = _collect_machines_on_col(state, col)
                cur.assaut_machine_idx = 0
                cur.assaut_pending_handled = False
                cur.assaut_pending_choice = None
                cur.assaut_sub = "T2_MACHINE"
                continue
            if cur.assaut_sub == "T2_MACHINE":
                if cur.assaut_machine_idx >= len(cur.assaut_remaining):
                    essai_c = essai_de(state)
                    if essai_c is not None:
                        if essai_c.lucide and cur.assaut_remaining and essai_c.parades_case == len(cur.assaut_remaining):
                            _bonus_presage(state, "#29", 2, "SOMMEIL", col=col)
                        essai_c.lucide = False
                        essai_c.parades_case = 0
                    cur.assaut_col = col + 1
                    cur.assaut_sub = "T1"
                    cur.assaut_remaining = ()
                    cur.assaut_machine_idx = 0
                    cur.assaut_pending_handled = False
                    cur.assaut_pending_choice = None
                    continue
                ms, mt = cur.assaut_remaining[cur.assaut_machine_idx]
                if assaut_hook is not None and not cur.assaut_pending_handled:
                    hook_req = assaut_hook(state, col, ms, mt)
                    if hook_req is not None:
                        if not (0 <= hook_req.seat < cfg.n_players) or not hook_req.options:
                            raise ValueError(
                                f"Demande d'Assaut invalide : {hook_req!r}"
                            )
                        stamped = _issue_cand_req(
                            state,
                            cur,
                            dataclass_replace(
                                hook_req,
                                kind="ASSAUT_CHOICE",
                                col=col,
                            ),
                        )
                        if len(stamped.options) >= 2:
                            state.record_assaut_pause(
                                stamped.request_id,
                                stamped.seat,
                                stamped.context,
                                len(stamped.options),
                            )
                        return stamped
                req = _step3_process_machine_until_pause(
                    state, cur, col, ms, mt, invariant_hook=invariant_hook
                )
                if req is not None:
                    return req
                cur.assaut_machine_idx += 1
                cur.assaut_pending_handled = False
                cur.assaut_pending_choice = None
                continue
            raise RuntimeError(f"Sous-étape 3 Assaut candidat inconnue : {cur.assaut_sub!r}")

        if st == "CAND_STEP4_CHECK_STOP":
            if not state._fast_sim and not state.candidat_suppress_central_stop:
                snap_pres = {
                    cid: {
                        "compteur": int(cnt),
                        "jumelle_enracinee": bool(
                            cid in state.tiles
                            and state.tiles[cid].status == STATUS_EN_REPOUSSE
                        ),
                    }
                    for cid, cnt in state.candidat_elig_presages_counters.items()
                }
                if len(state.candidat_assaut_presages_history) < state.tour:
                    state.candidat_assaut_presages_history.append(snap_pres)
            if cfg.mini_plateau:
                _mini_plateau_fin_assaut(state)
            stopped, outcome, _motif = _central_check_stop(state)
            if all(state.col_sombre):
                raw_t7_hit = (
                    False
                    if (
                        state.candidat_suppress_central_stop
                        or (state.central_track is None and not cfg.mini_plateau)
                    )
                    else check_central_stop(state)[0]
                )
                state.candidat_presage_atteint_tour7 = bool(raw_t7_hit)
                _j_turn(state)
                cur.cand_stop_outcome = OUTCOME_DECOMPTE_FINAL
                cur.stage = "CAND_STEP4_DERNIERE_ACCALMIE_INIT"
                continue
            if stopped:
                state.candidat_presage_atteint_tour7 = False
                _j_turn(state)
                if (
                    cfg.continue_after_triomphe
                    and not state.candidat_suppress_central_stop
                ):
                    proj = state.clone()
                    proj.candidat_suppress_central_stop = True
                    proj.turn_cursor = TurnCursor(
                        stage="CAND_STEP4_ACCALMIE_INIT",
                        next_request_id=cur.next_request_id,
                    )
                    state.candidat_pending_projection = proj
                cur.cand_stop_outcome = outcome
                cur.stage = "CAND_STEP4_DERNIERE_ACCALMIE_INIT"
                continue
            cur.stage = "CAND_STEP4_ACCALMIE_INIT"
            continue

        if st == "CAND_STEP4_ACCALMIE_INIT":
            state.etape = "4_CLOTURE"
            cur.cand_acc_seats = cfg.universal_seats
            cur.cand_acc_idx = 0
            cur.cand_acc_subs = ()
            cur.stage = "CAND_STEP4_ACCALMIE"
            continue

        if st == "CAND_STEP4_ACCALMIE":
            if cur.cand_acc_idx < len(cur.cand_acc_seats):
                s = cur.cand_acc_seats[cur.cand_acc_idx]
                legal = candidat_list_accalmie_actions(state, s)
                if len(legal) <= 1:
                    cur.cand_acc_subs = _dict_put(
                        cur.cand_acc_subs, s, legal[0] if legal else ("PASSER",)
                    )
                    cur.cand_acc_idx += 1
                    continue
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=s,
                        kind="CONCERTATION_ACCALMIE",
                        etape="4_CLOTURE",
                        context="CAND_ACCALMIE",
                        moment="ACCALMIE",
                        options=legal,
                    ),
                )
            for s in cfg.universal_seats:
                act = dict(cur.cand_acc_subs).get(s)
                if act is not None and act[0] != "PASSER":
                    _apply_accalmie_action_candidat(state, s, act, motif="accalmie")
            cur.stage = "CAND_STEP4_CONSTRUCTIONS_INIT"
            continue

        if st == "CAND_STEP4_CONSTRUCTIONS_INIT":
            cur.cand_build_queue = _build_ready_tiles(state)
            cur.cand_build_idx = 0
            cur.stage = "CAND_STEP4_CONSTRUCTIONS"
            continue

        if st == "CAND_STEP4_CONSTRUCTIONS":
            if cur.cand_build_idx >= len(cur.cand_build_queue):
                cur.stage = "CAND_STEP4_EFFETS_CLOTURE_INIT"
                continue
            tid = cur.cand_build_queue[cur.cand_build_idx]
            ts = state.tiles[tid]
            td = CATALOG_30_TILES[tid]
            if ts.status != STATUS_A_CONSTRUIRE or (
                len(ts.occupants) + (1 if ts.tambour else 0)
            ) < 2:
                cur.cand_build_idx += 1
                continue
            if td.famille == FAMILLE_GARDIEN:
                b_seats = sorted(ts.occupants, key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]])
                had_tamb = ts.tambour
                ts.status = STATUS_ACTIF
                _return_builders(state, tid)
                if not state._fast_sim and cfg.track_metrics:
                    state.record_tile_built(tid)
                _record_ordinaire_build(state, tid, b_seats, had_tamb)
                cur.cand_build_idx += 1
                continue
            if td.famille == FAMILLE_REVE:
                occupied_cols = {
                    other.reve_col
                    for oid, other in state.tiles.items()
                    if CATALOG_30_TILES[oid].famille == FAMILLE_REVE
                    and other.status == STATUS_ACTIF
                }
                col_r = next(
                    (c for c in range(TRACK_LEN, 0, -1) if c not in occupied_cols),
                    None,
                )
                if col_r is not None:
                    b_seats = sorted(
                        ts.occupants, key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]]
                    )
                    had_tamb = ts.tambour
                    ts.status = STATUS_ACTIF
                    ts.reve_col = col_r
                    if not state._fast_sim and cfg.track_metrics:
                        state.record_tile_built(tid)
                    _record_ordinaire_build(state, tid, b_seats, had_tamb)
                _return_builders(state, tid)
                cur.cand_build_idx += 1
                continue
            # FAMILLE_NID (règle 4c) : jusqu'à 2 Nids cumulés sur une parcelle boisée du lien
            prot, vois = cfg.tile_lien_seats(tid)
            opts: list[Action] = []
            for r_s in (prot, vois):
                for p in state.rayons[r_s].parcelles:
                    if p.est_boisee:
                        opts.append(("PARCELLE", r_s, p.rang))
            if not opts:
                _return_builders(state, tid)
                cur.cand_build_idx += 1
                continue
            if len(opts) == 1:
                _, nr, np = opts[0]
                b_seats = sorted(ts.occupants, key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]])
                had_tamb = ts.tambour
                ts.status = STATUS_ACTIF
                ts.nid_pos = (nr, np)
                p_dst = state.rayons[nr].parcel(np)
                if tid not in p_dst.nids:
                    p_dst.nids.append(tid)
                    p_dst.nids.sort(key=lambda t: int(t[1:]))
                _return_builders(state, tid)
                if not state._fast_sim and cfg.track_metrics:
                    state.record_tile_built(tid)
                _record_ordinaire_build(state, tid, b_seats, had_tamb)
                cur.cand_build_idx += 1
                continue
            return _issue_cand_req(
                state,
                cur,
                DecisionRequest(
                    request_id=0,
                    seat=prot,
                    kind="CONCERTATION_OPTION",
                    etape="4_CLOTURE",
                    context="CAND_PLACEMENT_NID",
                    tile_id=tid,
                    moment="CONSTRUCTION_NID",
                    options=tuple(opts),
                ),
            )

        if st == "CAND_STEP4_EFFETS_CLOTURE_INIT":
            cur.cand_effect_queue = get_registered_effects(ETIQ_CLOTURE)
            cur.cand_effect_idx = 0
            cur.cand_effect_sub = ()
            cur.stage = "CAND_STEP4_EFFETS_CLOTURE"
            continue

        if st == "CAND_STEP4_EFFETS_CLOTURE":
            if cur.cand_effect_idx >= len(cur.cand_effect_queue):
                cur.stage = "CAND_STEP4_MENAGE"
                continue
            issued = _run_effect_step(state, cur, ETIQ_CLOTURE)
            if issued is not None:
                return issued
            continue

        if st == "CAND_STEP4_MENAGE":
            _candidat_menage(state)
            _assert_inv(state, invariant_hook, "4.menage")
            state.turn_cursor = TurnCursor(
                stage="TURN_START", next_request_id=cur.next_request_id
            )
            if stop_after_turn:
                return None
            continue

        if st == "CAND_STEP4_DERNIERE_ACCALMIE_INIT":
            state.etape = "4_DERNIERE_ACCALMIE"
            cur.cand_last_acc_seats = cfg.universal_seats
            cur.cand_last_acc_idx = 0
            cur.cand_acc_subs = ()
            cur.stage = "CAND_STEP4_DERNIERE_ACCALMIE"
            continue

        if st == "CAND_STEP4_DERNIERE_ACCALMIE":
            if cur.cand_last_acc_idx < len(cur.cand_last_acc_seats):
                s = cur.cand_last_acc_seats[cur.cand_last_acc_idx]
                legal = candidat_list_last_accalmie_enraciner(state, s)
                if len(legal) <= 1:
                    cur.cand_acc_subs = _dict_put(
                        cur.cand_acc_subs, s, ("PASSER",)
                    )
                    cur.cand_last_acc_idx += 1
                    continue
                return _issue_cand_req(
                    state,
                    cur,
                    DecisionRequest(
                        request_id=0,
                        seat=s,
                        kind="CONCERTATION_ACCALMIE",
                        etape="4_DERNIERE_ACCALMIE",
                        context="CAND_DERNIERE_ACCALMIE",
                        moment="DERNIERE_ACCALMIE",
                        options=legal,
                    ),
                )
            for s in cfg.universal_seats:
                act = dict(cur.cand_acc_subs).get(s)
                if act is not None and act[0] != "PASSER":
                    _apply_accalmie_action_candidat(state, s, act, motif="dernier")
            state.candidat_decompte_bonus = 0
            cur.cand_effect_queue = get_registered_effects(ETIQ_DECOMPTE)
            cur.cand_effect_idx = 0
            cur.cand_effect_sub = ()
            cur.stage = "CAND_STEP4_DECOMPTE_EFFECTS"
            continue

        if st == "CAND_STEP4_DECOMPTE_EFFECTS":
            if cur.cand_effect_idx >= len(cur.cand_effect_queue):
                _compute_and_apply_final_decompte(
                    state, cur, invariant_hook=invariant_hook
                )
                return None
            issued = _run_effect_step(state, cur, ETIQ_DECOMPTE)
            if issued is not None:
                return issued
            continue

        raise RuntimeError(f"Étape TurnCursor candidat inconnue : {st!r}")

    state.turn_cursor = None
    return None


def candidat_apply_decision(
    state: GameState,
    choice: Any,
    *,
    actor_seat: int | None = None,
    request_id: int | None = None,
) -> None:
    cur = state.turn_cursor
    if cur is None or cur.pending_decision is None:
        raise RuntimeError("Aucune demande de décision active sur state.turn_cursor.")
    req = cur.pending_decision
    if actor_seat is not None and actor_seat != req.seat:
        raise ValueError(
            f"Siège décideur invalide : reçu {actor_seat}, attendu {req.seat}"
        )
    if request_id is not None and request_id != req.request_id:
        raise ValueError(
            f"Identifiant de requête invalide : reçu {request_id}, attendu {req.request_id}"
        )
    kind = req.kind
    _j_dec(
        state,
        req,
        choice,
        fenetre_simultanee=kind in ("WAVE1", "WAVE2", "WAVE2_LOCK", "WAVE2_CONFIRM", "OISEAUX_DIE")
        or req.context in ("CAND_ACCALMIE", "CAND_DERNIERE_ACCALMIE"),
    )

    if kind == "WAVE1":
        if choice not in req.options:
            raise ValueError(f"Action V1 illégale : {choice!r}")
        cur.w1_subs = _dict_put(cur.w1_subs, req.seat, choice)
        cur.w1_idx += 1
        cur.pending_decision = None
        return
    if kind == "WAVE2":
        if choice not in req.options:
            raise ValueError(f"Action V2 illégale : {choice!r}")
        cur.w2_subs = _dict_put(cur.w2_subs, req.seat, choice)
        if state.config.wave2_confirm_pass and len(req.options) > 1:
            cur.w2_awaiting_lock = True
        else:
            cur.w2_locked = _dict_put(cur.w2_locked, req.seat, True)
            cur.w2_idx += 1
        cur.pending_decision = None
        return
    if kind == "WAVE2_LOCK":
        if not isinstance(choice, bool):
            raise ValueError(f"Verrouillage V2 invalide : {choice!r}")
        cur.w2_locked = _dict_put(cur.w2_locked, req.seat, bool(choice))
        cur.w2_awaiting_lock = False
        cur.w2_idx += 1
        cur.pending_decision = None
        return
    if kind == "WAVE2_CONFIRM":
        if choice not in req.options:
            raise ValueError(f"Confirmation V2 illégale : {choice!r}")
        cur.w2_final_subs = _dict_put(cur.w2_final_subs, req.seat, choice)
        cur.refl_idx += 1
        cur.pending_decision = None
        return
    if kind == "OISEAUX_DIE":
        if choice not in (0, 1):
            raise ValueError(f"Index de dé Oiseaux invalide : {choice!r}")
        sd_o = state.seat_draws[req.seat]
        idx = int(choice)
        sd_o.chosen_die_idx = idx
        sd_o.kept_die = sd_o.dice[idx]
        sd_o.discarded_die = sd_o.dice[1 - idx]
        cur.pending_decision = None
        return
    if kind == "ASSAUT_CHOICE":
        if choice not in req.options:
            raise ValueError(f"Choix d'Assaut illégal : {choice!r}")
        cur.assaut_pending_handled = True
        cur.assaut_pending_choice = choice
        cur.pending_decision = None
        return
    if kind == "CONCERTATION_ACCALMIE":
        if choice not in req.options:
            raise ValueError(f"Action d'Accalmie illégale : {choice!r}")
        if cur.stage == "CAND_STEP4_ACCALMIE":
            cur.cand_acc_subs = _dict_put(cur.cand_acc_subs, req.seat, choice)
            cur.cand_acc_idx += 1
        elif cur.stage == "CAND_STEP4_DERNIERE_ACCALMIE":
            cur.cand_acc_subs = _dict_put(cur.cand_acc_subs, req.seat, choice)
            cur.cand_last_acc_idx += 1
        else:
            raise RuntimeError(f"Étape Accalmie inattendue : {cur.stage!r}")
        cur.pending_decision = None
        return
    if kind == "CONCERTATION_OPTION":
        if choice not in req.options:
            raise ValueError(f"Option illégale : {choice!r}")
        if req.context == "CAND_PLACEMENT_NID":
            _, nr, np = choice
            tid = req.tile_id
            ts = state.tiles[tid]
            b_seats = sorted(
                ts.occupants, key=lambda s: UNIVERSAL_RANK[state.config.peuples[s]]
            )
            had_tamb = ts.tambour
            ts.status = STATUS_ACTIF
            ts.nid_pos = (int(nr), int(np))
            p_dst = state.rayons[int(nr)].parcel(int(np))
            if tid not in p_dst.nids:
                p_dst.nids.append(tid)
                p_dst.nids.sort(key=lambda t: int(t[1:]))
            _return_builders(state, tid)
            if not state._fast_sim and state.config.track_metrics:
                state.record_tile_built(tid)
            _record_ordinaire_build(state, tid, b_seats, had_tamb)
            cur.cand_build_idx += 1
        elif req.context == "SURPLUS_OUVERTURE":
            _apply_skim_pair(state, req.tile_id, str(choice[1]), str(choice[2]))
            if cur.stage == "CAND_STEP3_OUVERTURE_SURPLUS":
                cur.cand_effect_idx += 1
            elif cur.stage == "CAND_STEP3_OUVERTURE_EFFECTS":
                cur.cand_effect_sub = ()
                cur.cand_effect_idx += 1
        elif req.context == "ENTITES_ANNEAU_PENURIE":
            for ms, mt in choice[1:]:
                mach = state.rayons[int(ms)].machine(str(mt))
                mach.anneaux += 1
                state.reserve_anneaux -= 1
                jid = candidat_jeton_id(state, int(ms), str(mt))
                _j_op(
                    state,
                    "P2_PARAVENT",
                    PEUPLE_ENTITES,
                    "rangement_arbitre",
                    "POSE_ANNEAU_OUBLI",
                    col=req.col,
                    detail=f"jeton={jid};secteur={int(ms)};parcelle={mach.pos}",
                )
            _finish_reve_glide_and_return(state, req.tile_id, req.col)
            cur.cand_effect_sub = ()
            cur.assaut_sub = "T2_INIT"
        elif req.context in _EFFECT_APPLY_REGISTRY:
            prev_idx = cur.cand_effect_idx
            _EFFECT_APPLY_REGISTRY[req.context](state, req, choice)
            if cur.cand_effect_idx == prev_idx and not cur.cand_effect_sub:
                cur.cand_effect_idx += 1
        cur.pending_decision = None
        return
    raise ValueError(f"Type de décision candidat inconnu : {kind!r}")


def candidat_audit_invariants(state: GameState) -> list[str]:
    """Alias pratique vers `audit_invariants` pour le châssis candidat."""
    return audit_invariants(state)
