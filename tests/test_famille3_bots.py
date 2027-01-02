"""3e famille de bots (`bots/famille3.py`) : cloisonnement, étanchéité, symétrie, niveau, non-régression.

Les cinq épreuves demandées à la 3e famille, puis les garde-fous de sa construction : des mondes
compatibles avec ce que le siège observe, un déroulement fidèle au moteur, une convention de table
qui ne produit que des coups légaux.
"""

from __future__ import annotations

import ast
import random
import re
import shutil
import subprocess
import sys
import time
from dataclasses import replace as dataclass_replace
from functools import lru_cache
from pathlib import Path
from typing import Any

import pytest

from bots import (
    AGENT_KINDS,
    ObjectiveMode,
    famille3,
    make_agent,
    make_game_setup,
    panel,
)
from bots.famille3 import FAMILLE3_BUDGETS, FAMILLE3_KINDS, RolloutAgent
from campaigns import labo as campagne_labo
from engine import (
    ALL_197_CIRCLES,
    ALL_394_ORIENTED_CIRCLES,
    CATALOG_30_TILES,
    OUTCOME_DECOMPTE_FINAL,
    OUTCOME_TRIOMPHE_SOMMEIL,
    PEUPLE_ENTITES,
    PEUPLE_INSECTES,
    PEUPLE_OISEAUX,
    PIECE_KIND_MACHINE,
    PIECE_KIND_MINI_TUILE,
    STATUS_A_CONSTRUIRE,
    Action,
    Agent,
    BagPiece,
    DecisionRequest,
    GameConfig,
    GameResult,
    GameScenario,
    GameState,
    PlayerObservation,
    assert_assaut_pauses_valid,
    audit_invariants,
    init_turn_cursor,
    list_legal_wave_actions,
    play_game,
    resolve_wave_simultaneous,
    run_step1_ecoute,
    run_step2_pose_et_revelation,
)
from engine.state import JEU_RC5

RACINE = Path(__file__).resolve().parent.parent
SOURCE = RACINE / "bots" / "famille3.py"
CLOISONNES: tuple[str, ...] = ("bots.valuation", "bots.agents", "bots.search", "bots.beliefs")
PROTEGES: tuple[str, ...] = (
    "engine/",
    "contracts/",
    "docs/sources_v9/",
)
# Budget temps du palier x1 : 1,5 s par partie à 4 joueurs sous CPython, sur la machine de référence.
# Le test tolère une machine trois fois plus lente ; le nombre de parties déroulées, lui, est exact.
CIBLE_4J_S: float = 1.5
MARGE_MACHINE: float = 3.0
PLAFOND_DEROULEMENTS_4J: int = 1200


def _cercle(n: int, k: int = 0, avec: str | None = None) -> tuple[str, ...]:
    """k-ième cercle à n joueurs (parmi ceux qui comptent le Peuple `avec`, s'il est donné)."""
    pool = [c.peuples for c in ALL_197_CIRCLES if c.n_players == n and (avec is None or avec in c.peuples)]
    return pool[k % len(pool)]


def _ouvrir_etape2(st: GameState) -> None:
    """Droits de pose figés à l'entrée de l'Étape 2, comme le fait le moteur."""
    n = st.config.n_players
    st.etape = "2_POSE"
    st.wave1_available = [st.hands[s] >= 1 for s in range(n)]
    st.wave2_available = [st.hands[s] >= 2 for s in range(n)]
    st.wave = 1


# =====================================================================================
# 1. Cloisonnement du barème
# =====================================================================================


