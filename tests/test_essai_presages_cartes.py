"""Présages et Cartes à l'essai (2 janvier 2027) : chaque effet posé à la main, puis des parties entières.

Règles : `docs/REGLES_V1_CANDIDAT_MOTEUR.md`, section 8. Tout est éteint par défaut.
"""

from __future__ import annotations

import json
import random
from typing import Any, cast

import pytest

from bots.panel import make_agent
from campaigns.marche2_candidat import executer_marche2
from engine import (
    ALL_197_CIRCLES,
    RULESET_PROFILE_CANDIDAT,
    GameConfig,
    GameScenario,
    GameState,
    audit_invariants,
    play_game,
)
from engine.assises import ALL_394_ORIENTED_CIRCLES
from engine.candidat import (
    candidat_advance_until_decision,
    candidat_apply_decision,
    candidat_list_legal_wave_actions,
)
from engine.core import reconstruct_open_state
from engine.essai import presages_possibles
from engine.fin_alternative import fin_eveil_ouverte, fin_sommeil_ouverte
from engine.rng import (
    JAGUAR_BAG_PIECE,
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    PATRON_PIECE,
    machine_piece,
)
from engine.state import (
    CARTES_REMODELEES,
    PRESAGE_ALLIANCE,
    PRESAGE_PATRON,
    PRESAGES_ESSAI,
    STATUS_ACTIF,
    STATUS_EN_REPOUSSE,
    EssaiState,
    TurnCursor,
)

BASE: dict[str, Any] = {
    "tenir_coute_que_coute": False,
    "coups_d_eclat": False,
    "harpie_une_proie": True,
    "piege_sur_demande": True,
    "protection_gardien": True,
    "jeton_special": True,
    "pions_oubli": (1, 1, 1, 1, 1, 0),
    "mini_plateau": True,
    "jauge_max": (4,) * 6,
    "poids_jeton": 3,
    "poids_pion": 2,
    "zone_eveil": (22,) * 4,
    "zone_sommeil": (25,) * 4,
}
TOUT: dict[str, Any] = {
    **BASE,
    "presages_ouvrent": True,
    "presages_effets": "TOUS",
    "epargner_pion": True,
    "cartes_remodelees": "TOUTES",
}
M, R, O, H, E, I = "MAMMIFERES", "REPTILES", "OISEAUX", "HUMAINS", "ENTITES", "INSECTES"
AB, BU = MACHINE_ABATTEUSE, MACHINE_BULLDOZER


