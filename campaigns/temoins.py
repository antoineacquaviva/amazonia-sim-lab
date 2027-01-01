"""Parties témoins : empreintes de parties de référence pour repérer toute dérive du moteur ou des bots.

Deux familles, rejouées à chaque passage du portique :

- ``moteur`` : les 394 départs joués par des bots aléatoires, puis les 197 tables jouées par un
  bâtisseur aléatoire qui met en jeu toutes les tuiles. Leur empreinte ne dépend que du moteur
  (règles, légalité des coups, tirages) et de ces deux joueurs aléatoires. Elle ne doit bouger que
  si une règle change. Les compteurs de clauses sont exclus de l'empreinte : en ajouter un ne
  modifie aucun témoin.
- ``bots`` : quelques tables jouées par chaque profil du panel. Leur empreinte bouge dès qu'un bot
  décide autrement ; toute mise à jour doit être voulue et expliquée dans le message de commit.

Chaque empreinte chaîne l'état complet en fin de chaque tour : un écart en cours de partie est donc
détecté même si le score final est identique.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from bots import AGENT_KINDS, AUTOMATE_KINDS, FamilyRandomAgent, make_game_setup
from bots.projet import PROJET_KINDS
from bots.routines_externes import ROUTINE_KINDS
from bots.surcouches import SURCOUCHE_KINDS
from engine.assises import ALL_197_CIRCLES, ALL_394_STARTS, DIFFICULTIES, CircleSpec
from engine.core import Action, Agent, play_game
from engine.rng import GameScenario
from engine.state import STATUS_A_CONSTRUIRE, GameConfig, GameState, PlayerObservation

ROOT = Path(__file__).resolve().parent.parent
TEMOINS_PATH = ROOT / "tests" / "temoins_rc5.json"
SCHEMA = "temoins-rc5-v1"

_HASHED_LABELS: frozenset[str] = frozenset(("5A", "5B", "5B_FINAL"))
_ISSUE_CODES: dict[str, str] = {
    "DECOMPTE_FINAL": "D",
    "TRIOMPHE_EVEIL": "V",
    "TRIOMPHE_SOMMEIL": "S",
    "TRIOMPHE_DOUBLE": "X",
}
KIND_BATISSEUR = "TEMOIN_BATISSEUR"
_HEURISTIC_KINDS: tuple[str, ...] = ("B1_DEBUTANT", "B2_FAMILIAL", "B3_ATTENTIF")
_SEARCH_KINDS: tuple[str, ...] = ("B4_EXPERT", "H1_PARAVENTS_OUVERTS")
_OTHER_KINDS: tuple[str, ...] = tuple(
    k
    for k in AGENT_KINDS
    if k not in _HEURISTIC_KINDS
    and k not in _SEARCH_KINDS
    and k not in ("B0_UNIFORME", "B0_FAMILLES")
    and k not in AUTOMATE_KINDS
    and k not in ROUTINE_KINDS
    and k not in SURCOUCHE_KINDS
    and k not in PROJET_KINDS
)


class BatisseurAleatoire(FamilyRandomAgent):
    """Bot témoin : bâtit les tuiles deux par deux puis joue au hasard, pour exercer les 30 pouvoirs.

    Ce n'est pas un joueur du panel : il sert uniquement à couvrir les règles des tuiles.
    """

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if wave == 2:
            pending = [t.tile_id for t in obs.tiles if t.status == STATUS_A_CONSTRUIRE]
            if pending:
                cfg = obs.config
                rank = cfg.universal_seats.index(obs.observer_seat)
                n_pairs = (cfg.n_players + 1) // 2
                target = pending[((obs.tour - 1) * n_pairs + rank // 2) % len(pending)]
                for act in legal_actions:
                    if act[0] == "TUILE" and act[1] == target and not act[2]:
                        return act
        return super().choose_wave_action(obs, legal_actions, wave=wave)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        actifs = tuple(o for o in options if o[0] not in ("PASSER", "ARRETER"))
        return self._pick(obs, actifs if actifs else options)

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        if obs.tour < 4:
            legal_actions = tuple(a for a in legal_actions if a[0] != "ENRACINER")
        return super().choose_accalmie_action(obs, legal_actions)


def play_temoin(
    circle: CircleSpec,
    difficulty: str,
    kind: str,
    *,
    scenario_seed: int,
    bot_seed: int,
) -> str:
    """Joue une partie officielle et retourne « score issue+tour empreinte »."""
    st: GameState
    ag: Agent
    if kind == KIND_BATISSEUR:
        st = GameState(GameConfig(peuples=circle.peuples, difficulty=difficulty))
        ag = BatisseurAleatoire(bot_seed=bot_seed)
    else:
        st, ag = make_game_setup(circle.peuples, difficulty, kind, bot_seed=bot_seed)
    chain = hashlib.sha256()

    def _absorb(state: GameState) -> None:
        # Dernier élément de l'instantané = compteurs de clauses (instrumentation, pas état de jeu)
        chain.update(repr(state.canonical_snapshot()[:-1]).encode("utf-8"))

    def _hook(label: str, state: GameState) -> None:
        if label in _HASHED_LABELS:
            _absorb(state)

    res = play_game(
        st,
        GameScenario.generate(scenario_seed),
        ag,
        check_invariants=False,
        invariant_hook=_hook,
    )
    _absorb(st)
    return (
        f"{res.score_final} {_ISSUE_CODES[res.outcome]}{res.tour_fin} "
        f"{chain.hexdigest()[:12]}"
    )


def _circles_one_per_size(offset: int) -> list[CircleSpec]:
    out: list[CircleSpec] = []
    for n in (3, 4, 5, 6):
        pool = [c for c in ALL_197_CIRCLES if c.n_players == n]
        out.append(pool[(offset * 7) % len(pool)])
    return out


_COMPACT_TEMOIN_KINDS: frozenset[str] = frozenset(
    ("B6_ROLLOUT_X2", "B6_ROLLOUT_X4")
)


def compute_temoins() -> dict[str, dict[str, str]]:
    """Rejoue toutes les parties témoins (moins de dix secondes sous CPython)."""
    moteur: dict[str, str] = {}
    for cell in ALL_394_STARTS:
        c = cell.circle
        d_idx = DIFFICULTIES.index(cell.difficulty)
        kind = "B0_UNIFORME" if (c.circle_id + d_idx) % 2 == 0 else "B0_FAMILLES"
        moteur[f"{kind}|{c.key}|{cell.difficulty}"] = play_temoin(
            c,
            cell.difficulty,
            kind,
            scenario_seed=910_000_000 + cell.cell_id * 7919,
            bot_seed=920_000_000 + cell.cell_id * 104_729,
        )
    for c in ALL_197_CIRCLES:
        diff = DIFFICULTIES[c.circle_id % 2]
        moteur[f"{KIND_BATISSEUR}|{c.key}|{diff}"] = play_temoin(
            c,
            diff,
            KIND_BATISSEUR,
            scenario_seed=950_000_000 + c.circle_id * 7919,
            bot_seed=960_000_000 + c.circle_id * 104_729,
        )

    bots: dict[str, str] = {}
    plan: list[tuple[str, CircleSpec, str]] = []
    for k_idx, kind in enumerate(_HEURISTIC_KINDS):
        for rep in range(3):
            for c in _circles_one_per_size(k_idx + 3 * rep):
                plan.append((kind, c, DIFFICULTIES[(rep + c.n_players) % 2]))
    for k_idx, kind in enumerate(_SEARCH_KINDS):
        for c in _circles_one_per_size(11 + k_idx):
            plan.append((kind, c, DIFFICULTIES[c.n_players % 2]))
    for k_idx, kind in enumerate(_OTHER_KINDS):
        slot_idx = 0 if kind in _COMPACT_TEMOIN_KINDS else (k_idx % 2)
        c = _circles_one_per_size(20 + k_idx)[slot_idx]
        plan.append((kind, c, DIFFICULTIES[k_idx % 2]))
    for idx, (kind, c, diff) in enumerate(plan):
        bots[f"{kind}|{c.key}|{diff}"] = play_temoin(
            c,
            diff,
            kind,
            scenario_seed=930_000_000 + idx * 7919,
            bot_seed=940_000_000 + idx * 104_729,
        )
    return {"moteur": moteur, "bots": bots}


def load_temoins(path: Path = TEMOINS_PATH) -> dict[str, dict[str, str]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    if raw.get("schema") != SCHEMA:
        raise ValueError(f"Schéma de témoins inattendu : {raw.get('schema')!r}")
    return {"moteur": dict(raw["moteur"]), "bots": dict(raw["bots"])}


def write_temoins(
    temoins: dict[str, dict[str, str]], path: Path = TEMOINS_PATH
) -> None:
    payload = {"schema": SCHEMA, "moteur": temoins["moteur"], "bots": temoins["bots"]}
    text = json.dumps(payload, ensure_ascii=False, indent=0, sort_keys=False)
    path.write_text(text + "\n", encoding="utf-8", newline="\n")


def diff_temoins(
    expected: dict[str, dict[str, str]], actual: dict[str, dict[str, str]]
) -> dict[str, list[str]]:
    """Retourne, par famille, les lignes « clé : attendu -> obtenu » qui diffèrent."""
    out: dict[str, list[str]] = {}
    for fam in ("moteur", "bots"):
        exp, act = expected.get(fam, {}), actual.get(fam, {})
        lines = [
            f"{key} : {exp.get(key, '(absent)')} -> {act.get(key, '(absent)')}"
            for key in sorted(set(exp) | set(act))
            if exp.get(key) != act.get(key)
        ]
        if lines:
            out[fam] = lines
    return out


__all__ = [
    "KIND_BATISSEUR",
    "SCHEMA",
    "TEMOINS_PATH",
    "BatisseurAleatoire",
    "compute_temoins",
    "diff_temoins",
    "load_temoins",
    "play_temoin",
    "write_temoins",
]