def test_cloisonnement_ast_strict() -> None:
    """Ni barème ni bots historiques, aucun numéro de tuile, aucune dépendance hors moteur et stdlib."""
    src = SOURCE.read_text(encoding="utf-8")
    tree = ast.parse(src, filename=SOURCE.as_posix())
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0, "import relatif interdit"
            base = node.module or ""
            modules.add(base)
            modules.update(f"{base}.{alias.name}" for alias in node.names)
    # Seule exception : le savoir commun sur les Présages et Cartes à l'essai, qui ne lit que l'état ou l'observation
    modules = {m for m in modules if m != "bots.presages" and not m.startswith("bots.presages.")}
    for mod in modules:
        assert not any(mod == c or mod.startswith(c + ".") for c in CLOISONNES), mod
        assert mod.split(".")[0] != "bots", f"la 3e famille n'importe rien du paquet bots : {mod}"
    racines = {mod.split(".")[0] for mod in modules}
    assert racines - set(sys.stdlib_module_names) - {"__future__"} == {"engine"}

    # Aucun import détourné
    noms = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}
    noms |= {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert not noms & {"__import__", "import_module", "importlib", "exec", "eval", "compile"}

    # Aucun numéro de tuile : ni dans une constante chaîne, ni même dans un commentaire
    tuile = re.compile(r"#\d\d")
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            assert tuile.search(node.value) is None, node.lineno
    assert tuile.search(src) is None

    # Aucun objet du module ne vient d'un fichier cloisonné
    for nom, obj in vars(famille3).items():
        assert getattr(obj, "__module__", "") not in CLOISONNES, nom

    # Encodage du dépôt : UTF-8 sans BOM, fins de ligne LF
    brut = SOURCE.read_bytes()
    assert not brut.startswith(b"\xef\xbb\xbf") and b"\r" not in brut


# =====================================================================================
# 2. Étanchéité à l'information cachée
# =====================================================================================


def _autre_tirage_cache(st: GameState, moi: int, graine: int) -> GameState:
    """Même observation pour `moi`, autre réalité : les pièces des paravents fermés des autres
    sièges sont rebattues avec celles du sac, et leurs dés relancés."""
    cfg = st.config
    st2 = st.clone()
    rnd = random.Random(graine)
    caches = [
        s
        for s in range(cfg.n_players)
        if s != moi
        and st2.seat_draws[s].drawn_piece is not None
        and not (st2.tisseur_actif_debut_tour and cfg.peuples[s] in (PEUPLE_ENTITES, PEUPLE_INSECTES))
    ]

    def tenable(bp: BagPiece) -> bool:
        if bp.kind == PIECE_KIND_MINI_TUILE:
            return True
        ms = cfg.seat_of(bp.peuple or "")
        return bp.kind == PIECE_KIND_MACHINE and ms is not None and not st2.rayons[ms].est_rase

    reserve: list[BagPiece] = [bp for bp in st2.bag if tenable(bp)]
    for s in caches:
        piece = st2.seat_draws[s].drawn_piece
        assert piece is not None
        reserve.append(piece)
    rnd.shuffle(reserve)
    st2.bag = [bp for bp in st2.bag if not tenable(bp)]
    for ts in st2.tiles.values():
        if ts.drawn_by_seat in caches:
            ts.drawn_by_seat = None
    for s in caches:
        piece = reserve.pop()
        sd = st2.seat_draws[s]
        sd.drawn_piece = piece
        if piece.kind == PIECE_KIND_MACHINE:
            d1, d2 = rnd.randint(1, 6), rnd.randint(1, 6)
            sd.dice = (d1, d2) if cfg.peuples[s] == PEUPLE_OISEAUX else (d1,)
        else:
            sd.dice = ()
            tid = next(t for t in cfg.active_tiles if CATALOG_30_TILES[t].bag_piece == piece.subtype)
            st2.tiles[tid].drawn_by_seat = s
    st2.bag.extend(reserve)
    return st2


def test_etancheite_a_l_information_cachee() -> None:
    """Jetons et dés cachés des partenaires changés, observation du siège identique : même décision.

    Couvre la 1re vague, la 2e vague, le choix « En réflexion », le dé des Oiseaux et la passe de
    confirmation, de 3 à 6 joueurs.
    """
    examens = 0
    realites_differentes = 0
    des_examines = 0
    for idx, (n, diff) in enumerate(((3, "NORMAL"), (4, "DIFFICILE"), (5, "NORMAL"), (6, "DIFFICILE"))):
        peuples = _cercle(n, 3 * idx + 1, avec=PEUPLE_OISEAUX)
        graine = 500 + idx
        st = GameState(GameConfig(peuples=peuples, difficulty=diff))
        run_step1_ecoute(st, GameScenario.generate(4100 + idx))
        _ouvrir_etape2(st)
        cfg = st.config

        # --- 1re vague ---
        poses1: dict[int, Action] = {}
        for moi in cfg.universal_seats:
            if not st.wave1_available[moi]:
                continue
            legal = list_legal_wave_actions(st, moi, wave=1)
            obs = st.make_observation(moi)
            ref = RolloutAgent(graine).choose_wave_action(obs, legal, wave=1)
            assert ref in legal
            for g in range(2):
                st2 = _autre_tirage_cache(st, moi, 100 * idx + 10 * moi + g)
                assert audit_invariants(st2) == []
                obs2 = st2.make_observation(moi)
                assert obs2 == obs
                realites_differentes += st2.canonical_snapshot() != st.canonical_snapshot()
                assert RolloutAgent(graine).choose_wave_action(obs2, legal, wave=1) == ref
                examens += 1
            poses1[moi] = ref
        resolve_wave_simultaneous(st, poses1, wave=1)
        st.wave = 2

        # --- 2e vague et choix « En réflexion » ---
        poses2: dict[int, Action] = {}
        for moi in cfg.universal_seats:
            if not st.wave2_available[moi]:
                continue
            legal = list_legal_wave_actions(st, moi, wave=2)
            obs = st.make_observation(moi)
            agent = RolloutAgent(graine)
            ref = agent.choose_wave_action(obs, legal, wave=2)
            verrou = agent.choose_wave2_lock(obs, ref, legal)
            for g in range(2):
                st2 = _autre_tirage_cache(st, moi, 7000 + 100 * idx + 10 * moi + g)
                obs2 = st2.make_observation(moi)
                assert obs2 == obs
                realites_differentes += st2.canonical_snapshot() != st.canonical_snapshot()
                jumeau = RolloutAgent(graine)
                assert jumeau.choose_wave_action(obs2, legal, wave=2) == ref
                assert jumeau.choose_wave2_lock(obs2, ref, legal) == verrou
                examens += 1
            poses2[moi] = ref

        # --- Passe de confirmation et dé des Oiseaux (poses provisoires publiques) ---
        provisoires = tuple((s, poses2[s]) for s in cfg.universal_seats if s in poses2)
        for moi in poses2:
            legal = list_legal_wave_actions(st, moi, wave=2)
            obs = dataclass_replace(st.make_observation(moi), tentative_wave2=provisoires)
            ref = RolloutAgent(graine).choose_wave_action(obs, legal, wave=2)
            st2 = _autre_tirage_cache(st, moi, 9000 + 100 * idx + moi)
            obs2 = dataclass_replace(st2.make_observation(moi), tentative_wave2=provisoires)
            assert obs2 == obs
            assert RolloutAgent(graine).choose_wave_action(obs2, legal, wave=2) == ref
            examens += 1
        so = cfg.seat_of(PEUPLE_OISEAUX)
        assert so is not None
        sd = st.seat_draws[so]
        if sd.drawn_piece is not None and len(sd.dice) == 2:
            des = (sd.dice[0], sd.dice[1])
            for vue_des_poses in ((), provisoires):
                obs = dataclass_replace(st.make_observation(so), tentative_wave2=vue_des_poses)
                ref_de = RolloutAgent(graine).choose_oiseaux_die(obs, sd.drawn_piece, des)
                assert ref_de in (0, 1)
                st2 = _autre_tirage_cache(st, so, 9500 + idx)
                obs2 = dataclass_replace(st2.make_observation(so), tentative_wave2=vue_des_poses)
                assert obs2 == obs
                assert RolloutAgent(graine).choose_oiseaux_die(obs2, sd.drawn_piece, des) == ref_de
                des_examines += des[0] != des[1]
                examens += 1
    assert examens >= 60
    assert realites_differentes >= examens // 2
    assert des_examines >= 2


def test_decision_fonction_de_la_seule_observation() -> None:
    """Sans mémoire : la décision ne dépend ni de l'ordre des appels ni du prolongement de campagne."""
    st = GameState(GameConfig(peuples=_cercle(4, 5), difficulty="NORMAL"))
    run_step1_ecoute(st, GameScenario.generate(77))
    _ouvrir_etape2(st)
    sieges = st.config.universal_seats
    vues = {s: (st.make_observation(s), list_legal_wave_actions(st, s, wave=1)) for s in sieges}
    un_seul = RolloutAgent(9)
    dans_l_ordre = [un_seul.choose_wave_action(*vues[s], wave=1) for s in sieges]
    a_rebours = {s: un_seul.choose_wave_action(*vues[s], wave=1) for s in reversed(sieges)}
    isoles = [RolloutAgent(9).choose_wave_action(*vues[s], wave=1) for s in sieges]
    assert dans_l_ordre == [a_rebours[s] for s in sieges] == isoles

    # Une campagne prolonge la partie après une fin anticipée : la décision reste la même
    obs, legal = vues[sieges[0]]
    prolongee = dataclass_replace(obs, config=dataclass_replace(obs.config, continue_after_triomphe=True))
    assert RolloutAgent(9).choose_wave_action(prolongee, legal, wave=1) == isoles[0]


# =====================================================================================
# 3. Déterminisme et invariance chirale / rotationnelle (0.000) sur les 5 phases de décision
# =====================================================================================


class _Greffier:
    """Joue comme l'agent qu'il enveloppe et note chaque décision sans numéro de siège.

    Les coups légaux sont listés par le moteur dans l'ordre universel des Peuples : le rang du coup
    choisi dans sa liste est donc le même sur une table tournée ou retournée.
    """

    def __init__(self, agent: Any) -> None:
        self.agent = agent
        self.journal: list[tuple[int, str, str, int, int]] = []

    def _noter(self, obs: PlayerObservation, phase: str, rang: int, nb: int) -> None:
        self.journal.append((obs.tour, phase, obs.observer_peuple, rang, nb))

    def choose_wave_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int) -> Action:
        a = self.agent.choose_wave_action(obs, legal_actions, wave=wave)
        phase = "VAGUE_1" if wave == 1 else ("CONFIRMATION" if obs.tentative_wave2 else "VAGUE_2")
        self._noter(obs, phase, legal_actions.index(a), len(legal_actions))
        return a

    def choose_wave2_lock(self, obs: PlayerObservation, chosen_action: Action, legal_actions: tuple[Action, ...]) -> bool:
        verrou = self.agent.choose_wave2_lock(obs, chosen_action, legal_actions)
        self._noter(obs, "REFLEXION", int(verrou), 2)
        return verrou

    def choose_oiseaux_die(self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]) -> int:
        k = self.agent.choose_oiseaux_die(obs, piece, dice)
        self._noter(obs, "DE_OISEAUX", k, 2 if dice[0] != dice[1] else 1)
        return k

    def choose_order(self, obs: PlayerObservation, context: str, items: tuple[str, ...]) -> tuple[str, ...]:
        ordre = self.agent.choose_order(obs, context, items)
        self._noter(obs, "ENGAGEMENT", items.index(ordre[0]), len(items))
        return ordre

    def choose_option(self, obs: PlayerObservation, context: str, tile_id: str, options: tuple[Action, ...]) -> Action:
        a = self.agent.choose_option(obs, context, tile_id, options)
        phase = "ENGAGEMENT" if context.startswith("STEP4A") else "MISE_EN_JEU"
        self._noter(obs, phase, options.index(a), len(options))
        return a

    def choose_accalmie_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> Action:
        a = self.agent.choose_accalmie_action(obs, legal_actions)
        self._noter(obs, "ACCALMIE", legal_actions.index(a), len(legal_actions))
        return a