class Table:
    """Une position posée à la main : machines, pions, jetons, puis l'Ouverture et l'Assaut joués par le moteur."""

    def __init__(self, *peuples: str, presage: str = "", tour: int = 1, **options: Any) -> None:
        cfg = GameConfig(peuples=peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT, **{**TOUT, **options})
        self.st = st = GameState(cfg, record_journal=True)
        st.tour = tour
        st.etape = "3_OUVERTURE_ASSAUT"
        st.paravents_ouverts = True
        for ray in st.rayons:  # plateau nu : ni Piège, ni Insecte, ni Anneau posés d'avance
            for p in ray.parcelles:
                st.reserve_pieges += int(p.piege)
                p.piege = False
                st.reserve_insectes += p.insectes
                p.insectes = 0
            for m in (ray.abatteuse, ray.bulldozer):
                st.reserve_anneaux += m.anneaux
                m.anneaux = 0
        self.e = cast(EssaiState, st.fins.essai if st.fins else None)
        self.e.tires = True
        self.e.presage_eveil = self.e.presage_sommeil = presage

    def siege(self, peuple: str) -> int:
        s = self.st.config.seat_of(peuple)
        assert s is not None
        return s

    def parc(self, peuple: str, rang: int) -> Any:
        return self.st.rayons[self.siege(peuple)].parcel(rang)

    def machine(self, peuple: str, mt: str, pos: int, col: int = 0) -> Any:
        m = self.st.rayons[self.siege(peuple)].machine(mt)
        m.pos = pos
        if col:
            self.st.bag.remove(machine_piece(peuple, mt))
            m.track_col = col
        return m

    def defenseurs(self, peuple: str, rang: int, *qui: str) -> None:
        for q in qui:
            self.st.hands[self.siege(q)] -= 1
            self.parc(peuple, rang).defenseurs.append(self.siege(q))

    def insectes(self, peuple: str, rang: int, nb: int) -> None:
        self.st.reserve_insectes -= nb
        self.parc(peuple, rang).insectes += nb

    def piege(self, peuple: str, rang: int) -> None:
        self.st.reserve_pieges -= 1
        self.parc(peuple, rang).piege = True

    def batir(self, tid: str, **champs: Any) -> Any:
        ts = self.st.tiles[tid]
        ts.status = STATUS_ACTIF
        for k, v in champs.items():
            setattr(ts, k, v)
        if ts.nid_pos is not None:
            self.st.rayons[ts.nid_pos[0]].parcel(ts.nid_pos[1]).nids.append(tid)
        return ts

    def servir(self, tid: str, *qui: str) -> None:
        for q in qui:
            self.st.hands[self.siege(q)] -= 1
            self.st.tiles[tid].occupants.append(self.siege(q))

    def consigne(self, tid: str, qui: str, *, jeton: bool = True) -> None:
        if self.st.tiles[tid].status != STATUS_ACTIF:
            self.batir(tid)
        self.st.hands[self.siege(qui)] -= 1
        self.st.protection[tid] = (self.siege(qui), jeton)
        if jeton:
            assert self.st.fins is not None
            self.st.fins.jetons_gardien[tid] -= 1

    def jeton(self, tid: str, qui: str, peuple: str, rang: int) -> None:
        self.consigne(tid, qui)
        assert self.st.fins is not None
        self.st.fins.jetons_foret.setdefault((self.siege(peuple), rang), []).append(tid)

    def case(self, avance: int, mod: int | None = None) -> int:
        """Une case dont la Tactique claire fait avancer d'autant de pas."""
        return next(
            c for c in range(1, 7) if (t := self.st.tactic_at(c)).avance == avance and (mod is None or t.mod_seuil == mod)
        )

    def jouer(self, *choix: Any, etape: str = "CAND_STEP3_OUVERTURE_EFFECTS", fin: str = "CAND_STEP4_CHECK_STOP") -> list[Any]:
        """Joue d'`etape` à `fin` : chaque choix répond à la première question qui le propose, sinon on renonce."""
        from engine.candidat import ETIQ_CLOTURE, ETIQ_OUVERTURE, get_registered_effects

        assert audit_invariants(self.st) == []
        etiq = ETIQ_OUVERTURE if etape.startswith("CAND_STEP3") else ETIQ_CLOTURE
        self.st.turn_cursor = TurnCursor(stage=etape, cand_effect_queue=get_registered_effects(etiq))
        reste = list(choix)
        vues: list[Any] = []
        while (req := candidat_advance_until_decision(self.st, stop_at_stage=fin)) is not None:
            vues.append(req)
            pris = next((c for c in reste if c in req.options), None)
            if pris is not None:
                reste.remove(pris)
            else:
                pris = ("OUBLIER_CASE",) if ("OUBLIER_CASE",) in req.options else req.options[0]
            candidat_apply_decision(self.st, pris)
        assert reste == [], f"choix jamais proposés : {reste}"
        assert audit_invariants(self.st) == []
        return vues

    @property
    def eveil(self) -> int:
        assert self.st.fins is not None
        return self.st.fins.zone_eveil

    @property
    def sommeil(self) -> int:
        assert self.st.fins is not None
        return self.st.fins.zone_sommeil


# --- Options, tirage, fins ouvertes ---


def test_options_eteintes_par_defaut_et_reglages_refuses() -> None:
    cfg = GameConfig(peuples=(M, R, O), ruleset_profile=RULESET_PROFILE_CANDIDAT)
    assert not cfg.presages_ouvrent and cfg.presages_effets == () and not cfg.epargner_pion and cfg.cartes_remodelees == ()
    plein = GameConfig(peuples=(M, R, O), ruleset_profile=RULESET_PROFILE_CANDIDAT, **TOUT)
    assert plein.presages_effets == PRESAGES_ESSAI and plein.cartes_remodelees == CARTES_REMODELEES
    for mauvais in (
        {"presages_ouvrent": True},
        {**BASE, "presages_effets": "TOUS"},
        {**BASE, "cartes_remodelees": ["#01"]},
        {**BASE, "presages_ouvrent": True, "presages_effets": ["#02"]},
    ):
        with pytest.raises((ValueError, TypeError)):
            GameConfig(peuples=(M, R, O), ruleset_profile=RULESET_PROFILE_CANDIDAT, **cast(Any, mauvais))


