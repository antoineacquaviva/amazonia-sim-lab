"""Troisième famille de joueurs simulés : la valeur d'un coup est le score final d'une partie déroulée.

Les deux familles historiques (`bots/agents.py`, `bots/search.py`) jugent les positions avec le
même barème (`bots/valuation.py`). Celle-ci n'en lit aucun : elle n'importe que `engine/`.

Principe. À chaque décision, le bot se construit quelques « mondes » compatibles avec ce que son
siège a le droit de savoir (plateau public, son propre tirage, pièces encore cachées réparties
sous les paravents fermés, tirages futurs inventés), puis joue chaque coup candidat dans chacun de
ces mondes avec le vrai moteur jusqu'à la fin officielle de la partie : arrêt anticipé au Bilan des
Tours 1 à 6, ou Assaut du Tour 7, Dernier Enracinement et Décompte final avec la Repousse. La
valeur d'un coup est la moyenne des scores finals obtenus. Il n'y a ni fonction de valeur, ni arrêt
du déroulement en fin de tour.

Ce qui tient le coût et le bruit :

- les mêmes mondes servent à tous les coups candidats d'une décision (tirages communs couplés), et
  le hasard de la suite ne dépend que du monde, du tour, du Peuple et de la phase ;
- le budget se concentre par élimination successive sur les candidats encore en lice ;
- le coup que jouerait la politique de déroulement reste le choix par défaut : un autre coup ne le
  remplace que si son avantage, mesuré monde par monde, dépasse le bruit.

Ce que le siège ignore est tiré au hasard, puis pesé par ce qu'il voit : un partenaire qui connaît
un Combat à parer s'y pose le plus souvent, donc sa pose rend plus probables les tirages cachés qui
l'expliquent (`_Croyance`). Le bot ne lit jamais l'état caché du moteur ni ses tirages futurs.

La politique de déroulement (`_Politique`) joue tous les sièges des parties simulées. Elle est
sobre : chaque siège y défend la menace qu'il connaît (son propre jeton Machine), rejoint les
poses visibles de ses partenaires, bâtit à deux selon une convention de table (`_apparier`), vise
avec un pouvoir la machine la plus menaçante, et tire le reste au sort. Elle ne connaît les tuiles
que par leurs propriétés génériques (famille, mode, Gouverneur, Voisin) et par les prédicats de
`engine/regles.py` : aucun numéro de tuile ne figure dans ce fichier. Ses poids ont été réglés sur
le seul score final de parties jouées par le vrai moteur (auto-jeu de la politique seule, tirages
de réglage distincts des tirages de mesure), sans regarder aucun autre bot.

Les trois profils `B6_ROLLOUT`, `B6_ROLLOUT_X2` et `B6_ROLLOUT_X4` partagent ce code et ne diffèrent
que par leur multiplicateur de budget de simulation.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace as dataclass_replace
from functools import lru_cache
from typing import Any

from bots.presages import classer_parcelles
from engine.assises import PEUPLE_OISEAUX, UNIVERSAL_ORDER, UNIVERSAL_RANK
from engine.catalog import CATALOG_30_TILES, FAMILLE_NID, FAMILLE_REVE
from engine.catalog_candidat import (
    candidat_places_en_jeu,
    candidat_ralliement_sans_plafond,
)
from engine.core import (
    Action,
    Agent,
    advance_until_decision,
    apply_decision,
    current_decision_request,
    finish_wave2,
    init_turn_cursor,
    list_legal_wave_actions,
    play_from_cursor,
    reconstruct_open_state,
    resolve_wave_simultaneous,
    run_step1_ecoute,
    run_step2_pose_et_revelation,
    run_wave2_and_reveal,
)
from engine.essai import (
    PRESAGE_FOSSE,
    defenseur_de_la_carapace,
    presage_joue,
    valeur_jeton,
)
from engine.fin_alternative import derived_seed, fin_eveil_ouverte, taille_zone
from engine.regles import (
    compute_advance_dest,
    compute_combat_values,
    compute_recul_dest,
    max_col_oubli_reve,
    tile_cancels_sur_place_seuil,
    tile_cancels_sur_place_with_insect,
    tile_caps_avance_to_one,
    tile_coeur_defense_bonus,
    tile_def_insect_defense_bonus,
)
from engine.rng import (
    MACHINE_ABATTEUSE,
    MACHINE_TYPES,
    PIECE_KIND_MACHINE,
    PIECE_KIND_MINI_TUILE,
    BagPiece,
    BotRng,
    GameScenario,
)
from engine.state import (
    RULESET_PROFILE_CANDIDAT,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    TAC_SUR_PLACE,
    TRACK_LEN,
    TRIOMPHE_OUTCOMES,
    DecisionRequest,
    GameConfig,
    GameResult,
    GameState,
    PlayerObservation,
    TileState,
    TurnCursor,
)

FAMILLE3_KINDS: tuple[str, ...] = ("B6_ROLLOUT", "B6_ROLLOUT_X2", "B6_ROLLOUT_X4")
FAMILLE3_BUDGETS: dict[str, int] = {"B6_ROLLOUT": 1, "B6_ROLLOUT_X2": 2, "B6_ROLLOUT_X4": 4}

# --- Objectifs du laboratoire (contrat standard `objective=` / `target_ratio=` de `make_agent`) ---

OBJECTIF_CONSERVATION: str = "CONSERVATION_PURE"
OBJECTIF_EQUILIBRE: str = "EQUILIBRE"
OBJECTIF_TRIOMPHE: str = "TRIOMPHE_PRIORITAIRE"
OBJECTIF_SEUIL: str = "SEUIL"
OBJECTIFS: tuple[str, ...] = (OBJECTIF_CONSERVATION, OBJECTIF_EQUILIBRE, OBJECTIF_TRIOMPHE, OBJECTIF_SEUIL)

# Les utilités sont des entiers, en centièmes d'arbre : sommes exactes, sans ordre de calcul.
_CENT: int = 100
# « Fin anticipée avec bonus » : prime de 5 points de forêt (5 % des palets de la table).
PRIME_EQUILIBRE_PCT: int = 5

# --- Budget de simulation (parties déroulées par décision, au palier x1) ---

BUDGET_POSE: int = 16
CANDIDATS_POSE: int = 2  # poses candidates : ce nombre plus le multiplicateur de budget
BUDGET_OUVERT: int = 8
BUDGET_DE: int = 4
# Seuil de remplacement du choix par défaut : (somme des écarts)² > Z2 x variance estimée de cette somme.
Z2_REMPLACEMENT: int = 1

# --- Politique de déroulement : familles de coups et poids ---

M_PARADE: int = 0  # ma pose suffit à parer la menace que je connais
M_APPROCHE: int = 1  # ma pose rapproche de la Parade, sans y suffire
M_SOUTIEN: int = 2  # parcelle où un partenaire s'est déjà posé, sous le chiffre gravé
M_GARDE: int = 3  # parcelle où une machine se tient ou arrive d'un pas
M_FORET: int = 4  # autre parcelle boisée
M_BATIR_SEUL: int = 5  # tuile À construire, avec le Tambour : 2 places prises à moi seul
M_BATIR_FINIR: int = 6  # tuile À construire où il ne manque qu'une place
M_BATIR_OUVRIR: int = 7  # tuile À construire vide
M_REVE_DUO: int = 8  # Rêve En jeu qui porte déjà 1 Défenseur
M_REVE_SOLO: int = 9  # Rêve En jeu vide
M_REVE_TAMBOUR: int = 10  # Rêve En jeu vide, avec le Tambour
M_GARDIEN: int = 11  # Gardien volontaire En jeu
M_VEILLE: int = 12  # place de Veilleur dans la Clairière
M_RESTE: int = 13  # pose sans objet (déjà paré, Duel gaspillé, tuile sans suite)
NB_FAMILLES: int = 14

# Poids par famille de coups : [1re vague, 2e vague] x [Tours 1 à 3, Tours 4 à 7]
POIDS_POSE: tuple[tuple[tuple[int, ...], tuple[int, ...]], tuple[tuple[int, ...], tuple[int, ...]]] = (
    (
        (100, 30, 30, 4, 2, 30, 35, 12, 20, 8, 10, 10, 15, 0),
        (200, 60, 30, 4, 2, 30, 35, 12, 20, 32, 10, 10, 8, 0),
    ),
    (
        (100, 30, 30, 8, 2, 480, 35, 48, 20, 8, 10, 10, 15, 0),
        (1600, 30, 30, 8, 2, 60, 35, 12, 20, 8, 10, 10, 8, 0),
    ),
)
# Accalmie : passer, Enraciner, S'infiltrer, Tendre un Piège, par période
POIDS_ACCALMIE: tuple[tuple[int, int, int, int], tuple[int, int, int, int]] = ((10, 5, 40, 120), (10, 10, 20, 60))
TOUR_BASCULE: int = 4  # premier tour de la seconde période
# Pouvoirs : 1 chance sur N de renoncer quand le moteur le permet
RENONCER_1_SUR: int = 6

# Poses sans engagement : celles qu'une passe de confirmation peut déplacer
_FAMILLES_LIBRES: frozenset[int] = frozenset((M_SOUTIEN, M_GARDE, M_FORET, M_RESTE))
# Poses laissées En réflexion : les précédentes, et la tuile ouverte seul
_FAMILLES_REVISABLES: tuple[int, ...] = (M_SOUTIEN, M_GARDE, M_FORET, M_RESTE, M_BATIR_OUVRIR)

_RENONCER: frozenset[str] = frozenset(("PASSER", "ARRETER"))


def _h31(x: int) -> int:
    """Mélange 31 bits (produits sous 2^63 : entiers machine sous PyPy, identiques sous CPython)."""
    x &= 0x7FFFFFFF
    x = ((x ^ (x >> 16)) * 0x7FEB352D) & 0x7FFFFFFF
    x = ((x ^ (x >> 15)) * 0x846CA68B) & 0x7FFFFFFF
    return x ^ (x >> 16)


class _Table:
    """Ce qu'une table a de fixe, lu une fois dans le catalogue et dans les règles du moteur."""

    __slots__ = (
        "bonus_coeur",
        "bonus_insecte",
        "candidat",
        "cfg",
        "exotique",
        "famille",
        "freins",
        "n",
        "oiseaux",
        "oubli_max",
        "prime",
        "priorite",
        "rang",
        "reves",
        "sans_hausse",
        "sans_hausse_insecte",
        "sieges",
        "symboles",
        "tuile_du_sac",
    )

    def __init__(self, cfg_reelle: GameConfig) -> None:
        # Les parties simulées s'arrêtent à la fin officielle, sans journal ni compteurs.
        cfg = dataclass_replace(
            cfg_reelle,
            continue_after_triomphe=False,
            track_metrics=False,
            track_clauses=False,
            record_log=False,
            hidden_neutralized_tiles=frozenset(),
        )
        self.cfg: GameConfig = cfg
        self.candidat: bool = cfg.ruleset_profile == RULESET_PROFILE_CANDIDAT
        n = cfg.n_players
        self.n: int = n
        self.sieges: tuple[int, ...] = cfg.universal_seats
        self.rang: tuple[int, ...] = tuple(UNIVERSAL_RANK[p] for p in cfg.peuples)
        self.oiseaux: int | None = cfg.seat_of(PEUPLE_OISEAUX)
        if self.candidat:
            self.freins: tuple[tuple[str, ...], ...] = tuple(() for _ in range(n))
            self.sans_hausse: tuple[tuple[str, ...], ...] = tuple(() for _ in range(n))
            self.bonus_coeur: tuple[tuple[tuple[str, int], ...], ...] = tuple(() for _ in range(n))
            self.bonus_insecte: tuple[tuple[tuple[str, int], ...], ...] = tuple(() for _ in range(n))
            self.sans_hausse_insecte: tuple[str, ...] = ()
        else:
            freins: list[tuple[str, ...]] = []
            sans_hausse: list[tuple[str, ...]] = []
            coeur: list[tuple[tuple[str, int], ...]] = []
            insecte: list[tuple[tuple[str, int], ...]] = []
            for s in range(n):
                bord = cfg.own_frontier_tiles(s)
                freins.append(tuple(t for t in bord if tile_caps_avance_to_one(cfg, t)))
                sans_hausse.append(tuple(t for t in bord if tile_cancels_sur_place_seuil(cfg, t)))
                coeur.append(
                    tuple((t, tile_coeur_defense_bonus(cfg, t)) for t in bord if tile_coeur_defense_bonus(cfg, t))
                )
                insecte.append(
                    tuple((t, tile_def_insect_defense_bonus(cfg, t)) for t in bord if tile_def_insect_defense_bonus(cfg, t))
                )
            self.freins = tuple(freins)
            self.sans_hausse = tuple(sans_hausse)
            self.bonus_coeur = tuple(coeur)
            self.bonus_insecte = tuple(insecte)
            self.sans_hausse_insecte = tuple(
                t for t in cfg.active_tiles if tile_cancels_sur_place_with_insect(cfg, t)
            )
        self.famille: dict[str, str] = {t: CATALOG_30_TILES[t].famille for t in cfg.active_tiles}
        sym_g, sym_r, sym_n = cfg.repousse_symbols
        self.symboles: dict[str, int] = {
            t: (sym_n if f == FAMILLE_NID else sym_r if f == FAMILLE_REVE else sym_g) for t, f in self.famille.items()
        }
        self.tuile_du_sac: dict[str, str] = {
            str(CATALOG_30_TILES[t].bag_piece): t for t in cfg.active_tiles if CATALOG_30_TILES[t].bag_piece is not None
        }
        self.prime: int = PRIME_EQUILIBRE_PCT * cfg.total_initial_palets
        self.reves: tuple[str, ...] = tuple(t for t in cfg.active_tiles if self.famille[t] == FAMILLE_REVE)
        # Oubli de case entière : dernière case où un Rêve à 2 Défenseurs oublie les machines (0 : règle éteinte)
        if self.candidat:
            self.oubli_max: int = 5
        else:
            self.oubli_max = max_col_oubli_reve(cfg) if cfg.oubli_case_entiere and cfg.tambour_appel else 0
        # Ordre de priorité sur une tuile disputée : Protecteur/Gouverneur, Voisin, puis ordre universel
        self.priorite: dict[str, tuple[int, ...]] = {}
        for t in cfg.active_tiles:
            td = CATALOG_30_TILES[t]
            self.priorite[t] = tuple(
                (0 if p == td.gouverneur else 1 if p == td.voisin else 2) * 8 + UNIVERSAL_RANK[p] for p in cfg.peuples
            )
        # Variantes où l'Étape 2 ne suit pas le fil ordinaire : le moteur la joue lui-même.
        self.exotique: bool = False if self.candidat else bool(cfg.preplan_wave2 or cfg.early_oiseaux_die or not cfg.tapir_clairiere)

    def reve_servi(self, ts: TileState) -> bool:
        """Ce Rêve porte-t-il les deux Défenseurs qui font Oublier ?"""
        occ = ts.occupants
        return len(occ) >= 2 and not (self.cfg.oubli_deux_peuples and occ[0] == occ[1])

    def case_d_oubli(self, sim: GameState, col: int) -> bool:
        """Un Rêve servi par deux Défenseurs Oublie-t-il sur cette case ? (point d'extension des joueurs à projet)"""
        return col <= self.oubli_max

    def combat(self, sim: GameState, ms: int, mt: str, col: int) -> tuple[int, int] | None:
        """Parcelle et Force/Seuil du Combat que livrerait cette machine depuis la case `col` (None : aucun)."""
        ray = sim.rayons[ms]
        if ray.est_rase:
            return None
        mach = ray.abatteuse if mt == MACHINE_ABATTEUSE else ray.bulldozer
        if mach.retiree or mach.anneaux >= 1 or (not self.candidat and mach.couchee):
            return None
        tuiles = sim.tiles
        if self.case_d_oubli(sim, col):
            for t in self.reves:
                ts = tuiles[t]
                if ts.reve_col == col and ts.status == STATUS_ACTIF and self.reve_servi(ts):
                    return None  # le Rêve de cette case oubliera le jeton
        tac = sim.tactic_at(col)
        if self.candidat:
            flags = sim.candidat_machine_flags.get((ms, mt), set())
            if "PAS_INVERSES" in flags:
                dest = mach.pos
                for _ in range(max(0, tac.avance)):
                    dest = compute_recul_dest(ray, dest)
            elif "SUB_RECUL" in flags:
                dest = compute_recul_dest(ray, mach.pos)
            elif "NO_AVANCE" in flags:
                dest = mach.pos
            else:
                dest = compute_advance_dest(ray, mach.pos, max(0, tac.avance))
            if dest <= 0:
                return None
            p = ray.parcelles[dest - 1]
            fosse = 0
            if p.piege:
                # La Fosse : la machine combat, affaiblie, si un jeton spécial l'attend sur le Piège
                if (
                    sim.fins is None
                    or sim.fins.essai is None
                    or not sim.fins.jetons_foret.get((ms, dest))
                    or not presage_joue(self.cfg, sim.fins.essai, PRESAGE_FOSSE)
                ):
                    return None
                fosse = 2
            force = compute_combat_values(
                p.chiffre_grave,
                dest,
                tac,
                0,
                p.insectes,
                False,
            ).force
            return (dest, max(1, force - fosse))
        pas = tac.avance
        if pas > 1:
            for t in self.freins[ms]:
                if tuiles[t].status == STATUS_ACTIF:
                    pas = 1
        dest = compute_advance_dest(ray, mach.pos, pas)
        if dest <= 0:
            return None
        p = ray.parcelles[dest - 1]
        if p.piege:
            return None
        canc_sp = False
        tbl_sp_ins = False
        if tac.mod_seuil > 0 and tac.name == TAC_SUR_PLACE:
            for t in self.sans_hausse[ms]:
                if tuiles[t].status == STATUS_ACTIF:
                    canc_sp = True
                    break
            if not canc_sp and p.insectes >= 1:
                for t in self.sans_hausse_insecte:
                    if tuiles[t].status == STATUS_ACTIF:
                        tbl_sp_ins = True
                        break
        seuil = compute_combat_values(
            p.chiffre_grave,
            dest,
            tac,
            0,
            p.insectes,
            False,
            cancels_sur_place=canc_sp,
            table_cancels_sur_place_insect=tbl_sp_ins,
        ).seuil
        return (dest, seuil)

    def defense(self, sim: GameState, ms: int, rang: int) -> int:
        p = sim.rayons[ms].parcelles[rang - 1]
        nb = len(p.defenseurs)
        if self.candidat:
            bonus_g = sim.candidat_parcel_bonus.get((ms, rang), 0)
            if sim.caiman_pos == (ms, rang):
                bonus_g += 1
            if sim.proteges_foret:
                bonus_g += min(sim.proteges_foret.get((ms, rang), 0), nb)  # un protégé sorti compte double
            if sim.fins is not None:
                nb_j = sim.fins.nb_jetons(ms, rang)
                if nb_j:
                    bonus_g += nb_j * valeur_jeton(self.cfg, sim.fins, p)  # un jeton spécial déjà posé vaut 2
                if sim.fins.essai is not None and defenseur_de_la_carapace(
                    self.cfg, sim.protection, sim.candidat_matamata_pos, ms, rang
                ) is not None:
                    nb += 1
            return compute_combat_values(
                p.chiffre_grave,
                rang,
                sim.tactic_at(1),
                nb,
                p.insectes,
                p.duel and nb >= 1,
                bonus_guerriere=bonus_g,
            ).defense_totale
        b_coeur = 0
        b_ins = 0
        if nb:
            tuiles = sim.tiles
            if rang == 5:
                for t, bonus in self.bonus_coeur[ms]:
                    if tuiles[t].status == STATUS_ACTIF:
                        b_coeur += bonus
            if p.insectes:
                for t, bonus in self.bonus_insecte[ms]:
                    if tuiles[t].status == STATUS_ACTIF:
                        b_ins += bonus
        return compute_combat_values(
            p.chiffre_grave,
            rang,
            sim.tactic_at(1),
            nb,
            p.insectes,
            p.duel,
            bonus_coeur=b_coeur,
            bonus_def_insecte=b_ins,
        ).defense_totale

    def degat(self, sim: GameState, ms: int, mt: str, rang: int) -> int:
        """Ce que coûterait une Percée, en demi-arbres (ordre de grandeur pour départager deux cibles)."""
        p = sim.rayons[ms].parcelles[rang - 1]
        if rang == 5 or sim.patron_ray == ms:
            return 2 * p.arbres_debout + p.souches
        if mt == MACHINE_ABATTEUSE:
            return p.arbres_debout if p.arbres_debout else 1
        return p.souches if p.souches else 2

    def utilite(
        self,
        res: GameResult,
        objectif: str,
        ratio_cible: float,
        prime_equilibre_pct: int | None = None,
    ) -> int:
        u = res.score_final * _CENT
        if objectif == OBJECTIF_SEUIL:
            return u + (_CENT * self.cfg.total_initial_palets if res.ratio_score >= ratio_cible else 0)
        if res.outcome in TRIOMPHE_OUTCOMES:
            if objectif == OBJECTIF_EQUILIBRE:
                p_val = self.prime if prime_equilibre_pct is None else int(prime_equilibre_pct) * self.cfg.total_initial_palets
                u += p_val
            elif objectif == OBJECTIF_TRIOMPHE:
                u += _CENT * self.cfg.total_initial_palets
        return u