_Partie = tuple[GameResult, tuple[tuple[int, str, str, int, int], ...], float, int, int]


@lru_cache(maxsize=64)
def _partie_b6(peuples: tuple[str, ...], difficulte: str, graine_tirages: int, graine_bot: int) -> _Partie:
    """Partie complète de `B6_ROLLOUT`, invariants du moteur vérifiés à chaque pas.

    Rend le résultat, le journal des décisions, la durée, le nombre de parties déroulées et le
    nombre de décisions que l'état reconstruit n'a pas retrouvées.
    """
    agent = make_agent("B6_ROLLOUT", bot_seed=graine_bot)
    assert isinstance(agent, RolloutAgent)
    greffier = _Greffier(agent)
    st = GameState(GameConfig(peuples=peuples, difficulty=difficulte))
    t0 = time.perf_counter()
    res = play_game(st, GameScenario.generate(graine_tirages), greffier, check_invariants=True)
    duree = time.perf_counter() - t0
    assert audit_invariants(st) == []
    assert_assaut_pauses_valid(st)
    return (res, tuple(greffier.journal), duree, agent.parties_deroulees, agent.decisions_non_retrouvees)


# Une table par taille, chacune avec les Oiseaux (dé) ; difficulté alternée
_TABLES_SYMETRIE: tuple[tuple[int, int, str], ...] = ((3, 2, "NORMAL"), (4, 9, "DIFFICILE"), (5, 4, "NORMAL"), (6, 1, "DIFFICILE"))


