# Sonde locale — le jeton spécial face à une recette d'Éveil (31 décembre 2026)

Relevé d'ordres de grandeur, pas une campagne. 197 parties par ligne, départs naturels, graines d'exploration (`20261229`), code au commit `2408457`.

## 1. Méthode

Le jeton spécial n'est pas dans le moteur. La sonde l'imite par-dessus la variante du marqueur gardé (en forêt, un pion et son marqueur valent deux, comme le jeton) et ajoute :
- `bloc` : un Gardien ne protège plus tant que son jeton n'a pas réussi de Parade ;
- `cap` : deux jetons par joueur pour toute la partie ;
- `enr` : la recette bâtit d'abord la Carte jumelle du *Présage* et l'Enracine, pour prendre le cran offert.

Écarts avec la règle : le Défenseur en consigne rentre en main au lieu de rester sur le Gardien, et le jeton peut servir hors de la forêt. Les bots n'ont rien appris du blocage. Le Sommeil est neutralisé.

## 2. Fins par l'Éveil, %

| Profil | Seuil 3J/4J/5J/6J | Freins | Toutes tailles | Avant le Tour 5 | 3J | 4J | 5J | 6J | Arbres sauvés |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `C_PROTEGE_CYCLE` | 3/3/3/3 | aucun | 76 | 15 | 80 | 78 | 64 | 87 | 50,5 |
| `C_PROTEGE_CYCLE` | 3/3/3/3 | bloc | 66 | 9 | 55 | 67 | 62 | 73 | 48,6 |
| `C_PROTEGE_CYCLE` | 3/3/3/3 | bloc, cap | 65 | 9 | 40 | 67 | 62 | 75 | 48,6 |
| `C_PROTEGE_CYCLE`, Jumelle Enracinée | 3/3/3/3 | aucun | 89 | 56 | 80 | 84 | 89 | 97 | 57,3 |
| `C_PROTEGE_CYCLE`, Jumelle Enracinée | 3/3/3/3 | bloc, cap | 88 | 44 | 80 | 82 | 92 | 92 | 56,6 |
| `C_PROTEGE_CYCLE`, Jumelle Enracinée | 4/4/4/4 | bloc, cap | 73 | 11 | 20 | 71 | 75 | 88 | 51,6 |
| `C_PROTEGE_CYCLE`, Jumelle Enracinée | 5/5/5/5 | bloc, cap | 54 | 1 | 5 | 27 | 65 | 77 | 48,2 |
| `C_PROTEGE_CYCLE`, Jumelle Enracinée | 3/4/5/6 | bloc, cap | 65 | 5 | 80 | 71 | 65 | 57 | 49,7 |
| `C_PROTEGE_CYCLE` | 4/5/6/7 | bloc, cap | 6 | 0 | 5 | 0 | 4 | 13 | 42,2 |
| `C_PROTEGE_CYCLE`, Jumelle Enracinée | 4/5/6/7 | bloc, cap | 31 | 0 | 20 | 27 | 32 | 38 | 46,0 |
| `B3_ATTENTIF` | 3/3/3/3 | aucun | 23 | 2 | 30 | 18 | 25 | 23 | 57,5 |
| `B3_ATTENTIF` | 3/3/3/3 | bloc, cap | 6 | 0 | 15 | 7 | 7 | 2 | 55,8 |
| `B3_ATTENTIF` | 4/5/6/7 | bloc, cap | 0 | 0 | 0 | 0 | 0 | 0 | 55,3 |

## 3. Code de la sonde

`python -I dispositif_jeton.py <dépôt> <profil> 400 <seuil ou a/b/c/d> [bloc,cap,enr]`, avec l'environnement du dépôt.