def test_chaque_table_ouvre_les_fins_prevues() -> None:
    compte = {"deux": 0, "eveil": 0, "sommeil": 0, "speciaux": 0}
    for c in ALL_197_CIRCLES:
        cfg = GameConfig(peuples=c.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT, **TOUT)
        ev, so = presages_possibles(cfg)
        if ev == (PRESAGE_ALLIANCE,):
            assert so == (PRESAGE_PATRON,)
            compte["speciaux"] += 1
        else:
            compte["deux" if ev and so else "eveil" if ev else "sommeil"] += 1
    assert compte == {"deux": 138, "eveil": 49, "sommeil": 7, "speciaux": 3}


def test_une_fin_sans_presage_reste_fermee_et_garde_ses_pieces() -> None:
    t = Table(M, O, R, E)
    t.e.presage_eveil = ""
    t.e.presage_sommeil = ""
    assert not fin_eveil_ouverte(t.st.config, t.st.fins) and not fin_sommeil_ouverte(t.st.config, t.st.fins)
    col = t.case(1, 0)
    t.machine(M, AB, 1, col)
    t.jeton("#03", M, M, 2)
    t.jouer()
    assert t.eveil == 0 and t.st.fins is not None and not t.st.fins.jetons_foret, "le jeton a paré et va dans la boîte"


# --- Présages d'Éveil ---


def test_reflux_compte_chaque_pas() -> None:
    t = Table(R, M, H, I, presage="#01")
    t.batir("#01")
    t.st.caiman_pos = (t.siege(M), 4)
    t.machine(M, AB, 3, t.case(1, 0))
    t.defenseurs(M, 4, M, H)
    t.jouer()
    assert t.eveil == 2, "Parade sur la parcelle du Caïman : deux pas"
    t = Table(R, M, H, I, presage="#01")
    t.piege(R, 3)
    t.machine(R, AB, 2, t.case(1, 0))
    t.jouer()
    assert t.eveil == 1, "un Piège fait Reculer d'un pas"


def test_haute_futaie() -> None:
    for rang, valeur, gain in ((5, 4, 2), (4, 3, 1), (2, 1, 0)):
        t = Table(M, O, H, I, presage="#03")
        t.jeton("#03", M, M, rang)
        t.machine(M, BU, rang - 1, t.case(1, 0))
        t.jouer()
        force = {5: 4, 4: 3, 2: 1}[rang]
        assert valeur >= force and t.eveil == 3 + gain, (rang, t.eveil)
    t = Table(M, O, H, I, presage="#03")
    t.jeton("#03", M, M, 4)
    t.parc(M, 4).arbres_debout, t.parc(M, 4).souches = 1, 2
    t.machine(M, BU, 3, t.case(1, 0))
    t.jouer()
    assert t.eveil == 0, "un seul Arbre debout : le jeton ne vaut plus que 1"


def test_perchoir() -> None:
    t = Table(O, R, M, I, presage="#05")
    col = t.case(1, 0)
    t.consigne("#05", O)
    actions = candidat_list_legal_wave_actions(t.st, t.siege(O), wave=1)
    assert {a[1] for a in actions if a[0] == "PERCHER"} == set(range(1, 7))
    t.e.perches = ((col, "#05"),)
    t.machine(M, AB, 1, col)
    t.machine(R, AB, 1, col)
    t.defenseurs(M, 2, M)
    t.defenseurs(R, 2, R)
    t.jouer()
    assert t.eveil == 5 and t.e.perches == () and t.e.perches_pares == ((col, "#05"),)
    t = Table(O, R, M, I, presage="#05")
    t.consigne("#05", O)
    t.e.perches = ((col, "#05"),)
    t.machine(M, AB, 1, col)
    t.jouer()
    assert t.eveil == 0 and t.e.perches == ((col, "#05"),), "sans Parade, le jeton reste à rentrer en main"


