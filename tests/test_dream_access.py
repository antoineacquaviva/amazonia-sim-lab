"""Décision d’auteur rc5, indépendante des expériences de simulation."""

from engine import STATUS_ACTIF, GameConfig, GameState, list_legal_wave_actions


def test_reve_accessible_sur_sa_propre_frontiere_et_ailleurs() -> None:
    st = GameState(GameConfig(peuples=("M", "R", "H")))
    tile = st.tiles["#21"]
    tile.status = STATUS_ACTIF
    tile.reve_col = 6
    for wave in (1, 2):
        for count in range(3):
            tile.occupants = list(range(count))
            for seat in range(3):
                actions = list_legal_wave_actions(st, seat, wave=wave)
                assert (("TUILE", "#21", False) in actions) == (count < 2)
                assert (("TUILE", "#21", True) in actions) == (seat == 2 and count == 0)
