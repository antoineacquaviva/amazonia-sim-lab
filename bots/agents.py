"""Agents compatibles v1.0-rc1 S1 (100 % stdlib PyPy/CPython, zéro heuristique spécifique aux tuiles)."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from engine.assises import (
    PEUPLE_INSECTES,
    PEUPLE_MAMMIFERES,
    PEUPLE_REPTILES,
    UNIVERSAL_RANK,
)
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.core import Action
from engine.rng import (
    MACHINE_ABATTEUSE,
    PIECE_KIND_MACHINE,
    BagPiece,
    BotRng,
)
from engine.state import (
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    GameState,
    PlayerObservation,
    RayonObs,
    TileObs,
)

AGENT_KINDS: tuple[str, ...] = (
    "B0_HASARD",
    "B0_UNIFORME",
    "B0_FAMILLES",
    "B1_MYOPE",
    "B1_5_OCCASIONNEL",
    "B2_BONNE_MUET",
    "B3_EXCELLENTE_MUET",
    "B4_EXCELLENTE_OUVERT",
    "C4_ATTENTIF_OUVERT",
)


def _visible_threat_for_ray(obs: PlayerObservation, ray: RayonObs) -> tuple[int, int, int]:
    """Score (sévérité_par_défenseur_absent, parcelle_cible, défaut) basé UNIQUEMENT sur obs."""
    if ray.est_rase:
        return (0, 0, 0)
    dr = ray.dernier_rempart or 0
    patron_here = obs.patron_ray == ray.seat
    best_sev = 0
    best_rang = dr
    best_def_gap = 0

    for sd in obs.seat_draws:
        piece = sd.revealed_piece
        if piece is None or piece.kind != PIECE_KIND_MACHINE:
            continue
        if piece.peuple != ray.peuple:
            continue
        if not sd.dice:
            continue
        mach = ray.abatteuse if piece.subtype == MACHINE_ABATTEUSE else ray.bulldozer
        if mach.retiree or mach.anneaux >= 1:
            continue
        # Utiliser le dé conservé si connu (ou le plus menaçant si Oiseaux visible sous Tisseur)
        col = sd.dice[0]
        tac = obs.tactic_at(col)
        pos = mach.pos
        for _ in range(tac.avance):
            nxt = next(
                (
                    r
                    for r in range(pos + 1, 6)
                    if ray.parcelles[r - 1].est_boisee_non_couverte
                ),
                None,
            )
            if nxt is None or (dr and nxt > dr):
                break
            pos = nxt
        p = ray.parcelles[pos - 1]
        if p.piege:
            continue
        seuil = max(1, p.chiffre_grave + tac.mod_seuil)
        cur_def = len(p.defenseurs) + p.insectes + (1 if p.duel else 0)
        gap = max(0, seuil - cur_def)
        is_crit = patron_here or (pos == dr)
        sev = (100 if is_crit else 30) + p.arbres_debout * 8 + p.souches * 3
        if piece.subtype == MACHINE_ABATTEUSE:
            sev += 10
        if gap == 0:
            sev = sev // 5
        if sev > best_sev:
            best_sev = sev
            best_rang = pos
            best_def_gap = gap

    return (best_sev, best_rang, best_def_gap)


class UniformRandomAgent:
    """Bot aléatoire légal uniforme (flux BotRng indépendant par Peuple)."""

    def __init__(self, bot_seed: int = 0) -> None:
        self.rng = BotRng(bot_seed)

    def _pick(self, obs: PlayerObservation, seq: Sequence[Action]) -> Action:
        return self.rng.choice(obs.observer_peuple, seq)

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        _ = wave
        return self._pick(obs, legal_actions)

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        _ = (piece, dice)
        return self.rng.randbelow(obs.observer_peuple, 2)

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        _ = context
        if len(items) <= 1:
            return items
        if self.rng.randbelow(obs.observer_peuple, 2) == 0:
            return items
        return tuple(reversed(items))

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        _ = (context, tile_id)
        return self._pick(obs, options)

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        return self._pick(obs, legal_actions)


class FamilyRandomAgent(UniformRandomAgent):
    """Bot aléatoire légal uniforme par famille d'action (`action[0]`), puis uniforme dans la famille."""

    def _pick_by_family(
        self, obs: PlayerObservation, options: Sequence[Action]
    ) -> Action:
        groups: dict[str, list[Action]] = {}
        for act in options:
            fam = str(act[0])
            groups.setdefault(fam, []).append(act)
        fam_keys = tuple(sorted(groups.keys()))
        chosen_fam = self.rng.choice(obs.observer_peuple, fam_keys)
        return self.rng.choice(obs.observer_peuple, groups[chosen_fam])

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        _ = wave
        return self._pick_by_family(obs, legal_actions)

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        _ = (context, tile_id)
        return self._pick_by_family(obs, options)

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        return self._pick_by_family(obs, legal_actions)


