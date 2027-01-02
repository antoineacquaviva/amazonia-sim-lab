"""Tests du mini-plateau des fins anticipées (règle à l'essai, décisions d'auteur du 1er janvier 2027).

Trois règles, éteintes par défaut, écrites en options de `GameConfig` :
- `jeton_special` : un Défenseur posé sur un Gardien bâti y reste en consigne ; son joueur prend un jeton qui se
  pose seul, en forêt seulement, et vaut 2. Après une Parade réussie le jeton quitte le jeu et le Défenseur revient ;
- `pions_oubli` : chaque Oubli retire un pion de sa case ; sans pion, plus d'Oubli ;
- `mini_plateau` : zone A (palets sortis ce tour-ci), zone B, zone Éveil et zone Sommeil. La partie s'arrête quand
  B est pleine et qu'une zone de fin ouverte est pleine.
"""

from __future__ import annotations

from collections import Counter
from typing import Any, cast

import pytest

from analysis.lecteurs_v1.journal_io import validate_fact_journal
from bots import make_agent
from engine import (
    ALL_197_CIRCLES,
    ALL_394_ORIENTED_CIRCLES,
    RULESET_PROFILE_CANDIDAT,
    GameConfig,
    GameScenario,
    GameState,
    audit_invariants,
    play_game,
)
from engine import candidat as moteur
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_REVE
from engine.fin_alternative import (
    check_central_stop,
    consommer_pion_oubli,
    fin_eveil_ouverte,
    fin_sommeil_ouverte,
    limite_zone_a,
    mini_plateau_fin_assaut,
    taille_zone,
    verser_jeton_zone_eveil,
)
from engine.rng import MACHINE_ABATTEUSE, MACHINE_BULLDOZER
from engine.state import (
    OUTCOME_TRIOMPHE_EVEIL,
    OUTCOME_TRIOMPHE_SOMMEIL,
    STATUS_A_CONSTRUIRE,
    STATUS_ACTIF,
)

REMANIE: dict[str, Any] = {
    "tenir_coute_que_coute": False,
    "coups_d_eclat": False,
    "harpie_une_proie": True,
    "piege_sur_demande": True,
}
JETON: dict[str, Any] = {**REMANIE, "protection_gardien": True, "jeton_special": True}
PIONS: tuple[int, ...] = (1, 1, 1, 1, 1, 0)
TOUT: dict[str, Any] = {**JETON, "pions_oubli": PIONS, "mini_plateau": True}

SAUVAGES = {"MAMMIFERES", "REPTILES", "OISEAUX"}
ONIRIQUES = {"HUMAINS", "ENTITES"}


def _gardiens(peuples: tuple[str, ...]) -> int:
    cfg = GameConfig(peuples=peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT)
    return sum(CATALOG_30_TILES[t].famille == FAMILLE_GARDIEN for t in cfg.active_tiles)


def _reves(peuples: tuple[str, ...]) -> int:
    cfg = GameConfig(peuples=peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT)
    return sum(CATALOG_30_TILES[t].famille == FAMILLE_REVE for t in cfg.active_tiles)


# Une table à quatre avec les deux fins ouvertes, des Gardiens et des Rêves
CERCLE = next(
    c
    for c in ALL_197_CIRCLES
    if c.n_players == 4 and SAUVAGES & set(c.peuples) and ONIRIQUES & set(c.peuples) and _gardiens(c.peuples) >= 4 and _reves(c.peuples) >= 2
)
SANS_ONIRIQUE = next(c for c in ALL_197_CIRCLES if not ONIRIQUES & set(c.peuples))
SANS_SAUVAGE = next(c for c in ALL_197_CIRCLES if not SAUVAGES & set(c.peuples))


def _d(op: dict[str, Any]) -> dict[str, str]:
    return dict(x.split("=", 1) for x in op["detail"].split(";") if "=" in x)


def _cfg(peuples: tuple[str, ...], **options: Any) -> GameConfig:
    return GameConfig(peuples=peuples, difficulty="NORMAL", ruleset_profile=RULESET_PROFILE_CANDIDAT, **options)


def _jouer(
    prof: str, peuples: tuple[str, ...], seed: int = 4242, *, agent: Any = None, **options: Any
) -> tuple[GameState, Any, list[dict[str, Any]]]:
    st = GameState(_cfg(peuples, **options), record_journal=True)
    ag = agent if agent is not None else make_agent(prof, bot_seed=5)
    res = play_game(st, GameScenario.generate(seed), cast(Any, ag), check_invariants=True)
    assert st.fact_journal is not None
    return st, res, st.fact_journal.to_dict()["operations"]


