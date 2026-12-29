"""Enregistreur neutre de Journal factuel brut (`fact-journal-v1`) — 100 % stdlib, sans barème."""

from __future__ import annotations

import json
from typing import Any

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


def _json_safe(value: Any) -> Any:
    """Convertit récursivement tuples et primitives en structure JSON sûre."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (tuple, list)):
        return [_json_safe(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    return str(value)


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
        self.operations: list[dict[str, Any]] = []
        self.decisions: list[dict[str, Any]] = []
        self.summaries: list[dict[str, Any]] = []
        self.turns: list[dict[str, Any]] = []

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
    ) -> None:
        self.decisions.append(
            {
                "type": "decision",
                "tour": int(tour),
                "etape": str(etape),
                "moment": str(moment),
                "acteur": str(acteur),
                "seat": int(seat),
                "source": str(source),
                "nb_options_legales": int(nb_options_legales),
                "option_choisie": _json_safe(option_choisie),
                "fenetre_simultanee": bool(fenetre_simultanee),
            }
        )

    def record_summary(self, state: Any, *, kind: str, motif: str = "") -> None:
        arbres_par_secteur = [int(r.total_arbres()) for r in state.rayons]
        souches_par_secteur = [
            int(sum(p.souches for p in r.parcelles)) for r in state.rayons
        ]
        etats_tuiles = {
            str(tid): str(ts.status)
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
            str(tid): str(ts.status)
            for tid, ts in sorted(state.tiles.items(), key=lambda kv: int(kv[0][1:]))
        }
        ct = state.central_track
        self.turns.append(
            {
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
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "ruleset_profile": self.ruleset_profile,
            "peuples": list(self.peuples),
            "difficulty": self.difficulty,
            "operations": list(self.operations),
            "decisions": list(self.decisions),
            "summaries": list(self.summaries),
            "turns": list(self.turns),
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
