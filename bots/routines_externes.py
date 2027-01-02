"""Routines automatiques issues des deux études externes de robustesse (30 décembre 2026).

Ce module complète la bibliothèque `A1..A6` de `bots/automates.py` : il reprend les recettes que les deux
consultations externes ont trouvées, pour les rejouer sur le candidat scellé avec les mêmes instruments.

- Étude 2, « Robustesse face aux routines de jeu automatiques » : codes `R00` à `R41`, plus `R12`, `R33`,
  `R34` et `R35`. Le code est celui de l'annexe de l'étude, repris geste pour geste. Trois retouches :
  les départages ne lisent plus l'indice de siège mais `UNIVERSAL_RANK`, pour l'invariance par rotation et
  miroir ; le Gardien à bonus de Défense est reconnu par ses propriétés de catalogue ; le chantier tournant
  de l'étude, lié à la numérotation des sièges et hors cadran d'alerte, n'est pas repris.
- Étude 1, « Jusqu'où peut-on jouer en automatique ? » : codes `E1_SECRET_NU`, `E1_SECRET_EQUIPE`,
  `E1_PAS_DEVANT`, `E1_RELAIS`, `E1_APPEL` et `E1_HARPIE`, recodés d'après la description des gestes, l'annexe de
  cette étude n'étant pas disponible : leurs chiffres se lisent comme ceux de cette relecture, pas comme une
  reproduction partie par partie. Rejouées dans les conditions de l'étude, elles retombent à deux points près
  sur les scores publiés, sauf `E1_APPEL`, qui sort environ cinq points au-dessus.

Loyauté : chaque automate ne décide qu'à partir de sa `PlayerObservation` et des actions légales. Aucune
lecture de `GameState`, de `GameScenario` ni des tirages des autres paravents, aucun déroulement, aucun
appel à `valuation.py`. La mémoire se limite, par siège et par tour, à ce que le joueur a décidé plus tôt
dans le même tour. Une variante à un geste changé s'écrit `R33+tenir=JAMAIS` ; celle-là est aussi inscrite
sous le nom `R33_SANS_TENIR`, pour pouvoir être mesurée par les instruments de campagne.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any

from engine.assises import UNIVERSAL_RANK
from engine.candidat import MARQUEUR_EN_MAIN
from engine.catalog import CATALOG_30_TILES, FAMILLE_GARDIEN, FAMILLE_NID, FAMILLE_REVE
from engine.essai import defenseur_de_la_carapace, valeur_jeton
from engine.fin_alternative import FAMILLE_EVEIL, FIN_ALTERNATIVE_CARDS
from engine.rng import MACHINE_ABATTEUSE, PIECE_KIND_MACHINE, BotRng
from engine.state import STATUS_A_CONSTRUIRE, STATUS_ACTIF

Action = tuple[Any, ...]

PASSER: Action = ("PASSER",)

# Gardien posé en forêt qui ajoute 1 à la Défense de sa parcelle : reconnu par son lien, jamais par son numéro.
_GARDIEN_BONUS_DEFENSE: str = next(
    tid
    for tid, td in CATALOG_30_TILES.items()
    if td.famille == FAMILLE_GARDIEN and td.gouverneur == "REPTILES" and td.voisin == "MAMMIFERES"
)


# Gardien servi « par Défenseur » pour Oublier un jeton Machine seul sur sa case : reconnu par son lien lui aussi.
_GARDIEN_OUBLI_PAR_DEFENSEUR: str = next(
    tid
    for tid, td in CATALOG_30_TILES.items()
    if td.famille == FAMILLE_GARDIEN and td.gouverneur == "OISEAUX" and td.voisin == "MAMMIFERES"
)


# Deux Rêves « chercheurs », reconnus par leur lien : l'un attire un jeton Machine sur sa case, l'autre change de case.
_REVE_QUI_ATTIRE: str | None = next(
    (tid for tid, td in CATALOG_30_TILES.items() if td.famille == FAMILLE_REVE and td.gouverneur == "HUMAINS" and td.voisin == "ENTITES"),
    None,
)
_REVE_QUI_GLISSE: str | None = next(
    (tid for tid, td in CATALOG_30_TILES.items() if td.famille == FAMILLE_REVE and td.gouverneur == "ENTITES" and td.voisin == "OISEAUX"),
    None,
)


def _ur(obs: Any, seat: int) -> int:
    """Rang universel du Peuple d'un siège : seule clé de départage admise entre secteurs."""
    return UNIVERSAL_RANK[obs.config.peuples[seat]]


# --------------------------------------------------------------------------------------
# Spécification d'une routine
# --------------------------------------------------------------------------------------


@dataclass(frozen=True)
class RoutineSpec:
    code: str
    nom: str
    niveau: int
    # Règle de pose : HASARD | SENTINELLES | FACE_MACHINE | CIBLE | CIBLE_COMPTEE
    pose: str = "CIBLE"
    # Poste de garde d'un pion sans destination informée : COEUR | DEVANT_MACHINE | DEVANT_ABATTEUSE | RANG_4
    garde: str = "COEUR"
    # Convention muette sur les deux faces du 2e Défenseur :
    # AUCUNE | RENTRE | RENFORTS | RENTRE_ET_RENFORTS | RENTRE_SI_BESOIN_ET_RENFORTS
    # | RELAIS | APPEL (conventions de la première étude)
    convention: str = "AUCUNE"
    tenir: str = "TOUJOURS"  # TOUJOURS | JAMAIS | COEUR_OU_ABATTEUSE
    duel: str = "JAMAIS"  # JAMAIS | CIBLE | PREMIERE_POSE
    de_oiseaux: str = "MOINS_AVANCE"  # PREMIER | MOINS_AVANCE | PARABLE
    piege: str = "JAMAIS"  # JAMAIS | REFLEXE | SOUS_MACHINE | COEUR | COEUR_OU_DEVANT
    infiltrer: str = "JAMAIS"  # JAMAIS | REFLEXE
    # NON | BATIR_ENRACINER | BATIR_SEUL | GARDIENS (le second pion bâtit d'abord, des Gardiens seulement,
    # jusqu'à « joueurs moins un » Gardiens bâtis : recette de contrôle de la protection du Gardien)
    # | REVES (des Rêves seulement) | GARDIENS_PUIS_REVES (les Gardiens jusqu'au plafond, puis les Rêves)
    chantier: str = "NON"
    # Plafond de Gardiens bâtis par la table pour les chantiers GARDIENS et GARDIENS_PUIS_REVES ; 0 = joueurs moins un
    gardiens_max: int = 0
    # Recette de Rêves : NON | SECRET (quand le dé de ma machine secrète tombe sur la case d'un Rêve en jeu qui peut
    # Oublier, mes deux pions y vont) | COMPLET (en plus, les deux Rêves chercheurs sont servis et utilisés)
    reves: str = "NON"
    pouvoirs: str = "PASSER"  # PASSER | PIRE_MENACE
    # Cible déjà neutralisée par un Anneau ou un Piège : IGNOREE (pion libre) | GARDEE (on y pose quand même)
    cible_neutralisee: str = "IGNOREE"
    # Gardien à Oublis bâti à plusieurs au premier tour, puis servi en première vague :
    # AUCUNE | GARDIEN_OUBLI_BINOME (les deux premiers Peuples qui ont un pion) | GARDIEN_OUBLI_TOUS
    # | GARDIEN_OUBLI_SOLO (le premier Peuple seulement : la réponse à « une seule proie par tour »)
    carte: str = "AUCUNE"
    # Recette de contrôle du second compteur de l'Éveil : NON | LISIERE (laisse passer les Bulldozers en lisière)
    sacrifice: str = "NON"
    # Option `protection_gardien` : NON | CYCLE (le second pion se met sous protection dès qu'un emplacement est
    # libre) | LIBRE (seulement quand il n'a pas de cible). Le protégé sort sur la cible du secret s'il la tient.
    protection: str = "NON"
    description: str = ""

    def avec(self, **kw: Any) -> RoutineSpec:
        return replace(self, **kw)


# --------------------------------------------------------------------------------------
# Lecture du plateau (fonctions pures sur l'observation légale)
# --------------------------------------------------------------------------------------


def _machine(ray: Any, mtype: str) -> Any:
    return ray.abatteuse if mtype == MACHINE_ABATTEUSE else ray.bulldozer