```python
"""Sonde locale : solidité du dispositif « jeton spécial, Défenseur en consigne » face à une recette d'Éveil.
Émulation par-dessus la variante du marqueur gardé (en forêt, pion + marqueur = jeton qui vaut deux) :
  bloc : un Gardien ne protège plus tant que son jeton n'a pas réussi de Parade ;
  cap  : deux jetons par joueur pour toute la partie (le jeton reste sur la carte Présage) ;
  enr  : la recette bâtit d'abord la Carte jumelle du Présage et l'Enracine.
Usage : python3 -I dispositif_jeton.py <dépôt> <profil> <nb tables> <seuil> [bloc,cap,enr]"""
import collections, sys, time
repo, kind, N, K = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; KS = tuple(int(x) for x in K.split('/')) if '/' in K else (int(K),) * 4; MODE = set((sys.argv[5] if len(sys.argv) > 5 else "").split(",")) - {""}
sys.path.append(repo)
import engine.candidat as ec
import bots.routines_externes as br
from bots import ObjectiveMode
from campaigns.marche2_candidat import build_candidat_team, derive_exploration_seeds
from campaigns.sonde_candidat import enumerate_394_natural_starts
from engine import RULESET_PROFILE_CANDIDAT, GameConfig, GameScenario, GameState, play_game
EV = ("#01", "#03", "#05", "#13", "#14", "#15"); SO = ("#19", "#20", "#29")
BLOQ: dict = {}; LIVR: collections.Counter = collections.Counter(); REEL: list = [None]; VUS = collections.Counter()
_libre, _menage, _combat, _legal = ec.protection_emplacement_libre, ec._candidat_menage, ec._step3_process_machine_until_pause, ec._legal_wave_actions_protection
def libre(state, tid): return _libre(state, tid) and not ("bloc" in MODE and tid in BLOQ)
def menage(state):
    if state is not REEL[0]: VUS['ménage sur copie'] += 1; return _menage(state)
    avant = dict(state.protection); m0 = list(state.marqueurs); _menage(state); gains = collections.Counter()
    for tid in sorted(avant, key=lambda t: int(t[1:])):
        s = avant[tid][0]
        if tid not in state.protection and state.marqueurs[s] - m0[s] - gains[s] > 0: gains[s] += 1; BLOQ[tid] = s
def combat(state, *a, **k):
    if state is not REEL[0]: VUS['combat sur copie'] += 1; return _combat(state, *a, **k)
    m0 = list(state.marqueurs); r = _combat(state, *a, **k)
    for s, v in enumerate(m0):
        for _ in range(v - state.marqueurs[s]):
            LIVR[s] += 1
            for tid in list(BLOQ):
                if BLOQ[tid] == s: del BLOQ[tid]; break
    return r
def legal(state, seat, *, wave):
    acts = _legal(state, seat, wave=wave)
    if "cap" in MODE and LIVR[seat] + state.marqueurs[seat] + sum(1 for v in state.protection.values() if v[0] == seat) >= 2:
        f = tuple(a for a in acts if a[0] != "PROTEGER")
        return f or acts
    return acts
ec.protection_emplacement_libre, ec._candidat_menage, ec._step3_process_machine_until_pause, ec._legal_wave_actions_protection = libre, menage, combat, legal
if "enr" in MODE:
    RA = br.RoutineAgent; _acc, _tc = RA.choose_accalmie_action, RA._tuile_chantier
    def jum(obs): return {c for c in (obs.central_card_id, obs.central_bis_card_id) if c in EV}
    def acc(self, obs, legal_actions):
        e = [a for a in legal_actions if a[0] == "ENRACINER" and str(a[1]) in jum(obs)]
        return e[0] if e else _acc(self, obs, legal_actions)
    def tc(self, obs, legal_actions):
        mine = set(obs.config.lien_tiles(obs.observer_seat))
        for t in obs.tiles:
            if t.tile_id in jum(obs) and t.tile_id in mine and t.status == "A_CONSTRUIRE" and ("TUILE", t.tile_id, False) in legal_actions: return ("TUILE", t.tile_id, False)
        return _tc(self, obs, legal_actions)
    RA.choose_accalmie_action, RA._tuile_chantier = acc, tc
nat = [ns for ns in enumerate_394_natural_starts() if ns.difficulty == "NORMAL"]; pas = max(1, len(nat) // N)
seuils = {k: (99, 99, 99, 99) for k in EV + SO}
for c in EV: seuils[c] = KS
sc = collections.Counter(); n = collections.Counter(); fin = collections.Counter(); tot = collections.Counter(); t0 = time.time(); crans = 0
for ns in nat[::pas][:N]:
    BLOQ.clear(); LIVR.clear()
    s, bt = derive_exploration_seeds(20261229, ns.circle_id, "NAT", 0)
    ag = build_candidat_team(ns.peuples, kind=kind, bot_seed=bt, objective=ObjectiveMode.EQUILIBRE, convention_entraide=None, seat_configs=None)[0]
    st = GameState(GameConfig(peuples=ns.peuples, difficulty="NORMAL", ruleset_profile=RULESET_PROFILE_CANDIDAT, central_card_override=ns.central_card_override, continue_after_triomphe=False,
                              tenir_coute_que_coute=False, coups_d_eclat=False, harpie_une_proie=True, piege_sur_demande=True, deux_presages=True, presage_seuils_override=seuils,
                              protection_gardien=True, eveil_compte="PROTEGES", marqueur_jusqu_a_parade=True), record_journal=True)
    REEL[0] = st; play_game(st, GameScenario.generate(s), ag, check_invariants=False)
    r = st.fact_journal.to_dict()["result"]; j = len(ns.peuples); t = int(r["tour_fin"])
    for cle in (j, 0): sc[cle] += float(r["ratio_score"]); n[cle] += 1; fin[cle, "tot"] += t < 7; fin[cle, "tot5"] += t < 5
    crans += sum(LIVR.values()); VUS['parades avec jeton au journal'] += sum(1 for o in st.fact_journal.to_dict()['operations'] if o['action'] == 'PARADE' and 'proteges=' in o['detail'] and 'proteges=0' not in o['detail'])
def l(c): return f"{100 * fin[c, 'tot'] / max(1, n[c]):3.0f}"
print(f"{kind:16s} Seuil {K:8s} {'+'.join(sorted(MODE)) or 'sans frein':12s}: fins par l'Éveil {l(0)} % (avant T5 {100 * fin[0, 'tot5'] / n[0]:3.0f} %) | par taille 3J/4J/5J/6J " + "/".join(l(c) for c in (3, 4, 5, 6))
      + f" | Arbres {100 * sc[0] / n[0]:4.1f} % | crans {crans / n[0]:.2f} par partie | {n[0]} parties, {time.time() - t0:.0f} s", dict(VUS) if "-v" in sys.argv else "", flush=True)
```