def test_sur_le_fil() -> None:
    for autres, gain in (((M,), 2), ((M, O), 0)):
        t = Table(M, I, O, H, presage="#13")
        t.jeton("#13", M, M, 4)
        t.defenseurs(M, 4, *autres)
        t.machine(M, AB, 3, t.case(1, 0))
        t.jouer()
        assert t.eveil == 3 + gain
    t = Table(M, I, O, H, presage="#13")
    t.jeton("#13", M, M, 2)
    t.machine(M, AB, 2, t.case(0))
    t.jouer()
    assert t.eveil == 3, "Défense 2 contre Force 2 : la Force est trop faible pour le bonus"


def test_fosse() -> None:
    t = Table(R, I, M, H, presage="#14", cartes_remodelees=())
    t.jeton("#14", R, R, 4)
    t.piege(R, 4)
    m = t.machine(R, AB, 3, t.case(1, 0))
    t.jouer()
    assert t.eveil == 5 and m.pos == 4 and not t.parc(R, 4).piege
    t = Table(R, I, M, H, presage="#14", cartes_remodelees=())
    t.piege(R, 4)
    m = t.machine(R, AB, 3, t.case(1, 0))
    t.jouer()
    assert t.eveil == 0 and m.pos == 3, "sans jeton, le Piège fait Reculer comme d'habitude"


def test_pollinisation_ne_redresse_rien_avant_le_decompte() -> None:
    t = Table(O, I, M, H, presage="#15")
    t.jeton("#15", O, O, 3)
    p = t.parc(O, 3)
    p.arbres_debout, p.souches = 1, 1
    t.machine(O, AB, 2, t.case(1, 0))
    t.jouer()
    assert t.eveil == 4 and t.e.retournes == 1
    assert (p.arbres_debout, p.souches) == (1, 1), "aucun Arbre ne repousse pendant la partie"
    t.st.col_sombre = [True] * 6
    t.st.turn_cursor = TurnCursor(stage="CAND_STEP4_DERNIERE_ACCALMIE_INIT")
    while (req := candidat_advance_until_decision(t.st)) is not None:
        candidat_apply_decision(t.st, ("PASSER",))
        assert req is not None
    assert t.st.result is not None and t.st.result.conversions_effectives == 1


def test_alliance() -> None:
    for autres, gain in (((M, H), 3), ((M, R), 0), ((H,), 0)):
        t = Table(M, H, R, E, presage=PRESAGE_ALLIANCE)
        t.jeton("#07", M, M, 3)
        t.defenseurs(M, 3, *autres)
        t.machine(M, AB, 2, t.case(1, 0))
        t.jouer()
        assert t.eveil == 3 + gain


def test_deux_jetons_dans_une_parade_donnent_un_seul_bonus() -> None:
    t = Table(M, I, O, H, presage="#15")
    t.e.presage_eveil = "#15"
    t.jeton("#13", M, M, 3)
    t.jeton("#15", O, M, 3)
    t.parc(M, 3).arbres_debout, t.parc(M, 3).souches = 1, 1
    t.machine(M, AB, 2, t.case(1, 0))
    t.jouer()
    assert t.eveil == 3 + 3 + 1 and t.e.retournes == 2


# --- Présages de Sommeil, pion épargné ---


def test_berceuse_par_la_ruche_remodelee() -> None:
    t = Table(H, I, M, O, presage="#19")
    col = 4
    t.batir("#19", nid_pos=(t.siege(I), 2))
    t.insectes(I, 2, 2)
    t.machine(I, BU, 3, col)
    t.machine(M, BU, 3, col)
    assert ("BERCER", t.siege(I), 3) in candidat_list_legal_wave_actions(t.st, t.siege(H), wave=2)
    assert ("BERCER", t.siege(I), 3) not in candidat_list_legal_wave_actions(t.st, t.siege(H), wave=1)
    t.defenseurs(I, 3, H)
    t.st.tambour_en_reserve = False
    t.e.tambour_parcelle = (t.siege(I), 3)
    t.jouer(("OUBLIER", t.siege(I), BU))
    assert t.sommeil == 4 and t.parc(I, 2).insectes == 0


