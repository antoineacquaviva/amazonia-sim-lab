"""Enregistreur neutre de Journal factuel brut (`fact-journal-v1`) — 100 % stdlib, sans barème."""

from __future__ import annotations

import json
from collections.abc import Sequence
from typing import Any

from engine.assises import ALL_197_CIRCLES, _canon_dihedral, active_tiles_for_circle

SCHEMA_VERSION: str = "fact-journal-v1"

PORTEURS: tuple[str, ...] = (
    "P1_COEUR",
    "P2_PARAVENT",
    "P3_CARTE",
    "P3_PRESAGE",
)

CATEGORIES_GESTE: tuple[str, ...] = (
    "decision_joueur",
    "rituel_joueur",
    "rangement_arbitre",
    "verification_pure",
)

_CIRCLE_ID_BY_KEY: dict[str, int] = {c.key: c.circle_id for c in ALL_197_CIRCLES}


def _json_safe(value: Any) -> Any:
    """Convertit récursivement tuples et primitives en structure JSON sûre."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (tuple, list)):
        return [_json_safe(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    return str(value)


def _tile_journal_status(ts: Any) -> str:
    """Convertit le statut moteur d'une tuile vers le Lexique v1.0 du journal."""
    st = str(ts.status)
    if st == "EN_REPOUSSE":
        return "ENRACINEE"
    if st == "ACTIF":
        return "AU_SAC" if getattr(ts, "in_bag", False) else "EN_JEU"
    return "A_CONSTRUIRE"


def _sorted_tile_dict(mapping: dict[str, int]) -> dict[str, int]:
    return {
        str(tid): int(turn)
        for tid, turn in sorted(mapping.items(), key=lambda kv: int(kv[0][1:]))
    }


