"""Parties témoins : le moteur et les bots rejouent exactement les parties de référence."""

from __future__ import annotations

from campaigns.temoins import compute_temoins, diff_temoins, load_temoins, play_temoin
from engine import ALL_197_CIRCLES, GameConfig, GameState


def test_temoins_moteur_et_bots_identiques_a_la_reference() -> None:
    expected = load_temoins()
    actual = compute_temoins()
    assert len(actual["moteur"]) == 394 + 197
    assert len(actual["bots"]) >= 50
    diffs = diff_temoins(expected, actual)
    resume = "\n".join(
        f"[{fam}] {len(lines)} écart(s), dont : " + " ; ".join(lines[:3])
        for fam, lines in diffs.items()
    )
    assert not diffs, (
        "Les parties témoins ont changé.\n"
        f"{resume}\n"
        "Famille « moteur » : une règle ou la légalité d'un coup a changé — mettre aussi à jour "
        "docs/REGLES_RC5_MOTEUR.md.\n"
        "Famille « bots » : un bot décide autrement.\n"
        "Si c'est voulu : uv run python scripts/temoins.py --update, et l'expliquer dans le commit."
    )


def test_temoin_insensible_aux_compteurs_de_clauses() -> None:
    st = GameState(GameConfig(peuples=("M", "R", "O")))
    snap = st.canonical_snapshot()
    assert snap[-1] == tuple(sorted(st.clause_counters.items()))
    st.inc_clause("piege_declenche")
    assert st.canonical_snapshot()[:-1] == snap[:-1]
    assert st.canonical_snapshot()[-1] != snap[-1]


def test_temoin_sensible_aux_tirages_et_au_bot() -> None:
    c = ALL_197_CIRCLES[0]
    ref = play_temoin(c, "NORMAL", "B3_ATTENTIF", scenario_seed=1, bot_seed=1)
    assert ref == play_temoin(c, "NORMAL", "B3_ATTENTIF", scenario_seed=1, bot_seed=1)
    assert ref != play_temoin(c, "NORMAL", "B3_ATTENTIF", scenario_seed=2, bot_seed=1)
    assert ref != play_temoin(c, "NORMAL", "B1_DEBUTANT", scenario_seed=1, bot_seed=1)