class _Pilote:
    """Enveloppe d'un joueur simulé : mène le projet (Gardiens, consignes, jetons, Rêves) et contrôle la règle.

    - aux Tours 1 et 2, en 2e vague, les deux Peuples du lien bâtissent le premier Gardien à construire, puis le
      premier Rêve ;
    - un Défenseur libre va en consigne dès qu'un emplacement est offert ;
    - un jeton en main se joue sur la pose que le joueur de base aurait faite ;
    - les deux Peuples du lien servent le Rêve en jeu de plus petit numéro, en 1re vague.
    À chaque pose, il vérifie ce que la règle autorise.
    """

    def __init__(self, inner: Any, *, reves: bool = False, gardiens: int = 2) -> None:
        self._i = inner
        self._reves = reves
        self._gardiens = gardiens
        self._choix: dict[tuple[int, int], Any] = {}
        self.consignes = 0
        self.jetons = 0
        self.passes_avec_jeton = 0

    def __getattr__(self, k: str) -> Any:
        return getattr(self._i, k)

    def _controler(self, obs: Any, legal: tuple[Any, ...], wave: int) -> None:
        me = obs.observer_seat
        fins = obs.fins
        etat = {t: (s, m) for t, s, m in obs.protection}
        poses = {t for _cle, v in fins.jetons_foret for t in v} | {t for _cle, v in fins.jetons_pares for t in v}
        en_main = {t for t, (s, m) in etat.items() if s == me and m and t not in poses}
        attente = sum(1 for s, m in etat.values() if s == me and not m)
        for a in legal:
            if a[0] == "PROTEGER":
                tuile = obs.tile(str(a[1]))
                assert CATALOG_30_TILES[str(a[1])].famille == FAMILLE_GARDIEN
                assert tuile.status != STATUS_A_CONSTRUIRE and not tuile.in_bag
                assert str(a[1]) not in etat and obs.hands[me] >= 1
                if obs.config.jeton_reserve == "GARDIEN":
                    assert dict(fins.jetons_gardien)[str(a[1])] > 0, "pas de consigne sur un Gardien sans jeton"
                else:
                    assert fins.jetons_reserve[me] - attente > 0, "pas de consigne sans jeton en réserve"
            elif a[0] == "FORET" and len(a) >= 5:
                assert str(a[4]) in en_main, "seul un jeton tenu en main peut se poser"
                assert not a[3], "le Duel n'accompagne pas le jeton"
                assert wave == 2 or int(a[1]) == me, "en 1re vague, le jeton se pose chez soi"
            elif a[0] == "PASSER" and len(legal) > 1:
                assert obs.hands[me] == 0 and en_main, "on ne passe que si l'on n'a plus que des jetons en main"

    def choose_wave_action(self, obs: Any, legal_actions: Any, *, wave: int) -> Any:
        legal = tuple(legal_actions)
        me = obs.observer_seat
        if obs.fins is not None and obs.config.jeton_special:
            self._controler(obs, legal, wave)
        base = self._i.choose_wave_action(obs, legal_actions, wave=wave)
        if len(legal) == 1:
            return base
        if obs.tentative_wave2 or obs.wave2_locked_seats:
            voulu = self._choix.get((me, obs.tour))
            return voulu if (voulu is not None and voulu in legal) else base
        cfg = obs.config
        choix: Any = None
        if wave == 2 and obs.tour <= 2:
            for famille, plafond in ((FAMILLE_GARDIEN, self._gardiens), (FAMILLE_REVE, 1 if self._reves else 0)):
                tuiles = [t for t in obs.tiles if CATALOG_30_TILES[t.tile_id].famille == famille]
                if choix is None and sum(1 for t in tuiles if t.status != STATUS_A_CONSTRUIRE) < plafond:
                    a_batir = sorted((t.tile_id for t in tuiles if t.status == STATUS_A_CONSTRUIRE and not t.in_bag), key=lambda t: int(t[1:]))
                    if a_batir and me in cfg.tile_lien_seats(a_batir[0]) and ("TUILE", a_batir[0], False) in legal:
                        choix = ("TUILE", a_batir[0], False)
        if choix is None and self._reves and wave == 1:
            en_jeu = sorted(
                (t for t in obs.tiles if CATALOG_30_TILES[t.tile_id].famille == FAMILLE_REVE and t.status == STATUS_ACTIF),
                key=lambda t: int(t.tile_id[1:]),
            )
            if en_jeu and me in cfg.tile_lien_seats(en_jeu[0].tile_id) and ("TUILE", en_jeu[0].tile_id, False) in legal:
                choix = ("TUILE", en_jeu[0].tile_id, False)
        if choix is None and wave == 2:
            consignes = [a for a in legal if a[0] == "PROTEGER" and cfg.tile_frontier_seats(str(a[1]))[(int(obs.tour) + 1) % 2] == me]
            if consignes:
                choix = min(consignes, key=lambda a: int(str(a[1])[1:]))
        if choix is None and base[0] == "FORET" and len(base) == 4 and not base[3]:
            avec_jeton = sorted(a for a in legal if a[0] == "FORET" and len(a) >= 5 and (a[1], a[2]) == (base[1], base[2]))
            if avec_jeton:
                choix = avec_jeton[0]
        if wave == 2:
            self._choix[(me, obs.tour)] = choix
        rendu = base if choix is None else choix
        if rendu[0] == "PROTEGER":
            self.consignes += 1
        elif rendu[0] == "FORET" and len(rendu) >= 5:
            self.jetons += 1
        elif rendu[0] == "PASSER" and len(legal) > 1:
            self.passes_avec_jeton += 1
        return rendu

    def choose_wave2_lock(self, obs: Any, chosen: Any, legal: Any) -> bool:
        if self._choix.get((obs.observer_seat, obs.tour)) is not None:
            return True
        return bool(self._i.choose_wave2_lock(obs, chosen, legal))


def _pilote(prof: str = "B3_ATTENTIF", **kw: Any) -> _Pilote:
    return _Pilote(make_agent(prof, bot_seed=5), **kw)


# --- Options et validation ---