@lru_cache(maxsize=64)
def _table(cfg: GameConfig) -> _Table:
    return _Table(cfg)


class _Politique:
    """Politique de déroulement : joue tous les sièges d'une partie simulée.

    Chaque siège n'y lit que le plateau public et son propre tirage. Le hasard d'une décision ne
    dépend que de la graine du monde, du tour, du Peuple et de la phase : deux coups candidats
    comparés dans le même monde voient donc leurs suites rester alignées tant que le plateau le permet.
    """

    __slots__ = ("_garde", "_garde_cle", "convention_entraide", "famille", "g", "t", "tie_seed")

    def __init__(
        self, table: _Table, *, convention_entraide: bool = True, tie_seed: int = 0
    ) -> None:
        self.t: _Table = table
        self.convention_entraide: bool = bool(convention_entraide)
        self.tie_seed: int = int(tie_seed)
        self.g: int = 1
        self._garde: frozenset[int] = frozenset()
        self._garde_cle: int = -1
        self.famille: int = M_RESTE  # famille de la dernière pose rendue par `pose`

    def semer(self, graine: int) -> None:
        self.g = graine & 0x7FFFFFFF
        self._garde_cle = -1

    def alea(self, tour: int, rang: int, phase: int) -> int:
        return _h31(self.g + ((tour * 8 + rang) * 64 + phase) * 0x9E3779B1)

    # --- Ce qu'un siège sait et voit ---

    def de_prefere(self, sim: GameState, ms: int, mt: str, des: tuple[int, ...]) -> int:
        """Indice du dé que les Oiseaux gardent : celui dont le Combat coûte le moins."""
        t = self.t
        meilleur = 0
        cle_min: tuple[int, int] | None = None
        for k in (0, 1):
            c = t.combat(sim, ms, mt, des[k])
            cout = 0
            if c is not None and t.defense(sim, ms, c[0]) < c[1]:
                cout = t.degat(sim, ms, mt, c[0])
            cle = (cout, sim.tactic_at(des[k]).avance)
            if cle_min is None or cle < cle_min:
                cle_min = cle
                meilleur = k
        return meilleur

    def menace(self, sim: GameState, s: int) -> tuple[int, int, int, int] | None:
        """Combat annoncé par le propre jeton Machine du siège : (rayon, parcelle, Seuil, case du jeton)."""
        sd = sim.seat_draws[s]
        piece = sd.drawn_piece
        if piece is None or piece.kind != PIECE_KIND_MACHINE or not sd.dice:
            return None
        ms = sim.config.seat_of(piece.peuple or "")
        if ms is None:
            return None
        mt = piece.subtype or ""
        des = sd.dice
        if len(des) == 2:
            col = sd.kept_die if sd.kept_die else des[self.de_prefere(sim, ms, mt, des)]
        else:
            col = des[0]
        c = self.t.combat(sim, ms, mt, col)
        if c is None:
            return None
        return (ms, c[0], c[1], col)

    def garde(self, sim: GameState) -> frozenset[int]:
        """Parcelles où une machine se tient ou arrive d'un pas (clé : siège x 8 + rang)."""
        cle = sim.tour
        if cle == self._garde_cle:
            return self._garde
        out: set[int] = set()
        for ray in sim.rayons:
            if ray.est_rase:
                continue
            base = ray.seat * 8
            for mach in (ray.abatteuse, ray.bulldozer):
                if mach.retiree:
                    continue
                out.add(base + mach.pos)
                out.add(base + compute_advance_dest(ray, mach.pos, 1))
        self._garde = frozenset(out)
        self._garde_cle = cle
        return self._garde

    # --- Pose muette ---

    def classer(
        self,
        sim: GameState,
        s: int,
        legal: tuple[Action, ...],
        *,
        confirmation: bool = False,
    ) -> list[list[Action]]:
        """Range les poses légales du siège par famille de coups."""
        seaux: list[list[Action]] = [[] for _ in range(NB_FAMILLES)]
        t = self.t
        m = self.menace(sim, s)
        case = -1  # case du Rêve qui oublierait ma menace
        if m is not None:
            mr, mp, seuil, col = m
            manque = seuil - t.defense(sim, mr, mp)
            if manque > 0 and t.case_d_oubli(sim, col):
                case = col
        else:
            mr = mp = -1
            manque = 0
        garde = self.garde(sim)
        rayons = sim.rayons
        tuiles = sim.tiles
        famille = t.famille
        dernier_tour = all(sim.col_sombre)
        protection = sim.config.protection_gardien
        eveil_proteges = (
            sim.config.eveil_compte == "PROTEGES"
            and not sim.config.sans_arret_presage
            and any(ct is not None and ct.famille == "EVEIL" for ct in (sim.central_track, sim.central_track_bis))
        ) or (
            # Mini-plateau : un jeton qui pare remplit la zone Éveil, tant qu'elle est ouverte et pas pleine
            sim.config.mini_plateau
            and sim.config.jeton_special
            and not sim.config.sans_arret_presage
            and sim.fins is not None
            and fin_eveil_ouverte(sim.config, sim.fins)
            and sim.fins.zone_eveil < taille_zone(sim.config, "zone_eveil")
        )
        for a in legal:
            genre = a[0]
            if protection and genre == "PROTEGER":
                # Mise sous protection, rangée dans la famille M_VEILLE (inemployée sur le candidat). Conventions
                # muettes contre les doublons : en 1re vague seul le gouverneur du Gardien se présente ; ensuite
                # l'emplacement revient au Peuple le mieux placé dans l'ordre universel.
                tid_p = a[1]
                tenu = sim.protection.get(tid_p)
                if (
                    dernier_tour
                    or sim.marqueurs[s] >= 2  # variante du marqueur gardé : deux marqueurs au plus par joueur
                    or (sim.wave == 1 and sim.config.tile_frontier_seats(tid_p)[0] != s)
                    or (tenu is not None and tenu[0] != s and t.rang[tenu[0]] < t.rang[s])
                ):
                    seaux[M_RESTE].append(a)
                else:
                    seaux[M_VEILLE].append(a)
                continue
            if protection and genre == "PASSER":
                # Mon protégé reste sur sa Carte : le choix par défaut de qui n'a plus que lui à jouer
                seaux[M_APPROCHE if (sim.hands[s] == 0 and not dernier_tour) else M_RESTE].append(a)
                continue
            if genre == "FORET":
                r = a[1]
                rg = a[2]
                sortie = _pose_de_protege(a)  # sortie d'un Défenseur protégé : il compte double
                if sortie and not (r == mr and rg == mp):
                    seaux[M_FORET if dernier_tour else M_RESTE].append(a)  # il ne sort que pour ma menace
                    continue
                if r == mr and rg == mp:
                    apport = (2 if a[3] else 1) + (1 if sortie else 0)
                    if sortie and sim.fins is not None and sim.fins.essai is not None:
                        apport = valeur_jeton(sim.config, sim.fins, rayons[r].parcelles[rg - 1])
                    if sortie and eveil_proteges and apport >= manque:
                        # Un protégé dans une Parade réussie vaut un cran d'Éveil, même quand un pion ordinaire
                        # suffirait : c'est la pose à essayer d'abord.
                        seaux[M_PARADE].insert(0, a)
                    elif manque <= 0 or (apport == 2 and manque == 1):
                        seaux[M_RESTE].append(a)
                    elif apport >= manque:
                        seaux[M_PARADE].append(a)
                    elif a[3] and seaux[M_APPROCHE]:
                        seaux[M_APPROCHE][-1] = a  # avec le Duel : la même pose, en mieux
                    else:
                        seaux[M_APPROCHE].append(a)
                    continue
                if a[3]:
                    seaux[M_RESTE].append(a)
                    continue
                p = rayons[r].parcelles[rg - 1]
                d = len(p.defenseurs) + p.insectes + (1 if p.duel else 0)
                ici = (r * 8 + rg) in garde
                if p.defenseurs and d < p.chiffre_grave + (1 if ici else 0):
                    seaux[M_SOUTIEN].append(a)
                elif ici and d < p.chiffre_grave:
                    seaux[M_GARDE].append(a)
                else:
                    seaux[M_FORET].append(a)
            elif genre == "TUILE":
                tid = a[1]
                ts = tuiles[tid]
                etat = ts.status
                if etat == STATUS_A_CONSTRUIRE:
                    prises = len(ts.occupants) + (1 if ts.tambour else 0)
                    if dernier_tour or prises >= 2 or (t.candidat and prises >= 1 and a[2]):
                        seaux[M_RESTE].append(a)
                    elif a[2]:
                        seaux[M_BATIR_SEUL].append(a)
                    elif prises == 1:
                        seaux[M_BATIR_FINIR].append(a)
                    elif t.candidat and confirmation:
                        seaux[M_RESTE].append(a)
                    else:
                        seaux[M_BATIR_OUVRIR].append(a)
                elif etat == STATUS_ACTIF:
                    if t.candidat and not candidat_ralliement_sans_plafond(tid):
                        prises_a = len(ts.occupants) + (1 if ts.tambour else 0)
                        if prises_a >= 2 or (len(ts.occupants) >= 1 and a[2]):
                            seaux[M_RESTE].append(a)
                            continue
                    if famille[tid] == FAMILLE_REVE:
                        if a[2]:
                            seaux[M_REVE_TAMBOUR].append(a)
                        elif ts.reve_col == case:
                            # Deux Défenseurs sur le Rêve de la case de mon jeton : il sera oublié
                            seaux[M_PARADE if ts.occupants else M_APPROCHE].append(a)
                        elif ts.occupants:
                            seaux[M_REVE_DUO].append(a)
                        else:
                            seaux[M_REVE_SOLO].append(a)
                    elif t.candidat:
                        if candidat_places_en_jeu(tid, sim.config) == 2 and not sim.config.is_tile_neutralized(tid) and not ts.in_bag:
                            seaux[M_GARDIEN].append(a)
                        else:
                            seaux[M_RESTE].append(a)
                    else:
                        seaux[M_GARDIEN].append(a)
                else:
                    seaux[M_RESTE if t.candidat else M_VEILLE].append(a)
            else:
                seaux[M_RESTE].append(a)
        ouvrir = seaux[M_BATIR_OUVRIR]
        if len(ouvrir) > 1:
            priorite = t.priorite
            if t.candidat:
                peuple_s = sim.config.peuples[s]
                ouvrir.sort(
                    key=lambda a: (
                        priorite[a[1]][s],
                        derived_seed(f"tie:{self.tie_seed}:{sim.tour}:{peuple_s}:{a[1]}"),
                    )
                )
            else:
                # Ouvrir d'abord une tuile que l'on gouverne, puis une tuile voisine (tri stable)
                ouvrir.sort(key=lambda a: priorite[a[1]][s])
        return seaux

    def pose(self, sim: GameState, s: int, vague: int, legal: tuple[Action, ...]) -> Action:
        if len(legal) == 1:
            self.famille = M_RESTE
            return legal[0]
        poids = POIDS_POSE[vague - 1][sim.tour >= TOUR_BASCULE]
        return self.tirer(self.classer(sim, s, legal), legal, poids, sim.tour, s, vague, premier=False)

    def tirer(
        self,
        seaux: list[list[Action]],
        legal: tuple[Action, ...],
        poids: tuple[int, ...],
        tour: int,
        s: int,
        vague: int,
        *,
        premier: bool,
    ) -> Action:
        """Tire une famille de coups au prorata des poids, puis un coup dans cette famille."""
        self.famille = M_RESTE
        total = 0
        for f in range(NB_FAMILLES):
            if seaux[f]:
                total += poids[f]
        u = self.alea(tour, self.t.rang[s], vague)
        if total <= 0:
            return legal[0] if premier else legal[u % len(legal)]
        x = u % total
        for f in range(NB_FAMILLES):
            seau = seaux[f]
            if seau:
                x -= poids[f]
                if x < 0:
                    self.famille = f
                    if premier or f == M_BATIR_OUVRIR or f == M_BATIR_FINIR:
                        # Tuile convenue : la première dans l'ordre canonique, pour s'y retrouver à deux
                        return seau[0]
                    return seau[(u >> 8) % len(seau)]
        return legal[0]

    def pose_par_defaut(
        self,
        vue: GameState,
        s: int,
        vague: int,
        legal: tuple[Action, ...],
        seaux: list[list[Action]],
        poids: tuple[int, ...],
    ) -> Action:
        """Choix par défaut d'une vraie décision de pose : le coup de la politique, familles déjà rangées."""
        return self.tirer(seaux, legal, poids, vue.tour, s, vague, premier=True)

    def convenir(
        self, base: GameState, provisoires: dict[int, Action], verrous: frozenset[int]
    ) -> dict[int, Action]:
        """Poses attendues à l'issue de la passe de confirmation, d'après les poses provisoires publiques."""
        return _convention(base, self.t, provisoires, verrous, tie_seed=self.tie_seed)

    def de(self, sim: GameState, s: int) -> int:
        sd = sim.seat_draws[s]
        piece = sd.drawn_piece
        if piece is None or len(sd.dice) != 2:
            return 0
        ms = sim.config.seat_of(piece.peuple or "")
        if ms is None:
            return 0
        return self.de_prefere(sim, ms, piece.subtype or "", sd.dice)

    # --- Concertation (pouvoirs, Accalmie, mises En jeu) ---

    def choix_req(self, sim: GameState, req: DecisionRequest) -> Any:
        options = req.options
        if len(options) == 1 or req.kind == "CONCERTATION_ORDER":
            return options[0]
        if req.kind == "WAVE1":
            return self.pose(sim, req.seat, 1, options)
        if req.kind == "WAVE2":
            return self.pose(sim, req.seat, 2, options)
        if req.kind == "WAVE2_CONFIRM":
            if self.convention_entraide and req.tentative_wave2:
                connues = dict(req.tentative_wave2)
                attendues = _convention(
                    sim, self.t, connues, frozenset(req.wave2_locked_seats), tie_seed=self.tie_seed
                )
                voulue = attendues.get(req.seat)
                if voulue is not None and voulue in options:
                    return voulue
            return self.pose(sim, req.seat, 2, options)
        if req.kind == "WAVE2_LOCK":
            if not self.convention_entraide:
                return True
            seaux = self.classer(sim, req.seat, options)
            for f in _FAMILLES_REVISABLES:
                if req.own_wave2_chosen in seaux[f]:
                    return False
            return True
        if req.kind == "OISEAUX_DIE":
            return self.de(sim, req.seat)
        if req.kind == "ASSAUT_CHOICE":
            return self._tenir(sim, req)
        if req.context == "CAND_DERNIERE_ACCALMIE":
            return self._derniere_accalmie(sim, options)
        if req.context == "CAND_PLACEMENT_NID" or (
            self.t.candidat
            and req.kind == "CONCERTATION_OPTION"
            and req.tile_id in self.t.famille
            and self.t.famille[req.tile_id] == FAMILLE_NID
            and all(
                isinstance(o, tuple) and len(o) == 3 and o[0] == "PARCELLE"
                for o in options
            )
        ):
            return self._placement_nid(sim, options)
        u = self.alea(
            sim.tour,
            self.t.rang[req.seat],
            8 + ((len(req.context) * 7 + len(options)) & 31),
        )
        if req.kind == "CONCERTATION_ACCALMIE":
            return self._accalmie(sim, options, u)
        if sim.fins is not None and sim.fins.essai is not None and req.kind == "CONCERTATION_OPTION":
            utiles = self.options_utiles(sim, req)
            if utiles:
                return utiles[0]
        return self._pouvoir(sim, options, u)

    def _tenir(self, sim: GameState, req: DecisionRequest) -> Any:
        """Politique rapide non récursive pour répondre à la question binaire Tenir / Laisser percer."""
        if ("TENIR",) not in req.options:
            return req.options[0]
        if ("LAISSER_PERCER",) not in req.options:
            return ("TENIR",)
        seat = req.seat
        ray = sim.rayons[seat]
        p_rang = 0
        for part in req.context.split(":"):
            if part.startswith("p") and part[1:].isdigit():
                p_rang = int(part[1:])
                break
        if all(sim.col_sombre):
            return ("TENIR",)
        if p_rang == 5 or sim.patron_ray == seat:
            return ("TENIR",)
        if 1 <= p_rang <= 5:
            p = ray.parcelles[p_rang - 1]
            # Si l'attaque vient d'une Abatteuse (plusieurs arbres debout) ou menace de raser le secteur
            if ":ABATTEUSE:" in req.context and p.arbres_debout >= 2:
                return ("TENIR",)
            tot_a = ray.total_arbres()
            if tot_a > 0 and tot_a <= p.arbres_debout:
                return ("TENIR",)
            if p.arbres_debout + p.souches <= 2 and bool(p.nids):
                return ("TENIR",)
        ct = sim.central_track
        if ct is not None and ct.famille == "EVEIL" and ct.remaining <= 2:
            return ("TENIR",)
        return ("LAISSER_PERCER",)

    def _derniere_accalmie(self, sim: GameState, options: tuple[Action, ...]) -> Action:
        """Enracine systématiquement en privilégiant la Repousse puis le pion source le moins disputé."""
        enr = [a for a in options if a[0] == "ENRACINER"]
        if not enr:
            return options[0]
        # Compte combien d'autres tuiles distinctes convoitent exactement la même source
        src_tiles: dict[tuple[Any, ...], set[str]] = {}
        for a in enr:
            sk = (str(a[2]), int(a[3]), int(a[4]))
            src_tiles.setdefault(sk, set()).add(str(a[1]))
        sym = self.t.symboles
        return max(
            enr,
            key=lambda a: (
                sym.get(str(a[1]), 1),
                -len(src_tiles[(str(a[2]), int(a[3]), int(a[4]))]),
                -int(a[1][1:]) if str(a[1])[1:].isdigit() else 0,
            ),
        )

    def _placement_nid(self, sim: GameState, options: tuple[Action, ...]) -> Action:
        """Choisit la parcelle boisée la plus solide et la plus profonde pour poser un Nid."""
        if not options:
            return ("PASSER",)
        peuples = sim.config.peuples
        return max(
            options,
            key=lambda o: (
                sim.rayons[int(o[1])].parcelles[int(o[2]) - 1].arbres_debout,
                int(o[2]),
                -UNIVERSAL_RANK[peuples[int(o[1])]],
            ),
        )

    def _accalmie(self, sim: GameState, options: tuple[Action, ...], u: int) -> Action:
        enraciner: list[Action] = []
        infiltrer: list[Action] = []
        pieges: list[Action] = []
        for a in options:
            genre = a[0]
            if genre == "ENRACINER":
                enraciner.append(a)
            elif genre == "INFILTRER":
                infiltrer.append(a)
            elif genre == "TENDRE_PIEGE":
                pieges.append(a)
        w0, w_enr, w_inf, w_piege = POIDS_ACCALMIE[sim.tour >= TOUR_BASCULE]
        total = w0 + (w_enr if enraciner else 0) + (w_inf if infiltrer else 0) + (w_piege if pieges else 0)
        x = u % total
        if x < w0:
            return options[0]
        x -= w0
        if enraciner:
            if x < w_enr:
                sym = self.t.symboles
                return max(enraciner, key=lambda a: sym[a[1]])
            x -= w_enr
        if infiltrer:
            if x < w_inf:
                return infiltrer[(u >> 8) % len(infiltrer)]
            x -= w_inf
        return self._piege(sim, pieges, u >> 8)

    def _piege(self, sim: GameState, pieges: list[Action], u: int) -> Action:
        """Tendre un Piège : de préférence pris en réserve, devant une machine."""
        garde = self.garde_fraiche(sim)
        bons = [a for a in pieges if a[3] == "RESERVE" and (a[4] * 8 + a[5]) in garde]
        if not bons:
            bons = [a for a in pieges if (a[4] * 8 + a[5]) in garde]
        if not bons:
            bons = pieges
        return bons[u % len(bons)]

    def garde_fraiche(self, sim: GameState) -> frozenset[int]:
        self._garde_cle = -1
        garde = self.garde(sim)
        self._garde_cle = -1
        return garde

    def options_utiles(self, sim: GameState, req: DecisionRequest) -> list[Action]:
        """Règles à l'essai : les déploiements qui changent une Percée en Parade, les plus utiles d'abord."""
        t = self.t
        ts = sim.tiles.get(req.tile_id)
        return classer_parcelles(
            sim,
            req.options,
            len(ts.occupants) if ts is not None else 1,
            lambda ms, mt, col: t.combat(sim, ms, mt, col),
            lambda ms, rg: t.defense(sim, ms, rg),
            lambda ms, mt, rg: t.degat(sim, ms, mt, rg),
        )

    def _pouvoir(self, sim: GameState, options: tuple[Action, ...], u: int) -> Action:
        actifs = [o for o in options if o[0] not in _RENONCER]
        if not actifs:
            return options[0]
        if len(actifs) < len(options) and u % RENONCER_1_SUR == 0:
            return options[0]
        u >>= 4
        if len(actifs) == 1:
            return actifs[0]
        if all(
            len(o) >= 3
            and isinstance(o[-2], int)
            and 0 <= o[-2] < len(sim.rayons)
            and o[-1] in MACHINE_TYPES
            for o in actifs
        ):
            # Pouvoir qui vise une machine : celle dont le Combat perdu coûterait le plus
            t = self.t
            meilleurs: list[Action] = []
            cout_max = -1
            for o in actifs:
                ms = o[-2]
                mt = o[-1]
                mach = sim.rayons[ms].machine(mt)
                cout = 0
                if mach.track_col > 0:
                    c = t.combat(sim, ms, mt, mach.track_col)
                    if c is not None and t.defense(sim, ms, c[0]) < c[1]:
                        cout = 1 + t.degat(sim, ms, mt, c[0])
                if cout > cout_max:
                    cout_max = cout
                    meilleurs = [o]
                elif cout == cout_max:
                    meilleurs.append(o)
            return meilleurs[u % len(meilleurs)]
        return actifs[u % len(actifs)]