class AttentiveCoreAgent:
    """Agent agnostique des tuiles v1.0-rc1 : lit uniquement PlayerObservation (zéro fuite)."""

    def __init__(self, bot_seed: int = 0) -> None:
        self.rng = BotRng(bot_seed)

    def _tie(self, obs: PlayerObservation) -> float:
        return self.rng.random(obs.observer_peuple)

    def _score_wave_action(
        self,
        obs: PlayerObservation,
        act: Action,
        *,
        wave: int,
        ray_threats: tuple[tuple[int, int, int], ...] | None = None,
        tile_map: dict[str, TileObs] | None = None,
    ) -> float:
        if act[0] == "PASSER":
            return -1e9
        if act[0] == "FORET":
            _, r_seat_raw, rang_raw, with_duel_raw = act
            r_seat, rang, with_duel = int(r_seat_raw), int(rang_raw), bool(with_duel_raw)
            ray = obs.rayons[r_seat]
            p = ray.parcelles[rang - 1]
            sev, t_rang, gap = (
                ray_threats[r_seat]
                if ray_threats is not None
                else _visible_threat_for_ray(obs, ray)
            )
            score = 0.0
            if sev > 0 and rang == t_rang:
                score += float(sev)
                if gap == 1:
                    score += 35.0
                elif gap == 2 and with_duel:
                    score += 40.0
                elif gap >= 2:
                    score += 15.0
            else:
                # Protection générique de base (Dernier Rempart / Patron / Abatteuse)
                if obs.patron_ray == r_seat:
                    score += 22.0
                if ray.dernier_rempart == rang:
                    score += 16.0
                if ray.abatteuse.pos == rang and not ray.abatteuse.retiree:
                    score += 10.0
                score += p.arbres_debout * 2.5 + p.souches * 0.5
            if with_duel:
                # Préserver le Duel si le combat n'est pas critique
                score += 6.0 if (sev > 0 and rang == t_rang and gap >= 2) else -10.0
            # Légère préférence pour son propre rayon en vague 1
            if wave == 1 and r_seat == obs.observer_seat:
                score += 4.0
            return score + 1e-4 * self._tie(obs)

        # Action ("TUILE", tid, with_tambour)
        _, tid_raw, with_tamb_raw = act
        tid = str(tid_raw)
        with_tamb = bool(with_tamb_raw)
        to = tile_map[tid] if tile_map is not None else obs.tile(tid)
        td = CATALOG_30_TILES[tid]
        score = 18.0
        if to.status == STATUS_A_CONSTRUIRE:
            if len(to.occupants) == 1:
                score += 26.0  # Compléter une construction
            else:
                score += 12.0 if obs.tour <= 3 else 4.0
        elif td.famille == FAMILLE_REVE and to.status == STATUS_ACTIF:
            # Défense générique d'un Rêve sur la piste
            if len(to.occupants) == 1:
                score += 20.0
            else:
                score += 10.0
        elif td.famille == FAMILLE_GARDIEN and to.status == STATUS_ACTIF:
            score += 14.0
        if with_tamb:
            score += 8.0 if (to.status == STATUS_ACTIF and obs.tour <= 5) else 2.0
        return score + 1e-4 * self._tie(obs)

    def choose_wave_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
        *,
        wave: int,
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]
        ray_threats = tuple(_visible_threat_for_ray(obs, r) for r in obs.rayons)
        tile_map = {t.tile_id: t for t in obs.tiles}
        # Clé secondaire canonique sans dépendance à l'indice de siège
        best_act = legal_actions[0]
        best_key: tuple[float, tuple[Any, ...]] | None = None
        for act in legal_actions:
            sc = self._score_wave_action(
                obs, act, wave=wave, ray_threats=ray_threats, tile_map=tile_map
            )
            if act[0] == "FORET":
                tie_k: tuple[Any, ...] = (
                    "FORET",
                    UNIVERSAL_RANK[obs.config.peuples[int(act[1])]],
                    int(act[2]),
                    1 if act[3] else 0,
                )
            elif act[0] == "TUILE":
                tie_k = ("TUILE", str(act[1]), 1 if act[2] else 0)
            else:
                tie_k = ("PASSER",)
            key = (sc, tie_k)
            if best_key is None or key[0] > best_key[0] or (
                key[0] == best_key[0] and key[1] < best_key[1]
            ):
                best_key = key
                best_act = act
        return best_act

    def choose_oiseaux_die(
        self,
        obs: PlayerObservation,
        piece: BagPiece,
        dice: tuple[int, int],
    ) -> int:
        # Préférer la tactique la plus douce (SUR_PLACE > DEVANT > AU_LOIN), sans règle de tuile
        target_peuple = piece.peuple
        if target_peuple is None:
            return 0
        t_seat = obs.config.seat_of(target_peuple)
        if t_seat is not None and obs.rayons[t_seat].est_rase:
            return 0
        order_pref = {"SUR_PLACE": 3, "DEVANT": 2, "AU_LOIN": 1}
        s0 = (order_pref.get(obs.tactic_at(dice[0]).name, 0), dice[0])
        s1 = (order_pref.get(obs.tactic_at(dice[1]).name, 0), dice[1])
        return 0 if s0 >= s1 else 1

    def choose_order(
        self,
        obs: PlayerObservation,
        context: str,
        items: tuple[str, ...],
    ) -> tuple[str, ...]:
        _ = (obs, context)
        return tuple(sorted(items))

    def choose_option(
        self,
        obs: PlayerObservation,
        context: str,
        tile_id: str,
        options: tuple[Action, ...],
    ) -> Action:
        _ = (context, tile_id)
        if len(options) == 1:
            return options[0]
        # Préférence générique pour agir plutôt que PASSER/ARRETER, tri canonique par Peuple
        non_pass = [o for o in options if o[0] not in ("PASSER", "ARRETER")]
        pool = non_pass if non_pass else list(options)
        if context == "STEP3_NID_PARCEL":
            # Poser le Nid sur la parcelle de rang maximal proche d'une machine / Dernier Rempart
            return max(
                pool,
                key=lambda o: (
                    int(o[2]),
                    -UNIVERSAL_RANK[obs.config.peuples[int(o[1])]],
                ),
            )
        if context == "STEP3_SIFFLEUR_COL":
            return max(pool, key=lambda o: int(o[1]))
        if context in ("STEP4A3_INSECTE_1", "STEP4A3_INSECTE_2"):
            for o in pool:
                if o[0] == "SOURCE_RESERVE":
                    return o
            return options[0]  # Ne pas dépouiller la forêt au hasard
        if context in ("STEP4A3_COLIBRI_1", "STEP4A3_COLIBRI_2"):
            res_opts = [o for o in pool if o[0] == "COLIBRI_RESERVE"]
            if res_opts:
                return max(
                    res_opts,
                    key=lambda o: (
                        int(o[2]),
                        -UNIVERSAL_RANK[obs.config.peuples[int(o[1])]],
                    ),
                )
            return options[0]
        if context == "STEP4A2_ACTIVISTE":
            res_opts = [o for o in pool if o[0] == "ACTIVISTE_RESERVE"]
            if res_opts:
                return max(
                    res_opts,
                    key=lambda o: (
                        int(o[2]),
                        -UNIVERSAL_RANK[obs.config.peuples[int(o[1])]],
                    ),
                )
            return options[0]
        # Les options moteur sont déjà ordonnées canoniquement (Peuples universels, rang, tile_id)
        return pool[0]

    def choose_accalmie_action(
        self,
        obs: PlayerObservation,
        legal_actions: tuple[Action, ...],
    ) -> Action:
        if len(legal_actions) == 1:
            return legal_actions[0]
        # Priorité générique : ENRACINER (progresse vers Triomphe / conversions) > TENDRE_PIEGE > INFILTRER > PASSER
        enr = [a for a in legal_actions if a[0] == "ENRACINER"]
        if enr:
            return min(enr, key=lambda a: (str(a[1]), str(a[2])))
        if obs.tour < 7:
            piege = [
                a
                for a in legal_actions
                if a[0] == "TENDRE_PIEGE" and a[3] == "RESERVE"
            ]
            if piege:
                return max(
                    piege,
                    key=lambda a: (
                        obs.rayons[int(a[4])].parcelles[int(a[5]) - 1].arbres_debout,
                        int(a[5]),
                        -UNIVERSAL_RANK[obs.config.peuples[int(a[4])]],
                    ),
                )
            inf = [a for a in legal_actions if a[0] == "INFILTRER"]
            if inf and obs.tour <= 5:
                return inf[0]
        return ("PASSER",)