def test_defauts_inchanges_et_validation() -> None:
    cfg = _cfg(CERCLE.peuples)
    assert not cfg.jeton_special and not cfg.jeton_usage_unique and not cfg.mini_plateau and cfg.pions_oubli is None
    assert cfg.zone_a is None and cfg.zone_b is None and cfg.zone_eveil is None and cfg.zone_sommeil is None
    st = GameState(cfg)
    assert st.fins is None and st.make_observation(0).fins is None and st.clone().fins is None
    assert not fin_eveil_ouverte(cfg) and not fin_sommeil_ouverte(cfg)
    for mauvais in (
        {"jeton_special": True},
        {"protection_gardien": True, "marqueur_jusqu_a_parade": True, "jeton_special": True},
        {"protection_gardien": True, "jeton_usage_unique": True},
        {"jetons_par_peuple": 0},
        {"jetons_par_gardien": 0},
        {"jeton_reserve": "BOITE"},
        {"pions_oubli": (1, 1, 1)},
        {"pions_oubli": (1, 1, 1, 1, 1, -1)},
        {"mini_plateau": True, "zone_a": (3, 4, 5)},
        {"zone_a_par_tour": (4, 4, 4, 4, 4, 4)},
        {"jauge_max": (4, 4, 4, 4, 4, 4)},
        {"mini_plateau": True, "jauge_max": (4, 4, 4)},
        {"mini_plateau": True, "jauge_max": (4, 4, 4, 4, 4, 4), "zone_a_par_tour": (4, 4, 4, 4, 4, 4)},
        {"mini_plateau": True, "jauge_max": (4, 4, 4, 4, 4, 4), "poids_pion": 0},
        {"mini_plateau": True, "poids_jeton": 2},
        {"mini_plateau": True, "zone_a_par_tour": (4, 4, 4, 4)},
        {"mini_plateau": True, "zone_a_par_tour": (4, 4, 4, 4, 4, 0)},
        {"mini_plateau": True, "zone_b": (0, 5, 5, 5)},
        {"mini_plateau": True, "zone_eveil": (2, 2, 2, -1)},
    ):
        with pytest.raises(ValueError):
            _cfg(CERCLE.peuples, **mauvais)
    with pytest.raises(TypeError):
        _cfg(CERCLE.peuples, pions_oubli="111110")
    plein = _cfg(CERCLE.peuples, pions_oubli=[2, 1, 1, 1, 1, 0], mini_plateau=True, zone_sommeil=[3, 3, 4, 4], **JETON)
    assert plein.pions_oubli == (2, 1, 1, 1, 1, 0) and plein.zone_sommeil == (3, 3, 4, 4)
    assert plein.zone_a == (3, 4, 5, 6) and plein.zone_b == (5, 5, 5, 5) and plein.zone_eveil == (2, 2, 2, 2)
    assert taille_zone(plein, "zone_a") == 4 and taille_zone(plein, "zone_sommeil") == 3
    assert hash(plein) == hash(_cfg(CERCLE.peuples, pions_oubli=(2, 1, 1, 1, 1, 0), mini_plateau=True, zone_sommeil=(3, 3, 4, 4), **JETON))


def test_les_fins_ouvertes_dependent_des_peuples() -> None:
    assert fin_eveil_ouverte(_cfg(CERCLE.peuples, **TOUT)) and fin_sommeil_ouverte(_cfg(CERCLE.peuples, **TOUT))
    assert fin_eveil_ouverte(_cfg(SANS_ONIRIQUE.peuples, **TOUT)) and not fin_sommeil_ouverte(_cfg(SANS_ONIRIQUE.peuples, **TOUT))
    assert fin_sommeil_ouverte(_cfg(SANS_SAUVAGE.peuples, **TOUT)) and not fin_eveil_ouverte(_cfg(SANS_SAUVAGE.peuples, **TOUT))
    # Une zone de taille 0 ferme la fin, même si le Peuple est à la table
    assert not fin_eveil_ouverte(_cfg(CERCLE.peuples, zone_eveil=(0, 0, 0, 0), **TOUT))
    assert not fin_sommeil_ouverte(_cfg(CERCLE.peuples, zone_sommeil=(0, 0, 0, 0), **TOUT))


def test_les_presages_sont_hors_jeu_avec_le_mini_plateau() -> None:
    st, _, ops = _jouer("B3_ATTENTIF", CERCLE.peuples, central_card_override="AUTO", **TOUT)
    assert st.central_track is None and st.central_track_bis is None
    assert st.fact_journal is not None
    meta = st.fact_journal.to_dict()["meta"]
    assert meta.get("presage_id") is None and meta.get("presage_bis_id") is None
    assert not any(op["action"] == "TIRAGE_CENTRALE" for op in ops)
    assert meta["mini_plateau"] is True and meta["zone_b"] == 5 and meta["pions_oubli"] == list(PIONS)


# --- Le jeton spécial ---


def test_jeton_cinematique_consigne_jeton_parade_retour() -> None:
    """Consigne, jeton pris à la fin du tour, pose au plus tôt au tour suivant, retour du Défenseur après la Parade."""
    vus: Counter[str] = Counter()
    for seed in (4242, 4243, 4244):
        pilote = _pilote()
        st, _, ops = _jouer("", CERCLE.peuples, seed, agent=pilote, **JETON)
        assert pilote.consignes > 0 and pilote.jetons > 0
        consignes = [op for op in ops if op["action"] in ("POSE_VAGUE1_PROTECTION", "POSE_VAGUE2_PROTECTION")]
        pris = [op for op in ops if op["action"] == "JETON_PRIS"]
        poses = [op for op in ops if op["action"] in ("POSE_VAGUE1_JETON", "POSE_VAGUE2_JETON")]
        pares = [op for op in ops if op["action"] == "JETON_PARE"]
        retours = [op for op in ops if op["action"] == "RETOUR_CONSIGNE"]
        assert consignes and pris and poses and pares
        for p in pris:  # le jeton est pris à la fin du tour où le Défenseur s'est posé sur le Gardien
            assert any(c["tour"] == p["tour"] and _d(c)["tile"] == _d(p)["tile"] and _d(c)["seat"] == _d(p)["seat"] for c in consignes)
        for pose in poses:  # il se joue au plus tôt au tour suivant, et en 1re vague chez soi
            x = _d(pose)
            assert any(p["tour"] < pose["tour"] and _d(p)["tile"] == x["tile"] and _d(p)["seat"] == x["seat"] for p in pris)
            assert pose["action"] == "POSE_VAGUE2_JETON" or x["secteur"] == x["seat"]
            # Le jeton se pose seul : aucune pose de Défenseur n'est tracée pour lui
            assert not any(
                o["tour"] == pose["tour"] and o["action"] == pose["action"].replace("JETON", "FORET") and _d(o)["seat"] == x["seat"]
                for o in ops
            )
        for pare in pares:  # après une Parade réussie, le Défenseur revient au Ménage du même tour
            x = _d(pare)
            assert x["destination"] == "BOITE"  # sans mini-plateau, le jeton va dans la boîte
            if pare["tour"] < 7:
                assert any(r["tour"] == pare["tour"] and _d(r)["tile"] == x["tile"] and _d(r)["sort"] == "PARE" for r in retours)
        # Chaque Carte Gardien apporte deux jetons pour toute la partie
        assert max(Counter(_d(p)["tile"] for p in pris).values()) <= 2
        assert st.fins is not None and all(0 <= r <= 2 for r in st.fins.jetons_gardien.values())
        assert set(st.fins.jetons_gardien) == {t for t in st.config.active_tiles if CATALOG_30_TILES[t].famille == FAMILLE_GARDIEN}
        assert audit_invariants(st) == []
        vus.update(op["action"] for op in ops)
    assert vus["JETON_REPRIS"] > 0, "un jeton qui ne pare pas revient en main"
    assert vus["JETON_DEFAUSSE"] == 0