class FactJournal:
    """Journal factuel neutre enregistrant opérations, décisions, tours et résumés d'état.

    Désactivé pendant `_fast_sim` et jamais recopié par `clone()` / `clone_fast()`.
    Ne contient aucun poids, coût ni tarif arbitraire (ex. pas de 3/5/7).
    """

    def __init__(
        self,
        *,
        ruleset_profile: str,
        peuples: tuple[str, ...],
        difficulty: str,
    ) -> None:
        self.schema_version: str = SCHEMA_VERSION
        self.ruleset_profile: str = ruleset_profile
        self.peuples: tuple[str, ...] = tuple(peuples)
        self.difficulty: str = difficulty
        canon_key, _ = _canon_dihedral(self.peuples)
        circle_id = _CIRCLE_ID_BY_KEY.get(canon_key)
        circle_key = canon_key if circle_id is not None else None
        self.meta: dict[str, Any] = {
            "circle_id": circle_id,
            "circle_key": circle_key,
            "n_players": len(self.peuples),
            "peuples": list(self.peuples),
            "difficulty": self.difficulty,
            "active_tiles": list(active_tiles_for_circle(self.peuples)),
            "presage_id": None,
            "presage_famille": None,
            "presage_seuil_initial": None,
            "scenario_seed": None,
            "bot_seed": None,
            "agent_kind": None,
            "convention_entraide": None,
            "agents_par_siege": [],
            "conventions_par_siege": [],
        }
        self._built_all: dict[str, int] = {}
        self._built_ordinaire: dict[str, int] = {}
        self._built_cheffe: dict[str, int] = {}
        self.operations: list[dict[str, Any]] = []
        self.decisions: list[dict[str, Any]] = []
        self.summaries: list[dict[str, Any]] = []
        self.turns: list[dict[str, Any]] = []
        self.result: dict[str, Any] | None = None
        self.projected_t7: dict[str, Any] | None = None

    def sync_state_meta(
        self, state: Any, *, scenario_seed: int | None = None
    ) -> None:
        """Synchronise les métadonnées de Présage, d'Arbres initiaux et la graine scénario depuis l'état moteur."""
        cfg = getattr(state, "config", None)
        if cfg is not None:
            self.meta["arbres_init_par_secteur"] = int(cfg.palets_per_ray)
        ct = getattr(state, "central_track", None)
        if ct is not None:
            self.meta["presage_id"] = str(ct.card_id)
            self.meta["presage_famille"] = str(ct.famille)
            self.meta["presage_seuil_initial"] = int(ct.initial_steps)
        ct_bis = getattr(state, "central_track_bis", None)
        if ct_bis is not None:
            self.meta["presage_bis_id"] = str(ct_bis.card_id)
            self.meta["presage_bis_famille"] = str(ct_bis.famille)
            self.meta["presage_bis_seuil_initial"] = int(ct_bis.initial_steps)
        if cfg is not None and getattr(cfg, "eveil_seuil_palets", None) is not None:
            self.meta["eveil_seuil_palets"] = int(cfg.eveil_seuil_palets[cfg.n_players - 3])
        if cfg is not None and getattr(cfg, "protection_gardien", False):
            self.meta["protection_gardien"] = True
            self.meta["eveil_compte"] = str(cfg.eveil_compte)
            self.meta["eveil_insectes"] = bool(cfg.eveil_insectes)
            self.meta["marqueur_jusqu_a_parade"] = bool(cfg.marqueur_jusqu_a_parade)
        if cfg is not None and getattr(cfg, "jeton_special", False):
            self.meta["jeton_special"] = True
            self.meta["jeton_reserve"] = str(cfg.jeton_reserve)
            self.meta["jetons_par_gardien"] = int(cfg.jetons_par_gardien)
            self.meta["jetons_par_peuple"] = int(cfg.jetons_par_peuple)
            self.meta["jeton_usage_unique"] = bool(cfg.jeton_usage_unique)
        if cfg is not None and getattr(cfg, "pions_oubli", None) is not None:
            self.meta["pions_oubli"] = [int(x) for x in cfg.pions_oubli]
        if cfg is not None and getattr(cfg, "mini_plateau", False):
            self.meta["mini_plateau"] = True
            for nom_z in ("zone_a", "zone_b", "zone_eveil", "zone_sommeil"):
                self.meta[nom_z] = int(getattr(cfg, nom_z)[cfg.n_players - 3])
            if getattr(cfg, "zone_a_par_tour", None) is not None:
                self.meta["zone_a_par_tour"] = [int(x) for x in cfg.zone_a_par_tour]
            if getattr(cfg, "jauge_max", None) is not None:
                self.meta["jauge_max"] = [int(x) for x in cfg.jauge_max]
                self.meta["poids_jeton"] = int(cfg.poids_jeton)
                self.meta["poids_pion"] = int(cfg.poids_pion)
        if scenario_seed is not None:
            self.meta["scenario_seed"] = int(scenario_seed)

    def configure_team(
        self,
        *,
        agents_par_siege: Sequence[str],
        conventions_par_siege: Sequence[bool],
        agent_kind: str | None = None,
        convention_entraide: bool | None = None,
        bot_seed: int | None = None,
        scenario_seed: int | None = None,
    ) -> None:
        """Renseigne la composition de table (homogène ou mixte P3) dans `meta`."""
        agents_list = [str(a) for a in agents_par_siege]
        convs_list = [bool(c) for c in conventions_par_siege]
        self.meta["agents_par_siege"] = agents_list
        self.meta["conventions_par_siege"] = convs_list
        if agent_kind is not None:
            self.meta["agent_kind"] = str(agent_kind)
        elif agents_list and len(set(agents_list)) == 1:
            self.meta["agent_kind"] = agents_list[0]
        elif agents_list:
            self.meta["agent_kind"] = "MIXTE"
        else:
            self.meta["agent_kind"] = None
        if convention_entraide is not None:
            self.meta["convention_entraide"] = bool(convention_entraide)
        elif convs_list and len(set(convs_list)) == 1:
            self.meta["convention_entraide"] = convs_list[0]
        else:
            self.meta["convention_entraide"] = None
        if bot_seed is not None:
            self.meta["bot_seed"] = int(bot_seed)
        if scenario_seed is not None:
            self.meta["scenario_seed"] = int(scenario_seed)

    def record_construction(self, tile_id: str, *, tour: int, mode: str) -> None:
        """Consigne la première mise en jeu d'une tuile selon son origine."""
        tid = str(tile_id)
        t_val = int(tour)
        self._built_all.setdefault(tid, t_val)
        if mode == "ORDINAIRE":
            self._built_ordinaire.setdefault(tid, t_val)
        elif mode == "CHEFFE_23":
            self._built_cheffe.setdefault(tid, t_val)
        else:
            raise ValueError(f"Mode de construction inconnu : {mode!r}")

    def record_operation(
        self,
        *,
        tour: int,
        etape: str,
        col: int,
        porteur: str,
        source: str,
        categorie_geste: str,
        action: str,
        detail: str = "",
    ) -> None:
        if porteur not in PORTEURS:
            raise ValueError(f"Porteur inconnu : {porteur!r} (attendu dans {PORTEURS!r})")
        if categorie_geste not in CATEGORIES_GESTE:
            raise ValueError(
                f"Catégorie de geste inconnue : {categorie_geste!r} (attendu dans {CATEGORIES_GESTE!r})"
            )
        self.operations.append(
            {
                "type": "operation",
                "tour": int(tour),
                "etape": str(etape),
                "col": int(col),
                "porteur": porteur,
                "source": str(source),
                "categorie_geste": categorie_geste,
                "action": str(action),
                "detail": str(detail),
            }
        )

    def record_decision(
        self,
        *,
        tour: int,
        etape: str,
        moment: str,
        acteur: str,
        seat: int,
        source: str,
        nb_options_legales: int,
        option_choisie: Any,
        fenetre_simultanee: bool,
        context: str = "",
        porteur: str = "P1_COEUR",
    ) -> None:
        if porteur not in PORTEURS:
            raise ValueError(f"Porteur inconnu : {porteur!r} (attendu dans {PORTEURS!r})")
        est_passe = bool(
            isinstance(option_choisie, (tuple, list))
            and len(option_choisie) >= 1
            and option_choisie[0] == "PASSER"
        )
        self.decisions.append(
            {
                "type": "decision",
                "tour": int(tour),
                "etape": str(etape),
                "moment": str(moment),
                "context": str(context),
                "porteur": porteur,
                "acteur": str(acteur),
                "peuple": str(acteur),
                "seat": int(seat),
                "source": str(source),
                "nb_options_legales": int(nb_options_legales),
                "option_choisie": _json_safe(option_choisie),
                "est_passe": est_passe,
                "fenetre_simultanee": bool(fenetre_simultanee),
            }
        )

    def record_summary(self, state: Any, *, kind: str, motif: str = "") -> None:
        arbres_par_secteur = [int(r.total_arbres()) for r in state.rayons]
        souches_par_secteur = [
            int(sum(p.souches for p in r.parcelles)) for r in state.rayons
        ]
        etats_tuiles = {
            str(tid): _tile_journal_status(ts)
            for tid, ts in sorted(state.tiles.items(), key=lambda kv: int(kv[0][1:]))
        }
        pions_couches = [int(c) for c in state.couches]
        surplus_debout = [int(x) for x in state.surplus_debout]
        ct = state.central_track
        centrale_id = None if ct is None else str(ct.card_id)
        centrale_reste = None if ct is None else int(ct.remaining)
        self.summaries.append(
            {
                "type": "summary",
                "kind": str(kind),
                "tour": int(state.tour),
                "etape": str(state.etape),
                "arbres_par_secteur": arbres_par_secteur,
                "souches_par_secteur": souches_par_secteur,
                "arbres_total": sum(arbres_par_secteur),
                "souches_total": sum(souches_par_secteur),
                "coupes_rases_cumulees": int(state.candidat_coupes_rases),
                "etats_tuiles": etats_tuiles,
                "pions_couches_par_secteur": pions_couches,
                "surplus_debout_par_secteur": surplus_debout,
                "centrale_id": centrale_id,
                "centrale_reste": centrale_reste,
                "motif_arret": str(motif),
            }
        )

    def record_turn(self, state: Any) -> None:
        """Enregistre le résumé factuel de fin de tour (1 entrée par tour joué)."""
        arbres_par_secteur = [int(r.total_arbres()) for r in state.rayons]
        souches_par_secteur = [
            int(sum(p.souches for p in r.parcelles)) for r in state.rayons
        ]
        tuiles_etat = {
            str(tid): _tile_journal_status(ts)
            for tid, ts in sorted(state.tiles.items(), key=lambda kv: int(kv[0][1:]))
        }
        ct = state.central_track
        turn_entry: dict[str, Any] = {
            "type": "turn",
            "tour": int(state.tour),
            "arbres_par_secteur": arbres_par_secteur,
            "souches_par_secteur": souches_par_secteur,
            "couches_par_secteur": [int(c) for c in state.couches],
            "surplus_debout_par_secteur": [int(x) for x in state.surplus_debout],
            "presage_restant": None if ct is None else int(ct.remaining),
            "tuiles_etat": tuiles_etat,
            "secteurs_rases": [bool(r.est_rase) for r in state.rayons],
        }
        ct_bis = getattr(state, "central_track_bis", None)
        if ct_bis is not None:
            turn_entry["presage_bis_restant"] = int(ct_bis.remaining)
        if getattr(state.config, "eveil_seuil_palets", None) is not None:
            turn_entry["palets_retires"] = int(state.palets_retires)
        if getattr(state.config, "protection_gardien", False):
            turn_entry["protection"] = [
                [str(t), int(sm[0]), bool(sm[1])] for t, sm in sorted(state.protection.items())
            ]
            if getattr(state.config, "marqueur_jusqu_a_parade", False):
                turn_entry["marqueurs"] = [int(x) for x in state.marqueurs]
        fins = getattr(state, "fins", None)
        if fins is not None:
            turn_entry["fins"] = {
                "jetons_reserve": [int(x) for x in fins.jetons_reserve],
                "jetons_gardien": {str(t): int(v) for t, v in sorted(fins.jetons_gardien.items())},
                "jetons_sortis": [int(x) for x in fins.jetons_sortis],
                "jetons_perdus": [int(x) for x in fins.jetons_perdus],
                "pions_oubli": [int(x) for x in fins.pions_oubli],
                "zone_b": int(fins.zone_b),
                "zone_eveil": int(fins.zone_eveil),
                "zone_sommeil": int(fins.zone_sommeil),
                "eveil_arbres": int(fins.eveil_arbres),
                "sommeil_arbres": int(fins.sommeil_arbres),
            }
        hist = getattr(state, "candidat_assaut_presages_history", None)
        if isinstance(hist, list) and 1 <= int(state.tour) <= len(hist):
            turn_entry["presages_fin_assaut"] = hist[int(state.tour) - 1]
        self.turns.append(turn_entry)

    def record_result(
        self,
        state: Any,
        res: Any,
        *,
        arbres_avant_repousse: Sequence[int],
        souches_avant_repousse: Sequence[int],
        presage_atteint_tour7: bool,
    ) -> None:
        """Enregistre le bilan final officiel (avant/après Repousse et état final post-Dernière Accalmie)."""
        tuiles_etat_final = {
            str(tid): _tile_journal_status(ts)
            for tid, ts in sorted(state.tiles.items(), key=lambda kv: int(kv[0][1:]))
        }
        self.result = {
            "tour_fin": int(res.tour_fin),
            "outcome": str(res.outcome),
            "presage_atteint_tour7": bool(presage_atteint_tour7),
            "score_final": int(res.score_final),
            "ratio_score": float(res.ratio_score),
            "arbres_avant_repousse_par_secteur": [int(x) for x in arbres_avant_repousse],
            "souches_avant_repousse_par_secteur": [
                int(x) for x in souches_avant_repousse
            ],
            "arbres_apres_repousse_par_secteur": [
                int(r.total_arbres()) for r in state.rayons
            ],
            "souches_apres_repousse_par_secteur": [
                int(sum(p.souches for p in r.parcelles)) for r in state.rayons
            ],
            "symboles_repousse": int(res.symboles),
            "conversions_effectives": int(res.conversions_effectives),
            "tuiles_construites_tour": _sorted_tile_dict(self._built_all),
            "tuiles_construites_ordinaire_tour": _sorted_tile_dict(
                self._built_ordinaire
            ),
            "tuiles_mises_en_jeu_cheffe_tour": _sorted_tile_dict(self._built_cheffe),
            "tuiles_etat_final": tuiles_etat_final,
            "secteurs_rases": [bool(r.est_rase) for r in state.rayons],
        }

    def record_projected_t7(self, proj_state: Any, proj_res: Any) -> None:
        """Enregistre la prolongation au Tour 7 d'un arrêt anticipé (Présage neutralisé)."""
        arbres_avant = getattr(proj_state, "candidat_arbres_avant_repousse", None)
        souches_avant = getattr(proj_state, "candidat_souches_avant_repousse", None)
        self.projected_t7 = {
            "tour_fin_t7": int(proj_res.tour_fin),
            "outcome_t7": str(proj_res.outcome),
            "score_final_t7": int(proj_res.score_final),
            "ratio_score_t7": float(proj_res.ratio_score),
            "arbres_t7_par_secteur": [int(r.total_arbres()) for r in proj_state.rayons],
            "arbres_avant_repousse_t7_par_secteur": (
                [int(x) for x in arbres_avant]
                if arbres_avant is not None
                else [int(r.total_arbres()) for r in proj_state.rayons]
            ),
            "souches_avant_repousse_t7_par_secteur": (
                [int(x) for x in souches_avant]
                if souches_avant is not None
                else [int(sum(p.souches for p in r.parcelles)) for r in proj_state.rayons]
            ),
            "symboles_repousse_t7": int(proj_res.symboles),
            "conversions_effectives_t7": int(proj_res.conversions_effectives),
        }

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "ruleset_profile": self.ruleset_profile,
            "peuples": list(self.peuples),
            "difficulty": self.difficulty,
            "meta": dict(self.meta),
            "operations": list(self.operations),
            "decisions": list(self.decisions),
            "summaries": list(self.summaries),
            "turns": list(self.turns),
            "result": None if self.result is None else dict(self.result),
            "projected_t7": (
                None if self.projected_t7 is None else dict(self.projected_t7)
            ),
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False, sort_keys=False)

    def to_jsonl(self) -> str:
        lines: list[str] = [
            json.dumps(
                {
                    "type": "header",
                    "schema_version": self.schema_version,
                    "ruleset_profile": self.ruleset_profile,
                    "peuples": list(self.peuples),
                    "difficulty": self.difficulty,
                    "meta": dict(self.meta),
                    "result": None if self.result is None else dict(self.result),
                    "projected_t7": (
                        None if self.projected_t7 is None else dict(self.projected_t7)
                    ),
                },
                ensure_ascii=False,
            )
        ]
        for op in self.operations:
            lines.append(json.dumps(op, ensure_ascii=False))
        for dec in self.decisions:
            lines.append(json.dumps(dec, ensure_ascii=False))
        for sm in self.summaries:
            lines.append(json.dumps(sm, ensure_ascii=False))
        for tr in self.turns:
            lines.append(json.dumps(tr, ensure_ascii=False))
        return "\n".join(lines)