class _Adaptateur:
    """Fait jouer la politique par l'Étape 2 du moteur lui-même (variantes hors du fil ordinaire)."""

    def __init__(self, sim: GameState, pol: _Politique, pose1: dict[int, Action], pose2: dict[int, Action], de: int | None) -> None:
        self.sim = sim
        self.pol = pol
        self.pose1 = dict(pose1)
        self.pose2 = dict(pose2)
        self.de = de

    def choose_wave_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...], *, wave: int) -> Action:
        s = obs.observer_seat
        imposees = self.pose1 if wave == 1 else self.pose2
        a = imposees.pop(s, None)
        if a is not None and a in legal_actions:
            return a
        return self.pol.pose(self.sim, s, wave, legal_actions)

    def choose_oiseaux_die(self, obs: PlayerObservation, piece: BagPiece, dice: tuple[int, int]) -> int:
        if self.de is not None:
            return self.de
        return self.pol.de(self.sim, obs.observer_seat)

    def choose_order(self, obs: PlayerObservation, context: str, items: tuple[str, ...]) -> tuple[str, ...]:
        return items

    def choose_option(self, obs: PlayerObservation, context: str, tile_id: str, options: tuple[Action, ...]) -> Action:
        return options[0]

    def choose_accalmie_action(self, obs: PlayerObservation, legal_actions: tuple[Action, ...]) -> Action:
        return legal_actions[0]