def test_le_jeton_vaut_deux_meme_seul() -> None:
    """Un jeton seul sur sa parcelle tient une machine de Force 2 ; il ne compte pas comme un Défenseur."""
    seul = 0
    for seed in range(4242, 4250):
        _, _, ops = _jouer("", CERCLE.peuples, seed, agent=_pilote(), **JETON)
        for op in ops:
            if op["action"] not in ("PARADE", "PERCEE", "COUPE_RASE"):
                continue
            x = _d(op)
            k = int(x["jetons_speciaux"])
            defs = [s for s in x["defenseurs_seats"].split(",") if s]
            plancher = len(defs) + int(x["insectes_presents"]) + int(x["duel_actif"]) + int(x["caiman_actif"]) + 2 * k
            assert int(x["defense"]) >= plancher
            if k == 1 and not defs and op["action"] == "PARADE" and int(x["defense"]) == 2 and int(x["force"]) == 2:
                seul += 1
    assert seul > 0


def test_le_jeton_ne_fait_ni_chantier_ni_carte_ni_accalmie() -> None:
    """Le jeton n'existe qu'en forêt : aucune pose sur une Carte, et il n'est jamais dans la liste des Défenseurs."""
    pilote = _pilote()
    st = GameState(_cfg(CERCLE.peuples, **JETON), record_journal=True)
    play_game(st, GameScenario.generate(4242), cast(Any, pilote), check_invariants=True)
    assert st.fact_journal is not None
    ops = st.fact_journal.to_dict()["operations"]
    poses = [op for op in ops if op["action"] in ("POSE_VAGUE1_JETON", "POSE_VAGUE2_JETON")]
    assert poses
    for pose in poses:
        x = _d(pose)
        combats = [
            _d(o)
            for o in ops
            if o["tour"] == pose["tour"] and o["action"] in ("PARADE", "PERCEE", "COUPE_RASE") and (_d(o)["secteur"], _d(o)["parcelle"]) == (x["secteur"], x["parcelle"])
        ]
        for c in combats:
            assert int(c["jetons_speciaux"]) >= 1


def test_variante_usage_unique() -> None:
    """`jeton_usage_unique` : tout jeton engagé quitte le jeu, et son Défenseur revient lui aussi."""
    defausses = 0
    for seed in (4242, 4243, 4244):
        st, _, ops = _jouer("", CERCLE.peuples, seed, agent=_pilote(), jeton_usage_unique=True, **JETON)
        assert not any(op["action"] == "JETON_REPRIS" for op in ops)
        assert st.fins is not None
        assert sum(st.fins.jetons_perdus) == sum(1 for op in ops if op["action"] == "JETON_DEFAUSSE")
        defausses += sum(st.fins.jetons_perdus)
        assert audit_invariants(st) == []
    assert defausses > 0


# --- Les pions Oubli ---


def _etat_reve(pions: tuple[int, ...], col: int, **options: Any) -> tuple[GameState, str, int]:
    """Un Rêve en jeu sur la case `col`, servi par ses deux Peuples, une machine sur la même case."""
    cfg = _cfg(CERCLE.peuples, pions_oubli=pions, **REMANIE, **options)
    st = GameState(cfg)
    reve = next(t for t in cfg.active_tiles if CATALOG_30_TILES[t].famille == FAMILLE_REVE)
    a, b = cfg.tile_lien_seats(reve)
    st.tiles[reve].status = STATUS_ACTIF
    st.tiles[reve].reve_col = col
    st.tiles[reve].occupants.extend((a, b))
    st.hands[a] -= 1
    st.hands[b] -= 1
    st.rayons[0].machine(MACHINE_BULLDOZER).track_col = col
    return st, reve, a


def test_un_oubli_retire_un_pion_et_toutes_les_machines_de_la_case() -> None:
    st, reve, _ = _etat_reve(PIONS, 3, mini_plateau=True)
    st.rayons[1].machine(MACHINE_ABATTEUSE).track_col = 3
    moteur._step3_reve_col(st, 3)
    assert st.fins is not None
    assert st.rayons[0].machine(MACHINE_BULLDOZER).track_col == 0 and st.rayons[1].machine(MACHINE_ABATTEUSE).track_col == 0
    assert st.fins.pions_oubli == [1, 1, 0, 1, 1, 0] and st.fins.pions_retires == 1
    assert st.fins.zone_sommeil == 1, "le pion va dans la zone Sommeil"
    assert st.tiles[reve].reve_col == 1 and not st.tiles[reve].occupants