def dest_avance(ray: Any, from_rang: int, steps: int) -> int:
    """Parcelle d'arrivée après `steps` pas vers le Cœur (parcelles boisées, bornée au dernier rempart)."""
    dr = ray.dernier_rempart
    if dr is None:
        return 0
    cur = from_rang
    for _ in range(max(0, steps)):
        nxt = None
        for rang in range(cur + 1, 6):
            if ray.parcelles[rang - 1].est_boisee_non_couverte:
                nxt = rang
                break
        if nxt is None or nxt > dr:
            break
        cur = nxt
    return min(cur, dr)


def dest_recul(ray: Any, from_rang: int) -> int:
    for rang in range(from_rang - 1, 0, -1):
        if ray.parcelles[rang - 1].est_boisee_non_couverte:
            return rang
    return from_rang


@dataclass(frozen=True)
class Menace:
    secteur: int
    mtype: str
    col: int
    rang: int
    force: int
    avance: int
    tactique: str


def menace_de(
    obs: Any, secteur: int, mtype: str, col: int, *, a_l_ouverture: bool = False, garder_neutralisee: bool = False
) -> Menace | None:
    """Menace portée par le jeton (secteur, mtype) posé sur la case `col`, ou None si elle s'éteint d'elle-même."""
    if not (1 <= col <= 6):
        return None
    ray = obs.rayons[secteur]
    if ray.est_rase or ray.dernier_rempart is None:
        return None
    mach = _machine(ray, mtype)
    if mach.retiree or (mach.anneaux >= 1 and not garder_neutralisee):
        return None  # l'Anneau renvoie le jeton au sac avant l'Avance
    tac = obs.tactics[col - 1]
    avance = tac.avance
    pos = mach.pos
    if a_l_ouverture:
        flags: tuple[str, ...] = ()
        for key, fl in obs.candidat_machine_flags:
            if tuple(key) == (secteur, mtype):
                flags = tuple(fl)
        if "PAS_INVERSES" in flags:
            dest = pos
            for _ in range(max(0, avance)):
                dest = dest_recul(ray, dest)
        elif "NO_AVANCE" in flags:
            dest = pos
        else:
            dest = dest_avance(ray, pos, avance)
    else:
        dest = dest_avance(ray, pos, avance)
    if dest < 1:
        return None
    p = ray.parcelles[dest - 1]
    if p.piege and not garder_neutralisee:
        return None  # le Piège fait reculer la machine et renvoie le jeton au sac
    force = max(1, p.chiffre_grave + tac.mod_seuil)
    return Menace(secteur, mtype, col, dest, force, avance, tac.name)


def defense_visible(obs: Any, secteur: int, rang: int) -> int:
    """Défense déjà visible sur la parcelle : pions, Insectes, Duel accompagné, Caïman, bonus de carte."""
    p = obs.rayons[secteur].parcelles[rang - 1]
    d = len(p.defenseurs) + p.insectes
    if p.duel and len(p.defenseurs) >= 1:
        d += 1
    if obs.caiman_pos is not None and tuple(obs.caiman_pos) == (secteur, rang):
        for t in obs.tiles:
            if t.tile_id == _GARDIEN_BONUS_DEFENSE and t.status == STATUS_ACTIF:
                d += 1
    for key, b in obs.candidat_parcel_bonus:
        if tuple(key) == (secteur, rang):
            d += int(b)
    for key, k in obs.proteges_foret:  # un Défenseur protégé déjà sorti compte double
        if tuple(key) == (secteur, rang):
            d += min(int(k), len(p.defenseurs))
    if obs.fins is not None:
        nb_j = obs.fins.nb_jetons(secteur, rang)
        d += nb_j * valeur_jeton(obs.config, obs.fins, p) if nb_j else 0  # un jeton spécial déjà posé vaut 2
        if obs.fins.essai is not None and defenseur_de_la_carapace(
            obs.config, obs.protection, obs.candidat_matamata_pos, secteur, rang
        ) is not None:
            d += 1
    return d


def case_peut_oublier(obs: Any, col: int) -> bool:
    """Un Rêve servi sur cette case peut-il Oublier ? Cases 1 à 5 sans pions Oubli ; sinon, il faut un pion."""
    if obs.fins is not None and obs.config.pions_oubli is not None:
        return 1 <= col <= len(obs.fins.pions_oubli) and obs.fins.pions_oubli[col - 1] > 0
    return 1 <= col <= 5


def reve_servi(obs: Any, t: Any) -> bool:
    """Ce Rêve porte-t-il les deux Défenseurs qui font Oublier ? (de deux Peuples, avec `oubli_deux_peuples`)"""
    return len(t.occupants) >= 2 and not (obs.config.oubli_deux_peuples and t.occupants[0] == t.occupants[1])


def aide_attendue(obs: Any, libres: list[Any]) -> dict[int, str]:
    """Essai `oubli_deux_peuples` : qui vient compléter quel Rêve, en 2e vague.

    Un pion seul sur un Rêve qui peut Oublier est un signal. Le Peuple suivant, dans l'ordre universel, vient le
    compléter ; on saute ceux qui ont eux-mêmes signalé un Rêve, sauf s'il ne reste qu'eux.
    """
    cfg = obs.config
    ordre = sorted(range(cfg.n_players), key=lambda s: UNIVERSAL_RANK[cfg.peuples[s]])
    signaleurs = {int(s) for t in libres for s in t.occupants}
    pris: dict[int, str] = {}
    for t in sorted(libres, key=lambda t: t.reve_col):
        if len(t.occupants) != 1 or t.tambour or not case_peut_oublier(obs, t.reve_col):
            continue
        i = ordre.index(int(t.occupants[0]))
        suivants = [s for s in ordre[i + 1 :] + ordre[:i] if s not in pris]
        aide = next((s for s in suivants if s not in signaleurs), suivants[0] if suivants else None)
        if aide is not None:
            pris[aide] = t.tile_id
    return pris


def reves_en_jeu(obs: Any) -> list[Any]:
    return sorted(
        (t for t in obs.tiles if CATALOG_30_TILES[t.tile_id].famille == FAMILLE_REVE and t.status == STATUS_ACTIF),
        key=lambda t: int(t.tile_id[1:]),
    )


def arbres_menaces(obs: Any, m: Menace) -> int:
    """Arbres (debout) que coûterait une Percée de cette menace, à vue."""
    p = obs.rayons[m.secteur].parcelles[m.rang - 1]
    if m.rang == 5 or obs.patron_ray == m.secteur:
        return p.arbres_debout
    if m.mtype == MACHINE_ABATTEUSE:
        return p.arbres_debout
    return 1 if (p.souches == 0 and p.arbres_debout > 0) else 0


def machine_la_plus_avancee(ray: Any) -> Any | None:
    best = None
    for m in (ray.abatteuse, ray.bulldozer):
        if m.retiree:
            continue
        if best is None or m.pos > best.pos:
            best = m
    return best


# --------------------------------------------------------------------------------------
# L'automate
# --------------------------------------------------------------------------------------