def test_choeur_des_lucioles() -> None:
    for nb, attendu in ((1, 2), (2, 4)):
        t = Table(I, E, M, O, presage="#20")
        t.batir("#30", reve_col=4)
        t.servir("#30", E, I)
        for peuple in (M, O)[:nb]:
            t.machine(peuple, BU, 2, 4)
        t.jouer()
        assert t.sommeil == attendu


def test_reve_lucide_et_pion_epargne() -> None:
    for epargne, parer, attendu in ((True, True, 2), (True, False, 0), (False, True, 2)):
        t = Table(E, H, M, O, presage="#29")
        col = t.case(1, 0)
        t.batir("#24", reve_col=col)
        t.servir("#24", H, E)
        t.machine(M, AB, 1, col)
        if parer:
            t.defenseurs(M, 2, M)
        vues = t.jouer(*((("PASSER",),) if epargne else ()))
        assert any(r.context == "CAND_EPARGNER_PION" for r in vues)
        assert t.sommeil == attendu
        assert t.st.fins is not None
        assert t.st.fins.pions_oubli[col - 1] == (1 if epargne else 0)


def test_le_patron_s_endort() -> None:
    t = Table(M, H, R, E, presage=PRESAGE_PATRON)
    t.st.bag.remove(PATRON_PIECE)
    t.st.patron_ray = t.siege(M)
    t.e.patron_col = 4
    t.batir("#21", reve_col=4)
    t.servir("#21", H, M)
    t.jouer()
    assert t.sommeil == 5 and t.e.patron_endormi and t.st.patron_ray is None and PATRON_PIECE not in t.st.bag


# --- Cartes remodelées ---


def _jaguar_pioche(t: Table) -> None:
    ts = t.batir("#02", in_bag=True, drawn_by_seat=0)
    t.st.seat_draws[0].drawn_piece = JAGUAR_BAG_PIECE
    assert ts.in_bag


def test_02_le_bond() -> None:
    t = Table(M, R, O, H)
    _jaguar_pioche(t)
    col = t.case(1, 0)
    t.machine(O, AB, 2, col)
    t.machine(R, AB, 2, 4)
    vues = t.jouer(("BONDIR", t.siege(O), 3))
    opts = vues[0].options
    assert ("OUBLIER", t.siege(R), AB) in opts and ("OUBLIER", t.siege(O), AB) not in opts, "seulement de ce lien"
    assert t.parc(O, 3).arbres_debout == 2, "le Jaguar vaut 2 : Parade"


def test_04_le_pique() -> None:
    t = Table(O, M, R, H)
    t.batir("#04")
    t.servir("#04", O)
    t.machine(H, AB, 2, 5)
    vues = t.jouer(("PIQUER", t.siege(H), 4))
    assert not any(o[0] == "OUBLIER" for o in vues[0].options), "un seul Défenseur n'Oublie plus"
    assert t.parc(H, 4).defenseurs == [t.siege(O)]
    t = Table(O, M, R, H)
    t.batir("#04")
    t.servir("#04", O, M)
    t.machine(H, AB, 2, 5)
    t.jouer(("OUBLIER", t.siege(H), AB))
    assert t.st.fins is not None and t.st.fins.pions_oubli[4] == 0


def test_07_couche_sur_la_souche() -> None:
    t = Table(M, H, R, O)
    t.batir("#07")
    p = t.parc(H, 4)
    p.arbres_debout, p.souches = 0, 3
    t.defenseurs(H, 4, O)
    t.st.etape = "4_CLOTURE"
    vues = t.jouer(("COUCHER", t.siege(H), 4), etape="CAND_STEP4_EFFETS_CLOTURE", fin="CAND_STEP4_MENAGE")
    assert vues[0].seat == t.siege(O), "le joueur du Défenseur décide seul"
    assert t.st.protection["#07"] == (t.siege(O), False) and p.defenseurs == []
    t.st.etape = "3_OUVERTURE_ASSAUT"
    t.machine(H, BU, 4, t.case(0))
    t.jouer()
    assert (p.arbres_debout, p.souches) == (0, 1), "une Souche est gardée"
    t.st.patron_ray = t.siege(H)
    t.st.bag.remove(PATRON_PIECE)
    t.machine(H, BU, 4, t.case(0))
    t.jouer()
    assert p.souches == 1, "même par une Coupe rase"
    t.st.tiles["#07"].status = STATUS_EN_REPOUSSE
    t.machine(H, BU, 4, t.case(0))
    t.jouer()
    assert not p.est_boisee, "Enraciné, le Tapir ne garde plus rien"