def test_sur_une_case_sans_pion_le_reve_glisse_sans_oublier() -> None:
    st, reve, a = _etat_reve((1, 1, 0, 1, 1, 0), 3, mini_plateau=True)
    moteur._step3_reve_col(st, 3)
    assert st.fins is not None
    assert st.rayons[0].machine(MACHINE_BULLDOZER).track_col == 3, "pas d'Oubli sans pion"
    assert st.fins.pions_oubli == [1, 1, 0, 1, 1, 0] and st.fins.pions_retires == 0 and st.fins.zone_sommeil == 0
    assert st.tiles[reve].reve_col == 1 and not st.tiles[reve].occupants and st.hands[a] == 2


def test_la_case_6_suit_la_disposition_des_pions() -> None:
    # Sans la règle des pions Oubli : jamais d'Oubli en case 6
    cfg = _cfg(CERCLE.peuples, **REMANIE)
    st = GameState(cfg)
    reve = next(t for t in cfg.active_tiles if CATALOG_30_TILES[t].famille == FAMILLE_REVE)
    a, b = cfg.tile_lien_seats(reve)
    st.tiles[reve].status = STATUS_ACTIF
    st.tiles[reve].reve_col = 6
    st.tiles[reve].occupants.extend((a, b))
    st.rayons[0].machine(MACHINE_BULLDOZER).track_col = 6
    moteur._step3_reve_col(st, 6)
    assert st.rayons[0].machine(MACHINE_BULLDOZER).track_col == 6
    # Avec la règle : un pion posé en case 6 y permet l'Oubli, son absence l'interdit
    st6, _, _ = _etat_reve((0, 0, 0, 0, 0, 1), 6)
    moteur._step3_reve_col(st6, 6)
    assert st6.rayons[0].machine(MACHINE_BULLDOZER).track_col == 0
    st0, _, _ = _etat_reve(PIONS, 6)
    moteur._step3_reve_col(st0, 6)
    assert st0.rayons[0].machine(MACHINE_BULLDOZER).track_col == 6


def test_oubli_par_deux_peuples_differents() -> None:
    """Essai `oubli_deux_peuples` : deux Défenseurs du même Peuple font glisser le Rêve, sans Oublier."""
    assert _cfg(CERCLE.peuples).oubli_deux_peuples is False
    for deux_peuples, meme_peuple, oublie in ((True, False, True), (True, True, False), (False, True, True)):
        st, reve, a = _etat_reve(PIONS, 4, oubli_deux_peuples=deux_peuples)
        if meme_peuple:
            b = st.tiles[reve].occupants[1]
            st.tiles[reve].occupants[:] = [a, a]
            st.hands[a] -= 1
            st.hands[b] += 1
        moteur._step3_reve_col(st, 4)
        assert st.fins is not None
        assert (st.rayons[0].machine(MACHINE_BULLDOZER).track_col == 0) is oublie
        assert (st.fins.pions_oubli[3] == 0) is oublie
        assert st.tiles[reve].reve_col == 2 and not st.tiles[reve].occupants, "il glisse de deux cases dans tous les cas"


def test_sans_fin_sommeil_le_pion_va_dans_la_boite() -> None:
    st, _, _ = _etat_reve(PIONS, 2)
    moteur._step3_reve_col(st, 2)
    assert st.fins is not None and st.fins.pions_retires == 1 and st.fins.zone_sommeil == 0


def test_pions_oubli_en_partie_complete() -> None:
    """Chaque Oubli a son pion, une case vide n'Oublie plus, les Cartes qui Oublient prennent aussi un pion."""
    oublis_reve = oublis_carte = 0
    for prof, seed, reves in (("B3_ATTENTIF", 4242, True), ("B3_ATTENTIF", 4243, True), ("E1_HARPIE", 4244, False), ("B4_EXPERT", 4245, False)):
        for cercle in (CERCLE, next(c for c in ALL_197_CIRCLES if c.n_players == 6)):
            st, _, ops = _jouer("", cercle.peuples, seed, agent=_pilote(prof, reves=reves, gardiens=0), pions_oubli=PIONS, **REMANIE)
            assert st.fins is not None
            reste = list(PIONS)
            for op in ops:
                if op["action"] == "PION_OUBLI":
                    reste[op["col"] - 1] -= 1
                    assert reste[op["col"] - 1] >= 0
                    memes = [
                        o
                        for o in ops
                        if o["tour"] == op["tour"] and o["action"] == "OUBLI_MACHINE" and int(_d(o)["col_avant"]) == op["col"] and _d(o)["cause"] == _d(op)["cause"]
                    ]
                    assert memes, "un pion retiré correspond à un Oubli sur sa case"
                    oublis_reve += _d(op)["cause"] == "REVE"
                    oublis_carte += _d(op)["cause"] == "CARTE"
            for o in ops:
                if o["action"] == "OUBLI_MACHINE":
                    assert any(p["action"] == "PION_OUBLI" and p["tour"] == o["tour"] and p["col"] == int(_d(o)["col_avant"]) for p in ops)
            assert reste == st.fins.pions_oubli and sum(PIONS) - sum(reste) == st.fins.pions_retires
            assert st.fins.pions_oubli[5] == 0 and audit_invariants(st) == []
    assert oublis_reve > 0 and oublis_carte > 0


# --- Les zones A et B, les zones de fin ---