class RoutineAgent:
    """Automate paramétré par une `RoutineSpec` ; une instance sert tous les sièges d'une partie."""

    def __init__(self, spec: RoutineSpec, *, bot_seed: int = 0) -> None:
        self.spec = spec
        self.rng = BotRng(bot_seed)
        self._memo: dict[tuple[int, int, str], Any] = {}
        self.decisions_non_retrouvees = 0
        self.secondes_poses_deplacees = 0

    # ---- utilitaires -----------------------------------------------------------------

    def _mem_get(self, obs: Any, key: str) -> Any:
        return self._memo.get((obs.observer_seat, obs.tour, key))

    def _mem_set(self, obs: Any, key: str, value: Any) -> None:
        self._memo[(obs.observer_seat, obs.tour, key)] = value

    def _rand(self, obs: Any, seq: tuple[Any, ...] | list[Any]) -> Any:
        return self.rng.choice(obs.observer_peuple, list(seq))

    # ---- lecture de son secret -------------------------------------------------------

    def _de_index(self, obs: Any) -> int:
        """Index du dé que je compte garder (Oiseaux : 2 dés ; autres : 0)."""
        dice = obs.own_dice
        if len(dice) < 2 or dice[0] == dice[1]:
            return 0
        memo = self._mem_get(obs, "de")
        if memo is not None:
            return int(memo)
        idx = self._choisir_de(obs, obs.own_drawn_piece, (dice[0], dice[1]))
        self._mem_set(obs, "de", idx)
        return idx

    def _choisir_de(self, obs: Any, piece: Any, dice: tuple[int, int]) -> int:
        sp = self.spec
        if sp.pose == "HASARD":
            return int(self.rng.randbelow(obs.observer_peuple, 2))
        if sp.reves != "NON" and piece is not None and piece.kind == PIECE_KIND_MACHINE:
            cases = {t.reve_col for t in reves_en_jeu(obs) if case_peut_oublier(obs, t.reve_col)}
            for i, d in enumerate(dice):
                if d in cases:
                    return i  # le dé qui envoie ma machine sur la case d'un Rêve
        if sp.de_oiseaux == "PREMIER" or piece is None or piece.kind != PIECE_KIND_MACHINE:
            return 0
        t0 = obs.tactics[dice[0] - 1]
        t1 = obs.tactics[dice[1] - 1]
        if sp.de_oiseaux == "PARABLE":
            sec = obs.config.seat_of(piece.peuple)
            ok = []
            for d in dice:
                m = menace_de(obs, sec, piece.subtype, d) if sec is not None else None
                if m is None:
                    ok.append(True)  # la menace s'éteint d'elle-même (Anneau, Piège)
                    continue
                ok.append(self._parade_atteignable(obs, m, mes_pions=2 if m.secteur == obs.observer_seat else 1))
            if ok[0] != ok[1]:
                return 0 if ok[0] else 1
        k0 = (t0.avance, t0.mod_seuil)
        k1 = (t1.avance, t1.mod_seuil)
        return 0 if k0 <= k1 else 1

    def _ma_cible(self, obs: Any) -> Menace | None:
        piece = obs.own_drawn_piece
        if piece is None or piece.kind != PIECE_KIND_MACHINE or not obs.own_dice:
            return None
        sec = obs.config.seat_of(piece.peuple)
        if sec is None:
            return None
        die = obs.own_dice[self._de_index(obs)]
        m = menace_de(obs, sec, piece.subtype, die, garder_neutralisee=self.spec.cible_neutralisee == "GARDEE")
        if m is not None and self.spec.sacrifice == "LISIERE" and m.mtype != MACHINE_ABATTEUSE and m.rang <= 3:
            return None  # palets offerts au second compteur : le pion reste libre pour d'autres Parades
        return m

    def _parade_atteignable(self, obs: Any, m: Menace, *, mes_pions: int) -> bool:
        """La Parade est-elle atteignable avec ce que je vois + `mes_pions` (+ Duel, + Tenir si je suis chez moi) ?"""
        me = obs.observer_seat
        d = defense_visible(obs, m.secteur, m.rang) + mes_pions
        if self.spec.protection != "NON" and mes_pions >= 1 and obs.marqueurs and obs.marqueurs[me] > 0:
            d += 1  # variante du marqueur gardé : mon marqueur vaut un point de défense
        p = obs.rayons[m.secteur].parcelles[m.rang - 1]
        if (
            self.spec.duel in ("CIBLE", "PREMIERE_POSE")
            and obs.observer_peuple == "MAMMIFERES"
            and obs.duel_en_reserve
            and not p.duel
        ):
            d += 1
        if d >= m.force:
            return True
        if self.spec.tenir != "JAMAIS" and d == m.force - 1:
            # Tenir coûte que coûte : possible si le propriétaire du secteur a un pion sur la parcelle
            if m.secteur == me and (mes_pions >= 1 or me in p.defenseurs):
                return True
            if m.secteur != me and m.secteur in p.defenseurs:
                return True
        return False

    # ---- postes ----------------------------------------------------------------------

    def _poste_de_garde(self, obs: Any) -> tuple[int, int] | None:
        me = obs.observer_seat
        ray = obs.rayons[me]
        if ray.est_rase or ray.dernier_rempart is None:
            return None
        if self.spec.garde == "DEVANT_MACHINE":
            mach = machine_la_plus_avancee(ray)
            if mach is not None:
                return (me, dest_avance(ray, mach.pos, 1))
        if self.spec.garde == "DEVANT_ABATTEUSE" and not ray.abatteuse.retiree:
            return (me, dest_avance(ray, ray.abatteuse.pos, 1))
        if self.spec.garde == "RANG_4":
            for rang in (4, 5, 3, 2, 1):  # le rang boisé le plus proche, de préférence vers le Cœur
                if ray.parcelles[rang - 1].est_boisee:
                    return (me, rang)
        return (me, ray.dernier_rempart)

    def _foret_ou_repli(
        self, obs: Any, legal: tuple[Action, ...], dest: tuple[int, int] | None, *, duel: bool = False
    ) -> Action:
        """Rend l'action FORET voulue si elle est légale, sinon un repli déterministe simple."""
        if dest is not None and self.spec.protection != "NON":
            # Variante du marqueur gardé : la recette joue son marqueur avec toute pose voulue (il revient sinon)
            for a_m in legal:
                if (
                    a_m[0] == "FORET"
                    and len(a_m) >= 5
                    and (a_m[4] == MARQUEUR_EN_MAIN or obs.config.jeton_special)
                    and (a_m[1], a_m[2]) == dest
                ):
                    return a_m  # avec `jeton_special` : le jeton se pose seul, le pion reste pour l'autre vague
        if dest is not None:
            if duel:
                a = ("FORET", dest[0], dest[1], True)
                if a in legal:
                    return a
            a = ("FORET", dest[0], dest[1], False)
            if a in legal:
                return a
            self.decisions_non_retrouvees += 1  # destination voulue non légale : repli (compteur de contrôle)
        g = self._poste_de_garde(obs)
        if g is not None:
            if self.spec.duel == "PREMIERE_POSE":
                a = ("FORET", g[0], g[1], True)
                if a in legal:
                    return a
            a = ("FORET", g[0], g[1], False)
            if a in legal:
                return a
        # Mon secteur est rasé : dernier rempart du secteur le plus boisé encore accessible
        best: tuple[int, int, Action] | None = None
        for a in legal:
            if a[0] == "FORET" and not a[3]:
                ray = obs.rayons[a[1]]
                if ray.dernier_rempart == a[2]:
                    key = (-ray.total_arbres, _ur(obs, int(a[1])))
                    if best is None or key < best[:2]:
                        best = (key[0], key[1], a)
        if best is not None:
            return best[2]
        return legal[0]

    # ---- Étape 2 : Pose muette -------------------------------------------------------

    def choose_wave_action(self, obs: Any, legal_actions: tuple[Action, ...], *, wave: int) -> Action:
        sp = self.spec
        legal = tuple(legal_actions)
        if len(legal) == 1:
            return legal[0]
        if sp.pose == "HASARD":
            return self._rand(obs, legal)
        if obs.tentative_wave2 or obs.wave2_locked_seats:
            act_c = self._confirmer(obs, legal)
            avant = {int(s): tuple(a) for s, a in obs.tentative_wave2}.get(obs.observer_seat)
            if avant is not None and tuple(act_c) != avant:
                self.secondes_poses_deplacees += 1  # compteur de lecture : pions déplacés à la confirmation
            return act_c
        me = obs.observer_seat
        if sp.protection != "NON" and not any(a[0] in ("FORET", "TUILE") and len(a) <= 4 for a in legal):
            # Plus de pion en main : mon protégé sort sur ma cible, ou reste sous protection
            a_s = self._sortie_protege(obs, legal)
            act_p = a_s if a_s is not None else (("PASSER",) if ("PASSER",) in legal else legal[0])
            if wave == 2:
                self._mem_set(obs, "cible_v2", None)
                self._mem_set(obs, "v2", act_p)
            return act_p
        if wave == 1:
            return self._vague1(obs, legal, me)
        act = self._vague2(obs, legal, me)
        self._mem_set(obs, "v2", act)
        return act

    def _vague1(self, obs: Any, legal: tuple[Action, ...], me: int) -> Action:
        sp = self.spec
        if sp.pose == "SENTINELLES":
            ray = obs.rayons[me]
            dest = (me, ray.dernier_rempart) if ray.dernier_rempart else None
            return self._foret_ou_repli(obs, legal, dest)
        if sp.pose == "FACE_MACHINE":
            ray = obs.rayons[me]
            mach = machine_la_plus_avancee(ray)
            dest = (me, dest_avance(ray, mach.pos, 1)) if (mach is not None and ray.dernier_rempart) else None
            return self._foret_ou_repli(obs, legal, dest)
        if sp.carte != "AUCUNE":
            a_carte = self._servir_carte(obs, legal, wave=1)
            if a_carte is not None:
                return a_carte
        if sp.reves != "NON":
            a_reve = self._servir_reve(obs, legal)
            if a_reve is not None:
                return a_reve
        m = self._ma_cible(obs)
        if m is not None and m.secteur == me:
            if sp.pose == "CIBLE_COMPTEE" and not self._parade_atteignable(obs, m, mes_pions=2):
                return self._foret_ou_repli(obs, legal, None)
            return self._foret_ou_repli(obs, legal, (me, m.rang), duel=(sp.duel in ("CIBLE", "PREMIERE_POSE")))
        return self._foret_ou_repli(obs, legal, None)

    def _servir_carte(self, obs: Any, legal: tuple[Action, ...], *, wave: int) -> Action | None:
        """Gardien à Oublis : tous le bâtissent au premier tour en seconde vague, puis il est servi en première."""
        carte = next((t for t in obs.tiles if t.tile_id == _GARDIEN_OUBLI_PAR_DEFENSEUR), None)
        a: Action = ("TUILE", _GARDIEN_OUBLI_PAR_DEFENSEUR, False)
        if carte is None or a not in legal:
            return None
        if wave == 2:
            return a if (carte.status == STATUS_A_CONSTRUIRE and obs.tour == 1) else None
        me = obs.observer_seat
        if carte.status != STATUS_ACTIF or me in carte.occupants:
            return None
        if self.spec.carte == "GARDIEN_OUBLI_TOUS":
            return a
        # Binôme : les deux premiers Peuples, dans l'ordre universel, qui ont un pion (en main ou déjà sur la Carte)
        dispos = sorted(
            (s for s in range(len(obs.hands)) if obs.hands[s] >= 1 or s in carte.occupants),
            key=lambda s: _ur(obs, s),
        )
        return a if me in dispos[: 1 if self.spec.carte == "GARDIEN_OUBLI_SOLO" else 2] else None

    def _servir_reve(self, obs: Any, legal: tuple[Action, ...]) -> Action | None:
        """Recette de Rêves : mes pions vont sur le Rêve dont la case recevra ma machine secrète, s'il peut Oublier.

        Avec `reves="COMPLET"`, à défaut, les deux Peuples du lien servent aussi les deux Rêves chercheurs.
        """
        me = obs.observer_seat
        piece = obs.own_drawn_piece
        if piece is not None and piece.kind == PIECE_KIND_MACHINE and obs.own_dice:
            sec = obs.config.seat_of(piece.peuple)
            if sec is not None and not obs.rayons[sec].est_rase:
                col = obs.own_dice[self._de_index(obs)]
                for t in reves_en_jeu(obs):
                    if t.reve_col == col and case_peut_oublier(obs, col) and len(t.occupants) < 2:
                        a: Action = ("TUILE", t.tile_id, False)
                        if a in legal:
                            return a
        if self.spec.reves == "COMPLET":
            for t in reves_en_jeu(obs):
                if t.tile_id not in (_REVE_QUI_ATTIRE, _REVE_QUI_GLISSE) or len(t.occupants) >= 2 or me in t.occupants:
                    continue
                if me not in obs.config.tile_lien_seats(t.tile_id):
                    continue
                utile = t.reve_col > 1 if t.tile_id == _REVE_QUI_GLISSE else case_peut_oublier(obs, t.reve_col)
                a = ("TUILE", t.tile_id, False)
                if utile and a in legal:
                    return a
        return None

    def _pouvoir_reves(self, obs: Any, tile_id: str, opts: tuple[Action, ...]) -> Action | None:
        """Recette de Rêves complète : les deux Rêves chercheurs, servis par deux pions, vont chercher un Oubli."""
        t = next((x for x in obs.tiles if x.tile_id == tile_id), None)
        if t is None or len(t.occupants) < 2:
            return None
        couvertes = {
            x.reve_col for x in reves_en_jeu(obs) if x.tile_id != tile_id and reve_servi(obs, x) and case_peut_oublier(obs, x.reve_col)
        }
        machines = [
            (ray.seat, m.mtype, m.track_col, m.pos)
            for ray in obs.rayons
            for m in (ray.abatteuse, ray.bulldozer)
            if m.track_col > 0
        ]
        attirer = [a for a in opts if a[0] == "ATTIRER"]
        if attirer and case_peut_oublier(obs, t.reve_col):
            pos = {(s, mt): (c, p) for s, mt, c, p in machines}
            libres = [a for a in attirer if pos.get((int(a[1]), str(a[2])), (0, 0))[0] not in couvertes]
            if libres:  # la machine la plus avancée, égalités dans l'ordre des Peuples
                return min(libres, key=lambda a: (-pos[(int(a[1]), str(a[2]))][1], _ur(obs, int(a[1])), str(a[2])))
        glisser = [a for a in opts if a[0] == "COL"]
        if glisser:
            par_case: dict[int, int] = {}
            for _s, _mt, c, _p in machines:
                if c not in couvertes and case_peut_oublier(obs, c):
                    par_case[c] = par_case.get(c, 0) + 1
            meilleure = max(glisser, key=lambda a: (par_case.get(int(a[1]), 0), int(a[1])))
            if par_case.get(int(meilleure[1]), 0) > par_case.get(int(t.reve_col), 0):
                return meilleure
        return None

    def _proteger(self, obs: Any, legal: tuple[Action, ...]) -> Action | None:
        """Mise sous protection sur un Gardien de mes frontières, sans doublon.

        Convention muette de la recette (pas une règle) : sur chaque Gardien, se présente son gouverneur aux tours
        impairs et le voisin de celui-ci aux tours pairs. Deux pions ne visent donc jamais le même emplacement.
        """
        cfg = obs.config
        me = obs.observer_seat
        if obs.marqueurs and obs.marqueurs[me] >= 2:
            return None  # deux marqueurs au plus par joueur
        # Pas de protection de trop : la table s'arrête quand ses marqueurs et ses protégés couvrent le reste du Seuil
        if cfg.eveil_compte == "PROTEGES" and not cfg.sans_arret_presage:
            for cid, reste in (
                (obs.central_card_id, obs.central_remaining),
                (obs.central_bis_card_id, obs.central_bis_remaining),
            ):
                if (
                    cid is not None
                    and reste is not None
                    and FIN_ALTERNATIVE_CARDS[cid].famille == FAMILLE_EVEIL
                    and sum(obs.marqueurs) + len(obs.protection) >= int(reste)
                ):
                    return None
        cands = [
            a
            for a in legal
            if a[0] == "PROTEGER" and cfg.tile_frontier_seats(str(a[1]))[(int(obs.tour) + 1) % 2] == me
        ]
        if not cands:
            return None
        return min(cands, key=lambda a: int(str(a[1])[1:]))

    def _sortie_protege(self, obs: Any, legal: tuple[Action, ...]) -> Action | None:
        """Mon Défenseur protégé sort sur la cible de mon secret s'il y tient la Parade en comptant double."""
        sorties = [a for a in legal if a[0] == "FORET" and len(a) >= 5]
        if not sorties:
            return None
        m = self._ma_cible(obs)
        if m is None or not self._parade_atteignable(obs, m, mes_pions=2):
            return None
        ici = [a for a in sorties if (int(a[1]), int(a[2])) == (m.secteur, m.rang)]
        return min(ici, key=lambda a: int(str(a[4])[1:])) if ici else None

    def _tuile_chantier(self, obs: Any, legal: tuple[Action, ...]) -> Action | None:
        """Tuile À construire préférée parmi celles de mes liens : Nid > Gardien > Rêve, puis plus petit numéro."""
        me = obs.observer_seat
        mine = set(obs.config.lien_tiles(me))
        best: tuple[tuple[int, int], Action] | None = None
        mode = self.spec.chantier
        familles: tuple[str, ...] | None = None
        if mode in ("GARDIENS", "REVES", "GARDIENS_PUIS_REVES"):
            if obs.tour >= 7:
                return None
            batis = sum(
                1
                for t in obs.tiles
                if CATALOG_30_TILES[t.tile_id].famille == FAMILLE_GARDIEN and t.status != STATUS_A_CONSTRUIRE
            )
            plafond = int(self.spec.gardiens_max) or (len(obs.hands) - 1)
            if mode == "GARDIENS":
                if batis >= plafond:
                    return None
                familles = (FAMILLE_GARDIEN,)
            elif mode == "REVES":
                familles = (FAMILLE_REVE,)
            else:
                a_faire = any(
                    t.status == STATUS_A_CONSTRUIRE and t.tile_id in mine and CATALOG_30_TILES[t.tile_id].famille == FAMILLE_GARDIEN
                    for t in obs.tiles
                )
                familles = (FAMILLE_GARDIEN,) if (batis < plafond and a_faire) else (FAMILLE_REVE,)
        for t in obs.tiles:
            if t.status != STATUS_A_CONSTRUIRE or t.tile_id not in mine:
                continue
            if familles is not None and CATALOG_30_TILES[t.tile_id].famille not in familles:
                continue
            a = ("TUILE", t.tile_id, False)
            if a not in legal:
                continue
            key = _cle_chantier(t.tile_id)
            if best is None or key < best[0]:
                best = (key, a)
        return None if best is None else best[1]

    def _vague2(self, obs: Any, legal: tuple[Action, ...], me: int) -> Action:
        sp = self.spec
        if sp.pose == "SENTINELLES":
            ray = obs.rayons[me]
            dest = (me, ray.dernier_rempart) if ray.dernier_rempart else None
            return self._foret_ou_repli(obs, legal, dest)
        if sp.pose == "FACE_MACHINE":
            ray = obs.rayons[me]
            mach = machine_la_plus_avancee(ray)
            dest = (me, dest_avance(ray, mach.pos, 1)) if (mach is not None and ray.dernier_rempart) else None
            return self._foret_ou_repli(obs, legal, dest)
        if sp.carte != "AUCUNE":
            a_carte = self._servir_carte(obs, legal, wave=2)
            if a_carte is not None:
                self._mem_set(obs, "cible_v2", None)
                return a_carte
        if sp.reves != "NON":
            a_reve = self._servir_reve(obs, legal)
            if a_reve is not None:
                self._mem_set(obs, "cible_v2", None)
                self._mem_set(obs, "reve_v2", True)
                return a_reve
        if sp.protection == "CYCLE":
            a_prot = self._proteger(obs, legal)
            if a_prot is not None:
                self._mem_set(obs, "cible_v2", None)
                return a_prot
        if sp.chantier in ("GARDIENS", "REVES", "GARDIENS_PUIS_REVES"):
            a_ch = self._tuile_chantier(obs, legal)
            if a_ch is not None:
                self._mem_set(obs, "cible_v2", None)
                return a_ch
        m = self._ma_cible(obs)
        if m is not None and sp.pose == "CIBLE_COMPTEE":
            d_now = defense_visible(obs, m.secteur, m.rang)
            if d_now >= m.force:
                m = None  # déjà paré à vue : mon pion est libre
            elif not self._parade_atteignable(obs, m, mes_pions=1):
                m = None  # hors d'atteinte : je ne gaspille pas mon pion
        if m is not None and sp.convention == "APPEL":
            # mon second pion comble-t-il le manque, Tenir du propriétaire compris ?
            self._mem_set(obs, "appel_comble", self._parade_atteignable(obs, m, mes_pions=1))
        self._mem_set(obs, "cible_v2", m)
        if m is not None:
            return self._foret_ou_repli(obs, legal, (m.secteur, m.rang), duel=(sp.duel in ("CIBLE", "PREMIERE_POSE")))
        if sp.protection == "LIBRE":
            a_prot = self._proteger(obs, legal)
            if a_prot is not None:
                return a_prot
        if sp.chantier in ("BATIR_ENRACINER", "BATIR_SEUL"):
            a = self._tuile_chantier(obs, legal)
            if a is not None:
                return a
        return self._foret_ou_repli(obs, legal, None)

    def choose_wave2_lock(self, obs: Any, chosen_action: Action, legal_actions: tuple[Action, ...]) -> bool:
        """True = face « Choix définitif » ; False = face « En réflexion »."""
        sp = self.spec
        if sp.pose == "HASARD":
            return bool(self.rng.randbelow(obs.observer_peuple, 2))
        conv = sp.convention
        if conv == "AUCUNE":
            return True
        if chosen_action[0] in ("PROTEGER", "PASSER") or (chosen_action[0] == "FORET" and len(chosen_action) >= 5):
            return True  # protection : mise, maintien ou sortie du protégé, toujours « Choix définitif »
        if self._mem_get(obs, "reve_v2"):
            return True  # recette de Rêves : le pion posé sur le Rêve de ma case n'en bouge plus
        me = obs.observer_seat
        m = self._mem_get(obs, "cible_v2")
        if m is None:
            return False  # pion libre : « En réflexion » (il peut rentrer, renforcer ou bâtir)
        if conv == "RELAIS":
            return True  # un secret fixe la seconde pose
        if conv == "APPEL":
            return bool(self._mem_get(obs, "appel_comble"))  # défense incomplète : laissée visible, « En réflexion »
        if m.secteur == me:
            return True  # menace chez moi : je reste, la marque est certaine
        # marque posée chez un autre : définitive seulement dans la convention « Renforts libres »
        return conv == "RENFORTS"

    # ---- Passe de confirmation -------------------------------------------------------

    def _confirmer(self, obs: Any, legal: tuple[Action, ...]) -> Action:
        sp = self.spec
        me = obs.observer_seat
        tent = {int(s): tuple(a) for s, a in obs.tentative_wave2}
        mine = tent.get(me)
        if mine is None or mine not in legal:
            mine = self._mem_get(obs, "v2")
        if mine is None or mine not in legal:
            mine = legal[0]
            self.decisions_non_retrouvees += 1
        if self._mem_get(obs, "reve_v2") and mine in legal:
            return mine  # recette de Rêves : le pion posé sur le Rêve de ma case n'en bouge plus
        locked = {int(s) for s in obs.wave2_locked_seats}
        conv = sp.convention
        m = self._mem_get(obs, "cible_v2")
        if conv in ("RELAIS", "APPEL"):
            if m is not None:
                return mine  # Relais : pose fixée. Appel : la défense incomplète reste visible, sans bouger.
            suivis = (locked if conv == "RELAIS" else set(tent) - locked) - {me}
            return self._rejoindre(obs, legal, mine, tent, suivis)

        def pions_tentatifs(sec: int, rang: int, *, sans_moi: bool = True) -> int:
            n = 0
            for s, a in tent.items():
                if sans_moi and s == me:
                    continue
                if a[0] == "FORET" and int(a[1]) == sec and int(a[2]) == rang:
                    n += 1
            return n

        def manque(sec: int, rang: int) -> int:
            p = obs.rayons[sec].parcelles[rang - 1]
            return p.chiffre_grave - (defense_visible(obs, sec, rang) + pions_tentatifs(sec, rang))

        # 1) « Je rentre défendre chez moi » : marque d'un autre joueur dans mon secteur
        if conv in ("RENTRE", "RENTRE_ET_RENFORTS", "RENTRE_SI_BESOIN_ET_RENFORTS"):
            deja_chez_moi_sur_cible = m is not None and m.secteur == me
            if not deja_chez_moi_sur_cible:
                marques: list[tuple[int, int, int]] = []
                for s, a in tent.items():
                    if s == me or a[0] != "FORET" or int(a[1]) != me:
                        continue
                    rang = int(a[2])
                    mq = manque(me, rang)
                    if mq < 0:
                        continue  # déjà couverte avec un point de marge : inutile de rentrer
                    if (
                        conv == "RENTRE_SI_BESOIN_ET_RENFORTS"
                        and mq <= 0
                        and me in obs.rayons[me].parcelles[rang - 1].defenseurs
                    ):
                        continue  # mon 1er pion y est déjà et la défense égale le chiffre gravé : Tenir suffira
                    marques.append((-mq, -rang, rang))
                if marques:
                    marques.sort()
                    dest = ("FORET", me, marques[0][2], False)
                    if dest in legal:
                        return dest
                    self.decisions_non_retrouvees += 1

        libre = m is None
        # 2) Chantier : les pions libres se regroupent sur une même tuile À construire
        if (
            libre
            and sp.chantier in ("BATIR_ENRACINER", "BATIR_SEUL", "GARDIENS", "REVES", "GARDIENS_PUIS_REVES")
            and mine[0] == "TUILE"
        ):
            compte: dict[str, int] = {}
            for s, a in tent.items():
                if a[0] == "TUILE":
                    tid = str(a[1])
                    st = next((t.status for t in obs.tiles if t.tile_id == tid), None)
                    if st == STATUS_A_CONSTRUIRE:
                        compte[tid] = compte.get(tid, 0) + 1
            ma_tuile = str(mine[1])
            if compte.get(ma_tuile, 0) >= 2:
                return mine
            autres = [tid for tid in compte if tid != ma_tuile]
            if autres:
                cible_t = min(list(compte.keys()), key=_cle_chantier)
                a = ("TUILE", cible_t, False)
                if a in legal:
                    return a
                return mine
            # seul bâtisseur de la table ce tour-ci : je redeviens un renfort ordinaire
            g = self._poste_de_garde(obs)
            if conv not in ("RENFORTS", "RENTRE_ET_RENFORTS", "RENTRE_SI_BESOIN_ET_RENFORTS"):
                return self._foret_ou_repli(obs, legal, g)
            mine_foret = self._foret_ou_repli(obs, legal, g)
        else:
            mine_foret = mine

        # 3) « Renforts libres » : je complète la marque la plus proche d'être tenue
        if libre and conv in ("RENFORTS", "RENTRE_ET_RENFORTS", "RENTRE_SI_BESOIN_ET_RENFORTS"):
            cands: list[tuple[int, int, int, int, int, int]] = []
            for s, a in tent.items():
                if s == me or a[0] != "FORET":
                    continue
                sec, rang = int(a[1]), int(a[2])
                if conv == "RENFORTS":
                    est_marque = s in locked
                else:
                    est_marque = (s in locked) or (sec != s)
                if not est_marque:
                    continue
                mq = manque(sec, rang)
                if mq < 1:
                    continue
                cands.append((0 if sec == me else 1, mq, -rang, _ur(obs, sec), sec, rang))
            if cands:
                cands.sort()
                dest = ("FORET", cands[0][4], cands[0][5], False)
                if dest in legal:
                    return dest
                self.decisions_non_retrouvees += 1
        return mine_foret

    # ---- Dé des Oiseaux --------------------------------------------------------------

    def choose_oiseaux_die(self, obs: Any, piece: Any, dice: tuple[int, int]) -> int:
        if self.spec.pose == "HASARD":
            return int(self.rng.randbelow(obs.observer_peuple, 2))
        return self._de_index(obs)

    def choose_order(self, obs: Any, context: str, items: tuple[str, ...]) -> tuple[str, ...]:
        return tuple(items)

    # ---- Choix à l'Ouverture / Assaut / Clôture --------------------------------------

    def choose_option(self, obs: Any, context: str, tile_id: str, options: tuple[Action, ...]) -> Action:
        sp = self.spec
        opts = tuple(options)
        if len(opts) == 1:
            return opts[0]
        if sp.pose == "HASARD":
            return self._rand(obs, opts)
        if context.startswith("TENIR_COUTE_QUE_COUTE"):
            return self._tenir(obs, context, opts)
        if context == "CAND_EPARGNER_PION":
            return opts[0]  # épargner un pion n'est pas un pouvoir : la routine le prend, comme sans cette règle
        if sp.pouvoirs == "PIRE_MENACE":
            ch = self._pouvoir_pire_menace(obs, context, tile_id, opts)
            if ch is not None:
                return ch
        if sp.reves == "COMPLET" and tile_id in (_REVE_QUI_ATTIRE, _REVE_QUI_GLISSE):
            ch_r = self._pouvoir_reves(obs, tile_id, opts)
            if ch_r is not None:
                return ch_r
        if sp.carte != "AUCUNE" and tile_id == _GARDIEN_OUBLI_PAR_DEFENSEUR:
            oublis = [a for a in opts if a[0] == "OUBLIER"]
            if oublis:  # dès que possible, dans l'ordre des Peuples, Abatteuse avant Bulldozer
                return min(oublis, key=lambda a: (_ur(obs, int(a[1])), 0 if a[2] == MACHINE_ABATTEUSE else 1))
        if PASSER in opts:
            return PASSER
        return self._imperatif_simple(obs, opts)

    def _tenir(self, obs: Any, context: str, opts: tuple[Action, ...]) -> Action:
        sp = self.spec
        oui, non = ("TENIR",), ("LAISSER_PERCER",)
        if sp.tenir == "JAMAIS":
            return non if non in opts else opts[0]
        if sp.tenir == "COEUR_OU_ABATTEUSE":
            # TENIR_COUTE_QUE_COUTE:<mtype>:col<c>:p<rang>
            parts = context.split(":")
            mtype = parts[1] if len(parts) > 1 else ""
            rang = int(parts[3][1:]) if len(parts) > 3 else 0
            if rang == 5 or mtype == MACHINE_ABATTEUSE or obs.patron_ray == obs.observer_seat:
                return oui if oui in opts else opts[0]
            return non if non in opts else opts[0]
        return oui if oui in opts else opts[0]

    def _imperatif_simple(self, obs: Any, opts: tuple[Action, ...]) -> Action:
        """Choix imposé sans pouvoir passer : mon dernier rempart si proposé, sinon la première option."""
        me = obs.observer_seat
        dr = obs.rayons[me].dernier_rempart
        for a in opts:
            if a[0] in ("PARCELLE", "DEPLOYER_GROUPE") and int(a[1]) == me and int(a[2]) == dr:
                return a
            if a[0] == "PARCELLE_COULEUR" and int(a[2]) == me and int(a[3]) == dr:
                return a
        return opts[0]

    def _menaces_visibles(self, obs: Any) -> list[Menace]:
        out: list[Menace] = []
        for ray in obs.rayons:
            for mach in (ray.abatteuse, ray.bulldozer):
                if mach.track_col > 0:
                    m = menace_de(obs, ray.seat, mach.mtype, mach.track_col, a_l_ouverture=True)
                    if m is not None:
                        out.append(m)
        return out

    def _pouvoir_pire_menace(self, obs: Any, context: str, tile_id: str, opts: tuple[Action, ...]) -> Action | None:
        """N5 : utilise un pouvoir sur la menace visible non parée qui coûterait le plus d'arbres."""
        menaces = self._menaces_visibles(obs)
        non_parees = [
            m for m in menaces if defense_visible(obs, m.secteur, m.rang) < m.force and arbres_menaces(obs, m) > 0
        ]
        non_parees.sort(key=lambda m: (-arbres_menaces(obs, m), m.col, _ur(obs, m.secteur), m.mtype))
        verbes = {a[0] for a in opts}
        # a) retirer / neutraliser un jeton ou une machine
        for verbe in ("OUBLIER", "OUBLI_ANNEAU", "INVERSER", "ANACONDA", "POSER_ANNEAU", "RECULER"):
            if verbe in verbes:
                for m in non_parees:
                    a = (verbe, m.secteur, m.mtype)
                    if a in opts:
                        return a
        # b) déployer des Défenseurs là où cela transforme une Percée en Parade
        if verbes & {"PARCELLE", "DEPLOYER_GROUPE", "PARCELLE_COULEUR"}:
            nb = 1
            for t in obs.tiles:
                if t.tile_id == tile_id:
                    nb = max(1, len(t.occupants))
            groupe = context in ("CAND_03_DEPLOY", "CAND_14_DEPLOY", "CAND_21_GUERRIERE")
            apport = nb if groupe else 1
            for m in non_parees:
                if defense_visible(obs, m.secteur, m.rang) + apport >= m.force:
                    for a in opts:
                        if a[0] in ("PARCELLE", "DEPLOYER_GROUPE") and int(a[1]) == m.secteur and int(a[2]) == m.rang:
                            return a
                        if a[0] == "PARCELLE_COULEUR" and int(a[2]) == m.secteur and int(a[3]) == m.rang:
                            return a
        if "METTRE_EN_JEU" in verbes:
            cands = [a for a in opts if a[0] == "METTRE_EN_JEU"]
            cands.sort(key=lambda a: _cle_chantier(str(a[1])))
            return cands[0]
        return None

    # ---- Accalmie --------------------------------------------------------------------

    def choose_accalmie_action(self, obs: Any, legal_actions: tuple[Action, ...]) -> Action:
        sp = self.spec
        legal = tuple(legal_actions)
        if len(legal) == 1:
            return legal[0]
        if sp.pose == "HASARD":
            return self._rand(obs, legal)
        derniere = obs.etape == "4_DERNIERE_ACCALMIE"
        enr = [a for a in legal if a[0] == "ENRACINER"]
        if enr and (derniere or sp.chantier == "BATIR_ENRACINER"):
            enr.sort(key=lambda a: _cle_chantier(str(a[1])))
            return enr[0]
        me = obs.observer_seat
        if sp.piege in ("COEUR", "COEUR_OU_DEVANT") and obs.observer_peuple == "REPTILES":
            a_coeur = self._piege_sur_un_coeur(obs, legal)
            if a_coeur is None and sp.piege == "COEUR_OU_DEVANT":
                a_coeur = self._piege_devant_une_machine(obs, legal)
            if a_coeur is not None:
                return a_coeur
        if sp.piege in ("REFLEXE", "SOUS_MACHINE") and obs.observer_peuple == "REPTILES":
            ray = obs.rayons[me]
            mach = machine_la_plus_avancee(ray)
            if mach is not None and ray.dernier_rempart is not None:
                cibles: list[int] = []
                for mm in sorted(
                    (x for x in (ray.abatteuse, ray.bulldozer) if not x.retiree), key=lambda x: -x.pos
                ):
                    rang = dest_avance(ray, mm.pos, 1) if sp.piege == "REFLEXE" else mm.pos
                    if rang >= 1 and rang not in cibles:
                        cibles.append(rang)
                for rang in cibles:
                    for a in legal:
                        if a[0] == "TENDRE_PIEGE" and a[3] == "RESERVE" and int(a[4]) == me and int(a[5]) == rang:
                            return a
        if sp.infiltrer == "REFLEXE":
            for a in legal:
                if a[0] == "INFILTRER":
                    return a
        return PASSER if PASSER in legal else legal[0]

    def _rejoindre(
        self, obs: Any, legal: tuple[Action, ...], mine: Action, tent: dict[int, Action], sieges: set[int]
    ) -> Action:
        """Rejoint, parmi les secondes poses en forêt de `sieges`, la plus proche du Cœur ; sinon reste."""
        best: tuple[tuple[int, int, int], Action] | None = None
        for s in sieges:
            a = tent.get(s)
            if a is None or a[0] != "FORET":
                continue
            dest: Action = ("FORET", int(a[1]), int(a[2]), False)
            if dest not in legal:
                continue
            key = (-int(a[2]), _ur(obs, int(a[1])), _ur(obs, s))  # égalités dans l'ordre des Peuples
            if best is None or key < best[0]:
                best = (key, dest)
        return mine if best is None else best[1]

    def _piege_devant_une_machine(self, obs: Any, legal: tuple[Action, ...]) -> Action | None:
        """À défaut de Cœur permis : la parcelle permise la plus proche du Cœur qu'une machine n'a pas dépassée."""
        best: tuple[tuple[int, int, int], Action] | None = None
        for a in legal:
            if a[0] != "TENDRE_PIEGE":
                continue
            sec, rang = int(a[4]), int(a[5])
            mach = machine_la_plus_avancee(obs.rayons[sec])
            if mach is None or mach.pos > rang:
                continue
            key = (-rang, _ur(obs, sec), 0 if a[3] == "RESERVE" else 1)
            if best is None or key < best[0]:
                best = (key, a)
        return None if best is None else best[1]

    def _piege_sur_un_coeur(self, obs: Any, legal: tuple[Action, ...]) -> Action | None:
        """Piège de réserve sur un Cœur libre, dans le secteur dont la machine est la plus avancée."""
        best: tuple[tuple[int, int, int, int], Action] | None = None
        for a in legal:
            if a[0] != "TENDRE_PIEGE" or a[3] != "RESERVE" or int(a[5]) != 5:
                continue
            sec = int(a[4])
            mach = machine_la_plus_avancee(obs.rayons[sec])
            key = (-(mach.pos if mach is not None else 0), _ur(obs, sec), _ur(obs, int(a[1])), int(a[2]))
            if best is None or key < best[0]:
                best = (key, a)
        return None if best is None else best[1]


