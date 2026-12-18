"""Fonctions pures partagees des regles du Coeur V9 (trajectoires, continus, repousse, eclosion)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from engine.assises import (
    FAMILLE_CROISSANCE,
    FAMILLE_GARDIEN,
    FAMILLE_REVE,
    SYNERGY_META,
)
from engine.state import (
    MACHINE_ABATTEUSE,
    MACHINE_BULLDOZER,
    STATUS_ACTIVE,
    STATUS_REPOUSSE,
    TAC_AU_LOIN,
    TAC_DEVANT,
    TAC_SUR_PLACE,
    TRACK_LEN,
    CoreConfig,
)

# Versos gradues SONDE_F2 (Oniriques: 0,0,0,+1,+1 ; Animaux: 0,+1,+1,+1,+2 ; Essaim: +1,+1,+2,+2,+2)
F2_VERSO_BY_TILE: dict[str, int] = {
    "R1": 0,
    "R3": 0,
    "R4": 0,
    "R5": 1,
    "R6": 1,
    "R7": 0,
    "R9": 0,
    "R8": 0,
    "R10": 1,
    "R2": 1,
    "G1": 0,
    "G8": 1,
    "G3": 1,
    "G13": 1,
    "G7": 2,
    "G2": 0,
    "G14": 1,
    "G5": 1,
    "G9": 1,
    "G10": 2,
    "G4": 0,
    "G15": 1,
    "G6": 1,
    "G11": 1,
    "G12": 2,
    "M2": 1,
    "M3": 1,
    "M1": 2,
    "M5": 2,
    "M4": 2,
}


def tile_verso_trees_95a(cfg: CoreConfig, tile_id: str) -> int:
    if cfg.sonde_f2_versos_gradues:
        return F2_VERSO_BY_TILE[tile_id]
    fam = SYNERGY_META[tile_id][0]
    if fam == FAMILLE_REVE:
        return 0
    if fam == FAMILLE_GARDIEN:
        return 1
    assert fam == FAMILLE_CROISSANCE
    return 2

# Les 7 Nids conservant une utilite continue en foret meme quand essaim_reserve == 0
PASSIVE_NID_EFFECTS: frozenset[str] = frozenset(
    {
        "M1_A_LE_VERROU_D_ARGILE",
        "M1_B_LA_TOUR_DE_GUET",
        "M1_C_REMPART_D_ARGILE_ROUGE",
        "M2_A_LA_FOSSE_GROUILLANTE",
        "M3_A_LE_NID_TOMBE",
        "M3_C_SENTINELLES_DES_CIMES",
        "M5_C_SPORES_D_ENVOUTEMENT",
    }
)


class LecteurPlateau(Protocol):
    @property
    def cfg(self) -> CoreConfig: ...
    def get_slot_status(self, slot_idx: int) -> int: ...
    def reve_at(self, col_1_6: int) -> int: ...
    def reve_col(self, r_num: int) -> int | None: ...
    def effective_reve_effect(self, r_num: int) -> str: ...
    def active_col_tactic(self, col_1_6: int) -> str: ...
    def get_nid(self, r: int, p: int) -> int: ...
    def defenders_count_on_cell(self, r: int, p: int) -> int: ...
    def mach_tuple(self, r: int, mt: int) -> tuple[int, bool, int, int, bool]: ...
    def est_boisee(self, r: int, p: int) -> bool: ...
    def next_boisee_vers_coeur(self, r: int, from_p: int) -> int | None: ...
    def next_boisee_vers_bordure(self, r: int, from_p: int) -> int | None: ...
    def next_machine_vers_coeur(self, r: int, from_p: int) -> int | None: ...
    def next_machine_vers_bordure(self, r: int, from_p: int) -> int | None: ...
    def track_bug_teju_at(self, col_1_6: int) -> int: ...


@dataclass(frozen=True, slots=True)
class EffetsContinus:
    m1_effect: str
    m1_pos: tuple[int, int] | None
    m1_rays: tuple[int, ...]
    m2a_rays: frozenset[int]
    m3a_pos: tuple[int, int] | None
    m3c_active: bool
    m5c_active: bool
    r7a_cols: frozenset[int]
    r4b_rays: frozenset[int]
    r2b_active: bool
    r2c_active: bool
    r1c_active: bool
    r10c_active: bool
    r8a_mirrors_by_ray: dict[int, int]
    r2a_seve_active: bool = False
    r8a_racines_rays: frozenset[int] = frozenset()


def _find_nid_pos(lecteur: LecteurPlateau, m_num: int) -> tuple[int, int] | None:
    cfg = lecteur.cfg
    for r in range(cfg.n_players):
        for p in range(1, cfg.p_max + 1):
            if lecteur.get_nid(r, p) == m_num:
                return (r, p)
    return None


def lire_effets_continus(lecteur: LecteurPlateau) -> EffetsContinus:
    cfg = lecteur.cfg
    m1_eff = ""
    m1_pos: tuple[int, int] | None = None
    m1_rays: tuple[int, ...] = ()
    sl_m1 = cfg.slot_of_tile("M1")
    if sl_m1 is not None and lecteur.get_slot_status(sl_m1) == STATUS_ACTIVE:
        m1_eff = cfg.tile_spec("M1").effect_kind
        m1_pos = _find_nid_pos(lecteur, 1)
        m1_rays = cfg.frontier_rays(sl_m1)

    m2a_rays: set[int] = set()
    sl_m2 = cfg.slot_of_tile("M2")
    if (
        sl_m2 is not None
        and lecteur.get_slot_status(sl_m2) == STATUS_ACTIVE
        and cfg.tile_spec("M2").effect_kind == "M2_A_LA_FOSSE_GROUILLANTE"
    ):
        m2a_rays.update(cfg.frontier_rays(sl_m2))

    m3a_pos: tuple[int, int] | None = None
    m3c_active = False
    sl_m3 = cfg.slot_of_tile("M3")
    if sl_m3 is not None and lecteur.get_slot_status(sl_m3) == STATUS_ACTIVE:
        ek3 = cfg.tile_spec("M3").effect_kind
        if ek3 == "M3_A_LE_NID_TOMBE":
            m3a_pos = _find_nid_pos(lecteur, 3)
        elif ek3 == "M3_C_SENTINELLES_DES_CIMES":
            m3c_active = True

    sl_m5 = cfg.slot_of_tile("M5")
    m5c_active = (
        sl_m5 is not None
        and lecteur.get_slot_status(sl_m5) == STATUS_ACTIVE
        and cfg.tile_spec("M5").effect_kind == "M5_C_SPORES_D_ENVOUTEMENT"
    )

    r7a_cols: set[int] = set()
    r4b_rays: set[int] = set()
    r2b_active = False
    r2c_active = False
    r1c_active = False
    r10c_active = False
    r8a_mirrors: dict[int, int] = {}
    r2a_seve_active = False
    r8a_racines_rays: set[int] = set()

    for col in range(1, TRACK_LEN + 1):
        rn = lecteur.reve_at(col)
        if rn <= 0:
            continue
        eff = lecteur.effective_reve_effect(rn)
        if eff == "R7_A_LA_FORET_A_L_ENVERS":
            r7a_cols.add(col)
        elif eff == "R4_B_LA_CHAINE_HUMAINE":
            sl_r = cfg.slot_of_tile(f"R{rn}")
            if sl_r is not None:
                r4b_rays.update(cfg.frontier_rays(sl_r))
        elif eff == "R2_B_CARCASSES_ENVOUTEES":
            r2b_active = True
        elif eff == "R2_A_SEVE":
            r2a_seve_active = True
        elif eff == "R2_C_DOUBLE_ECHO_DU_TAMBOUR":
            r2c_active = True
        elif eff == "R10_C_CLAIRVOYANCE_BIOLUMINESCENTE":
            r10c_active = True
        elif eff == "R8_A_LE_REFLET_DES_PIEGES":
            sl_r = cfg.slot_of_tile(f"R{rn}")
            if sl_r is not None:
                r0, r1 = cfg.frontier_rays(sl_r)
                r8a_mirrors[r0] = r1
                r8a_mirrors[r1] = r0
        elif eff == "R8_A_RACINES":
            sl_r = cfg.slot_of_tile(f"R{rn}")
            if sl_r is not None:
                r8a_racines_rays.update(cfg.frontier_rays(sl_r))

    return EffetsContinus(
        m1_effect=m1_eff,
        m1_pos=m1_pos,
        m1_rays=m1_rays,
        m2a_rays=frozenset(m2a_rays),
        m3a_pos=m3a_pos,
        m3c_active=m3c_active,
        m5c_active=m5c_active,
        r7a_cols=frozenset(r7a_cols),
        r4b_rays=frozenset(r4b_rays),
        r2b_active=r2b_active,
        r2c_active=r2c_active,
        r1c_active=r1c_active,
        r10c_active=r10c_active,
        r8a_mirrors_by_ray=r8a_mirrors,
        r2a_seve_active=r2a_seve_active,
        r8a_racines_rays=frozenset(r8a_racines_rays),
    )


def est_verrouillee_m1a(r: int, p: int, continus: EffetsContinus) -> bool:
    return continus.m1_effect == "M1_A_LE_VERROU_D_ARGILE" and continus.m1_pos == (r, p)


def destination_avance(
    lecteur: LecteurPlateau,
    r: int,
    mt: int,
    steps: int,
    continus: EffetsContinus | None = None,
) -> tuple[int, str]:
    """Calcule la parcelle d'arrivee en Avancer et le barrage eventuel ('', 'M1A', 'R4B', 'R2B')."""
    cur, retired, _, _, _ = lecteur.mach_tuple(r, mt)
    if retired or cur <= 0:
        return cur, ""
    c_eff = continus if continus is not None else lire_effets_continus(lecteur)
    m1a_pos = (
        c_eff.m1_pos if c_eff.m1_effect == "M1_A_LE_VERROU_D_ARGILE" else None
    )
    if m1a_pos == (r, cur):
        return cur, "M1A"
    if steps <= 0:
        return cur, ""
    if r in c_eff.r4b_rays and lecteur.defenders_count_on_cell(r, cur) > 0:
        return cur, "R4B"
    other_mt = MACHINE_BULLDOZER if mt == MACHINE_ABATTEUSE else MACHINE_ABATTEUSE
    o_pos, o_ret, o_alt, _, _ = lecteur.mach_tuple(r, other_mt)
    r2b_block = c_eff.r2b_active and not o_ret and o_alt > 0
    if r2b_block and o_pos == cur:
        return cur, "R2B"

    blocker = ""
    for _ in range(steps):
        nxt = lecteur.next_machine_vers_coeur(r, cur)
        if nxt is None:
            break
        if r in c_eff.r4b_rays and lecteur.defenders_count_on_cell(r, nxt) > 0:
            blocker = "R4B"
            break
        if r2b_block and o_pos == nxt:
            blocker = "R2B"
            break
        cur = nxt
        if m1a_pos == (r, cur):
            blocker = "M1A"
            break
    return cur, blocker