# --- Déroulement par le vrai moteur ---


def _vague1(sim: GameState, pol: _Politique, imposees: dict[int, Action]) -> None:
    """1re vague : poses imposées pour certains sièges, politique pour les autres, résolution par le moteur."""
    n = sim.config.n_players
    mains = sim.hands
    sim.etape = "2_POSE"
    sim.wave1_available = [mains[s] >= 1 for s in range(n)]
    sim.wave2_available = [mains[s] >= 2 for s in range(n)]
    sim.wave = 1
    poses: dict[int, Action] = {}
    for s in sim.config.universal_seats:
        if mains[s] >= 1:
            a = imposees.get(s)
            poses[s] = a if a is not None else pol.pose(sim, s, 1, list_legal_wave_actions(sim, s, wave=1))
    resolve_wave_simultaneous(sim, poses, wave=1)


def _apparier(
    sim: GameState,
    poses: dict[int, Action],
    libres: list[int],
    fixes: frozenset[int],
    *,
    tie_seed: int = 0,
) -> None:
    """Convention de table pour bâtir à deux, appliquée aux poses de 2e vague (modifiées sur place).

    Lisible par tous dans les poses provisoires : qui a ouvert seul une tuile À construire y reste ;
    les pions sans engagement (`libres`, dans l'ordre universel des Peuples) viennent prendre la 2e
    place, tuile après tuile dans l'ordre canonique (neutre sur `v1_0_candidat`) ; les ouvreurs
    encore seuls se regroupent deux par deux. Un siège de `fixes` (choix définitif) ne bouge pas.
    """
    ouvertures: dict[str, list[int]] = {}
    for s, a in poses.items():
        if a[0] == "TUILE" and not a[2] and sim.tiles[a[1]].status == STATUS_A_CONSTRUIRE:
            ouvertures.setdefault(a[1], []).append(s)
    if not ouvertures:
        return
    is_cand = sim.config.ruleset_profile == RULESET_PROFILE_CANDIDAT
    tids_ord = (
        sorted(
            ouvertures,
            key=lambda t: (derived_seed(f"tie:{tie_seed}:pair:{sim.tour}:{t}"), t),
        )
        if is_cand
        else sorted(ouvertures)
    )
    seules: list[str] = []
    for tid in tids_ord:
        ts = sim.tiles[tid]
        places = len(ts.occupants) + (1 if ts.tambour else 0)
        if places + len(ouvertures[tid]) == 1:
            seules.append(tid)
        elif is_cand and places + len(ouvertures[tid]) > 2:
            # Libérer les propositions excédentaires non verrouillées
            max_keep = max(0, 2 - places)
            cands = ouvertures[tid]
            kept = [s for s in cands if s in fixes][:max_keep]
            for s in cands:
                if s not in kept and len(kept) < max_keep:
                    kept.append(s)
            for s in cands:
                if s not in kept and s not in fixes and s not in libres:
                    libres.append(s)
    while seules and libres:
        poses[libres.pop(0)] = ("TUILE", seules.pop(0), False)
    while len(seules) >= 2:
        reste = seules.pop(0)
        cede = seules.pop(0)
        if ouvertures[cede][0] not in fixes:
            poses[ouvertures[cede][0]] = ("TUILE", reste, False)
        elif ouvertures[reste][0] not in fixes:
            poses[ouvertures[reste][0]] = ("TUILE", cede, False)


