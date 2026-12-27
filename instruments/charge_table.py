"""Instrument 4 (Phase 1 — P1.2) : capteur cognitif B1–B4 & B6 en lecture seule et 30 CLAUSE_KEYS.

N'altère aucune ligne de engine/, contracts/ ou bots/ : se branche uniquement sur
`invariant_hook` de `play_game` et lit `state.metrics` / `state.clause_counters`.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from engine.assises import DIFFICULTIES, UNIVERSAL_ORDER
from engine.catalog import (
    CATALOG_30_TILES,
    FAMILLE_REVE,
)
from engine.core import play_game
from engine.regles import effective_tile_mode
from engine.rng import GameScenario
from engine.state import (
    CLAUSE_KEYS,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    GameState,
)
from instruments.common import (
    AgentFactory,
    derived_seed,
    make_game_config,
    official_result_of,
    resolve_agent_factory,
    select_starts,
)

# Audit statique exhaustif des 30 CLAUSE_KEYS dans engine/core.py (socle gelé 6faf3d1)
CLAUSE_STATIC_AUDIT: dict[str, dict[str, str]] = {
    "repli_abatteuse": {"statut": "ACTIF", "site": "engine/core.py:742", "note": "Repli d'une Abatteuse lors de la pose"},
    "repli_main_rayon_rase": {"statut": "ACTIF", "site": "engine/core.py:733", "note": "Repli en main sur rayon rasé"},
    "tambour_evince_simultane": {"statut": "ACTIF", "site": "engine/core.py:708", "note": "Tambour évincé en pose simultanée"},
    "abstention_forcee_vague1": {"statut": "ACTIF", "site": "engine/core.py:613,636", "note": "PASSER forcé en Vague 1"},
    "jeton_rayon_rase_remis_sac": {"statut": "ACTIF", "site": "engine/core.py:364,464,929,1661,1711,1793", "note": "Jeton Machine remis au sac (rayon rasé)"},
    "toucan_etouffement": {"statut": "HERITE_OBSOLETE", "site": "engine/core.py:965", "note": "Éteint par défaut sous toucan_frein=True"},
    "matamata_demontee_derniere_parcelle": {"statut": "ACTIF", "site": "engine/core.py:338", "note": "#10 démontée quand la dernière parcelle tombe"},
    "nid_demonte_vidage": {"statut": "ACTIF", "site": "engine/core.py:328", "note": "Nid démonté au vidage de sa parcelle"},
    "nid_non_posable_faute_parcelle": {"statut": "ACTIF", "site": "engine/core.py:2912", "note": "Nid non posable faute de parcelle éligible"},
    "piste_reves_pleine_repousse_directe": {"statut": "GARDE_STRUCTURELLE", "site": "engine/core.py:2870", "note": "Branche active, inatteignable en 3J–6J (max 4 Rêves actifs / 6 cases)"},
    "glissement_repositionnement_machine": {"statut": "ACTIF", "site": "engine/core.py:350", "note": "Glissement/repositionnement lors d'un vidage"},
    "rayon_rase": {"statut": "ACTIF", "site": "engine/core.py:353", "note": "Rayon entièrement rasé"},
    "coupe_rase_coeur": {"statut": "ACTIF", "site": "engine/core.py:1998", "note": "Coupe rase sur la 5e parcelle (Cœur)"},
    "coupe_rase_patron": {"statut": "ACTIF", "site": "engine/core.py:2000", "note": "Coupe rase sur le rayon du Patron"},
    "ruche_protection_souches_percee_zero": {"statut": "HERITE_OBSOLETE", "site": "engine/core.py:2032,2045", "note": "Éteint par défaut sous permutation_16_19=True"},
    "alteration_prioritaire_sur_piege": {"statut": "ACTIF", "site": "engine/core.py:1803", "note": "Altération (anneau) prioritaire sur Piège"},
    "piege_declenche": {"statut": "ACTIF", "site": "engine/core.py:1834", "note": "Déclenchement d'un Piège à l'Assaut"},
    "machine_retiree_avec_anneau": {"statut": "ACTIF", "site": "engine/core.py:360", "note": "Machine retirée alors qu'elle portait un anneau"},
    "chamane_glissement_cascade": {"statut": "ACTIF", "site": "engine/core.py:3900", "note": "Glissement en cascade de #24 Le Chamane"},
    "bivouac_deplacement_auto": {"statut": "ACTIF", "site": "engine/core.py:3524", "note": "Déplacement automatique de #17 Le Bivouac"},
    "bivouac_bloque_autre_nid": {"statut": "ACTIF", "site": "engine/core.py:3527", "note": "Déplacement de #17 bloqué par un autre Nid"},
    "eclosion_recyclage_chaine": {"statut": "ACTIF", "site": "engine/core.py:4377", "note": "Recyclage en chaîne à l'Éclosion"},
    "patron_pioche_repioche": {"statut": "ACTIF", "site": "engine/core.py:429", "note": "Repioche immédiate après Le Patron"},
    "infiltre_retour_public": {"statut": "ACTIF", "site": "engine/core.py:444", "note": "Retour public d'un Défenseur infiltré"},
    "tisseur_visibilite_active": {"statut": "ACTIF", "site": "engine/core.py:401", "note": "Visibilité du sac activée par #30 Le Tisseur"},
    "siffleur_transfert_tambour_seul": {"statut": "ACTIF", "site": "engine/core.py:3134", "note": "#28 transfère un Défenseur en laissant le Tambour seul"},
    "cheffe_construction_forcee": {"statut": "ACTIF", "site": "engine/core.py:2950", "note": "Construction forcée par #23 La Cheffe"},
    "anaconda_capture": {"statut": "ACTIF", "site": "engine/core.py:3264", "note": "Capture d'une Machine par #09 L'Anaconda"},
    "anaconda_liberation_enracinement": {"statut": "ACTIF", "site": "engine/core.py:277", "note": "Libération d'une Machine à l'enracinement de #09"},
    "triomphe_tour_7": {"statut": "HERITE_OBSOLETE", "site": "engine/core.py:2226", "note": "Inatteignable sous clairiere=True (all(col_sombre) au Tour 7)"},
}

CONTINUOUS_MODES: frozenset[str] = frozenset(
    ("REFLEXE", "PASSIF", "CONTINU", "ETOUFFEMENT", "DECOMPTE", "ECOUTE")
)
_FRONTIER_MOD_TILES: tuple[str, ...] = ("#01", "#03", "#05", "#16", "#18")


def audit_clause_keys_static() -> dict[str, Any]:
    """Retourne l'audit statique exhaustif des 30 CLAUSE_KEYS du socle 6faf3d1."""
    missing = [k for k in CLAUSE_KEYS if k not in CLAUSE_STATIC_AUDIT]
    if missing:
        raise AssertionError(f"Clés CLAUSE_KEYS absentes de CLAUSE_STATIC_AUDIT : {missing}")
    counts = {"ACTIF": 0, "GARDE_STRUCTURELLE": 0, "HERITE_OBSOLETE": 0}
    for info in CLAUSE_STATIC_AUDIT.values():
        counts[info["statut"]] = counts.get(info["statut"], 0) + 1
    return {
        "n_keys": len(CLAUSE_KEYS),
        "counts": counts,
        "by_key": {k: dict(CLAUSE_STATIC_AUDIT[k]) for k in CLAUSE_KEYS},
    }