def _cle_chantier(tile_id: str) -> tuple[int, int]:
    fam = CATALOG_30_TILES[tile_id].famille
    rang = {FAMILLE_NID: 0, FAMILLE_GARDIEN: 1, FAMILLE_REVE: 2}[fam]
    return (rang, int(tile_id[1:]))


# --------------------------------------------------------------------------------------
# Registre des routines (étude 2 : pré-enregistrées, puis ajoutées après les premiers résultats)
# --------------------------------------------------------------------------------------

_R10 = RoutineSpec(
    code="R10",
    nom="Tout sur ma cible",
    niveau=1,
    pose="CIBLE",
    description=(
        "Je lis mon secret, je compte où ma machine va s'arrêter. 1er pion sur cette parcelle si elle est chez moi, "
        "sinon sur mon dernier rempart ; 2e pion sur cette parcelle où qu'elle soit, face Choix définitif."
    ),
)
_R11 = _R10.avec(code="R11", nom="Cible + réflexes de fiche", duel="CIBLE", piege="REFLEXE")
_R20 = _R11.avec(code="R20", nom="Cible comptée", niveau=2, pose="CIBLE_COMPTEE", de_oiseaux="PARABLE")
_R30 = _R11.avec(code="R30", nom="Chacun rentre défendre chez soi", niveau=3, convention="RENTRE")
_R31 = _R11.avec(code="R31", nom="Renforts libres", niveau=3, convention="RENFORTS")
_R32 = _R11.avec(code="R32", nom="Rentre + renforts", niveau=3, convention="RENTRE_ET_RENFORTS")
_R40 = _R32.avec(code="R40", nom="Bâtisseurs (bâtir, enraciner)", niveau=4, chantier="BATIR_ENRACINER")