def _orientations(n: int, k: int) -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
    """Cercle direct, cercle miroir et cercle tourné d'un cran."""
    avec_oiseaux = [c.circle_id for c in ALL_197_CIRCLES if c.n_players == n and PEUPLE_OISEAUX in c.peuples]
    cid = avec_oiseaux[k % len(avec_oiseaux)]
    direct, miroir = (oc.peuples for oc in ALL_394_ORIENTED_CIRCLES if oc.circle_id == cid)
    return (direct, miroir, direct[1:] + direct[:1])


def test_determinisme() -> None:
    """Mêmes graines, même partie, décision par décision ; une autre graine de bot change la partie."""
    direct = _orientations(4, 9)[0]
    _partie_b6.cache_clear()
    une = _partie_b6(direct, "DIFFICILE", 6101, 78)
    _partie_b6.cache_clear()
    deux = _partie_b6(direct, "DIFFICILE", 6101, 78)
    assert une[0] == deux[0] and une[1] == deux[1] and une[3] == deux[3]
    autre_graine = _partie_b6(direct, "DIFFICILE", 6101, 79)
    assert autre_graine[1] != une[1]
    autres_tirages = _partie_b6(direct, "DIFFICILE", 6102, 78)
    assert autres_tirages[1] != une[1]


def test_invariance_chirale_et_rotationnelle_sur_les_5_phases() -> None:
    """Cercle direct, miroir et tourné : même résultat (0.000) et mêmes décisions, phase par phase.

    Les cinq phases de décision doivent toutes avoir été rencontrées avec un vrai choix : 1re vague,
    2e vague, confirmation / dé des Oiseaux, ciblage d'Engagement / Éclosion, Accalmie.
    """
    phases_vues: set[str] = set()
    for idx, (n, k, diff) in enumerate(_TABLES_SYMETRIE):
        direct, miroir, tourne = _orientations(n, k)
        assert set(direct) == set(miroir) == set(tourne) and direct != miroir and direct != tourne
        # À 6 joueurs, la plus longue : direct et miroir seulement
        cercles = (direct, miroir) if n == 6 else (direct, miroir, tourne)
        parties = [_partie_b6(p, diff, 6100 + idx, 77 + idx) for p in cercles]
        ref = parties[0]
        for autre in parties[1:]:
            assert autre[0] == ref[0], (n, ref[0], autre[0])
            assert autre[1] == ref[1], (n, "journal des décisions")
            assert autre[3] == ref[3], (n, "parties déroulées")
        phases_vues |= {phase for _tour, phase, _peuple, _rang, nb in ref[1] if nb >= 2}
        assert ref[4] == 0, "décision non retrouvée dans l'état reconstruit"
    attendues = {"VAGUE_1", "VAGUE_2", "CONFIRMATION", "DE_OISEAUX", "ENGAGEMENT", "ACCALMIE"}
    assert attendues <= phases_vues, attendues - phases_vues


# =====================================================================================
# 4. Sanité de performance et de niveau (5e épreuve de contrôle)
# =====================================================================================


def test_sanite_de_performance_et_de_niveau() -> None:
    """Échantillon de parties complètes, de 3 à 6 joueurs, en NORMAL et en DIFFICILE.

    `B6_ROLLOUT` les termine sans erreur d'invariant, dans son budget, et bat nettement
    `B0_UNIFORME` (le joueur aléatoire) et `B1_DEBUTANT` sur les mêmes tables et les mêmes tirages.
    """
    plan: list[tuple[tuple[str, ...], str, int, int]] = []
    for idx, (n, k, diff) in enumerate(_TABLES_SYMETRIE):
        direct = _orientations(n, k)[0]
        plan.append((direct, diff, 6100 + idx, 77 + idx))  # déjà jouée par l'épreuve de symétrie
        plan.append((_cercle(n, 5 + idx), "DIFFICILE" if diff == "NORMAL" else "NORMAL", 6200 + idx, 177 + idx))
    assert {len(p[0]) for p in plan} == {3, 4, 5, 6}
    assert {(len(p[0]), p[1]) for p in plan} == {(n, d) for n in (3, 4, 5, 6) for d in ("NORMAL", "DIFFICILE")}

    foret: dict[str, list[float]] = {"B6_ROLLOUT": [], "B0_UNIFORME": [], "B1_DEBUTANT": []}
    for peuples, diff, graine_tirages, graine_bot in plan:
        res, _journal, duree, deroulements, non_retrouvees = _partie_b6(peuples, diff, graine_tirages, graine_bot)
        palets = 11 * len(peuples)
        assert res.outcome == OUTCOME_DECOMPTE_FINAL or res.tour_fin < 7
        assert 0 <= res.score_final <= palets and 1 <= res.tour_fin <= 7
        assert non_retrouvees == 0
        foret["B6_ROLLOUT"].append(100.0 * res.score_final / palets)
        if len(peuples) == 4:
            assert deroulements <= PLAFOND_DEROULEMENTS_4J, deroulements
            assert duree <= CIBLE_4J_S * MARGE_MACHINE, f"{duree:.2f} s pour une partie à 4 joueurs"
        for kind in ("B0_UNIFORME", "B1_DEBUTANT"):
            st, ag = make_game_setup(peuples, diff, kind, bot_seed=graine_bot)
            autre = play_game(st, GameScenario.generate(graine_tirages), ag, check_invariants=False)
            foret[kind].append(100.0 * autre.score_final / palets)

    def moyenne(xs: list[float]) -> float:
        return sum(xs) / len(xs)

    nb = len(plan)
    for kind in ("B0_UNIFORME", "B1_DEBUTANT"):
        ecart = moyenne(foret["B6_ROLLOUT"]) - moyenne(foret[kind])
        gagnees = sum(a > b for a, b in zip(foret["B6_ROLLOUT"], foret[kind], strict=True))
        assert ecart >= 10.0, f"B6_ROLLOUT - {kind} = {ecart:+.1f} points de forêt"
        assert gagnees >= nb - 2, f"{gagnees}/{nb} parties gagnées contre {kind}"