class MyopicCoreAgent(AttentiveCoreAgent):
    """Profil myope : ignore la planification de construction au profit de la défense directe."""

    def _score_wave_action(
        self,
        obs: PlayerObservation,
        act: Action,
        *,
        wave: int,
        ray_threats: tuple[tuple[int, int, int], ...] | None = None,
        tile_map: dict[str, TileObs] | None = None,
    ) -> float:
        base = super()._score_wave_action(
            obs, act, wave=wave, ray_threats=ray_threats, tile_map=tile_map
        )
        if act[0] == "FORET":
            return base + 20.0
        return base - 10.0


class OccasionalCoreAgent(AttentiveCoreAgent):
    """Profil occasionnel : bruit modéré dans le choix de pose."""

    def _score_wave_action(
        self,
        obs: PlayerObservation,
        act: Action,
        *,
        wave: int,
        ray_threats: tuple[tuple[int, int, int], ...] | None = None,
        tile_map: dict[str, TileObs] | None = None,
    ) -> float:
        return (
            super()._score_wave_action(
                obs, act, wave=wave, ray_threats=ray_threats, tile_map=tile_map
            )
            + 12.0 * self._tie(obs)
        )


class DoctrineCoreAgent(AttentiveCoreAgent):
    """Profil orienté construction / Enracinement."""

    def _score_wave_action(
        self,
        obs: PlayerObservation,
        act: Action,
        *,
        wave: int,
        ray_threats: tuple[tuple[int, int, int], ...] | None = None,
        tile_map: dict[str, TileObs] | None = None,
    ) -> float:
        base = super()._score_wave_action(
            obs, act, wave=wave, ray_threats=ray_threats, tile_map=tile_map
        )
        if act[0] == "TUILE":
            return base + 14.0
        return base