ROUTINES: dict[str, RoutineSpec] = {
    s.code: s
    for s in (
        RoutineSpec(code="R00", nom="Au hasard", niveau=0, pose="HASARD"),
        RoutineSpec(code="R01", nom="Sentinelles du Cœur", niveau=0, pose="SENTINELLES"),
        RoutineSpec(code="R02", nom="Face à mes machines", niveau=0, pose="FACE_MACHINE"),
        _R10,
        _R11,
        _R20,
        _R20.avec(code="R21", nom="Cible comptée + s'infiltrer", infiltrer="REFLEXE"),
        _R30,
        _R31,
        _R32,
        _R40,
        _R40.avec(code="R41", nom="Bâtisseurs + pouvoirs", niveau=5, pouvoirs="PIRE_MENACE"),
        # --- Ajoutées après les premiers résultats (hors pré-enregistrement), toujours conçues depuis les règles ---
        _R11.avec(code="R12", nom="Devant ma machine + ma cible", garde="DEVANT_MACHINE"),
        _R30.avec(code="R35", nom="Chacun rentre (convention nue)", duel="JAMAIS", piege="JAMAIS"),
        _R32.avec(code="R33", nom="Rentre + renforts, 1er pion devant ma machine", garde="DEVANT_MACHINE"),
        _R32.avec(
            code="R34",
            nom="Rentre si besoin + renforts, 1er pion devant ma machine",
            garde="DEVANT_MACHINE",
            convention="RENTRE_SI_BESOIN_ET_RENFORTS",
        ),
    )
}