# =====================================================================================
# 5. Non-régression de l'existant et enregistrement minimal des profils
# =====================================================================================


def test_fichiers_proteges_identiques_a_origin_main() -> None:
    """`docs/sources_v9/` toujours scellé face à `archive/v1.0-rc` ; gel de `engine/`/`contracts/` vérifié sur le socle `archive/v1.0-rc`."""
    git = shutil.which("git")
    if git is None:
        pytest.skip("git indisponible")
    base_ref = "archive/v1.0-rc"
    ref = subprocess.run(
        [git, "rev-parse", "--verify", "--quiet", base_ref], cwd=RACINE, capture_output=True, text=True, check=False
    )
    if ref.returncode != 0:
        base_ref = "origin/main"
        ref = subprocess.run(
            [git, "rev-parse", "--verify", "--quiet", base_ref], cwd=RACINE, capture_output=True, text=True, check=False
        )
        if ref.returncode != 0:
            pytest.skip("référence archive/v1.0-rc et origin/main absentes de ce clone")

    diff_sealed = subprocess.run(
        [git, "diff", "--stat", base_ref, "--", "docs/sources_v9/"],
        cwd=RACINE,
        capture_output=True,
        text=True,
        check=False,
    )
    assert diff_sealed.returncode == 0, diff_sealed.stderr
    assert diff_sealed.stdout.strip() == "", diff_sealed.stdout

    branch = subprocess.run(
        [git, "rev-parse", "--abbrev-ref", "HEAD"], cwd=RACINE, capture_output=True, text=True, check=True
    ).stdout.strip()
    head_sha = subprocess.run(
        [git, "rev-parse", "HEAD"], cwd=RACINE, capture_output=True, text=True, check=True
    ).stdout.strip()
    if branch == "main" and head_sha == ref.stdout.strip():
        diff = subprocess.run(
            [git, "diff", "--stat", base_ref, "--", *PROTEGES], cwd=RACINE, capture_output=True, text=True, check=False
        )
        assert diff.returncode == 0, diff.stderr
        assert diff.stdout.strip() == "", diff.stdout


def test_enregistrement_minimal_des_trois_profils() -> None:
    assert FAMILLE3_KINDS == ("B6_ROLLOUT", "B6_ROLLOUT_X2", "B6_ROLLOUT_X4")
    assert [FAMILLE3_BUDGETS[k] for k in FAMILLE3_KINDS] == [1, 2, 4]
    for kind in FAMILLE3_KINDS:
        assert kind in AGENT_KINDS
        agent = make_agent(kind, bot_seed=3)
        # Même code pour les trois paliers : seul le multiplicateur de budget diffère
        assert type(agent) is RolloutAgent
        assert agent.budget == FAMILLE3_BUDGETS[kind]
        assert vars(agent).keys() == vars(make_agent("B6_ROLLOUT", bot_seed=3)).keys()
    with pytest.raises(ValueError):
        make_agent("B6_ROLLOUT_X8")
    assert "B6_INCONNU" not in AGENT_KINDS

    # Arbitrage 1A Porte 0 : les 3 profils sont officiellement énumérés dans AGENT_KINDS
    assert tuple(AGENT_KINDS) == panel.AGENT_KINDS
    assert len(AGENT_KINDS) == len(panel.AGENT_KINDS) and AGENT_KINDS[-1] == panel.AGENT_KINDS[-1]
    assert all(k in AGENT_KINDS for k in panel.AGENT_KINDS)
    assert set(FAMILLE3_KINDS) <= set(panel.AGENT_KINDS)
    assert isinstance(make_agent("B3_ATTENTIF", bot_seed=1), type(panel.make_agent("B3_ATTENTIF", bot_seed=1)))

    st, agent = make_game_setup(("M", "R", "O"), "DIFFICILE", "B6_ROLLOUT_X2", bot_seed=5, continue_after_triomphe=True)
    assert isinstance(agent, RolloutAgent) and agent.budget == 2 and agent.bot_seed == 5
    assert st.config.difficulty == "DIFFICILE" and st.config.continue_after_triomphe

    # Le labo transmet aux trois profils l'objectif de fin anticipée demandé
    assert set(FAMILLE3_KINDS) <= campagne_labo._KINDS_WITH_OBJECTIVE


def test_le_budget_est_le_seul_ecart_entre_paliers() -> None:
    """Sur une même décision, x2 et x4 déroulent plus de parties, dans la limite de leur budget."""
    st = GameState(GameConfig(peuples=_cercle(5, 7), difficulty="NORMAL"))
    run_step1_ecoute(st, GameScenario.generate(31))
    _ouvrir_etape2(st)
    moi = st.config.universal_seats[0]
    obs = st.make_observation(moi)
    legal = list_legal_wave_actions(st, moi, wave=1)
    assert len(legal) >= 5
    deroulees: list[int] = []
    for kind in FAMILLE3_KINDS:
        agent = make_agent(kind, bot_seed=11)
        assert isinstance(agent, RolloutAgent)
        assert agent.choose_wave_action(obs, legal, wave=1) in legal
        assert agent.parties_deroulees <= famille3.BUDGET_POSE * agent.budget
        deroulees.append(agent.parties_deroulees)
    assert 0 < deroulees[0] < deroulees[1] < deroulees[2]
    temoin = RolloutAgent(11, budget=0)
    assert temoin.choose_wave_action(obs, legal, wave=1) in legal and temoin.parties_deroulees == 0