def test_zone_a_recoit_les_palets_qui_quittent_un_secteur() -> None:
    st = GameState(_cfg(CERCLE.peuples, **TOUT))
    assert st.fins is not None
    p2 = st.rayons[0].parcel(3)
    arbres = p2.arbres_debout
    # Une Abatteuse abat les Arbres : ils deviennent Souches et restent dans le secteur
    moteur._apply_percee_damage(st, 0, MACHINE_ABATTEUSE, 3, col=1)
    assert p2.souches == arbres and st.fins.zone_a == 0
    # Un Bulldozer arrache les Souches : ces palets quittent le secteur
    moteur._apply_percee_damage(st, 0, MACHINE_BULLDOZER, 3, col=1)
    assert st.fins.zone_a == arbres
    # Un Bulldozer arrache un Arbre debout
    avant = st.fins.zone_a
    moteur._apply_percee_damage(st, 1, MACHINE_BULLDOZER, 4, col=1)
    assert st.fins.zone_a == avant + 1
    # Une Coupe rase au Cœur retire tous les palets de la parcelle
    coeur = st.rayons[2].parcel(5)
    palets = coeur.arbres_debout + coeur.souches
    avant = st.fins.zone_a
    moteur._apply_percee_damage(st, 2, MACHINE_ABATTEUSE, 5, col=1)
    assert st.fins.zone_a == avant + palets


def test_une_limite_de_zone_a_propre_a_chaque_tour() -> None:
    cfg = _cfg(CERCLE.peuples, zone_a_par_tour=[2, 6, 4, 4, 3, 3], **TOUT)
    assert cfg.zone_a_par_tour == (2, 6, 4, 4, 3, 3)
    assert [limite_zone_a(cfg, t) for t in range(1, 8)] == [2, 6, 4, 4, 3, 3, 3]
    sans = _cfg(CERCLE.peuples, **TOUT)
    assert sans.zone_a_par_tour is None and {limite_zone_a(sans, t) for t in range(1, 8)} == {taille_zone(sans, "zone_a")}
    st = GameState(cfg)
    fins = st.fins
    assert fins is not None
    for tour, palets, attendu in ((1, 2, 0), (2, 5, 1), (3, 4, 1), (4, 3, 2), (5, 3, 2), (6, 2, 3)):
        st.tour = tour
        fins.zone_a = palets
        mini_plateau_fin_assaut(st)
        assert (fins.zone_a, fins.zone_b) == (0, attendu), tour


def test_une_limite_par_tour_constante_rejoue_la_limite_fixe() -> None:
    for prof in ("B3_ATTENTIF", "B1_DEBUTANT"):
        for seed in range(3):
            fixe = _jouer(prof, CERCLE.peuples, seed, zone_a=(4, 4, 4, 4), **TOUT)[1]
            tour = _jouer(prof, CERCLE.peuples, seed, zone_a_par_tour=(4, 4, 4, 4, 4, 4), **TOUT)[1]
            assert fixe == tour


def test_jauges_chaque_palet_perdu_en_moins_compte_sur_les_deux_jauges() -> None:
    cfg = _cfg(
        CERCLE.peuples, jauge_max=[3, 3, 3, 4, 4, 4], poids_jeton=3, poids_pion=2,
        zone_eveil=(9, 9, 9, 9), zone_sommeil=(8, 8, 8, 8), **TOUT,
    )
    st = GameState(cfg)
    fins = st.fins
    assert fins is not None
    # Tour 1 : maximum atteint, le tour n'apporte rien ; A est vidée
    fins.zone_a = 3
    assert mini_plateau_fin_assaut(st) == ("ZONE_A_PLEINE",)
    assert (fins.zone_a, fins.zone_b, fins.zone_eveil, fins.zone_sommeil) == (0, 0, 0, 0)
    # Tour 2 : un palet perdu sur 3, deux marqueurs sur chaque jauge ; jamais deux fois le même tour
    st.tour = 2
    fins.zone_a = 1
    assert mini_plateau_fin_assaut(st) == ("JAUGE_EVEIL", "JAUGE_SOMMEIL") and mini_plateau_fin_assaut(st) == ()
    assert (fins.zone_eveil, fins.zone_sommeil) == (2, 2)
    # Un jeton qui pare vaut 3, un pion pris vaut 2
    assert verser_jeton_zone_eveil(st) and fins.zone_eveil == 5
    assert consommer_pion_oubli(st, 1) == "ZONE_SOMMEIL" and fins.zone_sommeil == 4
    assert not check_central_stop(st)[0]
    # Tour 4 : aucun palet perdu sur 4 ; la jauge du Sommeil est pleine, sans zone B
    st.tour = 4
    mini_plateau_fin_assaut(st)
    assert (fins.zone_b, fins.zone_eveil, fins.zone_sommeil, fins.sommeil_arbres) == (0, 9, 8, 6)
    assert check_central_stop(st)[1] == "TRIOMPHE_EVEIL", "les deux pleines : l'Éveil d'abord, comme avec les zones"
    fins.zone_eveil = 8
    assert check_central_stop(st)[1] == "TRIOMPHE_SOMMEIL"