def _r(val: float | None, nd: int = 4) -> float | None:
    return None if val is None else round(float(val), nd)


def _mean(vals: Sequence[float]) -> float:
    return (sum(vals) / float(len(vals))) if vals else 0.0


class ChargeTableObserver:
    """Observateur lecture seule des indicateurs cognitifs B1–B4 et B6 via invariant_hook."""

    def __init__(self) -> None:
        self.b3_samples: list[dict[str, int]] = []
        self.b2_combats_total: int = 0
        self.b2_bilans_total: int = 0
        self.b4_conds_by_turn: list[int] = []
        self.b4_mods_by_turn: list[int] = []
        self.phys_4b_assaut: int = 0

        self._phys_before_4b: int = 0
        self._par_before_4b: int = 0
        self._pord_before_4b: int = 0
        self._pcr_before_4b: int = 0
        self._prev_pord: int = 0
        self._prev_pcr: int = 0
        self._b4_turn_base: int = 0
        self._b4_turn_mods: int = 0
        self._mods_by_ray: list[int] = []
        self._snap: dict[str, Any] | None = None

    def _capture_b3(self, state: GameState) -> dict[str, int]:
        cfg = state.config
        effets_cont = 0
        tuiles_en_jeu = 0
        chantiers_entames = 0
        def_tuiles = 0

        for tid in cfg.active_tiles:
            ts = state.tiles[tid]
            td = CATALOG_30_TILES[tid]
            if ts.status == STATUS_ACTIF:
                tuiles_en_jeu += 1
                def_tuiles += len(ts.occupants)
                mode = effective_tile_mode(cfg, td)
                if mode in CONTINUOUS_MODES or (
                    tid == "#07" and cfg.tapir_clairiere and not cfg.is_tile_neutralized("#07")
                ):
                    effets_cont += 1
            elif ts.status == STATUS_A_CONSTRUIRE:
                occ = len(ts.occupants) + (1 if ts.tambour else 0)
                if occ >= 1:
                    chantiers_entames += 1
                def_tuiles += len(ts.occupants)

        machines_piste = 0
        anneaux = 0
        def_foret = 0
        for ray in state.rayons:
            for mach in (ray.abatteuse, ray.bulldozer):
                if 1 <= mach.track_col <= 6:
                    machines_piste += 1
                anneaux += mach.anneaux
            for p in ray.parcelles:
                def_foret += len(p.defenseurs)

        pieges = state.total_pieges_en_foret()
        insectes = state.total_insectes_en_foret()
        patron = 1 if state.patron_ray is not None else 0
        def_poses = def_foret + def_tuiles
        total_pieces = (
            tuiles_en_jeu
            + chantiers_entames
            + machines_piste
            + pieges
            + insectes
            + anneaux
            + patron
            + def_poses
        )
        pieces_sac = sum(1 for x in state.infiltre_in_bag if x) + sum(
            1 for tid in ("#02", "#08") if tid in state.tiles and state.tiles[tid].in_bag
        )
        return {
            "effets_continus_actifs": effets_cont,
            "tuiles_en_jeu": tuiles_en_jeu,
            "chantiers_entames": chantiers_entames,
            "machines_en_piste": machines_piste,
            "pieges_en_foret": pieges,
            "insectes_en_foret": insectes,
            "anneaux_sur_machines": anneaux,
            "patron_en_piste": patron,
            "defenseurs_poses": def_poses,
            "total_pieces_actives_table": total_pieces,
            "pieces_cachees_sac": pieces_sac,
        }

    def on_hook(self, label: str, state: GameState) -> None:
        if state._fast_sim or not state.config.track_metrics:
            return
        if self._snap is not None:
            return

        if label == "2.Rev":
            self.b3_samples.append(self._capture_b3(state))
            return

        if label == "4A.4":
            m = state.metrics
            self._phys_before_4b = m.phys_ops
            self._par_before_4b = m.m_fate_parade
            self._pord_before_4b = m.m_fate_percee_ordinaire
            self._pcr_before_4b = m.m_fate_percee_coupe_rase
            self._prev_pord = m.m_fate_percee_ordinaire
            self._prev_pcr = m.m_fate_percee_coupe_rase

            reves_occ = sum(
                1
                for tid in state.config.active_tiles
                if CATALOG_30_TILES[tid].famille == FAMILLE_REVE
                and state.tiles[tid].status == STATUS_ACTIF
                and (len(state.tiles[tid].occupants) >= 1 or state.tiles[tid].tambour)
            )
            self._b4_turn_base = 3 * reves_occ
            self._b4_turn_mods = 0

            # Nombre de modificateurs continus actifs par rayon (frontière + globaux)
            ts21 = state.tiles.get("#21")
            glob_21 = (
                1
                if (
                    ts21 is not None
                    and state.is_tile_power_active("#21")
                    and (
                        len(ts21.occupants) >= 1
                        if state.config.tambour_appel
                        else (len(ts21.occupants) + (1 if ts21.tambour else 0)) >= 1
                    )
                )
                else 0
            )
            glob_27 = 1 if state.is_tile_power_active("#27") else 0
            mods: list[int] = []
            for ms in range(state.config.n_players):
                cnt = glob_21 + glob_27
                for tid in _FRONTIER_MOD_TILES:
                    if state.is_tile_active_on_ray(tid, ms):
                        cnt += 1
                mods.append(cnt)
            self._mods_by_ray = mods
            return

        if label.startswith("4B.c"):
            parts = label.split(".")
            if len(parts) == 5:
                ms = int(parts[2])
                event = parts[4]
                mod_ms = self._mods_by_ray[ms] if ms < len(self._mods_by_ray) else 0
                if event in ("alt", "piege"):
                    self._b4_turn_base += 3
                    self._b4_turn_mods += mod_ms
                elif event == "parade":
                    self._b4_turn_base += 5
                    self._b4_turn_mods += mod_ms
                elif event == "percee":
                    m = state.metrics
                    d_cr = m.m_fate_percee_coupe_rase - self._prev_pcr
                    d_ord = m.m_fate_percee_ordinaire - self._prev_pord
                    self._prev_pcr = m.m_fate_percee_coupe_rase
                    self._prev_pord = m.m_fate_percee_ordinaire
                    if d_cr > 0:
                        self._b4_turn_base += 5
                    elif d_ord > 0:
                        self._b4_turn_base += 7
                    else:
                        self._b4_turn_base += 5
                    self._b4_turn_mods += mod_ms
            return

        if label == "4B.bilan":
            m = state.metrics
            self.phys_4b_assaut += m.phys_ops - self._phys_before_4b
            combats_t = (
                (m.m_fate_parade - self._par_before_4b)
                + (m.m_fate_percee_ordinaire - self._pord_before_4b)
                + (m.m_fate_percee_coupe_rase - self._pcr_before_4b)
            )
            bilans_t = 1 if (state.tour <= 6 and state.clairiere_ouverte()) else 0
            self.b2_combats_total += combats_t
            self.b2_bilans_total += bilans_t
            self.b4_conds_by_turn.append(self._b4_turn_base)
            self.b4_mods_by_turn.append(self._b4_turn_mods)

            if state.triomphe_snapshot is not None:
                m_off = (
                    state.metrics_at_triomphe
                    if state.metrics_at_triomphe is not None
                    else state.metrics
                )
                self._snap = {
                    "clauses": dict(state.clause_counters),
                    "tile_activations": dict(m_off.tile_activations),
                    "b3_samples": list(self.b3_samples),
                    "b2_combats_total": self.b2_combats_total,
                    "b2_bilans_total": self.b2_bilans_total,
                    "b4_conds_by_turn": list(self.b4_conds_by_turn),
                    "b4_mods_by_turn": list(self.b4_mods_by_turn),
                    "phys_4b_assaut": self.phys_4b_assaut,
                    "phys_ops": int(m_off.phys_ops),
                    "phys_ops_step0": int(m_off.phys_ops_by_step[0]),
                    "off_turns": max(1, int(state.triomphe_snapshot.tour_fin)),
                }

    def finalize(self, state: GameState) -> dict[str, Any]:
        """Consolide B1, B2, B3, B4 et B6 au résultat officiel de la partie."""
        cfg = state.config
        if self._snap is not None:
            s = self._snap
            clauses = s["clauses"]
            tile_act = s["tile_activations"]
            b3_list = s["b3_samples"]
            combats_tot = int(s["b2_combats_total"])
            bilans_tot = int(s["b2_bilans_total"])
            b4_list = s["b4_conds_by_turn"]
            b4_mods = s["b4_mods_by_turn"]
            phys_4b = int(s["phys_4b_assaut"])
            phys_ops = int(s["phys_ops"])
            phys_s0 = int(s["phys_ops_step0"])
            off_turns = int(s["off_turns"])
        else:
            off = official_result_of(state)
            m = state.metrics
            clauses = dict(state.clause_counters)
            tile_act = dict(m.tile_activations)
            b3_list = self.b3_samples
            combats_tot = self.b2_combats_total
            bilans_tot = self.b2_bilans_total
            b4_list = self.b4_conds_by_turn
            b4_mods = self.b4_mods_by_turn
            phys_4b = self.phys_4b_assaut
            phys_ops = int(m.phys_ops)
            phys_s0 = int(m.phys_ops_by_step[0])
            off_turns = max(1, int(off.tour_fin))

        clauses_30 = {k: int(clauses.get(k, 0)) for k in CLAUSE_KEYS}
        clauses_tot = sum(clauses_30.values())
        clauses_dist = sum(1 for v in clauses_30.values() if v >= 1)
        ta_tot = sum(int(v) for v in tile_act.values())
        ta_dist = sum(1 for v in tile_act.values() if int(v) >= 1)

        calc_tot = combats_tot + 2 * bilans_tot
        b3_keys = (
            "effets_continus_actifs",
            "tuiles_en_jeu",
            "chantiers_entames",
            "machines_en_piste",
            "pieges_en_foret",
            "insectes_en_foret",
            "anneaux_sur_machines",
            "patron_en_piste",
            "defenseurs_poses",
            "total_pieces_actives_table",
            "pieces_cachees_sac",
        )
        b3_avg = {
            k: _mean([float(x[k]) for x in b3_list]) for k in b3_keys
        }
        b4_tot = sum(b4_list)
        b4_mods_tot = sum(b4_mods)
        n_p = float(cfg.n_players)
        inv_t = 1.0 / float(off_turns)

        return {
            "n_players": cfg.n_players,
            "difficulty": cfg.difficulty,
            "off_turns": off_turns,
            "b1": {
                "clauses_30": clauses_30,
                "clauses_total": clauses_tot,
                "clauses_distinctes": clauses_dist,
                "tile_activations_total": ta_tot,
                "tile_activations_distinctes": ta_dist,
            },
            "b2": {
                "combats_total": combats_tot,
                "bilans_anticipes_total": bilans_tot,
                "calculs_mentaux_total": calc_tot,
            },
            "b3": {
                **b3_avg,
                "n_ouvertures": len(b3_list),
            },
            "b4": {
                "conditions_assaut_total": b4_tot,
                "conditions_assaut_max_tour": max(b4_list) if b4_list else 0,
                "conditions_modificateurs_continus_total": b4_mods_tot,
                "conditions_modificateurs_continus_max_tour": max(b4_mods) if b4_mods else 0,
                "n_assauts": len(b4_list),
            },
            "b6": {
                "phys_ops": phys_ops,
                "phys_ops_ecoute": phys_s0,
                "phys_ops_assaut": phys_4b,
                "gestes_par_joueur_par_partie": phys_ops / n_p,
                "gestes_par_joueur_par_tour": (phys_ops * inv_t) / n_p,
                "pct_gestes_sans_decision": (
                    100.0 * float(phys_s0 + phys_4b) / float(phys_ops) if phys_ops > 0 else 0.0
                ),
            },
        }


