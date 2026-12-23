"""Tests de la sonde de flexibilité repris de labo-mesure (0cf833d)."""

from __future__ import annotations

from typing import Any

import pytest

from campaigns.metrics_s4 import _RigidPreRevealAgent, run_flexibility_probe
from engine import ALL_197_CIRCLES


@pytest.fixture(autouse=True)
def _isoler_masque(monkeypatch: pytest.MonkeyPatch) -> None:
    # Le second test réaffecte la fonction nue. Pytest doit restaurer le
    # descripteur staticmethod avant la prochaine utilisation de la sonde.
    monkeypatch.setattr(
        _RigidPreRevealAgent, "_mask_obs", staticmethod(_RigidPreRevealAgent._mask_obs)
    )


def test_la_sonde_de_flexibilite_survit_aux_options_nees_des_jetons_reveles() -> None:
    """Le joueur rigide ne voit pas les jetons révélés : une option qui n'existe que grâce à eux n'arrête plus la sonde.

    Sur ces trois tables et ces graines, la sonde levait « Choix invalide » avant la correction
    (Étouffement de l'Activiste, capture de l'Anaconda) : la répétition du pré-tir s'y est arrêtée.
    """
    cercles = [c for c in ALL_197_CIRCLES if c.circle_id in (2, 23, 52)]
    assert len(cercles) == 3
    res = run_flexibility_probe(cercles, difficulties=("NORMAL", "DIFFICILE"), base_seed=430000, max_events=10_000)
    assert res["n_events"] > 0 and res["total_concertation_decisions"] > 0
    assert 0.0 <= res["pivot_rate_pct"] <= 100.0


def test_le_joueur_rigide_choisit_a_l_aveugle_quand_la_simulation_echoue() -> None:
    class Bute:
        def choose_option(self, obs: Any, context: str, tile_id: str, options: Any) -> Any:
            raise ValueError("Choix invalide")

        def choose_order(self, obs: Any, context: str, items: Any) -> Any:
            raise ValueError("Ordre invalide")

    class Docile:
        def choose_option(self, obs: Any, context: str, tile_id: str, options: Any) -> Any:
            return options[-1]

        def choose_order(self, obs: Any, context: str, items: Any) -> Any:
            return tuple(reversed(items))

    class Observation:  # le masque ne lit que les rayons
        rayons: tuple[Any, ...] = ()

    masque = _RigidPreRevealAgent._mask_obs
    _RigidPreRevealAgent._mask_obs = staticmethod(lambda obs: obs)  # type: ignore[method-assign]
    try:
        options = (("PASSER",), ("ETOUFFER", 1, "BULLDOZER"), ("ETOUFFER", 0, "ABATTEUSE"))
        rigide = _RigidPreRevealAgent(Bute())  # type: ignore[arg-type]
        assert rigide.choose_option(Observation(), "STEP4A2_ACTIVISTE", "#22", options) == ("ETOUFFER", 1, "BULLDOZER")  # type: ignore[arg-type]
        assert rigide.choose_option(Observation(), "X", "#22", (("PASSER",),)) == ("PASSER",)  # type: ignore[arg-type]
        assert rigide.choose_order(Observation(), "X", ("#09", "#06")) == ("#09", "#06")  # type: ignore[arg-type]
        docile = _RigidPreRevealAgent(Docile())  # type: ignore[arg-type]
        assert docile.choose_option(Observation(), "X", "#22", options) == ("ETOUFFER", 0, "ABATTEUSE")  # type: ignore[arg-type]
        assert docile.choose_order(Observation(), "X", ("#09", "#06")) == ("#06", "#09")  # type: ignore[arg-type]
    finally:
        _RigidPreRevealAgent._mask_obs = masque  # type: ignore[method-assign]