def test_trois_objectifs_de_fin_anticipee() -> None:
    """Contrat standard `objective=` : sans bonus, avec bonus, fin anticipée prioritaire (et seuil)."""
    for objectif in ObjectiveMode:
        agent = make_agent("B6_ROLLOUT", bot_seed=2, objective=objectif, target_ratio=0.5)
        assert isinstance(agent, RolloutAgent) and agent.objectif == objectif.value
    assert RolloutAgent(1).objectif == ObjectiveMode.EQUILIBRE.value
    with pytest.raises(ValueError):
        RolloutAgent(1, objective="GAGNER")

    cfg = GameConfig(peuples=("M", "R", "O", "H"))
    table = famille3._table(cfg)

    def issue(score: int, outcome: str, tour: int) -> GameResult:
        return GameResult(outcome, tour, score, score, 0, 44 - score, 0, 0, 0, 0, score / 44.0)

    decompte, sommeil = issue(30, OUTCOME_DECOMPTE_FINAL, 7), issue(30, OUTCOME_TRIOMPHE_SOMMEIL, 4)
    petite_fin = issue(12, OUTCOME_TRIOMPHE_SOMMEIL, 6)
    u = table.utilite
    # Sans bonus : seul le score officiel compte
    assert u(decompte, "CONSERVATION_PURE", 0.65) == u(sommeil, "CONSERVATION_PURE", 0.65) == 3000
    # Avec bonus : 5 points de forêt pour une fin anticipée, le score reste premier
    assert u(sommeil, "EQUILIBRE", 0.65) - u(decompte, "EQUILIBRE", 0.65) == 5 * 44
    assert u(decompte, "EQUILIBRE", 0.65) > u(petite_fin, "EQUILIBRE", 0.65)
    # Prioritaire : toute fin anticipée passe devant tout Décompte du Tour 7
    assert u(petite_fin, "TRIOMPHE_PRIORITAIRE", 0.65) > u(issue(44, OUTCOME_DECOMPTE_FINAL, 7), "TRIOMPHE_PRIORITAIRE", 0.65)
    assert u(sommeil, "TRIOMPHE_PRIORITAIRE", 0.65) > u(petite_fin, "TRIOMPHE_PRIORITAIRE", 0.65)
    # Seuil de réussite
    assert u(decompte, "SEUIL", 0.65) > u(issue(28, OUTCOME_DECOMPTE_FINAL, 7), "SEUIL", 0.65) + 4400 - 300

    # Les trois objectifs jouent une partie de campagne (prolongée après une fin anticipée)
    for idx, objectif in enumerate(
        (ObjectiveMode.CONSERVATION_PURE, ObjectiveMode.EQUILIBRE, ObjectiveMode.TRIOMPHE_PRIORITAIRE)
    ):
        st = GameState(GameConfig(peuples=_cercle(3, 4), difficulty="NORMAL", continue_after_triomphe=True))
        agent = make_agent("B6_ROLLOUT", bot_seed=40 + idx, objective=objectif)
        res = play_game(st, GameScenario.generate(8100), agent, check_invariants=True)
        assert res.outcome == OUTCOME_DECOMPTE_FINAL and res.tour_fin == 7
        assert isinstance(agent, RolloutAgent) and agent.decisions_non_retrouvees == 0


# =====================================================================================
# Garde-fous de construction
# =====================================================================================


def test_mondes_caches_compatibles_avec_l_observation() -> None:
    """Chaque monde tiré respecte la conservation des pièces et rend au siège la même observation."""
    mondes_examines = 0
    for idx, n in enumerate((3, 4, 5, 6)):
        st = GameState(GameConfig(peuples=_cercle(n, 2 * idx + 3), difficulty="NORMAL" if idx % 2 else "DIFFICILE"))
        run_step1_ecoute(st, GameScenario.generate(5200 + idx))
        _ouvrir_etape2(st)
        cfg = st.config
        for vague in (1, 2):
            for moi in cfg.universal_seats:
                obs = st.make_observation(moi)
                table = famille3._table(obs.config)
                base = famille3._etat_de_base(obs, table)
                sieges = famille3._sieges_caches(obs, table)
                pieces = famille3._pieces_possibles(base, table)
                # La réalité fait partie des mondes possibles
                assert sieges == [s for s in cfg.universal_seats if s != moi and st.seat_draws[s].drawn_piece is not None]
                assert all(st.seat_draws[s].drawn_piece in pieces for s in sieges)
                assert st.seat_draws[moi].drawn_piece not in pieces
                croyance = famille3._Croyance(base, table, sieges, pieces, {}, avec_indices=vague == 2)
                hasard = famille3._Hasard(1000 * idx + 10 * moi + vague)
                tirages: set[tuple[Any, ...]] = set()
                for _ in range(8):
                    caches = croyance.tirer(hasard)
                    assert [s for s, _piece, _des in caches] == sieges
                    assert len({piece for _s, piece, _des in caches}) == len(caches)
                    for s, piece, des in caches:
                        attendu = 0 if piece.kind != PIECE_KIND_MACHINE else (2 if cfg.peuples[s] == PEUPLE_OISEAUX else 1)
                        assert len(des) == attendu and all(1 <= d <= 6 for d in des)
                    sim = base.clone_fast()
                    famille3._cacher(sim, table, caches)
                    assert audit_invariants(sim) == []
                    vue = dataclass_replace(sim.make_observation(moi), config=obs.config, public_history=obs.public_history)
                    assert vue == obs
                    tirages.add(tuple(caches))
                    mondes_examines += 1
                assert len(tirages) >= 2 or not sieges
            if vague == 1:
                # Passer en 2e vague : chaque siège joue la pose de sa politique de déroulement
                pol = famille3._Politique(famille3._table(cfg))
                pol.semer(17 + idx)
                poses = {
                    s: pol.pose(st, s, 1, list_legal_wave_actions(st, s, wave=1))
                    for s in cfg.universal_seats
                    if st.wave1_available[s]
                }
                resolve_wave_simultaneous(st, poses, wave=1)
                st.wave = 2
    assert mondes_examines >= 200