def destination_recul(
    lecteur: LecteurPlateau,
    r: int,
    mt: int,
    steps: int = 1,
    continus: EffetsContinus | None = None,
) -> tuple[int, bool]:
    """Calcule la parcelle d'arrivee en Recul sous M1:A et indique si M1:A a bloque/arrete."""
    cur, retired, _, _, _ = lecteur.mach_tuple(r, mt)
    if retired or cur <= 0:
        return cur, False
    c_eff = continus if continus is not None else lire_effets_continus(lecteur)
    m1a_pos = (
        c_eff.m1_pos if c_eff.m1_effect == "M1_A_LE_VERROU_D_ARGILE" else None
    )
    if m1a_pos == (r, cur):
        return cur, True
    if steps <= 0:
        return cur, False
    hit_m1a = False
    for _ in range(steps):
        nxt = lecteur.next_machine_vers_bordure(r, cur)
        if nxt is None:
            break
        cur = nxt
        if m1a_pos == (r, cur):
            hit_m1a = True
            break
    return cur, hit_m1a


def peut_machine_reculer(
    lecteur: LecteurPlateau,
    r: int,
    mt: int,
    continus: EffetsContinus | None = None,
) -> bool:
    cur, retired, _, _, _ = lecteur.mach_tuple(r, mt)
    if retired or cur <= 0:
        return False
    c_eff = continus if continus is not None else lire_effets_continus(lecteur)
    if c_eff.m1_effect == "M1_A_LE_VERROU_D_ARGILE" and c_eff.m1_pos == (r, cur):
        return False
    return lecteur.next_machine_vers_bordure(r, cur) is not None