class ExpertRolloutCoreAgent(AttentiveCoreAgent):
    """Compatibilité interface : hérite du profil attentif sans accès à l'état caché."""

    def __init__(self, bot_seed: int = 0, n_samples: int = 1) -> None:
        super().__init__(bot_seed=bot_seed)
        self.n_samples = n_samples


def evaluate_post_turn_state(state: GameState) -> float:
    """Évaluation rapide d'état v1.0-rc1 (arbres, souches, symboles de Repousse)."""
    g_rep, r_rep, n_rep = state.count_rooted_by_family()
    symboles = g_rep + 2 * n_rep
    if state.tiles.get("#25") is not None and state.tiles["#25"].status in (
        STATUS_ACTIF,
        STATUS_EN_REPOUSSE,
    ):
        symboles += state.total_insectes_en_foret()
    if state.tiles.get("#29") is not None and state.tiles["#29"].status in (
        STATUS_ACTIF,
        STATUS_EN_REPOUSSE,
    ):
        symboles += r_rep
    arbres = state.total_arbres()
    souches = state.total_souches()
    score_est = arbres + min(souches, symboles)
    return float(score_est) + 0.1 * float(g_rep + r_rep + n_rep)


def make_agent(kind: str, *, bot_seed: int = 0) -> AttentiveCoreAgent | UniformRandomAgent:
    if kind in ("B0_HASARD", "B0_UNIFORME"):
        return UniformRandomAgent(bot_seed=bot_seed)
    if kind == "B0_FAMILLES":
        return FamilyRandomAgent(bot_seed=bot_seed)
    if kind == "B1_MYOPE":
        return MyopicCoreAgent(bot_seed=bot_seed)
    if kind == "B1_5_OCCASIONNEL":
        return OccasionalCoreAgent(bot_seed=bot_seed)
    if kind in ("B2_BONNE_MUET", "B3_EXCELLENTE_MUET", "B4_EXCELLENTE_OUVERT", "C4_ATTENTIF_OUVERT"):
        return AttentiveCoreAgent(bot_seed=bot_seed)
    raise ValueError(f"Profil d'agent inconnu : {kind!r}")


_ = (
    FAMILLE_GARDIEN,
    FAMILLE_NID,
    PEUPLE_INSECTES,
    PEUPLE_MAMMIFERES,
    PEUPLE_REPTILES,
)