class _PolitiqueSeule:
    """Fait jouer par le moteur officiel la politique de déroulement, lue sur l'état réel de la partie."""

    def __init__(self, st: GameState, pol: Any) -> None:
        self.st = st
        self.pol = pol

    def choose_wave_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int) -> Action:
        return self.pol.pose(self.st, obs.observer_seat, wave, legal_actions)

    def choose_oiseaux_die(self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]) -> int:
        return self.pol.de(self.st, obs.observer_seat)

    def _choix(self, obs: PlayerObservation, genre: str, contexte: str, tuile: str, options: tuple[Any, ...]) -> Any:
        return self.pol.choix_req(
            self.st,
            DecisionRequest(
                0,
                obs.observer_seat,
                f"CONCERTATION_{genre}",
                self.st.etape,
                contexte,
                tile_id=tuile,
                options=options,
            ),
        )

    def choose_order(self, obs: PlayerObservation, context: str, items: tuple[str, ...]) -> tuple[str, ...]:
        return self._choix(obs, "ORDER", context, "", (items, (items[1], items[0])))

    def choose_option(self, obs: PlayerObservation, context: str, tile_id: str, options: tuple[Action, ...]) -> Action:
        return self._choix(obs, "OPTION", context, tile_id, options)

    def choose_accalmie_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> Action:
        return self._choix(obs, "ACCALMIE", "STEP5A_ACCALMIE", "", legal_actions)


def test_deroulement_fidele_au_moteur_officiel() -> None:
    """Le déroulement interne suit `play_game` : même état après chaque Étape 2, même fin de partie.

    La convention de confirmation est coupée pour cette comparaison : la partie officielle jouée par
    la politique seule n'a pas de passe de confirmation.
    """
    fins_anticipees = 0
    for idx in range(60):
        n = 3 + idx % 4
        cfg_reelle = GameConfig(peuples=_cercle(n, 3 * idx), difficulty="NORMAL" if idx % 3 else "DIFFICILE")
        table = famille3._table(cfg_reelle)
        avenir = GameScenario.generate(9100 + idx)

        # (a) déroulement interne, pas à pas, à côté de l'Étape 2 jouée par le moteur lui-même
        interne = GameState(table.cfg).clone_fast()
        moteur = interne.clone_fast()
        pol_a, pol_b = famille3._Politique(table), famille3._Politique(table)
        pol_a.semer(41 + idx)
        pol_b.semer(41 + idx)
        while interne.result is None:
            run_step1_ecoute(interne, avenir)
            run_step1_ecoute(moteur, avenir)
            famille3._vague1(interne, pol_a, {})
            famille3._vague2(interne, pol_a, {}, None, convenir=False)
            run_step2_pose_et_revelation(moteur, famille3._Adaptateur(moteur, pol_b, {}, {}, None))
            init_turn_cursor(moteur, "STEP3_INIT")
            assert interne.canonical_snapshot() == moteur.canonical_snapshot()
            famille3._fin_de_tour(interne, pol_a)
            famille3._fin_de_tour(moteur, pol_b)
            assert interne.canonical_snapshot() == moteur.canonical_snapshot()
            assert audit_invariants(interne) == []
        assert interne.result == moteur.result

        # (b) la même partie par le moteur officiel, de bout en bout
        officielle = GameState(table.cfg)
        pol_c = famille3._Politique(table)
        pol_c.semer(41 + idx)
        res = play_game(officielle, avenir, _PolitiqueSeule(officielle, pol_c), check_invariants=True)
        assert res == interne.result
        assert officielle.canonical_snapshot()[:-1] == interne.canonical_snapshot()[:-1]
        fins_anticipees += res.tour_fin < 7
    assert fins_anticipees >= 1, "aucune fin anticipée dans l'échantillon : l'arrêt officiel n'est pas exercé"


def test_convention_de_table_et_coups_legaux() -> None:
    """La convention pour bâtir à deux ne produit que des poses légales et suit l'ordre universel."""
    cfg = GameConfig(peuples=_cercle(4, 6))
    table = famille3._table(cfg)
    st = GameState(table.cfg).clone_fast()
    run_step1_ecoute(st, GameScenario.generate(3))
    _ouvrir_etape2(st)
    st.wave = 2
    a, b, c, d = table.sieges
    tuiles = [t for t in cfg.active_tiles if st.tiles[t].status == STATUS_A_CONSTRUIRE]
    foret = next(x for x in list_legal_wave_actions(st, c, wave=2) if x[0] == "FORET")

    # Un ouvreur seul, deux pions sans engagement : le premier dans l'ordre universel le rejoint
    poses: dict[int, Action] = {a: ("TUILE", tuiles[1], False), b: foret, c: foret, d: foret}
    famille3._apparier(st, poses, [b, c], frozenset())
    assert poses == {a: ("TUILE", tuiles[1], False), b: ("TUILE", tuiles[1], False), c: foret, d: foret}

    # Deux ouvreurs seuls, personne de libre : ils se regroupent sur la première tuile dans l'ordre canonique
    poses = {a: ("TUILE", tuiles[2], False), b: ("TUILE", tuiles[0], False), c: foret, d: foret}
    famille3._apparier(st, poses, [], frozenset())
    assert poses[a] == poses[b] == ("TUILE", tuiles[0], False)

    # Un choix définitif ne bouge pas : c'est l'autre ouvreur qui vient
    poses = {a: ("TUILE", tuiles[2], False), b: ("TUILE", tuiles[0], False), c: foret, d: foret}
    famille3._apparier(st, poses, [], frozenset({a}))
    assert poses[a] == poses[b] == ("TUILE", tuiles[2], False)

    # Paire déjà formée : rien ne change
    poses = {a: ("TUILE", tuiles[0], False), b: ("TUILE", tuiles[0], False), c: foret, d: foret}
    famille3._apparier(st, poses, [c, d], frozenset())
    assert poses[c] == poses[d] == foret

    # Même lecture par la partie réelle : poses provisoires publiques et sièges En réflexion
    attendues = famille3._convention(st, table, {a: ("TUILE", tuiles[1], False), b: foret, c: foret, d: foret}, frozenset({b}))
    assert attendues[c] == ("TUILE", tuiles[1], False) and attendues[b] == foret and attendues[d] == foret

    # En partie simulée, toute pose issue de la politique et de la convention est légale
    for idx in range(6):
        n = 3 + idx % 4
        table = famille3._table(GameConfig(peuples=_cercle(n, 5 * idx + 1)))
        sim = GameState(table.cfg).clone_fast()
        pol = famille3._Politique(table)
        pol.semer(900 + idx)
        avenir = GameScenario.generate(600 + idx)
        while sim.result is None:
            run_step1_ecoute(sim, avenir)
            famille3._vague1(sim, pol, {})
            sim.wave = 2
            poses = {}
            libres: list[int] = []
            legales: dict[int, tuple[Action, ...]] = {}
            for s in table.sieges:
                if sim.wave2_available[s]:
                    legales[s] = list_legal_wave_actions(sim, s, wave=2)
                    poses[s] = pol.pose(sim, s, 2, legales[s])
                    if pol.famille in famille3._FAMILLES_LIBRES:
                        libres.append(s)
            famille3._apparier(sim, poses, libres, frozenset())
            assert all(poses[s] in legales[s] for s in poses)
            famille3._vague2(sim, pol, poses, None, convenir=False)
            famille3._fin_de_tour(sim, pol)