def max_pas_recul(
    lecteur: LecteurPlateau,
    r: int,
    mt: int,
    continus: EffetsContinus | None = None,
) -> int:
    cur, retired, _, _, _ = lecteur.mach_tuple(r, mt)
    if retired or cur <= 0:
        return 0
    c_eff = continus if continus is not None else lire_effets_continus(lecteur)
    m1a_pos = (
        c_eff.m1_pos if c_eff.m1_effect == "M1_A_LE_VERROU_D_ARGILE" else None
    )
    if m1a_pos == (r, cur):
        return 0
    steps = 0
    while (nxt := lecteur.next_machine_vers_bordure(r, cur)) is not None:
        steps += 1
        cur = nxt
        if m1a_pos == (r, cur):
            break
    return steps


def trajectoire_machine(
    lecteur: LecteurPlateau,
    r: int,
    mt: int,
    col_1_6: int,
    tac: str | None = None,
    continus: EffetsContinus | None = None,
) -> tuple[int, int, bool]:
    """Retourne (parcelle_arrivee, seuil_avec_teju, est_inverse_par_r7a)."""
    cur, retired, _, _, _ = lecteur.mach_tuple(r, mt)
    if retired or cur <= 0:
        return 0, 1, False
    tac_eff = tac if tac is not None else lecteur.active_col_tactic(col_1_6)
    c_eff = continus if continus is not None else lire_effets_continus(lecteur)
    is_r7a = col_1_6 in c_eff.r7a_cols
    steps = 2 if tac_eff == TAC_AU_LOIN else (1 if tac_eff == TAC_DEVANT else 0)
    if is_r7a:
        dest, _ = destination_recul(lecteur, r, mt, steps, continus=c_eff)
    else:
        dest, _ = destination_avance(lecteur, r, mt, steps, continus=c_eff)
    base_s = lecteur.cfg.dotation[dest - 1]
    raw_seuil = (
        base_s + 1
        if tac_eff == TAC_SUR_PLACE
        else (max(1, base_s - 1) if tac_eff == TAC_AU_LOIN else base_s)
    )
    teju_d = -1 if lecteur.track_bug_teju_at(col_1_6) > 0 else 0
    return dest, max(1, raw_seuil + teju_d), is_r7a