def test_10_sous_la_carapace() -> None:
    t = Table(R, E, M, O)
    t.batir("#10")
    t.st.candidat_matamata_pos = (t.siege(E), 2)
    t.consigne("#10", O, jeton=False)
    t.machine(E, AB, 1, t.case(1, 0))
    t.jouer()
    assert t.parc(E, 2).arbres_debout == 1 and t.st.tiles["#10"].status == STATUS_ACTIF, "le Défenseur en consigne pare"


def test_11_le_messager() -> None:
    t = Table(O, H, M, R)
    t.batir("#11")
    t.batir("#21", reve_col=5)
    t.servir("#11", O, O)
    vues = t.jouer(("CONSIGNE", "#11"), ("REVE_HUMAINS", "#21"))
    assert not any(o[0] == "CONSIGNE" for o in vues[1].options), "deux sortes de destinations différentes"
    assert t.st.protection["#11"] == (t.siege(O), False)


def test_14_la_mue() -> None:
    t = Table(R, I, M, O)
    t.batir("#14")
    t.piege(R, 2)
    t.insectes(I, 4, 1)
    t.jouer(("MUE", t.siege(R), 2, t.siege(I), 4))
    assert t.parc(I, 4).piege and not t.parc(R, 2).piege and t.parc(R, 2).insectes == 1 and t.parc(I, 4).insectes == 0
    assert ("TUILE", "#14", False) not in candidat_list_legal_wave_actions(t.st, t.siege(R), wave=2), "plus aucune place"


def test_15_le_nectar() -> None:
    t = Table(O, I, M, R)
    t.batir("#15")
    t.defenseurs(O, 3, O)
    t.insectes(I, 2, 1)
    t.machine(O, AB, 1, 6)
    vues = t.jouer(("NECTAR_GAGNER", O, AB, O, 3))
    assert not any(o[0] == "NECTAR_PAYER" for o in vues[0].options)
    t = Table(O, I, M, R)
    t.batir("#15")
    t.defenseurs(O, 3, O)
    t.insectes(I, 2, 1)
    t.machine(O, AB, 1, 6)
    t.machine(M, AB, 1, 5)
    vues = t.jouer(("NECTAR_PAYER", O, AB, I, 2))
    assert not any(o[0] == "NECTAR_GAGNER" for o in vues[0].options), "la grouper coûte un Insecte, même sans Rêve"
    assert t.parc(I, 2).insectes == 0


def test_20_la_recolte_des_anneaux() -> None:
    t = Table(I, E, M, O)
    t.batir("#20", nid_pos=(t.siege(I), 3))
    t.insectes(I, 3, 1)
    m = t.machine(E, BU, 2, 4)
    m.anneaux = 1
    t.st.reserve_anneaux -= 1
    t.jouer(("OUBLI_ANNEAU", t.siege(E), BU))
    assert m.anneaux == 0 and m.track_col == 0 and t.parc(I, 3).insectes == 0


def test_22_la_barricade_ou_l_oubli() -> None:
    t = Table(H, R, M, E)
    t.batir("#22", reve_col=4)
    t.servir("#22", H, R)
    t.piege(R, 5)
    m = t.machine(M, BU, 1, 4)
    vues = t.jouer(("RETIRER", t.siege(R), 5))
    assert not any(r.context == "CAND_EPARGNER_PION" for r in vues)
    assert t.st.fins is not None and t.st.fins.pions_oubli[3] == 1 and m.track_col == 0, "la machine a agi, le pion reste"