# --- Étude 1 : recettes du secret, recodées d'après la description de leurs gestes ---
_E1_NU = RoutineSpec(
    code="E1_SECRET_NU",
    nom="Secret nu",
    niveau=1,
    pose="CIBLE",
    garde="RANG_4",
    de_oiseaux="PREMIER",
    cible_neutralisee="GARDEE",
    description=(
        "À chaque vague, je vise l'arrivée de ma machine secrète si la pose est légale, sinon je pose en 4 chez moi. "
        "Premier dé des Oiseaux, toujours Tenir, aucun équipement."
    ),
)
_E1_EQUIPE = _E1_NU.avec(
    code="E1_SECRET_EQUIPE",
    nom="Secret équipé",
    duel="PREMIERE_POSE",
    piege="COEUR",
    description=(
        "Secret nu, avec l'équipement : le Duel dès la première pose en forêt possible ; à l'Accalmie, les Reptiles "
        "posent un Piège de réserve sur un Cœur libre, dans le secteur dont la machine est la plus avancée."
    ),
)
ROUTINES.update(
    {
        s.code: s
        for s in (
            _E1_NU,
            _E1_EQUIPE,
            _E1_EQUIPE.avec(
                code="E1_PAS_DEVANT",
                nom="Pas devant",
                garde="DEVANT_ABATTEUSE",
                description=(
                    "Secret équipé, mais le pion sans cible se replie une parcelle boisée devant mon Abatteuse, "
                    "ou sur sa parcelle si elle ne peut plus avancer."
                ),
            ),
            _E1_EQUIPE.avec(
                code="E1_RELAIS",
                nom="Relais",
                niveau=2,
                convention="RELAIS",
                description=(
                    "Secret équipé. Avec une machine, je fixe mon second pion sur son arrivée. Sans machine, je le "
                    "pose en réflexion en 4 chez moi, puis je rejoins le pion fixé le plus proche du Cœur."
                ),
            ),
            _E1_EQUIPE.avec(
                code="E1_APPEL",
                nom="Appel",
                niveau=3,
                convention="APPEL",
                de_oiseaux="MOINS_AVANCE",
                cible_neutralisee="IGNOREE",
                description=(
                    "Secret équipé, dé de moindre avance, cibles déjà neutralisées ignorées. Si mon second pion comble "
                    "le manque, Tenir compris, je le fixe. Sinon je le laisse en réflexion sur la cible, sans bouger. "
                    "Sans rien à couvrir, je pose en réflexion en 4, puis je rejoins le pion en réflexion le plus "
                    "proche du Cœur."
                ),
            ),
            _E1_EQUIPE.avec(
                code="E1_HARPIE",
                nom="Harpie en binôme",
                niveau=2,
                carte="GARDIEN_OUBLI_BINOME",
                description=(
                    "Secret équipé, sauf que tous bâtissent le Gardien à Oublis au premier tour en seconde vague s'il "
                    "est offert. Ensuite, les deux premiers Peuples qui ont un pion le servent en première vague, et "
                    "il Oublie dès que possible, dans l'ordre des Peuples, Abatteuse avant Bulldozer."
                ),
            ),
        )
    }
)