def _vague2(
    sim: GameState, pol: _Politique, imposees: dict[int, Action], de: int | None, *, convenir: bool
) -> None:
    """2e vague, dé des Oiseaux et ouverture des paravents ; le curseur de Concertation est posé.

    `convenir` : la passe de confirmation est jouée en raccourci, par la convention `_apparier`.
    """
    table = pol.t
    sim.wave = 2
    droits = sim.wave2_available
    poses: dict[int, Action] = {}
    libres: list[int] = []
    for s in table.sieges:
        if droits[s]:
            a = imposees.get(s)
            if a is None:
                a = pol.pose(sim, s, 2, list_legal_wave_actions(sim, s, wave=2))
                if pol.famille in _FAMILLES_LIBRES:
                    libres.append(s)
            poses[s] = a
    if convenir and pol.convention_entraide:
        _apparier(sim, poses, libres, frozenset(imposees))
    so = table.oiseaux
    if so is not None:
        sd = sim.seat_draws[so]
        if sd.drawn_piece is not None and len(sd.dice) == 2:
            k = de if de is not None else pol.de(sim, so)
            sd.kept_die = sd.dice[k]
            sd.discarded_die = sd.dice[1 - k]
    finish_wave2(sim, poses)
    init_turn_cursor(sim, "STEP3_INIT")


def _fin_de_tour(sim: GameState, pol: _Politique) -> None:
    """Du curseur courant jusqu'au Ménage (ou au Décompte) : Engagement, Assaut, Bilan, Accalmie."""
    req = advance_until_decision(sim, stop_after_turn=True)
    while req is not None:
        apply_decision(sim, pol.choix_req(sim, req), actor_seat=req.seat, request_id=req.request_id)
        req = advance_until_decision(sim, stop_after_turn=True)


def _derouler_candidat(sim: GameState, avenir: GameScenario, pol: _Politique) -> GameResult:
    """Pilote une simulation `v1_0_candidat` jusqu'au Décompte officiel via le curseur commun."""
    req = advance_until_decision(sim, avenir)
    while req is not None:
        apply_decision(sim, pol.choix_req(sim, req), avenir, actor_seat=req.seat, request_id=req.request_id)
        req = advance_until_decision(sim, avenir)
    assert sim.result is not None
    return sim.result


def _tours_suivants(sim: GameState, avenir: GameScenario, pol: _Politique) -> GameResult:
    """Joue les tours restants jusqu'à la fin officielle de la partie."""
    if pol.t.candidat:
        if sim.result is not None:
            return sim.result
        if sim.turn_cursor is None:
            init_turn_cursor(sim, "TURN_START")
        return _derouler_candidat(sim, avenir, pol)
    exotique = pol.t.exotique
    while sim.result is None:
        if exotique:
            init_turn_cursor(sim, "TURN_START")
            play_from_cursor(sim, _Adaptateur(sim, pol, {}, {}, None), avenir, stop_at_stage="STEP3_INIT")
        else:
            run_step1_ecoute(sim, avenir)
            _vague1(sim, pol, {})
            _vague2(sim, pol, {}, None, convenir=True)
        _fin_de_tour(sim, pol)
    return sim.result


# --- Mondes : ce que le siège ne voit pas, tiré au hasard dans ce qui reste possible ---


def _etat_de_base(obs: PlayerObservation, table: _Table) -> GameState:
    """État simulable tiré de la seule observation du siège : plateau public et tirage propre.

    Sous paravents fermés, les pièces tenues par les autres sièges restent dans le sac de cet état :
    chaque monde les en sort pour les répartir.
    """
    vue = obs if obs.paravents_ouverts else dataclass_replace(obs, paravents_ouverts=True)
    st = reconstruct_open_state(vue)
    st.config = table.cfg
    st.paravents_ouverts = obs.paravents_ouverts
    n = table.n
    st.wave1_available = [h >= 1 for h in obs.hands]
    st.wave1_available[obs.observer_seat] = obs.own_wave1_playable
    st.wave2_available = list(obs.wave2_rights) if len(obs.wave2_rights) == n else [h >= 2 for h in obs.hands]
    return st