def test_29_le_regard_de_l_aieule() -> None:
    for remodelee, parade in ((("#29",), True), ((), False)):
        t = Table(E, H, M, O, cartes_remodelees=remodelee)
        col = t.case(1, 0)
        t.batir("#29", reve_col=col, tambour=True)
        t.st.tambour_en_reserve = False
        t.servir("#29", H)
        t.machine(M, AB, 2, col)
        t.defenseurs(M, 3, M)
        t.jouer(("PASSER",))
        assert (t.parc(M, 3).souches == 0) is parade, "Force 2 ramenée à 1"


# --- Parties entières ---


class _AuHasard:
    """Joue au hasard, avec un goût marqué pour les gestes nouveaux."""

    NEUFS = frozenset({"PERCHER", "BERCER", "PROTEGER", "COUCHER", "CONSIGNE", "MUE", "BONDIR", "PIQUER", "NECTAR_PAYER"})

    def __init__(self, graine: int) -> None:
        self.r = random.Random(graine)

    def _prendre(self, options: Any) -> Any:
        neufs = [a for a in options if a[0] in self.NEUFS or (a[0] == "FORET" and len(a) >= 5)]
        return self.r.choice(neufs if neufs and self.r.random() < 0.5 else list(options))

    def choose_wave_action(self, obs: Any, legal_actions: Any, *, wave: int) -> Any:
        if obs.paravents_ouverts is False and wave == 2 and obs.fins.essai.perches:
            assert {t for _c, t in obs.fins.essai.perches} <= obs.fins.jetons_poses()
        return self._prendre(legal_actions)

    def choose_wave2_lock(self, obs: Any, chosen_action: Any, legal_actions: Any) -> bool:
        return self.r.random() < 0.5

    def choose_oiseaux_die(self, obs: Any, piece: Any, dice: Any) -> int:
        return self.r.randrange(2)

    def choose_order(self, obs: Any, context: str, items: Any) -> Any:
        return items

    def choose_option(self, obs: Any, context: str, tile_id: str, options: Any) -> Any:
        sim = reconstruct_open_state(obs)
        assert sim.fins is not None and sim.fins.to_obs() == obs.fins
        return self._prendre(options)

    def choose_accalmie_action(self, obs: Any, legal_actions: Any) -> Any:
        return self.r.choice(list(legal_actions))


def test_parties_entieres_sur_les_197_tables() -> None:
    vus: set[str] = set()
    for i, c in enumerate(ALL_197_CIRCLES):
        cfg = GameConfig(peuples=c.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT, **TOUT)
        st = GameState(cfg, record_journal=True)
        play_game(st, GameScenario.generate(5000 + i), cast(Any, _AuHasard(i)), check_invariants=True)
        assert st.fins is not None and st.fins.essai is not None and st.fact_journal is not None
        vus |= {st.fins.essai.presage_eveil, st.fins.essai.presage_sommeil}
        for op in st.fact_journal.to_dict()["operations"]:
            if op["action"] == "BONUS_PRESAGE":
                assert op["detail"].split(";")[0].split("=")[1] in (st.fins.essai.presage_eveil, st.fins.essai.presage_sommeil)
    assert set(PRESAGES_ESSAI) <= vus


def test_un_presage_impose_remplace_le_tirage() -> None:
    cfg = GameConfig(peuples=(M, I, O, H), ruleset_profile=RULESET_PROFILE_CANDIDAT, **{**TOUT, "presages_imposes": ["#15"]})
    for graine in range(5):
        st = GameState(cfg)
        play_game(st, GameScenario.generate(graine), cast(Any, _AuHasard(graine)))
        assert st.fins is not None and st.fins.essai is not None and st.fins.essai.presage_eveil == "#15"


# --- Joueurs simulés ------------------------------------------------------------------------------------------------


def _issue(orient: tuple[str, ...], code: str, graine: int, **options: Any) -> tuple[Any, ...]:
    st = GameState(GameConfig(peuples=orient, ruleset_profile=RULESET_PROFILE_CANDIDAT, **{**TOUT, **options}))
    res = play_game(st, GameScenario.generate(graine), make_agent(code, bot_seed=777), check_invariants=True)
    assert st.fins is not None
    arbres = tuple(st.rayons[st.config.seat_of(p) or 0].total_arbres() for p in sorted(orient))
    return res.tour_fin, res.outcome, res.score_final, st.fins.zone_eveil, st.fins.zone_sommeil, arbres