def measure_game_charge(
    state: GameState,
    scenario: GameScenario,
    agent_factory: AgentFactory,
    *,
    bot_seed: int,
) -> dict[str, Any]:
    """Joue une partie avec ChargeTableObserver en lecture seule et retourne sa fiche."""
    obs = ChargeTableObserver()
    agent = agent_factory(bot_seed)
    play_game(state, scenario, agent, check_invariants=False, invariant_hook=obs.on_hook)
    return obs.finalize(state)


def aggregate_charge_records(records: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Agrège une liste de fiches `ChargeTableObserver.finalize()` (global + par taille + par diff)."""
    n = len(records)
    if n == 0:
        return {"n_games": 0}
    tot_turns = float(sum(int(r["off_turns"]) for r in records))
    inv_n = 1.0 / float(n)
    inv_t = 1.0 / max(1.0, tot_turns)

    clauses_summary: dict[str, Any] = {}
    for k in CLAUSE_KEYS:
        vals = [int(r["b1"]["clauses_30"].get(k, 0)) for r in records]
        tot_k = sum(vals)
        ge1 = sum(1 for v in vals if v >= 1)
        clauses_summary[k] = {
            "total": tot_k,
            "par_tour": _r(tot_k * inv_t, 4),
            "par_partie": _r(tot_k * inv_n, 4),
            "pct_parties_ge1": _r(100.0 * ge1 * inv_n, 2),
            "statut_statique": CLAUSE_STATIC_AUDIT[k]["statut"],
        }

    b3_keys = (
        "effets_continus_actifs",
        "tuiles_en_jeu",
        "chantiers_entames",
        "machines_en_piste",
        "pieges_en_foret",
        "insectes_en_foret",
        "anneaux_sur_machines",
        "patron_en_piste",
        "defenseurs_poses",
        "total_pieces_actives_table",
        "pieces_cachees_sac",
    )

    return {
        "n_games": n,
        "tours_moy": _r(tot_turns * inv_n, 3),
        "b1": {
            "clauses_par_tour": _r(sum(r["b1"]["clauses_total"] for r in records) * inv_t, 3),
            "clauses_par_partie": _r(sum(r["b1"]["clauses_total"] for r in records) * inv_n, 2),
            "clauses_distinctes_par_partie": _r(
                sum(r["b1"]["clauses_distinctes"] for r in records) * inv_n, 2
            ),
            "tile_activations_par_tour": _r(
                sum(r["b1"]["tile_activations_total"] for r in records) * inv_t, 3
            ),
            "tile_activations_par_partie": _r(
                sum(r["b1"]["tile_activations_total"] for r in records) * inv_n, 2
            ),
            "tile_activations_distinctes_par_partie": _r(
                sum(r["b1"]["tile_activations_distinctes"] for r in records) * inv_n, 2
            ),
            "clauses_30": clauses_summary,
        },
        "b2": {
            "combats_par_tour": _r(sum(r["b2"]["combats_total"] for r in records) * inv_t, 3),
            "combats_par_partie": _r(sum(r["b2"]["combats_total"] for r in records) * inv_n, 2),
            "bilans_par_tour": _r(sum(r["b2"]["bilans_anticipes_total"] for r in records) * inv_t, 3),
            "bilans_par_partie": _r(sum(r["b2"]["bilans_anticipes_total"] for r in records) * inv_n, 2),
            "calculs_mentaux_par_tour": _r(
                sum(r["b2"]["calculs_mentaux_total"] for r in records) * inv_t, 3
            ),
            "calculs_mentaux_par_partie": _r(
                sum(r["b2"]["calculs_mentaux_total"] for r in records) * inv_n, 2
            ),
        },
        "b3": {k: _r(_mean([float(r["b3"][k]) for r in records]), 2) for k in b3_keys},
        "b4": {
            "conditions_assaut_par_tour": _r(
                sum(r["b4"]["conditions_assaut_total"] for r in records) * inv_t, 2
            ),
            "conditions_assaut_par_partie": _r(
                sum(r["b4"]["conditions_assaut_total"] for r in records) * inv_n, 2
            ),
            "conditions_assaut_max_tour": max(
                int(r["b4"]["conditions_assaut_max_tour"]) for r in records
            ),
            "conditions_modificateurs_continus_par_tour": _r(
                sum(r["b4"]["conditions_modificateurs_continus_total"] for r in records) * inv_t, 2
            ),
            "conditions_modificateurs_continus_max_tour": max(
                int(r["b4"]["conditions_modificateurs_continus_max_tour"]) for r in records
            ),
        },
        "b6": {
            "gestes_par_joueur_par_partie": _r(
                _mean([float(r["b6"]["gestes_par_joueur_par_partie"]) for r in records]), 2
            ),
            "gestes_par_joueur_par_tour": _r(
                _mean([float(r["b6"]["gestes_par_joueur_par_tour"]) for r in records]), 2
            ),
            "pct_gestes_sans_decision": _r(
                100.0
                * sum(int(r["b6"]["phys_ops_ecoute"]) + int(r["b6"]["phys_ops_assaut"]) for r in records)
                / max(1, sum(int(r["b6"]["phys_ops"]) for r in records)),
                2,
            ),
        },
    }


def run_charge_table_analysis(
    *,
    bot: str | AgentFactory = "B3_ATTENTIF",
    n_tables: int | None = 8,
    difficulties: Sequence[str] = DIFFICULTIES,
    n_players: Sequence[int] = (3, 4, 5, 6),
    seeds_per_start: int = 1,
    base_seed: int = 20261227,
) -> dict[str, Any]:
    """Exécute la mesure `charge_table` sur une sélection équilibrée de départs."""
    starts = select_starts(
        n_tables=n_tables,
        difficulties=difficulties,
        n_players=n_players,
    )
    factory = resolve_agent_factory(bot)
    bot_label = bot if isinstance(bot, str) else getattr(bot, "__name__", "custom_agent")
    recs: list[dict[str, Any]] = []
    for circle, diff in starts:
        for rep in range(seeds_per_start):
            sc_s = derived_seed("charge_table_sc", base_seed, circle.circle_id, diff, rep)
            b_s = derived_seed("charge_table_bot", base_seed, circle.circle_id, diff, rep)
            cfg = make_game_config(circle, diff, continue_after_triomphe=True)
            st = GameState(cfg)
            rec = measure_game_charge(st, GameScenario.generate(sc_s), factory, bot_seed=b_s)
            recs.append(rec)

    by_size: dict[str, Any] = {}
    for n_p in (3, 4, 5, 6):
        sub = [r for r in recs if r["n_players"] == n_p]
        if sub:
            by_size[str(n_p)] = aggregate_charge_records(sub)

    by_diff: dict[str, Any] = {}
    for diff in DIFFICULTIES:
        sub = [r for r in recs if r["difficulty"] == diff]
        if sub:
            by_diff[diff] = aggregate_charge_records(sub)

    return {
        "schema": "charge-table-v1",
        "bot": bot_label,
        "audit_statique": audit_clause_keys_static(),
        "global": aggregate_charge_records(recs),
        "by_size": by_size,
        "by_diff": by_diff,
        "peuples_order": list(UNIVERSAL_ORDER),
    }


def render_charge_table_markdown(report: dict[str, Any]) -> str:
    """Rend une synthèse Markdown compacte du rapport `charge_table`."""
    g = report["global"]
    lines = [
        f"# Charge mentale à la table — `{report['bot']}` (`{g['n_games']}` parties)",
        "",
        "| Vue | B1 clauses/t | B1 dist./p | B1 cartes/t | B2 calculs/t | B3 eff. cont. | B3 pièces | B3 sac | B4 cond./t (max) | B4 mods/t | B6 g/J/t | B6 sans déc.% |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    views: list[tuple[str, dict[str, Any]]] = [("GLOBAL", g)]
    for sz in ("3", "4", "5", "6"):
        if sz in report.get("by_size", {}):
            views.append((f"{sz}J", report["by_size"][sz]))
    for lbl, v in views:
        lines.append(
            f"| `{lbl}` | {v['b1']['clauses_par_tour']:.2f} | {v['b1']['clauses_distinctes_par_partie']:.2f} | "
            f"{v['b1']['tile_activations_par_tour']:.2f} | {v['b2']['calculs_mentaux_par_tour']:.2f} | "
            f"{v['b3']['effets_continus_actifs']:.2f} | {v['b3']['total_pieces_actives_table']:.1f} | "
            f"{v['b3']['pieces_cachees_sac']:.2f} | {v['b4']['conditions_assaut_par_tour']:.1f} ({v['b4']['conditions_assaut_max_tour']}) | "
            f"{v['b4']['conditions_modificateurs_continus_par_tour']:.1f} | {v['b6']['gestes_par_joueur_par_tour']:.1f} | "
            f"{v['b6']['pct_gestes_sans_decision']:.1f} % |"
        )
    lines.append("")
    return "\n".join(lines) + "\n"


__all__ = (
    "CLAUSE_STATIC_AUDIT",
    "CONTINUOUS_MODES",
    "ChargeTableObserver",
    "aggregate_charge_records",
    "audit_clause_keys_static",
    "measure_game_charge",
    "render_charge_table_markdown",
    "run_charge_table_analysis",
)