def _sieges_caches(obs: PlayerObservation, table: _Table) -> list[int]:
    """Sièges dont le tirage est sous paravent fermé, dans l'ordre universel des Peuples."""
    if obs.paravents_ouverts:
        return []
    moi = obs.observer_seat
    draws = obs.seat_draws
    return [s for s in table.sieges if s != moi and draws[s].has_secret_draw and draws[s].revealed_piece is None]


def _pieces_possibles(base: GameState, table: _Table) -> list[BagPiece]:
    """Pièces qu'un paravent fermé peut cacher : jetons Machine de rayons debout et Mini-Tuiles du sac."""
    cfg = table.cfg
    out: list[BagPiece] = []
    for bp in base.bag:
        if bp.kind == PIECE_KIND_MINI_TUILE:
            out.append(bp)
        elif bp.kind == PIECE_KIND_MACHINE:
            ms = cfg.seat_of(bp.peuple or "")
            if ms is not None and not base.rayons[ms].est_rase:
                out.append(bp)
    return out


class _Hasard:
    """Suite pseudo-aléatoire 64 bits (SplitMix64), identique bit à bit sous CPython et PyPy."""

    __slots__ = ("e",)

    def __init__(self, graine: int) -> None:
        self.e = graine & 0xFFFFFFFFFFFFFFFF

    def suivant(self) -> int:
        self.e = (self.e + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = self.e
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return z ^ (z >> 31)

    def sous(self, n: int) -> int:
        return (self.suivant() * n) >> 64


_Cache = tuple[int, BagPiece, tuple[int, ...]]

# Ce que la pose visible d'un partenaire dit de son tirage caché : poids entiers d'une hypothèse
INDICE_NEUTRE: int = 4
INDICE_POSE_SUR_MENACE: int = 48  # il s'est posé là où ce tirage annonce un Combat à parer
INDICE_REVE_DE_LA_CASE: int = 12  # il s'est posé sur le Rêve de la case de ce jeton
INDICE_MENACE_DELAISSEE: int = 1  # il pouvait parer ce Combat et s'est posé ailleurs


class _Croyance:
    """Répartition des pièces cachées, pondérée par ce que les poses visibles des partenaires révèlent.

    Un siège qui connaît un Combat à parer s'y pose le plus souvent. Sa pose rend donc plus probables
    les tirages qui l'expliquent, et moins probables ceux qu'il aurait pu parer ailleurs. Sans pose
    visible (1re vague), toutes les répartitions sont également probables.
    """

    __slots__ = ("lignes", "oiseaux", "pieces", "sieges")

    def __init__(
        self,
        base: GameState,
        table: _Table,
        sieges: list[int],
        pieces: list[BagPiece],
        provisoires: dict[int, Action],
        *,
        avec_indices: bool,
    ) -> None:
        self.sieges: list[int] = sieges
        self.pieces: list[BagPiece] = pieces
        self.oiseaux: int | None = table.oiseaux
        self.lignes: dict[int, list[tuple[int, tuple[int, ...] | None]]] = {}
        cfg = table.cfg
        combats: list[tuple[int, list[tuple[int, int] | None]] | None] = []
        for piece in pieces:
            ms = cfg.seat_of(piece.peuple or "") if piece.kind == PIECE_KIND_MACHINE else None
            if ms is None or base.rayons[ms].machine(piece.subtype or "").couchee:
                combats.append(None)  # Mini-Tuile ou machine couchée : tenue sans dé
            elif avec_indices:
                mt = piece.subtype or ""
                combats.append((ms, [table.combat(base, ms, mt, col) for col in range(1, TRACK_LEN + 1)]))
            else:
                combats.append((ms, []))
        uniforme = (INDICE_NEUTRE,) * TRACK_LEN
        for s in sieges:
            pions: dict[int, int] = {}
            cases: set[int] = set()
            if avec_indices:
                for ray in base.rayons:
                    for p in ray.parcelles:
                        if s in p.defenseurs:
                            pions[ray.seat * 8 + p.rang] = p.defenseurs.count(s)
                for t in table.reves:
                    ts = base.tiles[t]
                    if ts.status == STATUS_ACTIF and s in ts.occupants:
                        cases.add(ts.reve_col)
            pose2 = provisoires.get(s)
            cle2 = -1
            if pose2 is not None:
                if pose2[0] == "FORET":
                    cle2 = pose2[1] * 8 + pose2[2]
                elif pose2[0] == "TUILE" and not pose2[2] and pose2[1] in table.reves:
                    ts = base.tiles[pose2[1]]
                    if ts.status == STATUS_ACTIF:
                        cases.add(ts.reve_col)
            a_pose = bool(pions) or bool(cases)
            lignes: list[tuple[int, tuple[int, ...] | None]] = []
            for c in combats:
                if c is None:
                    lignes.append((TRACK_LEN * INDICE_NEUTRE, None))
                    continue
                ms, par_case = c
                if not par_case:
                    lignes.append((TRACK_LEN * INDICE_NEUTRE, uniforme))
                    continue
                poids: list[int] = []
                for col in range(1, TRACK_LEN + 1):
                    w = INDICE_NEUTRE
                    cb = par_case[col - 1]
                    if col in cases and table.case_d_oubli(base, col):
                        w = INDICE_REVE_DE_LA_CASE
                    elif cb is not None:
                        cle = ms * 8 + cb[0]
                        ici = pions.get(cle, 0)
                        if cb[1] - (table.defense(base, ms, cb[0]) - ici) > 0:
                            if ici or cle == cle2:
                                w = INDICE_POSE_SUR_MENACE
                            elif (ms == s and a_pose) or pose2 is not None:
                                w = INDICE_MENACE_DELAISSEE
                    poids.append(w)
                lignes.append((sum(poids), tuple(poids)))
            self.lignes[s] = lignes

    def tirer(self, h: _Hasard) -> list[_Cache]:
        """Un monde : une pièce distincte, et ses dés, sous chaque paravent fermé."""
        libres = list(range(len(self.pieces)))
        out: list[_Cache] = []
        for s in self.sieges:
            if not libres:
                break
            lignes = self.lignes[s]
            total = 0
            for i in libres:
                total += lignes[i][0]
            x = h.sous(total)
            choisie = libres[-1]
            for i in libres:
                x -= lignes[i][0]
                if x < 0:
                    choisie = i
                    break
            libres.remove(choisie)
            somme, par_case = lignes[choisie]
            des: tuple[int, ...] = ()
            if par_case is not None:
                x = h.sous(somme)
                de = TRACK_LEN
                for col in range(TRACK_LEN):
                    x -= par_case[col]
                    if x < 0:
                        de = col + 1
                        break
                des = (de, 1 + h.sous(6)) if s == self.oiseaux else (de,)
            out.append((s, self.pieces[choisie], des))
        return out


def _cacher(sim: GameState, table: _Table, caches: list[_Cache]) -> None:
    """Glisse sous les paravents fermés d'un état simulé les pièces d'un monde."""
    for s, piece, des in caches:
        sd = sim.seat_draws[s]
        sd.drawn_piece = piece
        sd.dice = des
        sim.bag.remove(piece)
        if piece.kind == PIECE_KIND_MINI_TUILE:
            sim.tiles[table.tuile_du_sac[str(piece.subtype)]].drawn_by_seat = s


def _pose_de_protege(a: Any) -> bool:
    """Option `protection_gardien` : pose en forêt à cinq éléments, celle d'un Défenseur protégé ou d'un marqueur."""
    return len(a) >= 5


def _est_ouverture(sim: GameState, a: Action) -> bool:
    """Pose d'un pion, sans Tambour, sur une tuile À construire."""
    return a[0] == "TUILE" and not a[2] and sim.tiles[a[1]].status == STATUS_A_CONSTRUIRE


def _convention(
    base: GameState,
    table: _Table,
    provisoires: dict[int, Action],
    verrous: frozenset[int],
    *,
    tie_seed: int = 0,
) -> dict[int, Action]:
    """Poses attendues à l'issue de la passe de confirmation, d'après les poses provisoires publiques."""
    attendues = {s: provisoires[s] for s in table.sieges if s in provisoires}
    ouvreurs = {s for s, a in attendues.items() if _est_ouverture(base, a)}
    libres = [s for s in attendues if s not in verrous and s not in ouvreurs]
    _apparier(base, attendues, libres, verrous, tie_seed=tie_seed)
    return attendues


def _nom_objectif(objective: object) -> str:
    if objective is None:
        return OBJECTIF_EQUILIBRE
    nom = str(getattr(objective, "value", objective)).upper()
    if nom not in OBJECTIFS:
        raise ValueError(f"Objectif inconnu : {objective!r}. Objectifs : {', '.join(OBJECTIFS)}")
    return nom


_Monde = tuple[list[_Cache], GameScenario, int]


class RolloutAgent:
    """Joueur de la 3e famille : chaque coup est jugé par des parties déroulées jusqu'au score final.

    `budget` multiplie le nombre de parties déroulées par décision (0 : politique de déroulement
    seule, témoin interne). Une décision ne dépend que de l'observation du siège, des coups légaux
    et de `bot_seed` : jamais de l'état caché, ni des décisions passées, ni du numéro de siège.
    """

    def __init__(
        self,
        bot_seed: int = 0,
        *,
        budget: int = 1,
        objective: object = None,
        target_ratio: float = 0.65,
        convention_entraide: bool = True,
        prime_equilibre_pct: int = PRIME_EQUILIBRE_PCT,
    ) -> None:
        self.bot_seed: int = int(bot_seed)
        self.budget: int = max(0, int(budget))
        self.objectif: str = _nom_objectif(objective)
        self.target_ratio: float = float(target_ratio)
        self.convention_entraide: bool = bool(convention_entraide)
        self.prime_equilibre_pct: int = int(prime_equilibre_pct)
        racine = BotRng(self.bot_seed)
        # Un flux indépendant par Peuple : la table peut tourner ou se retourner sans rien changer
        self._graines: dict[str, int] = {p: racine.randbelow(p, 1 << 62) for p in UNIVERSAL_ORDER}
        self._avenirs: dict[tuple[str, int, int], GameScenario] = {}
        self._politiques: dict[int, _Politique] = {}
        # Compteurs de contrôle : parties déroulées, et décisions que l'état reconstruit n'a pas retrouvées
        self.parties_deroulees: int = 0
        self.decisions_non_retrouvees: int = 0

    # --- Outils communs ---

    def _table_de(self, cfg: GameConfig) -> _Table:
        return _table(cfg)

    def _politique_de(self, obs: PlayerObservation, table: _Table, base: GameState) -> _Politique:
        """Politique de déroulement de cette décision (la même pour toutes, sauf chez les joueurs à projet)."""
        return self._politique(table)

    def _politique(self, table: _Table) -> _Politique:
        pol = self._politiques.get(id(table))
        if pol is None:
            pol = _Politique(
                table,
                convention_entraide=self.convention_entraide,
                tie_seed=self.bot_seed,
            )
            self._politiques[id(table)] = pol
        else:
            pol.convention_entraide = self.convention_entraide
            pol.tie_seed = self.bot_seed
        return pol

    def _hasard(self, obs: PlayerObservation, phase: int) -> _Hasard:
        return _Hasard(self._graines[obs.observer_peuple] + obs.tour * 0x100000001B3 + phase * 0x9E3779B97F4A7C15)

    def _avenir(self, peuple: str, tour: int, k: int) -> GameScenario:
        """k-ième suite de tirages inventée par ce Peuple à ce tour (la même pour toutes ses décisions du tour)."""
        cle = (peuple, tour, k)
        sc = self._avenirs.get(cle)
        if sc is None:
            if len(self._avenirs) > 512:
                self._avenirs.clear()
            h = _Hasard(self._graines[peuple] ^ ((tour * 1009 + k) * 0xD1B54A32D192ED03))
            sc = GameScenario.generate(h.suivant())
            self._avenirs[cle] = sc
        return sc

    def _valeur(self, table: _Table, sim: GameState, avenir: GameScenario, pol: _Politique) -> int:
        """Finit le tour en cours, joue les suivants, et rend l'utilité du score final."""
        self.parties_deroulees += 1
        if table.candidat:
            res = sim.result if sim.result is not None else _derouler_candidat(sim, avenir, pol)
            return table.utilite(res, self.objectif, self.target_ratio, self.prime_equilibre_pct)
        _fin_de_tour(sim, pol)
        return table.utilite(_tours_suivants(sim, avenir, pol), self.objectif, self.target_ratio, self.prime_equilibre_pct)

    def _departager(
        self,
        nb: int,
        valeur: Callable[[int, int], int],
        budget: int,
        *,
        defaut: bool,
    ) -> int:
        """Élimination successive sur mondes communs. Rend l'indice du candidat retenu.

        `valeur(i, k)` : utilité du candidat `i` dans le monde `k`. Avec `defaut`, le candidat 0 est
        le choix par défaut : il va jusqu'en finale et n'est remplacé que si l'avantage de son rival,
        mesuré monde par monde, dépasse le bruit.
        """
        if nb <= 1:
            return 0
        vivants = list(range(nb))
        echantillons: list[list[int]] = [[] for _ in range(nb)]
        manches = 1
        while (1 << manches) < nb:
            manches += 1
        reste = budget
        k = 0
        for manche in range(manches):
            # Le budget restant se partage entre les manches restantes : la finale reçoit le reliquat
            nb_mondes = max(1, reste // ((manches - manche) * len(vivants)))
            reste -= nb_mondes * len(vivants)
            for i in vivants:
                ech = echantillons[i]
                for kk in range(k, k + nb_mondes):
                    ech.append(valeur(i, kk))
            k += nb_mondes
            if manche == manches - 1:
                break
            if all(echantillons[i] == echantillons[vivants[0]] for i in vivants):
                # Mêmes scores finals dans tous les mondes : les candidats se valent, inutile de poursuivre
                return 0 if defaut else vivants[0]
            garder = (len(vivants) + 1) // 2
            ordre = sorted(vivants, key=lambda i: (-sum(echantillons[i]), i))
            retenus = ordre[:garder]
            if defaut and 0 not in retenus:
                retenus[-1] = 0
            vivants = sorted(retenus)
        if not defaut:
            return min(vivants, key=lambda i: (-sum(echantillons[i]), i))
        rival = min((i for i in vivants if i != 0), key=lambda i: (-sum(echantillons[i]), i), default=0)
        if rival == 0:
            return 0
        # Écarts appariés : les deux finalistes ont vu les mêmes mondes, dans le même ordre
        e0 = echantillons[0]
        e1 = echantillons[rival]
        commun = min(len(e0), len(e1))
        somme = 0
        carres = 0
        for j in range(commun):
            d = e1[j] - e0[j]
            somme += d
            carres += d * d
        if somme <= 0 or commun < 2:
            return 0
        # somme² x (K - 1) > Z2 x (K x carres - somme²) : avantage au-delà de Z2 erreurs types
        if somme * somme * (commun - 1) > Z2_REMPLACEMENT * (commun * carres - somme * somme):
            return rival
        return 0

    # --- Pose muette ---

    @staticmethod
    def _ordonner(sim: GameState, seaux: list[list[Action]]) -> None:
        """Range les poses en forêt d'une même famille : la plus proche de la Parade d'abord, puis la plus boisée."""
        rayons = sim.rayons

        def cle(a: Action) -> tuple[int, int]:
            p = rayons[a[1]].parcelles[a[2] - 1]
            return (
                p.chiffre_grave - len(p.defenseurs) - p.insectes - (1 if p.duel else 0),
                -(p.arbres_debout + p.souches),
            )

        for f in (M_SOUTIEN, M_GARDE, M_FORET):
            if len(seaux[f]) > 1:
                seaux[f].sort(key=cle)  # tri stable : l'ordre canonique du moteur départage

    @staticmethod
    def _selection(seaux: list[list[Action]], poids: tuple[int, ...], nb: int) -> list[Action]:
        """Candidats : le premier coup de chaque famille, familles prises par poids décroissant."""
        familles = sorted((f for f in range(NB_FAMILLES) if seaux[f]), key=lambda f: (-poids[f], f))
        out: list[Action] = []
        rang = 0
        while len(out) < nb:
            ajout = False
            for f in familles:
                if rang < len(seaux[f]) and len(out) < nb:
                    out.append(seaux[f][rang])
                    ajout = True
            if not ajout:
                break
            rang += 1
        return out

    def _mondes(
        self, obs: PlayerObservation, base: GameState, table: _Table, provisoires: dict[int, Action], h: _Hasard
    ) -> Callable[[int], _Monde]:
        """Fabrique paresseuse des mondes d'une décision sous paravents fermés."""
        sieges = _sieges_caches(obs, table)
        pieces = _pieces_possibles(base, table) if sieges else []
        croyance = _Croyance(base, table, sieges, pieces, provisoires, avec_indices=obs.wave == 2) if sieges else None
        mondes: list[_Monde] = []
        peuple = obs.observer_peuple
        tour = obs.tour

        def monde(k: int) -> _Monde:
            while len(mondes) <= k:
                caches = croyance.tirer(h) if croyance is not None else []
                mondes.append((caches, self._avenir(peuple, tour, len(mondes)), h.suivant()))
            return mondes[k]

        return monde

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]
        table = self._table_de(obs.config)
        moi = obs.observer_seat
        base = _etat_de_base(obs, table)
        pol = self._politique_de(obs, table, base)
        confirmation = wave == 2 and bool(obs.tentative_wave2)
        h = self._hasard(obs, 3 if confirmation else wave)
        pol.semer(h.suivant())
        poids = POIDS_POSE[wave - 1][obs.tour >= TOUR_BASCULE]
        provisoires: dict[int, Action] = {}
        defaut: Action | None = None
        vue = base
        if confirmation:
            connues = dict(obs.tentative_wave2)
            if self.convention_entraide:
                attendues = pol.convenir(base, connues, frozenset(obs.wave2_locked_seats))
                provisoires = {s: a for s, a in attendues.items() if s != moi}
            else:
                attendues = dict(connues)
                provisoires = {s: a for s, a in connues.items() if s != moi}
            la_mienne = connues.get(moi)
            if la_mienne is not None and la_mienne in legal_actions:
                defaut = la_mienne
                if table.candidat and la_mienne[0] == "TUILE":
                    tid_m = str(la_mienne[1])
                    ts_m = base.tiles[tid_m]
                    if (
                        ts_m.status == STATUS_A_CONSTRUIRE
                        or not candidat_ralliement_sans_plafond(tid_m)
                    ):
                        deja_m = len(ts_m.occupants) + (1 if ts_m.tambour else 0)
                        allies_m = sum(
                            (2 if a[2] else 1)
                            for a in provisoires.values()
                            if a[0] == "TUILE" and str(a[1]) == tid_m
                        )
                        if deja_m + allies_m >= 2:
                            defaut = None
                if defaut is not None and self.convention_entraide and _est_ouverture(base, la_mienne):
                    # J'ai ouvert une tuile : j'y reste si la convention m'y donne une place
                    rivaux = sorted(
                        [s for s, a in provisoires.items() if a[0] == "TUILE" and a[1] == la_mienne[1]] + [moi],
                        key=lambda s: table.priorite[la_mienne[1]][s],
                    )
                    if len(rivaux) >= 2 and moi in rivaux[:2]:
                        return la_mienne
                    defaut = None
            voulue = attendues.get(moi)
            if self.convention_entraide and voulue is not None and voulue != la_mienne and voulue in legal_actions:
                defaut = voulue  # la convention m'envoie compléter une tuile ouverte
            vue = base.clone_fast()
            resolve_wave_simultaneous(vue, provisoires, wave=2)
            vue.wave = 2
        seaux = pol.classer(vue, moi, legal_actions, confirmation=(table.candidat and confirmation))
        self._ordonner(vue, seaux)
        if defaut is None:
            defaut = pol.pose_par_defaut(vue, moi, wave, legal_actions, seaux, poids)
        nb_candidats = CANDIDATS_POSE + self.budget
        candidats = [defaut]
        for a in self._selection(seaux, poids, nb_candidats):
            if a != defaut and len(candidats) < nb_candidats:
                candidats.append(a)
        if self.budget <= 0 or len(candidats) <= 1 or obs.own_extra_wave1_pawn:
            return defaut
        monde = self._mondes(obs, base, table, provisoires if confirmation else {}, h)

        def valeur(i: int, k: int) -> int:
            caches, avenir, graine = monde(k)
            sim = base.clone_fast()
            _cacher(sim, table, caches)
            pol.semer(graine)
            if table.candidat:
                cand_i = candidats[i]
                self.parties_deroulees += 1
                if confirmation:
                    connues_c = dict(obs.tentative_wave2)
                    locked_set = frozenset(obs.wave2_locked_seats)
                    w2_act = tuple(sorted(connues_c))
                    refl = tuple(s for s in w2_act if s not in locked_set)
                    sim.turn_cursor = TurnCursor(
                        stage="CAND_STEP2_CONFIRM",
                        w2_active_seats=w2_act,
                        w2_subs=tuple(sorted(connues_c.items())),
                        w2_locked=tuple((s, s in locked_set) for s in w2_act),
                        w2_legal=tuple(
                            (s, legal_actions if s == moi else list_legal_wave_actions(sim, s, wave=2))
                            for s in refl
                        ),
                        w2_final_subs=tuple(sorted(connues_c.items())),
                        refl_seats=refl,
                        refl_idx=0,
                    )
                    target_kind = "WAVE2_CONFIRM"
                elif wave == 1:
                    sim.turn_cursor = TurnCursor(stage="CAND_STEP2_INIT")
                    target_kind = "WAVE1"
                else:
                    sim.turn_cursor = TurnCursor(stage="CAND_STEP2_V2_INIT")
                    target_kind = "WAVE2"
                injected = False
                req_c = advance_until_decision(sim, avenir)
                while req_c is not None:
                    if not injected and req_c.seat == moi and req_c.kind == target_kind and cand_i in req_c.options:
                        ch_c: Any = cand_i
                        injected = True
                    else:
                        ch_c = pol.choix_req(sim, req_c)
                    apply_decision(sim, ch_c, avenir, actor_seat=req_c.seat, request_id=req_c.request_id)
                    req_c = advance_until_decision(sim, avenir)
                assert sim.result is not None
                return table.utilite(sim.result, self.objectif, self.target_ratio, self.prime_equilibre_pct)
            if table.exotique:
                ad = _Adaptateur(
                    sim,
                    pol,
                    {moi: candidats[i]} if wave == 1 else {},
                    {**provisoires, moi: candidats[i]} if wave == 2 else {},
                    None,
                )
                if wave == 1:
                    run_step2_pose_et_revelation(sim, ad)
                else:
                    run_wave2_and_reveal(sim, ad)
                init_turn_cursor(sim, "STEP3_INIT")
            elif wave == 1:
                _vague1(sim, pol, {moi: candidats[i]})
                _vague2(sim, pol, {}, None, convenir=True)
            else:
                _vague2(sim, pol, {**provisoires, moi: candidats[i]}, None, convenir=not confirmation)
            return self._valeur(table, sim, avenir, pol)

        return candidats[self._departager(len(candidats), valeur, BUDGET_POSE * self.budget, defaut=True)]

    def choose_wave2_lock(
        self,
        obs: PlayerObservation,
        chosen_action: Action,
        legal_actions: tuple[Action, ...],
    ) -> bool:
        """Choix définitif, sauf pour une pose sans engagement ou une tuile ouverte seul : En réflexion."""
        if not self.convention_entraide:
            return True
        table = self._table_de(obs.config)
        base = _etat_de_base(obs, table)
        pol = self._politique_de(obs, table, base)
        pol.semer(1)
        seaux = pol.classer(base, obs.observer_seat, legal_actions)
        for f in _FAMILLES_REVISABLES:
            if chosen_action in seaux[f]:
                return False
        return True

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        if dice[0] == dice[1]:
            return 0
        table = self._table_de(obs.config)
        moi = obs.observer_seat
        base = _etat_de_base(obs, table)
        pol = self._politique_de(obs, table, base)
        pol.semer(1)
        provisoires = dict(obs.tentative_wave2)
        vue = base
        if provisoires:
            vue = base.clone_fast()
            resolve_wave_simultaneous(vue, provisoires, wave=2)
        prefere = pol.de(vue, moi)
        if self.budget <= 0 or obs.paravents_ouverts:
            return prefere
        ordre = (prefere, 1 - prefere)
        h = self._hasard(obs, 5 if provisoires else 4)
        monde = self._mondes(obs, base, table, {s: a for s, a in provisoires.items() if s != moi}, h)
        avant_pose = obs.wave == 1

        def valeur(i: int, k: int) -> int:
            caches, avenir, graine = monde(k)
            sim = base.clone_fast()
            _cacher(sim, table, caches)
            pol.semer(graine)
            if table.candidat:
                die_idx = ordre[i]
                self.parties_deroulees += 1
                sd_o = sim.seat_draws[moi]
                if len(sd_o.dice) == 2:
                    sd_o.kept_die = sd_o.dice[die_idx]
                    sd_o.discarded_die = sd_o.dice[1 - die_idx]
                if provisoires:
                    locked_set = frozenset(obs.wave2_locked_seats)
                    w2_act = tuple(sorted(provisoires))
                    refl = tuple(s for s in w2_act if s not in locked_set)
                    sim.turn_cursor = TurnCursor(
                        stage="CAND_STEP2_CONFIRM" if refl else "CAND_STEP2_FINISH",
                        w2_active_seats=w2_act,
                        w2_subs=tuple(sorted(provisoires.items())),
                        w2_locked=tuple((s, s in locked_set) for s in w2_act),
                        w2_legal=tuple((s, list_legal_wave_actions(sim, s, wave=2)) for s in refl),
                        w2_final_subs=tuple(sorted(provisoires.items())),
                        refl_seats=refl,
                        refl_idx=0,
                    )
                elif avant_pose:
                    sim.turn_cursor = TurnCursor(stage="CAND_STEP2_INIT")
                else:
                    sim.turn_cursor = TurnCursor(stage="CAND_STEP2_V2_INIT")
                res_c = _derouler_candidat(sim, avenir, pol)
                return table.utilite(res_c, self.objectif, self.target_ratio, self.prime_equilibre_pct)
            if table.exotique:
                ad = _Adaptateur(sim, pol, {}, provisoires, ordre[i])
                if avant_pose:
                    run_step2_pose_et_revelation(sim, ad)
                else:
                    run_wave2_and_reveal(sim, ad)
                init_turn_cursor(sim, "STEP3_INIT")
            else:
                if avant_pose:
                    _vague1(sim, pol, {})
                _vague2(sim, pol, provisoires, ordre[i], convenir=not provisoires)
            return self._valeur(table, sim, avenir, pol)

        return ordre[self._departager(2, valeur, BUDGET_DE * self.budget, defaut=True)]

    # --- Paravents ouverts : pouvoirs, mises En jeu, Accalmie ---

    def _decider_ouvert(self, obs: PlayerObservation, options: tuple[Any, ...]) -> Any:
        if len(options) == 1:
            return options[0]
        table = self._table_de(obs.config)
        base = _etat_de_base(obs, table)
        pol = self._politique_de(obs, table, base)
        h = self._hasard(obs, 6)
        pol.semer(h.suivant())
        probe = base.clone_fast()
        req = advance_until_decision(probe, stop_after_turn=True)
        if (
            req is None
            or current_decision_request(probe) != req
            or req.seat != obs.observer_seat
            or req.options != options
        ):
            self.decisions_non_retrouvees += 1
            return options[0]
        defaut = pol.choix_req(probe, req)
        if self.budget <= 0:
            return defaut
        nb_max = 4 + 2 * self.budget
        candidats: list[Any] = [defaut] + [o for o in options if o != defaut]
        if len(candidats) > nb_max and base.fins is not None and base.fins.essai is not None:
            # Présages et Cartes à l'essai : les options que la politique juge utiles passent devant
            tetes = pol.options_utiles(probe, req)
            candidats = [defaut] + [o for o in tetes if o != defaut] + [o for o in candidats[1:] if o not in tetes]
            nb_tetes = min(len(tetes), nb_max - 3)
            figes = candidats[: 1 + nb_tetes]
            reste_e = [o for o in candidats if o not in figes]
            if options[0][0] in _RENONCER and options[0] in reste_e:
                figes.append(options[0])
                reste_e.remove(options[0])
            depart_e = h.sous(len(reste_e))
            a_tirer_e = nb_max - len(figes)
            candidats = figes + [reste_e[(depart_e + (j * len(reste_e)) // a_tirer_e) % len(reste_e)] for j in range(a_tirer_e)]
        elif len(candidats) > nb_max:
            # Trop d'options pour le budget : la préférée, celle qui renonce, et un tirage régulier du reste
            reste = candidats[1:]
            garde: list[Any] = [defaut]
            if options[0] != defaut and options[0][0] in _RENONCER:
                garde.append(options[0])
                reste = [o for o in reste if o != options[0]]
            depart = h.sous(len(reste))
            a_tirer = nb_max - len(garde)
            garde.extend(reste[(depart + (j * len(reste)) // a_tirer) % len(reste)] for j in range(a_tirer))
            candidats = garde
        graines: list[int] = []
        peuple = obs.observer_peuple
        tour = obs.tour

        def valeur(i: int, k: int) -> int:
            while len(graines) <= k:
                graines.append(h.suivant())
            sim = probe.clone_fast()
            pol.semer(graines[k])
            apply_decision(sim, candidats[i], actor_seat=req.seat, request_id=req.request_id)
            return self._valeur(table, sim, self._avenir(peuple, tour, k), pol)

        return candidats[self._departager(len(candidats), valeur, BUDGET_OUVERT * self.budget, defaut=True)]

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        if len(items) != 2:
            return items
        choisi = self._decider_ouvert(obs, (items, (items[1], items[0])))
        return tuple(str(x) for x in choisi)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        return self._decider_ouvert(obs, options)

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        return self._decider_ouvert(obs, legal_actions)


def make_famille3_agent(
    kind: str,
    *,
    bot_seed: int = 0,
    objective: object = None,
    target_ratio: float = 0.65,
    convention_entraide: bool = True,
    prime_equilibre_pct: int = PRIME_EQUILIBRE_PCT,
) -> Agent:
    """Instancie un profil de la 3e famille par son nom canonique."""
    if kind not in FAMILLE3_BUDGETS:
        raise ValueError(f"Profil de la 3e famille inconnu : {kind!r}")
    return RolloutAgent(
        bot_seed=bot_seed,
        budget=FAMILLE3_BUDGETS[kind],
        objective=objective,
        target_ratio=target_ratio,
        convention_entraide=convention_entraide,
        prime_equilibre_pct=prime_equilibre_pct,
    )


__all__ = (
    "FAMILLE3_BUDGETS",
    "FAMILLE3_KINDS",
    "OBJECTIFS",
    "RolloutAgent",
    "make_famille3_agent",
)