@pytest.mark.parametrize("code", ("B3_ATTENTIF", "T_PRESAGES", "R_PRESAGES"))
def test_joueurs_symetrie_chirale_et_rotative(code: str) -> None:
    for c in ALL_197_CIRCLES[::7]:
        direct, miroir = (oc.peuples for oc in ALL_394_ORIENTED_CIRCLES if oc.circle_id == c.circle_id)
        ref = _issue(direct, code, 8100 + c.circle_id)
        for orient in (miroir, direct[1:] + direct[:1], miroir[2:] + miroir[:2]):
            assert _issue(orient, code, 8100 + c.circle_id) == ref, (code, c.circle_id, orient)


def test_joueur_par_anticipation_symetrie() -> None:
    direct, miroir = (oc.peuples for oc in ALL_394_ORIENTED_CIRCLES if oc.circle_id == ALL_197_CIRCLES[0].circle_id)
    assert _issue(miroir, "B7_CHOIX", 8200) == _issue(direct, "B7_CHOIX", 8200)


def _gestes(code: str, tables: Any, **options: Any) -> set[str]:
    vus: set[str] = set()
    for c in tables:
        st = GameState(
            GameConfig(peuples=c.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT, **{**TOUT, **options}), record_journal=True
        )
        play_game(st, GameScenario.generate(8300 + c.circle_id), make_agent(code, bot_seed=c.circle_id), check_invariants=True)
        assert st.fact_journal is not None
        vus |= {op["action"] for op in st.fact_journal.to_dict()["operations"]}
    return vus


def test_les_joueurs_perchent_bercent_et_epargnent() -> None:
    def possibles(c: Any, sorte: int) -> tuple[str, ...]:
        return presages_possibles(GameConfig(peuples=c.peuples, ruleset_profile=RULESET_PROFILE_CANDIDAT, **TOUT))[sorte]

    perchoir = [c for c in ALL_197_CIRCLES if "#05" in possibles(c, 0)][::4]
    berceuse = [c for c in ALL_197_CIRCLES if "#19" in possibles(c, 1)][::4]
    assert "POSE_VAGUE1_JETON_PERCHE" in _gestes("T_PRESAGES", perchoir, presages_imposes=["#05"])
    assert {"POSE_VAGUE1_BERCEUSE", "POSE_VAGUE2_BERCEUSE"} & _gestes("T_PRESAGES", berceuse, presages_imposes=["#19"])
    assert "PION_EPARGNE" in _gestes("R_PRESAGES", ALL_197_CIRCLES[::12])
    assert "PION_EPARGNE" not in _gestes("R_REVES", ALL_197_CIRCLES[::12])


def test_gardien_deja_bati_sert_seulement_a_mesurer() -> None:
    cfg = GameConfig(peuples=(M, R, O, H), ruleset_profile=RULESET_PROFILE_CANDIDAT, gardiens_deja_batis=["#07", "#14"], **TOUT)
    st = GameState(cfg)
    batis = {t for t, ts in st.tiles.items() if ts.status == STATUS_ACTIF}
    assert batis == {"#07", "#14"} & set(st.tiles) and batis
    with pytest.raises(ValueError, match="gardiens_deja_batis"):
        GameConfig(peuples=(M, R, O, H), ruleset_profile=RULESET_PROFILE_CANDIDAT, gardiens_deja_batis=["#20"], **TOUT)


def test_rapport_de_campagne_par_presage_et_par_carte() -> None:
    options = {k: list(v) if isinstance(v, tuple) else v for k, v in TOUT.items()}
    res = executer_marche2(
        volet="v1a-socle", profils=("T_PRESAGES",), plans=("naturel",), limite_cercles=12, workers=1, config_json=json.dumps(options)
    )
    cellule = res["synthese"]["cellules"]["T_PRESAGES|naturel"]
    essai = cellule["essai"]
    assert sum(v["n"] for k, v in essai["par_presage"].items() if k.startswith("EVEIL:")) == cellule["n"]
    assert set(CARTES_REMODELEES) & set(essai["cartes"]) and essai["gestes_pour_100_parties"]