def test_fin_de_l_assaut_un_arbre_dans_b_puis_dans_les_zones_de_fin() -> None:
    cfg = _cfg(CERCLE.peuples, zone_b=(2, 2, 2, 2), zone_eveil=(2, 2, 2, 2), zone_sommeil=(3, 3, 3, 3), **TOUT)
    st = GameState(cfg)
    fins = st.fins
    assert fins is not None and taille_zone(cfg, "zone_a") == 4
    # Tour 1 : 3 palets, la zone A (4 emplacements) n'est pas pleine -> un Arbre dans B
    fins.zone_a = 3
    assert mini_plateau_fin_assaut(st) == ("ARBRE_ZONE_B",)
    assert (fins.zone_a, fins.zone_b) == (0, 1)
    # Jamais deux fois le même tour
    assert mini_plateau_fin_assaut(st) == () and fins.zone_b == 1
    # Tour 2 : 4 palets, la zone A est pleine -> rien n'avance, A est vidée
    st.tour = 2
    fins.zone_a = 4
    assert mini_plateau_fin_assaut(st) == ("ZONE_A_PLEINE",)
    assert (fins.zone_a, fins.zone_b) == (0, 1)
    # Tour 3 : aucun palet perdu -> l'Arbre vient de la boîte, B est pleine
    st.tour = 3
    assert mini_plateau_fin_assaut(st) == ("ARBRE_ZONE_B",) and fins.zone_b == 2
    assert check_central_stop(st) == (False, "", ""), "B pleine ne suffit pas"
    # Tour 4 : B est pleine -> un Arbre dans chaque zone de fin ouverte
    st.tour = 4
    assert mini_plateau_fin_assaut(st) == ("ARBRE_ZONE_EVEIL", "ARBRE_ZONE_SOMMEIL")
    assert (fins.zone_b, fins.zone_eveil, fins.zone_sommeil, fins.eveil_arbres, fins.sommeil_arbres) == (2, 1, 1, 1, 1)
    assert not check_central_stop(st)[0]
    # Tour 5 : la zone Éveil (2 emplacements) est pleine -> la partie s'arrête par l'Éveil
    st.tour = 5
    mini_plateau_fin_assaut(st)
    arret, issue, motif = check_central_stop(st)
    assert arret and issue == OUTCOME_TRIOMPHE_EVEIL and motif.startswith("MINI_PLATEAU_EVEIL")
    # Une zone pleine ne reçoit plus rien
    st.tour = 6
    mini_plateau_fin_assaut(st)
    assert fins.zone_eveil == 2 and fins.zone_sommeil == 3


def test_une_zone_de_fin_pleine_ne_suffit_pas_sans_b() -> None:
    cfg = _cfg(CERCLE.peuples, **TOUT)
    st = GameState(cfg)
    assert st.fins is not None
    st.fins.zone_eveil = taille_zone(cfg, "zone_eveil")
    st.fins.zone_sommeil = taille_zone(cfg, "zone_sommeil")
    st.fins.zone_b = taille_zone(cfg, "zone_b") - 1
    assert not check_central_stop(st)[0]
    st.fins.zone_b += 1
    assert check_central_stop(st)[0]
    st.fins.zone_eveil = 0
    assert check_central_stop(st)[1] == OUTCOME_TRIOMPHE_SOMMEIL


def test_une_fin_fermee_ne_recoit_rien_et_n_arrete_rien() -> None:
    cfg = _cfg(SANS_ONIRIQUE.peuples, zone_b=(1, 1, 1, 1), **TOUT)
    st = GameState(cfg)
    assert st.fins is not None
    assert mini_plateau_fin_assaut(st) == ("ARBRE_ZONE_B",)
    st.tour = 2
    assert mini_plateau_fin_assaut(st) == ("ARBRE_ZONE_EVEIL",) and st.fins.zone_sommeil == 0
    st.fins.zone_sommeil = 99
    assert not check_central_stop(st)[0]


def test_le_jeton_pare_va_dans_la_zone_eveil() -> None:
    """Avec le mini-plateau, un jeton qui réussit une Parade remplit la zone Éveil, dès le début de la partie."""
    zone = boite = 0
    for seed in (4242, 4243, 4244, 4245):
        st, res, ops = _jouer("", CERCLE.peuples, seed, agent=_pilote(), zone_eveil=(3, 3, 3, 3), **TOUT)
        assert st.fins is not None
        pares = [_d(op)["destination"] for op in ops if op["action"] == "JETON_PARE"]
        zone += pares.count("ZONE_EVEIL")
        boite += pares.count("BOITE")
        assert st.fins.zone_eveil == pares.count("ZONE_EVEIL") + st.fins.eveil_arbres <= 3
        if res.outcome == OUTCOME_TRIOMPHE_EVEIL:
            assert st.fins.zone_eveil == 3 and st.fins.zone_b == 5 and res.tour_fin >= 5
    assert zone > 0


# --- Parties complètes ---


@pytest.mark.parametrize("prof", ("B3_ATTENTIF", "C_PROTEGE_CYCLE", "C_PROTEGE_LIBRE", "R33_SANS_TENIR", "E1_HARPIE", "B1_DEBUTANT"))
def test_parties_completes_3j_a_6j(prof: str) -> None:
    """Toutes les règles allumées : parties complètes, invariants et journal propres, arrêt conforme."""
    for n_players in (3, 4, 5, 6):
        for reglage in ({}, {"zone_b": (3, 3, 3, 3), "zone_a": (5, 6, 7, 8), "jeton_usage_unique": True}):
            circle = next(c for c in ALL_197_CIRCLES if c.n_players == n_players and _gardiens(c.peuples) >= 2)
            st, res, _ = _jouer(prof, circle.peuples, 5600 + n_players, **{**TOUT, **reglage})
            cfg = st.config
            assert res.tour_fin >= 1 and audit_invariants(st) == [] and st.fins is not None
            assert st.fact_journal is not None
            rep, _ = validate_fact_journal(st.fact_journal.to_dict(), strict_details=True)
            assert rep.ok_contrat and rep.ok_comptable and rep.ok_tours and rep.ok_fin
            assert rep.ok_details and not rep.detail_errors
            if res.outcome in (OUTCOME_TRIOMPHE_EVEIL, OUTCOME_TRIOMPHE_SOMMEIL):
                # Aucune fin avant que la zone B soit pleine : il faut autant de tours que B a d'emplacements
                assert taille_zone(cfg, "zone_b") <= res.tour_fin < 7
                assert st.fins.zone_b == taille_zone(cfg, "zone_b")
                nom = "zone_eveil" if res.outcome == OUTCOME_TRIOMPHE_EVEIL else "zone_sommeil"
                assert getattr(st.fins, nom) == taille_zone(cfg, nom)