def quotas_repousse(lecteur: LecteurPlateau) -> list[int]:
    cfg = lecteur.cfg
    quotas = [0] * cfg.n_players
    if cfg.is_95a:
        for sl in range(2 * cfg.n_players):
            if lecteur.get_slot_status(sl) == STATUS_REPOUSSE:
                r_o, _r_v = cfg.frontier_rays(sl)
                quotas[r_o] += tile_verso_trees_95a(cfg, cfg.frontier_slots[sl])
        return quotas
    for sl in range(2 * cfg.n_players):
        if lecteur.get_slot_status(sl) == STATUS_REPOUSSE:
            motif = cfg.tile_spec(cfg.frontier_slots[sl]).repousse_motif
            r_o, r_v = cfg.frontier_rays(sl)
            quotas[r_o] += 2 if motif == "[2]" else 1
            if motif == "[1+1]":
                quotas[r_v] += 1
    return quotas


def cases_eclosion(lecteur: LecteurPlateau, r: int, p: int) -> tuple[tuple[int, int], ...]:
    if lecteur.cfg.is_95a:
        return ((r, p),)
    cells: list[tuple[int, int]] = [(r, p)]
    pb = lecteur.next_boisee_vers_bordure(r, p)
    if pb is not None:
        cells.append((r, pb))
    ph = lecteur.next_boisee_vers_coeur(r, p)
    if ph is not None:
        cells.append((r, ph))
    return tuple(cells)


def bandeau_of_gardien_slot_meta(tile_id: str) -> bool:
    return SYNERGY_META[tile_id][0] == FAMILLE_GARDIEN