# --- Recettes de contrôle de la protection du Gardien (second remaniement du 31 décembre 2026) ---
_C_PROT: dict[str, str] = {"tenir": "JAMAIS", "chantier": "GARDIENS"}

# Sonde nommée : la routine principale privée du geste que les deux études désignent comme point d'appui.
ROUTINES["R33_SANS_TENIR"] = ROUTINES["R33"].avec(code="R33_SANS_TENIR", nom="R33 sans jamais Tenir", tenir="JAMAIS")

# --- Recettes de contrôle du remaniement du 31 décembre 2026 (une par règle nouvelle exposée à un exploit) ---
ROUTINES["C_HARPIE_SOLO"] = ROUTINES["E1_HARPIE"].avec(
    code="C_HARPIE_SOLO",
    nom="Harpie servie par un seul joueur",
    carte="GARDIEN_OUBLI_SOLO",
    tenir="JAMAIS",
    description="Recette de la Harpie ajustée à « une seule proie par tour » : un seul Défenseur la sert.",
)
ROUTINES["C_SACRIFICE_LISIERE"] = ROUTINES["R33"].avec(
    code="C_SACRIFICE_LISIERE",
    nom="Lisières sacrifiées",
    tenir="JAMAIS",
    sacrifice="LISIERE",
    description=(
        "R33 sans Tenir, qui laisse passer les Bulldozers sur les parcelles 1 à 3 pour remplir la Carte Présage "
        "de palets, et garde ses pions pour les autres Parades."
    ),
)
ROUTINES["C_PROTEGE_CYCLE"] = ROUTINES["R33"].avec(
    code="C_PROTEGE_CYCLE",
    nom="Protection à la chaîne",
    protection="CYCLE",
    description=(
        "R33 sans Tenir : les seconds pions bâtissent d'abord des Gardiens, jusqu'à « joueurs moins un », puis se "
        "mettent sous protection dès qu'un emplacement est libre ; le protégé sort sur la cible du secret quand il y "
        "tient la Parade en comptant double, sinon il attend."
    ),
    **_C_PROT,
)
ROUTINES["C_PROTEGE_LIBRE"] = ROUTINES["R33"].avec(
    code="C_PROTEGE_LIBRE",
    nom="Protection des pions libres",
    protection="LIBRE",
    description=(
        "Même recette, mais seul un second pion sans cible se met sous protection : la mécanique de base jouée "
        "sans rien sacrifier."
    ),
    **_C_PROT,
)
ROUTINES["C_BATISSEUR_GARDIENS"] = ROUTINES["R33"].avec(
    code="C_BATISSEUR_GARDIENS",
    nom="Bâtisseurs de Gardiens, sans protection",
    description="Témoin des deux précédentes : mêmes Gardiens bâtis, aucun Défenseur mis sous protection.",
    **_C_PROT,
)
ROUTINES["C_APPEL_PIEGE"] = ROUTINES["R32"].avec(
    code="C_APPEL_PIEGE",
    nom="Appel du Piège",
    tenir="JAMAIS",
    piege="COEUR_OU_DEVANT",
    description=(
        "R32 sans Tenir : le pion sans cible se tient au plus près du Cœur de son secteur, ce qui appelle le Piège ; "
        "les Reptiles le tendent sur un Cœur demandé, à défaut devant une machine."
    ),
)