def test_le_projet_mene_jusqu_a_une_fin_anticipee() -> None:
    """Une table qui mène le projet finit parfois en avance, jamais avant le Tour 5 avec une zone B de 5."""
    fins: Counter[str] = Counter()
    for seed in range(4242, 4254):
        for reves in (False, True):
            _, res, _ = _jouer("", CERCLE.peuples, seed, agent=_pilote(reves=reves), zone_a=(5, 6, 7, 8), zone_sommeil=(2, 2, 2, 2), **TOUT)
            if res.outcome in (OUTCOME_TRIOMPHE_EVEIL, OUTCOME_TRIOMPHE_SOMMEIL):
                assert res.tour_fin >= 5
                fins[res.outcome] += 1
    assert fins[OUTCOME_TRIOMPHE_EVEIL] > 0 and fins[OUTCOME_TRIOMPHE_SOMMEIL] > 0, fins


@pytest.mark.parametrize("prof", ("B4_EXPERT", "B6_ROLLOUT"))
def test_les_joueurs_a_recherche_jouent_la_regle(prof: str) -> None:
    circle = next(c for c in ALL_197_CIRCLES if c.n_players == 3 and _gardiens(c.peuples) >= 4 and ONIRIQUES & set(c.peuples))
    st, res, _ = _jouer(prof, circle.peuples, 6601, **TOUT)
    assert res.tour_fin >= 1 and audit_invariants(st) == []


@pytest.mark.parametrize("prof", ("C_PROTEGE_CYCLE", "B3_ATTENTIF"))
def test_symetrie_chirale_et_rotative(prof: str) -> None:
    """Le mini-plateau ne dépend ni du sens ni de la rotation de la table."""
    direct, miroir = (oc.peuples for oc in ALL_394_ORIENTED_CIRCLES if oc.circle_id == CERCLE.circle_id)
    issues = []
    for orient in (direct, miroir, direct[1:] + direct[:1], direct[2:] + direct[:2]):
        st, res, ops = _jouer(prof, orient, 7701, **TOUT)
        assert st.fins is not None
        gestes = sorted(
            (op["tour"], op["action"], _d(op).get("tile", ""), orient[int(_d(op)["seat"])] if "seat" in _d(op) else "")
            for op in ops
            if any(k in op["action"] for k in ("JETON", "CONSIGNE", "PION_OUBLI", "ZONE", "_PROTECTION"))
        )
        issues.append(
            (
                res.tour_fin,
                res.outcome,
                res.score_final,
                tuple(st.rayons[st.config.seat_of(p) or 0].total_arbres() for p in sorted(orient)),
                (st.fins.zone_b, st.fins.zone_eveil, st.fins.zone_sommeil, tuple(st.fins.pions_oubli)),
                tuple(gestes),
            )
        )
    assert issues[0] == issues[1] == issues[2] == issues[3], issues


def test_la_prolongation_jusqu_au_tour_7_reste_disponible() -> None:
    """`continue_after_triomphe` : après une fin par le mini-plateau, la partie prolongée se joue sans nouvel arrêt."""
    vues = 0
    for seed in range(4242, 4254):
        st, res, _ = _jouer(
            "", CERCLE.peuples, seed, agent=_pilote(reves=True), zone_a=(5, 6, 7, 8), zone_sommeil=(2, 2, 2, 2), continue_after_triomphe=True, **TOUT
        )
        if res.outcome in (OUTCOME_TRIOMPHE_EVEIL, OUTCOME_TRIOMPHE_SOMMEIL):
            vues += 1
            assert res.tour_fin < 7 and st.projected_t7_result is not None
            assert st.projected_t7_result.tour_fin == 7
            assert audit_invariants(st) == []
    assert vues > 0


def test_un_gardien_apporte_ses_deux_jetons_puis_se_ferme() -> None:
    """Règle : deux jetons par Carte Gardien. Quand ils sont partis, plus personne ne peut s'y mettre en consigne."""
    fermes = 0
    for seed in range(4242, 4250):
        st, _, ops = _jouer("", CERCLE.peuples, seed, agent=_pilote("C_PROTEGE_CYCLE", gardiens=1), **JETON)
        assert st.fins is not None
        for tuile, reste in st.fins.jetons_gardien.items():
            pris = [op for op in ops if op["action"] == "JETON_PRIS" and _d(op)["tile"] == tuile]
            rendus = [op for op in ops if op["action"] == "RETOUR_CONSIGNE" and _d(op)["tile"] == tuile and _d(op)["sort"] == "RESERVE"]
            assert reste == 2 - len(pris) + len(rendus) >= 0
            # Un seul jeton d'une Carte est dehors à la fois : le second ne sort qu'après le retour du premier
            tours = sorted(op["tour"] for op in pris)
            assert len(set(tours)) == len(tours)
            fermes += reste == 0 and tuile not in st.protection
        assert audit_invariants(st) == []
    assert fermes > 0


def test_variante_jetons_par_peuple() -> None:
    """`jeton_reserve="PEUPLE"` : deux jetons par Peuple, quel que soit le Gardien."""
    for seed in (4242, 4243, 4244):
        st, _, ops = _jouer("", CERCLE.peuples, seed, agent=_pilote("C_PROTEGE_CYCLE"), jeton_reserve="PEUPLE", **JETON)
        assert st.fins is not None and not st.fins.jetons_gardien
        pris = [op for op in ops if op["action"] == "JETON_PRIS"]
        assert pris and max(Counter(_d(p)["seat"] for p in pris).values()) <= 2
        assert all(0 <= r <= 2 for r in st.fins.jetons_reserve) and audit_invariants(st) == []