def test_variantes_de_regles_du_labo() -> None:
    """Les curseurs du labo ne cassent rien : jeu v1.0-rc5, constructions à l'Étape 3, sondes, bornes."""
    variantes: tuple[dict[str, Any], ...] = (
        dict(JEU_RC5),
        {**JEU_RC5, "build_wave2_only": False, "build_end_of_turn": False},
        {"wave2_confirm_pass": False, "preplan_wave2": True},
        {"early_oiseaux_die": True, "oiseaux_prechoix_vague2": False},
        {"auto_order_same_player": False, "parade_couche": "toute", "continue_after_triomphe": True},
        {"open_paravents_bound": True, "disable_triomphe": True},
    )
    for idx, options in enumerate(variantes):
        peuples = _cercle(3, 2 * idx + 1, avec=PEUPLE_OISEAUX)
        cfg = GameConfig(peuples=peuples, difficulty="NORMAL" if idx % 2 else "DIFFICILE", **options)
        if idx == 0:
            cfg = dataclass_replace(cfg, neutralized_tiles=frozenset({cfg.active_tiles[0]}))
        agent = RolloutAgent(60 + idx)
        res = play_game(GameState(cfg), GameScenario.generate(7300 + idx), agent, check_invariants=True)
        assert 1 <= res.tour_fin <= 7 and 0 <= res.score_final <= 33, options
        assert agent.parties_deroulees > 0 and agent.decisions_non_retrouvees == 0, options


def test_elimination_successive_et_choix_par_defaut() -> None:
    """Le candidat par défaut n'est remplacé que par un avantage qui dépasse le bruit."""
    agent = RolloutAgent(0)
    appels: list[tuple[int, int]] = []

    def valeurs(table: dict[int, list[int]]) -> Any:
        def valeur(i: int, k: int) -> int:
            appels.append((i, k))
            return table[i][k % len(table[i])]

        return valeur

    # Rival nettement et régulièrement meilleur : remplacé
    assert agent._departager(2, valeurs({0: [100, 200, 300], 1: [400, 500, 650]}), 16, defaut=True) == 1
    # Avantage noyé dans le bruit : le choix par défaut reste
    assert agent._departager(2, valeurs({0: [100, 900, 100, 900], 1: [1000, 0, 1100, 0]}), 16, defaut=True) == 0
    # Sans choix par défaut : la meilleure somme l'emporte
    assert agent._departager(2, valeurs({0: [100, 900, 100, 900], 1: [1000, 0, 1100, 0]}), 16, defaut=False) == 1
    # Égalité parfaite dès la première manche : inutile de poursuivre
    appels.clear()
    assert agent._departager(3, valeurs({0: [7], 1: [7], 2: [7]}), 16, defaut=True) == 0
    assert len(appels) == 6
    # Tirages communs : chaque manche compare les candidats dans les mêmes mondes, sans dépasser le budget
    appels.clear()
    assert agent._departager(6, valeurs({i: [10 * i, 11 * i, 12 * i] for i in range(6)}), 64, defaut=True) == 5
    assert len(appels) <= 64
    mondes_par_candidat: dict[int, list[int]] = {}
    for i, k in appels:
        mondes_par_candidat.setdefault(i, []).append(k)
    finalistes = [i for i, ks in mondes_par_candidat.items() if len(ks) == max(map(len, mondes_par_candidat.values()))]
    assert 0 in finalistes and 5 in finalistes and len(finalistes) == 2
    assert mondes_par_candidat[0] == mondes_par_candidat[5] == list(range(len(mondes_par_candidat[0])))


def test_interface_d_agent_du_moteur() -> None:
    """Le profil suit le protocole `Agent` du moteur et refuse les profils inconnus."""
    agent: Agent = famille3.make_famille3_agent("B6_ROLLOUT_X4", bot_seed=1)
    assert isinstance(agent, RolloutAgent) and agent.budget == 4
    for methode in (
        "choose_wave_action",
        "choose_oiseaux_die",
        "choose_order",
        "choose_option",
        "choose_accalmie_action",
        "choose_wave2_lock",
    ):
        assert callable(getattr(agent, methode))
    with pytest.raises(ValueError):
        famille3.make_famille3_agent("B4_EXPERT")