# --- Recettes de contrôle du mini-plateau des fins anticipées (1er janvier 2027) ---
ROUTINES["C_CHAINE_SOBRE"] = ROUTINES["C_PROTEGE_CYCLE"].avec(
    code="C_CHAINE_SOBRE",
    nom="Consignes à la chaîne, deux Gardiens",
    gardiens_max=2,
    description=(
        "Protection à la chaîne, mais la table cesse de bâtir à deux Gardiens : la course aux jetons sans la course "
        "aux Gardiens."
    ),
)
ROUTINES["C_REVES_SECRET"] = ROUTINES["C_APPEL_PIEGE"].avec(
    code="C_REVES_SECRET",
    nom="Rêves sur secret",
    chantier="REVES",
    reves="SECRET",
    description=(
        "Appel du Piège, mais les seconds pions bâtissent d'abord les Rêves ; quand le dé de ma machine secrète "
        "tombe sur la case d'un Rêve en jeu qui peut Oublier, mes deux pions y vont : l'Oubli est garanti, sans aide."
    ),
)
ROUTINES["C_REVES_COMPLET"] = ROUTINES["C_REVES_SECRET"].avec(
    code="C_REVES_COMPLET",
    nom="Rêves sur secret, chercheurs et Gardien à Oublis",
    reves="COMPLET",
    carte="GARDIEN_OUBLI_SOLO",
    description=(
        "Rêves sur secret, plus : les deux Rêves chercheurs servis par les Peuples de leur lien (l'un attire la "
        "machine la plus avancée sur sa case, l'autre rejoint la case la plus chargée), et le Gardien à Oublis bâti "
        "au premier tour puis servi par un pion."
    ),
)
ROUTINES["C_MIXTE"] = ROUTINES["C_CHAINE_SOBRE"].avec(
    code="C_MIXTE",
    nom="Deux Gardiens, puis les Rêves",
    chantier="GARDIENS_PUIS_REVES",
    reves="COMPLET",
    description=(
        "Consignes à la chaîne sur deux Gardiens, puis la recette de Rêves complète : la table vise les deux fins "
        "anticipées à la fois."
    ),
)

ROUTINE_KINDS: tuple[str, ...] = tuple(ROUTINES)
# Les recettes que les deux études placent dans leur cadran d'alerte : simples, et au niveau d'une table attentive.
ROUTINES_ALERTE: tuple[str, ...] = (
    "R12",
    "R35",
    "R30",
    "R31",
    "R32",
    "R33",
    "E1_SECRET_EQUIPE",
    "E1_PAS_DEVANT",
    "E1_RELAIS",
    "E1_APPEL",
    "E1_HARPIE",
)


def get_spec(code: str) -> RoutineSpec:
    """Résout `R10`, ou `R10+tenir=JAMAIS+garde=DEVANT_MACHINE` (variantes d'ablation)."""
    base, *mods = code.split("+")
    spec = ROUTINES[base]
    if mods:
        kw: dict[str, Any] = {}
        for mod in mods:
            k, v = mod.split("=", 1)
            kw[k] = v
        spec = spec.avec(code=code, **kw)
    return spec


def make_routine(code: str, *, bot_seed: int = 0) -> RoutineAgent:
    return RoutineAgent(get_spec(code), bot_seed=bot_seed)
