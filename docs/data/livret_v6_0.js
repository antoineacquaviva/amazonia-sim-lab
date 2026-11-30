// =========================================================================
// data/livret_v6_0.js — Livret de Règles Modulaire & Synthèse Cœur (Amazonia v7.0)
// Architecture modulaire (Tronc commun + 3 Modules + Asymétrie 3+3 + 8 Verbes + 18 Invariants)
// =========================================================================

const LIVRET_SCHEMA_VERSION = "7.0.0";

const REGLES_COEUR_SYNTHESE = {
  "schema_version": "7.0.0",
  "but_et_format": "Jeu coopératif asymétrique à communication muette (3 à 6 joueurs parmi Humains, Entités Magiques, Mammifères, Reptiles, Oiseaux, Insectes ; 8 tours maximum répartis en 2 Actes). Objectif commun : maximiser le nombre et le pourcentage d’Arbres encore debout à la fin de la partie (après application des tuiles retournées face Repousse en frontière) ou remporter une fin anticipée en Acte 2 (Sommeil du Contremaître ou Éveil « La Forêt tient » aux Tours 5 à 7). Matériel fini recto-verso : 11 × N pions uniques Arbre debout / Souche sur 5 parcelles 1-2-2-3-3 (zéro réserve illimitée) et jetons Puissance réversibles Rouge (+1) / Bleu Surchauffe (−1).",
  "huit_verbes_du_coeur": {
    "Refroidir": "Retourner 1 jeton Rouge existant d’une machine (mobile ou en Ratissage) sur sa face Bleu Surchauffe (−1 dans tous les modes ; jamais de Bleu posé à sec depuis la réserve hors Twist Le Serpent Corail).",
    "Altérer": "Poser 1 jeton d’Altération de la réserve Entités sur une machine mobile qui n’en porte pas encore (max 1 par mobile ; jamais en Ratissage).",
    "Reculer": "Déplacer une machine mobile d’1 parcelle vers la bordure de son rayon en sautant les Routes Forestières (sans sortir du plateau ; sans effet en Ratissage hors Twist L’Anaconda vert).",
    "Étouffer": "Neutraliser toute l’activation restante d’une machine à ce tour : incliner son jeton Machine mobile à 90° devant son rayon et retirer immédiatement son dé de la Réglette, ou tourner une machine en Ratissage à 90° sur place jusqu’au ménage.",
    "Semer au sac": "Glisser 1 jeton disponible (Écaille de la réserve Reptiles ou Sabotage du Dépôt) dans le sac opaque sans allumer d’icône.",
    "Glisser un Rêve": "Déplacer une tuile Rêve vers un rang libre de Rêve de la Réglette 1–6 en emportant ses Défenseurs dans leur posture actuelle (sans déplacer les Insectes).",
    "Relever": "Remettre debout un Défenseur couché (combattant en forêt, rêveur sur Rêve résolu, ou bâtisseur/saboteur couché en attente).",
    "Redresser": "Remettre droit un Gardien incliné à 90° sur la Piste-horloge (lui offrant une seconde activation potentielle si son icône se rallume)."
  },
  "principes_transverses": {
    "gouvernance_unitaire": "Chaque Tuile de Synergie (Gardien, Rêve ou Nid) est décidée exclusivement par son Peuple d’origine, la pose du Piège d’accalmie appartient au propriétaire du rayon, le bonus du Dépôt à 3 joueurs appartient au 2nd poseur, et tout passage simultané entre rayons suit l’ordre fixe Mammifères, Reptiles, Humains, Entités, Insectes, Oiseaux (Abatteuse avant Bulldozer sur un même rayon). Zéro vote collectif.",
    "communication_muette": "Silence tactique complet tant que les paravents sont fermés. Tous les joueurs lancent leurs 2 dés standards 1–6 sous paravent (même sur Sabotage ou Écaille, jet ignoré) pour éliminer toute fuite sonore.",
    "quatre_lois_physiques": "1) Une parcelle désigne uniquement une case de forêt non devenue Route Forestière ; les Routes sont sautées par saut radial (pour viser Devant ou Derrière, avancer, Reculer ou déployer un Insecte) et infranchissables latéralement hors pouvoir explicite. 2) Chaque rayon possède 1 unique Piège personnel autonome (pare 1 frappe puis regagne la réserve du rayon ; le Croc Reptile peut cohabiter et pare en premier). 3) Une machine en Ratissage agit sur la dernière parcelle survivante de son rayon (la parcelle non devenue Route la plus proche du cœur) en Assaut permanent sur place, reste immobile (hors Twist L’Anaconda vert), et sa case compte comme parcelle ciblée tant qu’elle n’a pas frappé. 4) Zéro écrasement au contact hors Route : déplacer une machine laisse Nids, Insectes, Pièges, Croc et Duel intacts ; seule la création d’une Route Forestière (0 Arbre et 0 Souche) vide la case (Nid renvoyé côté Recto en frontière, Défenseurs en main, Piège/Croc/Insectes/Duel en réserve) et replie les machines vers la bordure (sinon vers le cœur).",
    "piste_horloge_directe_6_icones": "La Piste-horloge porte 6 icônes directes de gauche à droite : [Sabotage, Rêve, Insecte] (Aube) | [Piégeage, Parade, Alerte] (Bataille). On résout intégralement l’action en cours avant d’allumer son unique icône éventuelle : si un Gardien droit l’occupe, il applique son pouvoir puis s’incline à 90° jusqu’au ménage (1 activation max par tour sauf Redresser)."
  },
  "architecture_modulaire": {
    "tronc_commun": "Forêt finie 11 × N (5 parcelles gravées 1-2-2-3-3, départ décalé Bulldozer sur la parcelle 2 / Abatteuse sur la parcelle 3), sac opaque de jetons épais (2N Machines + dotation finie de 4 jetons Sabotage répartis entre sac et Dépôt de Sabotage + jusqu’à 4 Écailles), Réglette fixe 1–6 (1/4 Sur place · 2/5 Derrière · 3/6 Devant + avancée ; 1 activation = 1 cible = 1 parade ; zéro modificateur de rang) à bandelette d’Acte réversible (Face A / Face B retournée seule au début du Tour 5) et Fil d’ouverture imprimé (1. Altérations → 2. Sabotages & Écailles → 3. Déviations ±1 → 4. Rêves défendus), 2 Défenseurs recto-verso (Réflexion / Définitif), posture Debout/Couché, 1 Piège personnel par rayon (Piège d’accalmie), Seuil unifié avec Bleus actifs en tous modes, Ratissage sur dernière parcelle survivante (+1 Rouge physique), Repousse irréversible en frontière sans texte et score final.",
    "module_gardiens": "Actif dès qu’au moins un Peuple Animal Sauvage (Mammifères, Reptiles ou Oiseaux) joue : Piste-horloge directe à 6 icônes (1 Gardien max par icône, une seule face de pouvoir, inclinaison à 90° jusqu’au ménage) et Éveil « La Forêt tient » en Acte 2 (Tours 5 à 7 : au moins A + 1 Gardiens présents en piste ET marqueur de Tour resté droit).",
    "module_reves": "Actif dès qu’au moins un Peuple Onirique (Humains ou Entités Magiques) joue : pose de Rêves à droite de la Réglette sans déplacer les Insectes, résolution toujours sur le Rêve portant au moins 1 Défenseur debout le plus à gauche, Défenseurs couchés à plat sur Rêve résolu et solidaires de ses glissements, et Sommeil du Contremaître en Acte 2 (rangs 1–2 à 1 Onirique, rangs 1–2–3 à 2 Oniriques).",
    "module_essaim": "Actif uniquement si les Insectes jouent : jetons Insectes et 5 Nids laissés dans la boîte sans ce Peuple (icône Insecte inactive) ; Production des Nids défendus (+1/+2 immédiatement posés sur ce Nid, parcelle adjacente ou rangs 1–6 depuis la dernière parcelle survivante ou La Souche-lanterne, allumant Insecte), Amorçage natif en réserve, Déménagement unifié des Nids, Déviation ±1 à l’Ouverture (max 1 par mobile/tour) et Parade Insecte."
  },
  "sequence_tour_6_etapes": {
    "preparation": "Début du Tour 5 uniquement : retournez seule la bandelette d’Acte sur Face B (sans toucher aux Rêves ni aux Insectes). Pioche secrète d’1 jeton dans le sac opaque, Oiseau toujours servi en dernier (regarde jusqu’à 2 jetons, en garde 1 et remet le second dans le sac ; pénurie départagée par moins de Ratissages, puis moins d’Arbres debout, puis ordre fixe M, R, H, E, I). Lancer universel de 2 dés standards 1–6 sous paravent par tous les joueurs même sur Sabotage ou Écaille (Oiseau choisit librement lequel de ses 2 dés il retient ; le second reste visible comme dé écarté jusqu’au ménage).",
    "deploiement": "Premier temps en temps réel libre directement face Définitif (sa forêt ou rayon allié si son rayon est 100 % Routes, ses 2 frontières constructibles, un Rêve sur la Réglette ou une place libre du Dépôt de Sabotage s’il porte au moins 1 Sabotage ; le Tambour des Humains accède à tout rayon). Temps suivant face Réflexion partout puis validation irréversible sur Définitif (figeant Duel et Vigie, ajustables durant toute cette étape) ; clôture à N−1 joueurs validés (au plus 1 ultime ajustement pour le dernier joueur).",
    "constructions_depot_et_ouverture": "Avant d’ouvrir les paravents : constructions obligatoires des tuiles réunissant 2 Défenseurs dans l’ordre fixe M, R, H, E, I, O entre Peuples (Gardien droit sur icône libre, Rêve sur le rang libre le plus à droite, Nid sur parcelle libre ; bâtisseurs couchés en attente sauf à 3 joueurs où 1 bâtisseur est posé debout en forêt) et Dépôt de Sabotage complet à 2 places (Semer 1 Sabotage du Dépôt au sac sans allumer Sabotage ; à 3 joueurs à 2 Défenseurs, le 2nd poseur place son pion debout sur son rayon). Ouverture des paravents : révélez jetons et dés écartés, posez les dés retenus sur 1–6, puis Fil d’ouverture : 1. Altérations (Reculer 1 + Étouffer) → 2. Sabotages & Écailles un par un dans l’ordre M, R, H, E, I, O (allument Sabotage ; Sabotage Refroidit sinon Recule 1 machine voisine ; Écaille pose/déplace le Croc partout) → 3. Déviations ±1 (max 1 par mobile/tour, allument Insecte) → 4. Rêve défendu portant au moins 1 Défenseur debout le plus à gauche (de 0 à k Étouffements, pouvoir, glissement du Chant si rang vide, coucher Défenseurs, allumer Rêve).",
    "production_nids": "Uniquement si les Insectes jouent : dans l’ordre choisi par les Insectes, chaque Nid portant au moins 1 Défenseur produit +1 Insecte (0–1 présent) ou +2 Insectes (≥ 2 présents), immédiatement posés sur ce Nid, une parcelle adjacente (saut radial des Routes) ou sur un rang 1–6 depuis la dernière parcelle survivante, puis pouvoir propre du Nid, puis allumage de l’icône Insecte.",
    "attaques_pieges_et_verdict": "Rangs 1 à 6 (ordre fixe M, R, H, E, I, O entre rayons et Abatteuse avant Bulldozer sur un même rayon ; dé retiré sitôt résolu) puis machines en Ratissage non Étouffées (même ordre). Réglette v7.0 : 1/4 Sur place, 2/5 Derrière, 3/6 Devant (+ avancée). Chaîne des parades : Croc → Piège personnel (Piégeage) → Parade classique couchant les Défenseurs sur place (Parade ou Insecte ; couchés, ils tiennent toujours contre une 2e frappe). Duel retourné sur Territoire tenu (interdit uniquement les avancées vers le cœur). Frappe non parée : dégâts, +1 Rouge en Mode Charge, inclinaison à 90° du marqueur de Tour aux Tours 5–7, puis icône Alerte. Fin d’attaques : Piège d’accalmie sur chaque rayon ayant son Piège en réserve et une parcelle sans machine à ≥ 2 Défenseurs debout. Test de fin en Acte 2 uniquement (Tours 5–8 : Tour 8 absolu ; Tours 5–7 Sommeil prioritaire sur Éveil « La Forêt tient »).",
    "menage_et_repousse": "Tours 1 à 7 si la partie continue : retour des Défenseurs en main, redressement des Gardiens inclinés et des Ratissages Étouffés (la Vigie reste en place sur son rayon ou son rang). Repousse volontaire : max 1 tuile construite par joueur retirée du plateau et replacée irréversiblement sur sa frontière d’origine face Repousse visuelle sans texte ([1], [2] ou [1+1]). Passage en Ratissage de toute machine mobile sur la dernière parcelle survivante de son rayon (+1 Rouge physique). Remise au sac des jetons révélés et avancement du marqueur de Tour en le redressant droit."
  },
  "accessoires_3_plus_3": {
    "actifs_tour_1": "Humains (2 Chamanes recto-verso : 1 Tambour posable partout au 1er temps et 1 Chant glissant son Rêve d’1 rang à gauche dès que son rang finit sans mobile active), Mammifères (1 jeton Duel Défi ↔ Territoire tenu bloquant uniquement les avancées vers le cœur), Oiseaux (pioche dernier 2 vus / 1 gardé / 1 remis au sac, choix libre entre ses 2 dés standards, 1 Vigie mobile sans polarité ajustable à la pose et conservée en place au ménage avec définition unique de « désigné par la Vigie »).",
    "progressifs_tuiles": "Entités Magiques (jetons d’Altération sur machine mobile, max 1), Reptiles (4 Écailles + 1 Croc réutilisable), Insectes (Module Essaim clos sur les 10 tuiles des 5 frontières des Insectes)."
  }
};

const LIVRET_ALL_PEUPLES = ['H', 'E', 'M', 'R', 'O', 'I'];

const LIVRET_PRESETS = [
  {
    id: 'decouverte',
    label: 'Découverte sans Insectes',
    badge: 'H · M · O',
    peuples: ['H', 'M', 'O']
  },
  {
    id: 'sans_animaux',
    label: 'Table sans Animaux',
    badge: 'H · E · I',
    peuples: ['H', 'E', 'I']
  },
  {
    id: 'sans_reves',
    label: 'Table sans Rêves',
    badge: 'M · R · O · I',
    peuples: ['M', 'R', 'O', 'I']
  },
  {
    id: 'complete_6j',
    label: 'Table complète',
    badge: '6J',
    peuples: ['H', 'E', 'M', 'R', 'O', 'I']
  }
];

const _livretFilterState = {
  mode: 'COMPLET', // 'COMPLET' | 'TABLE'
  peuples: LIVRET_ALL_PEUPLES.slice()
};

function _normalizeLivretPeoples(rawList) {
  if (!Array.isArray(rawList)) return [];
  const seen = new Set();
  const out = [];
  for (let i = 0; i < rawList.length; i++) {
    const code = String(rawList[i] || '').toUpperCase().trim();
    if (LIVRET_ALL_PEUPLES.includes(code) && !seen.has(code)) {
      seen.add(code);
      out.push(code);
    }
  }
  return out;
}

function _computeLivretActiveModules(mode, peuplesList) {
  if (mode !== 'TABLE') {
    return { GARDIENS: true, REVES: true, ESSAIM: true };
  }
  const active = _normalizeLivretPeoples(peuplesList);
  return {
    GARDIENS: active.some(p => p === 'M' || p === 'R' || p === 'O'),
    REVES: active.some(p => p === 'H' || p === 'E'),
    ESSAIM: active.includes('I')
  };
}

function _syncLivretDomVisibility() {
  if (typeof document === 'undefined' || !document) return;
  const article = typeof document.getElementById === 'function'
    ? document.getElementById('rulebook-article')
    : null;
  if (!article || typeof article.querySelectorAll !== 'function') return;

  const isTable = _livretFilterState.mode === 'TABLE';
  const activePeoples = isTable ? _livretFilterState.peuples : LIVRET_ALL_PEUPLES;
  const mods = _computeLivretActiveModules(_livretFilterState.mode, activePeoples);

  const modNodes = article.querySelectorAll('[data-module]');
  for (let i = 0; i < modNodes.length; i++) {
    const el = modNodes[i];
    const mName = el && typeof el.getAttribute === 'function' ? el.getAttribute('data-module') : null;
    if (!mName || typeof mods[mName] === 'undefined') continue;
    const visible = Boolean(mods[mName]);
    el.hidden = !visible;
    if (el.classList) {
      if (visible) {
        el.classList.remove('hidden', 'livret-hidden');
      } else {
        el.classList.add('hidden', 'livret-hidden');
      }
    }
    if (typeof el.setAttribute === 'function') {
      el.setAttribute('data-module-active', visible ? 'true' : 'false');
    }
  }

  const peupleNodes = article.querySelectorAll('[data-peuple]');
  for (let i = 0; i < peupleNodes.length; i++) {
    const el = peupleNodes[i];
    const pCode = el && typeof el.getAttribute === 'function' ? el.getAttribute('data-peuple') : null;
    if (!pCode) continue;
    const visible = !isTable || activePeoples.includes(pCode);
    el.hidden = !visible;
    if (el.classList) {
      if (visible) {
        el.classList.remove('hidden', 'livret-hidden');
      } else {
        el.classList.add('hidden', 'livret-hidden');
      }
    }
    if (typeof el.setAttribute === 'function') {
      el.setAttribute('data-peuple-active', visible ? 'true' : 'false');
    }
  }
}

function _rerenderLivretAfterFilterChange() {
  if (typeof document === 'undefined') return;
  if (typeof refreshAllUI === 'function') {
    refreshAllUI();
  } else if (typeof renderDidacticRulebook === 'function') {
    renderDidacticRulebook();
  }
  _syncLivretDomVisibility();
}

function getLivretFilterState() {
  const activePeoples = _livretFilterState.mode === 'TABLE'
    ? _livretFilterState.peuples.slice()
    : LIVRET_ALL_PEUPLES.slice();
  return {
    mode: _livretFilterState.mode,
    peuples: activePeoples,
    activeModules: _computeLivretActiveModules(_livretFilterState.mode, activePeoples)
  };
}

function setLivretTablePeoples(peuplesList) {
  const clean = _normalizeLivretPeoples(peuplesList);
  if (clean.length < 3 || clean.length > 6) {
    if (typeof showToast === 'function' && typeof document !== 'undefined') {
      showToast('Sélection de table invalide', 'Choisissez entre 3 et 6 Peuples autour de la table.');
    }
    return getLivretFilterState();
  }
  _livretFilterState.mode = 'TABLE';
  _livretFilterState.peuples = clean.slice();
  if (typeof state !== 'undefined' && state && Array.isArray(state.peuplesCercle)) {
    state.peuplesCercle = clean.slice();
  }
  _rerenderLivretAfterFilterChange();
  return getLivretFilterState();
}

function toggleLivretPeuple(code) {
  const upper = String(code || '').toUpperCase().trim();
  if (!LIVRET_ALL_PEUPLES.includes(upper)) return getLivretFilterState();

  let current;
  if (_livretFilterState.mode !== 'TABLE') {
    current = LIVRET_ALL_PEUPLES.slice();
  } else {
    current = _livretFilterState.peuples.slice();
  }

  const idx = current.indexOf(upper);
  if (idx >= 0) {
    if (current.length <= 3) {
      if (typeof showToast === 'function' && typeof document !== 'undefined') {
        showToast('Minimum 3 joueurs', 'Une table d’Amazonia compte toujours entre 3 et 6 Peuples.');
      }
      _rerenderLivretAfterFilterChange();
      return getLivretFilterState();
    }
    current.splice(idx, 1);
  } else {
    current.push(upper);
  }

  _livretFilterState.mode = 'TABLE';
  _livretFilterState.peuples = current;
  if (typeof state !== 'undefined' && state && Array.isArray(state.peuplesCercle)) {
    state.peuplesCercle = current.slice();
  }
  _rerenderLivretAfterFilterChange();
  return getLivretFilterState();
}

function resetLivretComplet() {
  _livretFilterState.mode = 'COMPLET';
  _livretFilterState.peuples = LIVRET_ALL_PEUPLES.slice();
  if (typeof state !== 'undefined' && state && Array.isArray(state.peuplesCercle)) {
    state.peuplesCercle = LIVRET_ALL_PEUPLES.slice();
  }
  _rerenderLivretAfterFilterChange();
  return getLivretFilterState();
}

function activateLivretTableMode() {
  const fallback = (typeof state !== 'undefined' && state && Array.isArray(state.peuplesCercle) && state.peuplesCercle.length >= 3)
    ? state.peuplesCercle.slice()
    : ['H', 'M', 'O'];
  return setLivretTablePeoples(fallback);
}

if (typeof globalThis !== 'undefined') {
  globalThis.LIVRET_SCHEMA_VERSION = LIVRET_SCHEMA_VERSION;
  globalThis.setLivretTablePeoples = setLivretTablePeoples;
  globalThis.toggleLivretPeuple = toggleLivretPeuple;
  globalThis.resetLivretComplet = resetLivretComplet;
  globalThis.activateLivretTableMode = activateLivretTableMode;
  globalThis.getLivretFilterState = getLivretFilterState;
}
if (typeof window !== 'undefined') {
  window.LIVRET_SCHEMA_VERSION = LIVRET_SCHEMA_VERSION;
  window.setLivretTablePeoples = setLivretTablePeoples;
  window.toggleLivretPeuple = toggleLivretPeuple;
  window.resetLivretComplet = resetLivretComplet;
  window.activateLivretTableMode = activateLivretTableMode;
  window.getLivretFilterState = getLivretFilterState;
}

function _livretModAttrs(moduleName, isVisible, extraClasses) {
  const cls = `${extraClasses || ''}${isVisible ? '' : ' hidden livret-hidden'}`.trim();
  const hid = isVisible ? '' : ' hidden';
  return `data-module="${moduleName}" data-module-active="${isVisible ? 'true' : 'false'}"${hid}${cls ? ` class="${cls}"` : ''}`;
}

function _livretPeupleAttrs(code, isVisible, extraClasses) {
  const cls = `${extraClasses || ''}${isVisible ? '' : ' hidden livret-hidden'}`.trim();
  const hid = isVisible ? '' : ' hidden';
  return `data-peuple="${code}" data-peuple-active="${isVisible ? 'true' : 'false'}"${hid}${cls ? ` class="${cls}"` : ''}`;
}

function _escLivretHtml(text) {
  return String(text || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

const _LIVRET_ICON_NAMES = {
  ICONE_SABOTAGE: 'Sabotage',
  ICONE_REVE: 'Rêve',
  ICONE_INSECTE: 'Insecte',
  ICONE_PIEGEAGE: 'Piégeage',
  ICONE_PARADE: 'Parade',
  ICONE_ALERTE: 'Alerte'
};

function _formatV70TileForLivret(tile) {
  if (!tile) return null;
  const cj = tile.carte_joueur || {};
  const tr = cj.texte_regle || {};
  const tp = tile.tuile_plateau || {};
  const parts = [];
  if (tile.famille === 'GARDIEN') {
    const icList = Array.isArray(tile.icones_horloge) ? tile.icones_horloge : [];
    const icLabel = icList.map(ic => _LIVRET_ICON_NAMES[ic] || ic).join(' | ');
    if (icLabel) parts.push(`<strong>Icône :</strong> ${_escLivretHtml(icLabel)}`);
    if (tr.face_1) parts.push(_escLivretHtml(tr.face_1));
  } else if (tr.face_1) {
    if (tile.nature === 'LOI_PASSIVE') {
      parts.push(`<strong>Loi passive :</strong> ${_escLivretHtml(tr.face_1)}`);
    } else {
      parts.push(_escLivretHtml(tr.face_1));
    }
  }
  const rep = tile.verso_repousse || tp.verso_repousse;
  if (rep && (rep.label_visuel || rep.motif)) {
    parts.push(`<strong>Verso Repousse :</strong> ${_escLivretHtml(rep.motif || '')} ${_escLivretHtml(rep.label_visuel || '')}`);
  }
  return {
    nom: cj.titre_complet || tp.nom_court || tile.id,
    famille: tile.famille,
    origine: tile.origine,
    texte: parts.join('<br>')
  };
}

function _buildFallbackPeuplesMap() {
  return {
    H: { code: 'H', nom: 'Humains', icon: '🏹', famille: 'Onirique (Rêve)' },
    E: { code: 'E', nom: 'Entités Magiques', icon: '✨', famille: 'Onirique (Rêve)' },
    M: { code: 'M', nom: 'Mammifères', icon: '🐆', famille: 'Animal Sauvage (Gardien)' },
    R: { code: 'R', nom: 'Reptiles', icon: '🦎', famille: 'Animal Sauvage (Gardien)' },
    O: { code: 'O', nom: 'Oiseaux', icon: '🦜', famille: 'Animal Sauvage (Gardien)' },
    I: { code: 'I', nom: 'Insectes', icon: '🐜', famille: 'Symbiotique (Essaim)' }
  };
}

function renderDidacticRulebook() {
  if (typeof document === 'undefined') return '';

  const peuplesMap = (typeof PEUPLES !== 'undefined' && PEUPLES) ? PEUPLES : _buildFallbackPeuplesMap();
  const hasStudioState = typeof state !== 'undefined' && state && Array.isArray(state.peuplesCercle);

  if (_livretFilterState.mode === 'TABLE' && hasStudioState && state.peuplesCercle.length >= 3) {
    _livretFilterState.peuples = _normalizeLivretPeoples(state.peuplesCercle);
  }

  const isTableMode = _livretFilterState.mode === 'TABLE';
  const tablePeoples = isTableMode
    ? _livretFilterState.peuples.slice()
    : (hasStudioState && state.peuplesCercle.length >= 3
      ? _normalizeLivretPeoples(state.peuplesCercle)
      : LIVRET_ALL_PEUPLES.slice());

  const filterPeoples = isTableMode ? tablePeoples : LIVRET_ALL_PEUPLES;
  const visibleModules = _computeLivretActiveModules(_livretFilterState.mode, filterPeoples);
  const showGardiens = visibleModules.GARDIENS;
  const showReves = visibleModules.REVES;
  const showEssaim = visibleModules.ESSAIM;

  const isPeupleVisible = (code) => !isTableMode || filterPeoples.includes(code);
  const showGroupTour1 = isPeupleVisible('H') || isPeupleVisible('M') || isPeupleVisible('O');
  const showGroupProgressif = isPeupleVisible('E') || isPeupleVisible('R') || isPeupleVisible('I');

  const n = tablePeoples.length;
  const topoSpec = (typeof TOPOLOGIES_PISTE_SPEC !== 'undefined' && TOPOLOGIES_PISTE_SPEC.P5_12233)
    ? TOPOLOGIES_PISTE_SPEC.P5_12233
    : { code: 'P5_12233', p_max: 5, dotation: [1, 2, 2, 3, 3], somme: 11, arbres_par_rayon: 11 };
  const pMax = topoSpec.p_max || 5;
  const arbresParRayon = topoSpec.arbres_par_rayon || topoSpec.somme || 11;
  const totalArbres = n * arbresParRayon;
  const dotationStr = (topoSpec.dotation || [1, 2, 2, 3, 3]).join('-');
  const sabotagesAuSacDepart = n === 3 ? 2 : 1;
  const sabotagesAuDepotDepart = 4 - sabotagesAuSacDepart;

  const tableNbAnimaux = tablePeoples.filter(p => p === 'M' || p === 'R' || p === 'O').length;
  const tableGardiensActif = tableNbAnimaux >= 1;
  const tableEveilTarget = tableNbAnimaux + 1;
  const tableEveilPool = 2 * tableNbAnimaux;
  const tableNbOniriques = tablePeoples.filter(p => p === 'H' || p === 'E').length;
  const tableNbReves = 2 * tableNbOniriques;
  const tableSommeilRangs = tableNbOniriques === 1 ? 'rangs 1–2' : 'rangs 1–2–3';
  const tableSommeilRequis = tableNbOniriques === 1 ? 'au moins 2 Rêves' : '3 Rêves';
  const tableEssaimActif = tablePeoples.includes('I');

  const configNum = typeof computeConfigurationIndex === 'function' ? computeConfigurationIndex() : 1;
  const totalConfigs = (typeof CHASSIS_AXES_SPEC !== 'undefined' && Array.isArray(CHASSIS_AXES_SPEC))
    ? CHASSIS_AXES_SPEC.reduce((acc, ax) => acc * (ax.options ? ax.options.length : 1), 1)
    : 1;

  let lisieres = [];
  if (typeof getActiveLisieresAndTiles === 'function' && hasStudioState) {
    lisieres = getActiveLisieresAndTiles().lisieres || [];
  } else if (typeof MATRICE_PAIRES !== 'undefined') {
    for (let i = 0; i < tablePeoples.length; i++) {
      const p1 = tablePeoples[i];
      const p2 = tablePeoples[(i + 1) % tablePeoples.length];
      lisieres.push({ index: i + 1, p1, p2, tuiles: MATRICE_PAIRES[`${p1}_${p2}`] || [] });
    }
  }

  const tableSummary = tablePeoples
    .map(code => `${peuplesMap[code].icon} ${peuplesMap[code].nom}`)
    .join(' · ');

  const presetKeyNow = tablePeoples.slice().sort().join(',');

  const presetsHtml = LIVRET_PRESETS.map(pr => {
    const prKey = pr.peuples.slice().sort().join(',');
    const isActivePreset = isTableMode && presetKeyNow === prKey;
    const argsJs = JSON.stringify(pr.peuples).replace(/"/g, "'");
    return `
      <button type="button" onclick="setLivretTablePeoples(${argsJs})" class="livret-preset-btn ${isActivePreset ? 'livret-preset-btn-active' : ''}">
        <span class="font-semibold">${pr.label}</span>
        <span class="livret-preset-tag">${pr.badge}</span>
      </button>
    `;
  }).join('');

  const checkboxesHtml = LIVRET_ALL_PEUPLES.map(code => {
    const p = peuplesMap[code];
    const checked = isTableMode ? tablePeoples.includes(code) : true;
    const checkedAttr = checked ? ' checked' : '';
    return `
      <label class="livret-peuple-chip ${checked ? 'livret-peuple-chip-on' : 'livret-peuple-chip-off'}">
        <input type="checkbox" value="${code}"${checkedAttr} onclick="toggleLivretPeuple('${code}')" class="rounded text-emerald-700 focus:ring-emerald-600" />
        <span>${p.icon} <strong>${p.nom}</strong> <span class="text-[10px] opacity-75">(${code})</span></span>
      </label>
    `;
  }).join('');

  const canonTilesMap = (typeof CANON_V7_0 !== 'undefined' && CANON_V7_0 && CANON_V7_0.tuiles_ciblees)
    ? CANON_V7_0.tuiles_ciblees
    : ((typeof CANON_V6_5 !== 'undefined' && CANON_V6_5 && CANON_V6_5.tuiles_ciblees)
      ? CANON_V6_5.tuiles_ciblees
      : null);

  const lisieresRowsHtml = lisieres.map(l => (l.tuiles || []).map((tId, idx) => {
    let resolved = null;
    if (canonTilesMap && canonTilesMap[tId]) {
      resolved = _formatV70TileForLivret(canonTilesMap[tId]);
    } else if (typeof CATALOGUE_TUILES !== 'undefined' && CATALOGUE_TUILES[tId]) {
      const t = CATALOGUE_TUILES[tId];
      const pLetter = (hasStudioState && state.profileOverrides && state.profileOverrides[tId]) || 'A';
      const prof = (t.profils && (t.profils[pLetter] || t.profils.A)) || { nom: tId, texte: '' };
      resolved = { nom: prof.nom, famille: t.famille, origine: t.origine, texte: prof.texte };
    }
    if (!resolved) return '';
    const famLabel = resolved.famille === 'GARDIEN'
      ? '<span class="px-1.5 py-0.5 rounded bg-amber-100 text-amber-900 font-semibold">Gardien</span>'
      : resolved.famille === 'REVE'
        ? '<span class="px-1.5 py-0.5 rounded bg-purple-100 text-purple-900 font-semibold">Rêve</span>'
        : '<span class="px-1.5 py-0.5 rounded bg-lime-100 text-lime-900 font-semibold">Nid</span>';
    const origObj = peuplesMap[resolved.origine];
    const origName = origObj ? `${origObj.icon} ${origObj.nom}` : resolved.origine;
    return `
      <tr class="hover:bg-slate-50">
        ${idx === 0 ? `<td rowspan="2" class="p-2.5 font-bold bg-slate-50 border-r border-slate-200 align-middle whitespace-nowrap">Frontière ${l.index}<br><span class="text-forest-700">${peuplesMap[l.p1].icon} ${peuplesMap[l.p1].nom} ↔ ${peuplesMap[l.p2].icon} ${peuplesMap[l.p2].nom}</span></td>` : ''}
        <td class="p-2.5 align-top whitespace-nowrap">
          <div class="font-bold text-slate-900">${resolved.nom}</div>
          <div class="mt-1">${famLabel}</div>
        </td>
        <td class="p-2.5 align-top whitespace-nowrap font-medium text-forest-800">${origName}</td>
        <td class="p-2.5 align-top text-slate-700 leading-relaxed">${resolved.texte}</td>
      </tr>
    `;
  }).join('')).join('');

  const html = `
    <style id="livret-v62-styles">
      .livret-hidden,
      [data-module][hidden],
      [data-peuple][hidden] {
        display: none !important;
      }
      .livret-config-banner {
        background: linear-gradient(135deg, #f0fdf4 0%, #f8fafc 60%, #fffbeb 100%);
        border: 2px solid #86efac;
        border-radius: 1rem;
        padding: 1rem 1.25rem;
        margin-bottom: 1.5rem;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.05);
      }
      .livret-mode-btn {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.45rem 0.9rem;
        border-radius: 0.65rem;
        font-size: 0.78rem;
        font-weight: 700;
        border: 1px solid #cbd5e1;
        background: #ffffff;
        color: #334155;
        cursor: pointer;
        transition: all 0.15s ease;
      }
      .livret-mode-btn:hover {
        border-color: #16a34a;
        color: #14532d;
      }
      .livret-mode-btn-active {
        background: #14532d;
        border-color: #14532d;
        color: #ffffff;
        box-shadow: 0 1px 4px rgba(20, 83, 45, 0.25);
      }
      .livret-mode-btn-active:hover {
        color: #ffffff;
      }
      .livret-preset-btn {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.35rem 0.7rem;
        border-radius: 9999px;
        font-size: 0.72rem;
        border: 1px solid #cbd5e1;
        background: #ffffff;
        color: #1e293b;
        cursor: pointer;
        transition: all 0.15s ease;
      }
      .livret-preset-btn:hover {
        border-color: #059669;
        background: #ecfdf5;
      }
      .livret-preset-btn-active {
        border-color: #047857;
        background: #d1fae5;
        color: #064e3b;
      }
      .livret-preset-tag {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.65rem;
        padding: 0.05rem 0.35rem;
        border-radius: 9999px;
        background: #f1f5f9;
        color: #475569;
      }
      .livret-peuple-chip {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.35rem 0.65rem;
        border-radius: 0.6rem;
        font-size: 0.76rem;
        border: 1px solid #cbd5e1;
        cursor: pointer;
        user-select: none;
        transition: all 0.15s ease;
      }
      .livret-peuple-chip-on {
        background: #ecfdf5;
        border-color: #34d399;
        color: #064e3b;
      }
      .livret-peuple-chip-off {
        background: #f8fafc;
        border-color: #e2e8f0;
        color: #64748b;
        opacity: 0.75;
      }
      .livret-module-summary {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
        gap: 0.6rem;
        margin-top: 0.85rem;
        padding-top: 0.85rem;
        border-top: 1px dashed #bbf7d0;
      }
      .livret-mod-pill {
        border-radius: 0.7rem;
        padding: 0.55rem 0.75rem;
        font-size: 0.74rem;
        border: 1px solid #e2e8f0;
        background: #ffffff;
      }
      .livret-mod-pill-on {
        border-color: #86efac;
        background: #f0fdf4;
        color: #14532d;
      }
      .livret-mod-pill-off {
        border-color: #cbd5e1;
        background: #f1f5f9;
        color: #475569;
      }
      .livret-law-card {
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-left: 4px solid #1e3b2e;
        border-radius: 0.75rem;
        padding: 0.85rem 1rem;
      }
      .livret-peuple-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 0.9rem;
        padding: 1rem 1.15rem;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
        break-inside: avoid;
        page-break-inside: avoid;
      }
      @media print {
        .livret-config-controls {
          display: none !important;
        }
        .livret-config-banner {
          background: #ffffff !important;
          border: 1px solid #94a3b8 !important;
          padding: 0.6rem 0.8rem !important;
        }
      }
    </style>

    <!-- =================================================================== -->
    <!-- BANDEAU INTERACTIF AUTO-EMBARQUÉ : CONFIGURER LE LIVRET             -->
    <!-- =================================================================== -->
    <div id="livret-table-configurator" class="livret-config-banner">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div>
          <div class="text-xs font-bold uppercase tracking-wider text-forest-800">
            🧭 Configurer le livret pour ma table
          </div>
          <p class="text-xs text-slate-600 mt-0.5">
            Lisez le livret complet à 6 Peuples ou adaptez-le instantanément aux Peuples présents autour de votre table (3 à 6 joueurs) pour replier les modules inutiles ce soir.
          </p>
        </div>
        <div class="livret-config-controls flex flex-wrap items-center gap-2 no-print">
          <button type="button" id="btn-livret-mode-complet" onclick="resetLivretComplet()" class="livret-mode-btn ${!isTableMode ? 'livret-mode-btn-active' : ''}">
            📚 Livret complet (6 Peuples)
          </button>
          <button type="button" id="btn-livret-mode-table" onclick="activateLivretTableMode()" class="livret-mode-btn ${isTableMode ? 'livret-mode-btn-active' : ''}">
            🎯 Sur-mesure pour ma table (3 à 6 joueurs)
          </button>
        </div>
      </div>

      <div class="livret-config-controls mt-3 space-y-2.5 no-print">
        <div class="flex flex-wrap items-center gap-2">
          <span class="text-[11px] font-bold uppercase tracking-wider text-slate-600">Pré-réglages rapides :</span>
          ${presetsHtml}
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <span class="text-[11px] font-bold uppercase tracking-wider text-slate-600">Peuples sélectionnés :</span>
          ${checkboxesHtml}
        </div>
      </div>

      <div id="livret-modules-recap" class="livret-module-summary">
        <div class="livret-mod-pill livret-mod-pill-on">
          <div class="font-bold">🌳 Tronc commun · Toujours actif</div>
          <div class="text-[11px] mt-0.5">${isTableMode ? `Table sur-mesure (${n} joueurs : ${tablePeoples.join('–')})` : 'Mode Livret complet · 6 Peuples, 8 Verbes du Cœur &amp; 18 règles d’arbitrage affichés'}</div>
        </div>
        <div class="livret-mod-pill ${showGardiens ? 'livret-mod-pill-on' : 'livret-mod-pill-off'}">
          <div class="font-bold">🐾 Module Gardiens &amp; Éveil · ${showGardiens ? 'Actif' : 'Masqué (sans Animaux)'}</div>
          <div class="text-[11px] mt-0.5">${showGardiens ? 'Piste-horloge à 6 icônes (inclinaison 90°) et Éveil « La Forêt tient » en Acte 2 affichés.' : 'Aucun Animal Sauvage (M, R, O) autour de la table : la Piste-horloge reste dans la boîte.'}</div>
        </div>
        <div class="livret-mod-pill ${showReves ? 'livret-mod-pill-on' : 'livret-mod-pill-off'}">
          <div class="font-bold">🌙 Module Rêves &amp; Sommeil · ${showReves ? 'Actif' : 'Masqué (sans Rêves)'}</div>
          <div class="text-[11px] mt-0.5">${showReves ? 'Tuiles Rêve sur la Réglette, résolution la plus à gauche, Défenseurs couchés et Sommeil en Acte 2 affichés.' : 'Aucun Peuple Onirique (H, E) autour de la table : aucune tuile Rêve ni Sommeil dans cette partie.'}</div>
        </div>
        <div class="livret-mod-pill ${showEssaim ? 'livret-mod-pill-on' : 'livret-mod-pill-off'}">
          <div class="font-bold">🐜 Module Essaim · ${showEssaim ? 'Actif' : 'Masqué (sans Insectes)'}</div>
          <div class="text-[11px] mt-0.5">${showEssaim ? 'Nids, Production directe, Amorçage natif, Déménagement unifié, Déviation ±1 et Parade Insecte affichés.' : 'Jetons Insectes et Nids laissés dans la boîte : Production, Déviation ±1 et icône Insecte repliés.'}</div>
        </div>
      </div>
    </div>

    <!-- EN-TÊTE ÉDITORIAL -->
    <header class="border-b-4 border-forest-800 pb-6 mb-8">
      <div class="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div class="text-xs font-semibold uppercase tracking-[0.18em] text-forest-700 mb-1">
            Livret de Règles Officiel · Édition Consolidée v7.0
          </div>
          <h1 class="text-3xl sm:text-4xl font-bold text-forest-950 tracking-tight">
            AMAZONIA : DERNIER REMPART
          </h1>
          <p class="text-sm text-slate-600 mt-1.5 font-medium">
            Jeu coopératif asymétrique à communication silencieuse · <strong>3 à 6 joueurs</strong> · <strong>8 tours en 2 Actes</strong>
          </p>
        </div>
        <div class="bg-forest-50 border border-forest-200 rounded-xl px-4 py-3 text-xs text-forest-900 space-y-1">
          <div><strong class="text-forest-800">Table configurée :</strong> <span class="dyn-span">Table à ${n} joueurs</span></div>
          <div><strong class="text-forest-800">Forêt initiale :</strong> <span class="dyn-span">${totalArbres} Arbres (${pMax} parcelles : ${dotationStr})</span></div>
          <div><strong class="text-forest-800">Standard officiel :</strong> #${configNum} / ${totalConfigs} · Départ décalé</div>
        </div>
      </div>

      <div class="mt-4 bg-slate-50 border border-slate-200 rounded-xl px-4 py-3 text-xs text-slate-700 flex flex-wrap items-center justify-between gap-2">
        <div><strong>Peuples autour de la table :</strong> <span class="dyn-span">${tableSummary}</span></div>
        <div class="flex flex-wrap gap-2">
          <span class="px-2 py-0.5 rounded-full ${tableGardiensActif ? 'bg-amber-100 text-amber-900' : 'bg-slate-200 text-slate-600'} font-semibold">
            ${tableGardiensActif ? `🐾 Gardiens &amp; Éveil actifs (≥ ${tableEveilTarget}/${tableEveilPool} en piste)` : '🐾 Sans Animaux Sauvages'}
          </span>
          <span class="px-2 py-0.5 rounded-full ${tableNbReves > 0 ? 'bg-purple-100 text-purple-900' : 'bg-slate-200 text-slate-600'} font-semibold">
            ${tableNbReves > 0 ? `🌙 ${tableNbReves} Rêves · Sommeil ${tableSommeilRangs}` : '🌙 Sans Peuples Oniriques'}
          </span>
          <span class="px-2 py-0.5 rounded-full ${tableEssaimActif ? 'bg-lime-100 text-lime-900' : 'bg-slate-200 text-slate-600'} font-semibold">
            ${tableEssaimActif ? '🐜 Essaim présent' : '🐜 Sans Insectes'}
          </span>
        </div>
      </div>
    </header>

    <!-- =================================================================== -->
    <!-- SECTION 1 : PRÉSENTATION, BUT DU JEU & MATÉRIEL INTELLIGENT         -->
    <!-- =================================================================== -->
    <section id="sec-presentation" class="mb-10 scroll-mt-24 space-y-5">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        1. Présentation, But du jeu &amp; Matériel intelligent
      </h2>

      <p class="text-sm text-slate-700 leading-relaxed">
        Les machines du Contremaître encerclent la grande forêt amazonienne. Depuis la bordure de chaque rayon, Abatteuses et Bulldozers s’enfoncent vers le cœur sacré, transformant les arbres centenaires en souches puis en routes de terre battue. Face à cette avancée implacable, les <strong>Peuples de la forêt</strong> — Humains, Entités Magiques, Mammifères, Reptiles, Oiseaux et Insectes — unissent leurs forces dans un silence tendu.
      </p>

      <p class="text-sm text-slate-700 leading-relaxed">
        <strong>Amazonia : Dernier Rempart</strong> est un jeu <strong>100 % coopératif</strong> : vous gagnez et scorez ensemble. Votre <strong>score collectif</strong> est égal au nombre — et au <strong>pourcentage (%)</strong> — d’<strong>Arbres encore debout</strong> à l’issue de la partie (après application de vos tuiles retournées face <strong>Repousse</strong> en frontière) sur votre capital initial de <span class="dyn-span"><strong>${totalArbres} Arbres</strong></span>. La partie dure <strong>8 tours maximum</strong>, découpés en <strong>deux Actes</strong> inversant la cadence des engins au début du 5<sup>e</sup> tour.
      </p>

      <div>
        <h3 class="text-base font-bold text-forest-900 mb-2">Les trois issues de fin de partie (Acte 2 uniquement : Tours 5 à 8)</h3>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
          <div class="bg-forest-50 border border-forest-200 rounded-xl p-3.5">
            <div class="font-bold text-forest-900 mb-1">⏳ 1. Tenir 8 tours (priorité absolue)</div>
            <p class="text-slate-600">Au terme des attaques du 8<sup>e</sup> tour, la partie prend toujours fin ici, quelles que soient la position des Rêves ou des Gardiens.</p>
          </div>
          <div ${_livretModAttrs('REVES', showReves, 'bg-purple-50 border border-purple-200 rounded-xl p-3.5')}>
            <div class="font-bold text-purple-900 mb-1">🌙 2. Sommeil du Contremaître (Tours 5 à 7)</div>
            <p class="text-slate-600">
              ${tableNbReves > 0
                ? `<span class="dyn-span">En fin d’attaques en Acte 2, réunissez <strong>${tableSommeilRequis}</strong> sur les <strong>${tableSommeilRangs}</strong> de la Réglette. Prioritaire sur l’Éveil en cas de réalisation simultanée.</span>`
                : '<span class="dyn-span">Condition inactive dans cette partie (aucun Peuple Onirique autour de la table).</span>'}
            </p>
          </div>
          <div ${_livretModAttrs('GARDIENS', showGardiens, 'bg-amber-50 border border-amber-200 rounded-xl p-3.5')}>
            <div class="font-bold text-amber-900 mb-1">🌿 3. Éveil « La Forêt tient » (Tours 5 à 7)</div>
            <p class="text-slate-600">
              ${tableGardiensActif
                ? `<span class="dyn-span">En fin d’attaques en Acte 2, ayez au moins <strong>${tableEveilTarget} Gardiens</strong> en piste (formule <strong>A + 1</strong> sur les ${tableEveilPool} Gardiens de la table, droits ou inclinés) <strong>et le marqueur de Tour resté droit</strong> (aucune frappe non parée ce tour).</span>`
                : '<span class="dyn-span">Condition inactive dans cette partie (aucun Peuple Animal Sauvage autour de la table).</span>'}
            </p>
          </div>
        </div>
      </div>

      <!-- ANCRE MATÉRIEL & MISE EN PLACE -->
      <div id="sec-materiel" class="scroll-mt-24">
        <div id="brique-mise-en-place" class="brique-card scroll-mt-24 space-y-5">
          <div class="brique-header">
            <div class="flex items-center gap-2.5 flex-wrap">
              <span class="brique-badge">Matériel &amp; Mise en place</span>
              <h3 class="text-lg font-bold text-forest-950">Un matériel auto-vérifiant pensé pour la table</h3>
            </div>
            <span class="text-xs font-mono text-forest-700"><span class="dyn-span">${n} rayons · ${totalArbres} Arbres · ${2 * n} tuiles</span></span>
          </div>

          <p class="text-sm text-slate-700">
            Dans <strong>Amazonia</strong>, chaque pièce porte sa propre règle dans sa forme, son orientation ou ses deux faces : aucune feuille de suivi, aucune mémoire cachée, aucun oubli possible.
          </p>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-3.5 text-xs text-slate-700">
            <div class="bg-slate-50 border border-slate-200 rounded-xl p-4 space-y-2.5">
              <h4 class="font-bold text-sm text-forest-900">🌳 Forêt, Puissance &amp; Pioche secrète</h4>
              <ul class="space-y-2 list-disc pl-4">
                <li data-inv="INV-01">
                  <strong>Dotation finie de 11 × N pions uniques recto-verso (Arbre debout / Souche) sur 5 parcelles 1-2-2-3-3 :</strong> il n’existe jamais de réserve illimitée d’arbres ou de souches. Les <span class="dyn-span"><strong>${totalArbres} pions</strong></span> posés au départ constituent toute votre forêt : l’Abatteuse retourne tous les <strong>Arbre debout</strong> d’une parcelle sur leur face <strong>Souche</strong> sans toucher aux Souches ; le Bulldozer retourne 1 Arbre debout en Souche puis retire toutes les Souches ; la <strong>Repousse</strong> finale retourne uniquement des Souches survivantes en Arbres debout.
                </li>
                <li data-inv="INV-02">
                  <strong>Jetons Puissance recto-verso Rouge (+1) / Bleu Surchauffe (−1) :</strong> chaque jeton Puissance porte une face <strong>Rouge (+1)</strong> et une face <strong>Bleu Surchauffe (−1)</strong>. <strong>Refroidir</strong> une machine retourne 1 de ses jetons Rouge existants sur sa face Bleu Surchauffe (jamais de Bleu posé à sec depuis la réserve, hors Twist <em>Le Serpent Corail</em>).
                </li>
                <li data-inv="INV-04">
                  <strong>Sac opaque &amp; Dépôt de Sabotage fini (4 jetons Sabotage) :</strong> le sac opaque reçoit les <span class="dyn-span"><strong>${2 * n} jetons Machine</strong></span> épais et la part initiale des <strong>4 jetons Sabotage</strong> ordinaires (<span class="dyn-span"><strong>${sabotagesAuSacDepart} au sac et ${sabotagesAuDepotDepart} sur le Dépôt de Sabotage</strong></span> pour votre table à ${n} joueurs : 1 au sac / 3 au Dépôt à 4–6 joueurs, 2 au sac / 2 au Dépôt à 3 joueurs), plus jusqu’à 4 <strong>Écailles</strong> si les Reptiles jouent. L’<strong>Oiseau pioche toujours en dernier</strong>, regarde jusqu’à 2 jetons, en garde 1 et <strong>remet le second dans le sac</strong>.
                </li>
                <li data-inv="INV-05">
                  <strong>Paravents, 2 dés standards &amp; dé écarté :</strong> chaque joueur dispose d’un paravent simple et de <strong>2 dés standards</strong> 1–6 (tous lancent sous paravent fermé, même sur Sabotage ou Écaille, éliminant toute <strong>fuite sonore</strong>). Le second dé demeure visible devant son porteur comme <strong>dé écarté</strong> jusqu’au ménage.
                </li>
              </ul>
            </div>

            <div class="bg-slate-50 border border-slate-200 rounded-xl p-4 space-y-2.5">
              <h4 class="font-bold text-sm text-forest-900">🛡️ Défenseurs &amp; Supports centraux fixes</h4>
              <ul class="space-y-2 list-disc pl-4">
                <li data-inv="INV-03">
                  <strong>2 pions Défenseurs recto-verso (Réflexion / Définitif) par joueur :</strong> un seul modèle de pion recto-verso pour tous. Votre premier pion se pose directement face <strong>Définitif</strong> ; votre autre pion se pose face <strong>Réflexion</strong> puis se valide irréversiblement sur <strong>Définitif</strong> (figeant au même instant votre jeton <em>Duel</em> ou votre <em>Vigie</em>). Dès que <strong>N − 1 joueurs</strong> ont validé, le dernier joueur dispose d’au plus 1 <strong>ultime ajustement</strong>. Chez les Humains, vos 2 pions Chamanes recto-verso sont <strong>1 Tambour</strong> et <strong>1 Chant</strong> auto-vérifiants.
                </li>
                <li data-inv="INV-06">
                  <strong>Réglette des Tactiques fixe 1–6, bandelette d’Acte &amp; Fil d’ouverture :</strong> la <strong>Réglette</strong> porte 6 rangs fixes (<em>1 &amp; 4 Sur place</em> · <em>2 &amp; 5 Derrière</em> · <em>3 &amp; 6 Devant + avancée</em> ; zéro modificateur de rang) et le <strong>Fil d’ouverture</strong> imprimé. Glissée dessous, la <strong>bandelette</strong> d’Acte réversible se retourne seule au début du <strong>Tour 5</strong> (Face A → Face B), sans déplacer ni Rêves ni Insectes. Chaque dé quitte la Réglette sitôt Étouffé ou résolu ; une frappe <strong>dans le vide</strong> ne cause ni dégât, ni Rouge, ni avancée, ni icône <em>Alerte</em>, ni inclinaison du marqueur de Tour.
                </li>
                <li ${_livretModAttrs('GARDIENS', showGardiens, '')} data-inv="INV-10">
                  <strong>Piste-horloge directe à 6 icônes (inclinaison 90°) :</strong> de gauche à droite : <strong>Sabotage · Rêve · Insecte</strong> <em>(Aube)</em> | <strong>Piégeage · Parade · Alerte</strong> <em>(Bataille)</em>. Maximum 1 Gardien par icône, une seule face de pouvoir. À la 1<sup>re</sup> activation de son icône, le Gardien droit agit puis s’incline à <strong>90°</strong> jusqu’au ménage (sauf <em>Redresser</em>).
                </li>
                <li>
                  <strong>1 Piège personnel par rayon &amp; Piste des Tours (1–8) :</strong> chaque rayon dispose de son unique jeton <strong>Piège personnel</strong> en réserve. Les cases <strong>5, 6 et 7</strong> de la Piste des Tours portent le rappel d’Éveil : la 1<sup>re</sup> frappe non parée du tour incline le <strong>marqueur de Tour</strong> à 90°.
                </li>
              </ul>
            </div>
          </div>

          <div>
            <h4 class="text-sm font-bold text-forest-900 uppercase tracking-wider mb-2">Mise en place en 5 gestes</h4>
            <ol class="space-y-1.5 text-sm text-slate-700 list-decimal pl-5">
              <li><strong>Assemblez la roue de la forêt :</strong> chaque joueur choisit un Peuple et s’installe face à son rayon de <strong>${pMax} parcelles</strong> gravées <span class="dyn-span"><strong>${dotationStr}</strong></span>. Garnissez chaque parcelle d’autant de pions <strong>Arbre debout</strong> que son chiffre gravé (<span class="dyn-span"><strong>${arbresParRayon} Arbres par rayon</strong>, soit <strong>${totalArbres} Arbres</strong></span>) et posez votre unique <strong>Piège personnel</strong> en réserve à côté de votre rayon.</li>
              <li><strong>Installez les supports centraux :</strong> posez la <strong>Réglette des Tactiques</strong> fixe avec la <strong>bandelette d’Acte sur sa Face A (Acte 1)</strong>, le <strong>Dépôt de Sabotage</strong> (2 places)<span ${_livretModAttrs('GARDIENS', showGardiens, '')}> ainsi que la <strong>Piste-horloge</strong> à 6 icônes</span>.</li>
              <li><strong>Garnissez les frontières :</strong> entre deux rayons voisins, placez face Recto visible les <span class="dyn-span"><strong>${2 * n} Tuiles de Synergie</strong></span> de vos couples de Peuples (tableau ci-dessous), chacune portant au verso son motif visuel <strong>Repousse</strong> sans texte.</li>
              <li><strong>Départ décalé des Machines, Sac opaque &amp; Dépôt :</strong> sur chaque rayon, placez le <strong>Bulldozer sur la parcelle 2</strong> et l’<strong>Abatteuse sur la parcelle 3</strong>, sans jeton Puissance (la parcelle 1 de bordure reste libre derrière eux). Glissez leurs <span class="dyn-span"><strong>${2 * n} jetons Machine</strong></span> et <span class="dyn-span"><strong>${sabotagesAuSacDepart} Sabotage(s)</strong></span> dans le sac opaque ; posez les <span class="dyn-span"><strong>${sabotagesAuDepotDepart} autre(s) Sabotage(s)</strong></span> sur le <strong>Dépôt de Sabotage</strong>.</li>
              <li><strong>Accessoires &amp; Marqueur de Tour :</strong> chaque joueur prend son paravent, ses <strong>2 dés standards</strong>, ses 2 pions Défenseurs et l’accessoire propre à son Peuple (Section 5). Posez le <strong>marqueur de Tour</strong> droit sur la case <strong>1</strong>.</li>
            </ol>
          </div>

          <div>
            <h4 class="text-sm font-bold text-forest-900 uppercase tracking-wider mb-2">Vos <span class="dyn-span">${2 * n} Tuiles de Synergie</span> en frontière pour cette table (Canon v7.0)</h4>
            <div class="overflow-x-auto border border-slate-200 rounded-xl">
              <table class="w-full text-xs text-left border-collapse">
                <thead class="bg-forest-900 text-white">
                  <tr>
                    <th class="p-2.5">Frontière</th>
                    <th class="p-2.5">Tuile &amp; Famille</th>
                    <th class="p-2.5">Peuple d’origine</th>
                    <th class="p-2.5">Effet officiel &amp; Verso Repousse</th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-slate-200">
                  ${lisieresRowsHtml}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- SECTION 2 : VUE D'ENSEMBLE, 4 LOIS PHYSIQUES & 8 VERBES DU CŒUR     -->
    <!-- =================================================================== -->
    <section id="sec-vue-tour" class="mb-10 scroll-mt-24 space-y-5">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        2. Vue d’ensemble &amp; Les 4 Lois Physiques permanentes
      </h2>

      <p class="text-sm text-slate-700 leading-relaxed">
        Autour du centre de la table rayonnent <span class="dyn-span"><strong>${n} rayons de forêt</strong></span>, chacun composé de <strong>5 parcelles</strong> numérotées de la <strong>bordure (parcelle 1)</strong> jusqu’au <strong>cœur (parcelle 5)</strong> avec les chiffres gravés <strong>1-2-2-3-3</strong>. Chaque chiffre gravé indique à la fois les Arbres plantés au départ et le <strong>Seuil de Parade imprimé</strong>. Chaque rayon démarre en <strong>départ décalé</strong> : le <strong>Bulldozer sur la parcelle 2</strong> et l’<strong>Abatteuse sur la parcelle 3</strong>. Entre deux joueurs voisins, chaque <strong>frontière partagée</strong> porte 2 Tuiles de Synergie ; au centre trônent la Réglette, le <strong>Dépôt de Sabotage</strong> à 2 places, la Piste des Tours et <span ${_livretModAttrs('GARDIENS', showGardiens, '')}>la <strong>Piste-horloge</strong></span>.
      </p>

      <!-- APERÇU DU TOUR EN 6 ÉTAPES -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 text-xs">
        <a href="#brique-preparation" class="block border border-slate-200 hover:border-forest-400 rounded-xl p-3.5 bg-slate-50 transition">
          <div class="flex items-center justify-between mb-1">
            <span class="font-bold text-forest-900 text-sm">1. Pioche &amp; 2 Dés secrets</span>
            <span class="px-2 py-0.5 rounded bg-slate-200 text-slate-700 font-semibold">🤫 Silence</span>
          </div>
          <p class="text-slate-600">Bandelette Face B au Tour 5, pioche au sac (Oiseau dernier, remet le 2<sup>e</sup> au sac) et lancer universel de 2 dés.</p>
        </a>

        <a href="#brique-pose" class="block border border-slate-200 hover:border-forest-400 rounded-xl p-3.5 bg-slate-50 transition">
          <div class="flex items-center justify-between mb-1">
            <span class="font-bold text-forest-900 text-sm">2. Pose muette des 2 Défenseurs</span>
            <span class="px-2 py-0.5 rounded bg-slate-200 text-slate-700 font-semibold">🤫 Silence</span>
          </div>
          <p class="text-slate-600">1<sup>er</sup> temps face Définitif, 2<sup>e</sup> temps en Réflexion → Définitif jusqu’à clôture à N−1.</p>
        </a>

        <a href="#brique-ouverture-reves" class="block border border-emerald-200 hover:border-emerald-400 rounded-xl p-3.5 bg-emerald-50/50 transition">
          <div class="flex items-center justify-between mb-1">
            <span class="font-bold text-forest-900 text-sm">3. Constructions, Dépôt &amp; Ouverture</span>
            <span class="px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 font-semibold">🗣️ Parole libre</span>
          </div>
          <p class="text-slate-600">Constructions (bonus 3J), Dépôt de Sabotage, puis Fil d’ouverture imprimé (1 → 4).</p>
        </a>

        <a href="#brique-nids-production" ${_livretModAttrs('ESSAIM', showEssaim, 'block border border-lime-200 hover:border-lime-400 rounded-xl p-3.5 bg-lime-50/60 transition')}>
          <div class="flex items-center justify-between mb-1">
            <span class="font-bold text-lime-950 text-sm">4. Production des Nids</span>
            <span class="px-2 py-0.5 rounded bg-lime-100 text-lime-900 font-semibold">🐜 Si I joue</span>
          </div>
          <p class="text-slate-600">Chaque Nid défendu produit +1/+2 Insectes, applique son pouvoir et allume Insecte.</p>
        </a>

        <a href="#brique-attaques-piegeages" class="block border border-rose-200 hover:border-rose-400 rounded-xl p-3.5 bg-rose-50/50 transition">
          <div class="flex items-center justify-between mb-1">
            <span class="font-bold text-rose-900 text-sm">5. Attaques, Accalmie &amp; Fin</span>
            <span class="px-2 py-0.5 rounded bg-rose-100 text-rose-800 font-semibold">⚔️ Résolution</span>
          </div>
          <p class="text-slate-600">Rangs 1–6 puis Ratissage, posture Debout/Couché, Piège d’accalmie et test de fin en Acte 2.</p>
        </a>

        <a href="#brique-menage" class="block border border-slate-200 hover:border-forest-400 rounded-xl p-3.5 bg-slate-50 transition">
          <div class="flex items-center justify-between mb-1">
            <span class="font-bold text-forest-900 text-sm">6. Ménage &amp; Repousse</span>
            <span class="px-2 py-0.5 rounded bg-slate-200 text-slate-700 font-semibold">🌱 Transition</span>
          </div>
          <p class="text-slate-600">Redressement, Repousse irréversible en frontière (sans texte), Ratissage et tour suivant.</p>
        </a>
      </div>

      <!-- BASCULEMENT ACTE 1 -> ACTE 2 -->
      <div class="rounded-2xl border-2 border-forest-300 bg-gradient-to-r from-amber-50/70 via-white to-rose-50/70 p-4 text-xs">
        <div class="font-bold uppercase tracking-wider text-forest-900 mb-2">
          🎭 Le basculement en 2 Actes — Retourner seule la bandelette d’Acte au début du Tour 5
        </div>
        <div class="grid grid-cols-1 md:grid-cols-11 gap-2 items-center">
          <div class="md:col-span-5 bg-white/90 border border-amber-200 rounded-xl p-3">
            <div class="font-bold text-amber-950 text-sm mb-1">Acte 1 · Tours 1 à 4 (Face A)</div>
            <p class="text-slate-700"><strong>Rangs 1–3 : ⚡ Mode Charge</strong> · <strong>Rangs 4–6 : 🔥 Mode Assaut</strong></p>
            <p class="text-slate-500 mt-1">La forêt se prépare et déploie ses tuiles ; aucune fin anticipée ne se déclenche durant l’Acte 1.</p>
          </div>
          <div class="md:col-span-1 text-center font-bold text-forest-800 text-base py-1">
            ↻<br><span class="text-[10px] uppercase tracking-wider">Tour 5</span>
          </div>
          <div class="md:col-span-5 bg-white/90 border border-rose-200 rounded-xl p-3">
            <div class="font-bold text-rose-950 text-sm mb-1">Acte 2 · Tours 5 à 8 (Face B)</div>
            <p class="text-slate-700"><strong>Rangs 1–3 : 🔥 Mode Assaut</strong> · <strong>Rangs 4–6 : ⚡ Mode Charge</strong></p>
            <p class="text-slate-500 mt-1">Les rangs 1–3 libèrent la puissance rouge accumulée, et les deux victoires anticipées (Sommeil et Éveil « La Forêt tient ») s’ouvrent aux Tours 5 à 7 !</p>
          </div>
        </div>
      </div>

      <!-- LES 4 LOIS PHYSIQUES PERMANENTES -->
      <div class="rounded-2xl border-2 border-forest-800/20 bg-forest-50/60 p-5 space-y-3.5">
        <div>
          <span class="brique-badge">Règles d’or du plateau</span>
          <h3 class="text-xl font-bold text-forest-950 mt-1.5">Les 4 Lois Physiques permanentes</h3>
          <p class="text-xs text-slate-600 mt-0.5">Ces quatre lois s’appliquent à chaque instant et tranchent immédiatement tous les cas particuliers sur la roue.</p>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs text-slate-700">
          <div class="livret-law-card space-y-1.5">
            <div class="font-bold text-sm text-forest-950">Loi 1 · Parcelle &amp; Saut radial des Routes</div>
            <p>
              Le mot <strong>parcelle</strong> désigne exclusivement une case de forêt contenant encore au moins 1 Arbre debout ou 1 Souche : une <strong>Route Forestière</strong> n’est plus une parcelle. Le long d’un rayon, toute Route Forestière est franchie par <strong>saut radial</strong> (pour viser <em>Devant</em> ou <em>Derrière</em>, avancer, Reculer ou déployer un Insecte — y compris si la frappe vient de créer une Route), mais reste infranchissable latéralement hors pouvoir explicite de tuile.
            </p>
          </div>

          <div class="livret-law-card space-y-1.5" data-inv="INV-09">
            <div class="font-bold text-sm text-forest-950">Loi 2 · Posture Debout/Couché, Piège personnel &amp; Croc</div>
            <p>
              Chaque rayon dispose d’<strong>1 unique Piège personnel</strong> autonome (max 1 par parcelle : bloque seul 1 frappe sans consommer les pions présents, allume <em>Piégeage</em> et regagne la réserve du rayon). Le <strong>Croc</strong> des Reptiles peut cohabiter avec lui et pare <strong>en premier</strong>. En Parade classique, les Défenseurs de la parcelle se <strong>couchent sur place</strong> (ils continuent néanmoins de tenir la parcelle contre une 2<sup>e</sup> frappe ce tour). En fin d’attaques, toute parcelle sans machine portant <strong>≥ 2 Défenseurs encore debout</strong> permet de poser le <strong>Piège d’accalmie</strong> disponible du rayon.
            </p>
          </div>

          <div class="livret-law-card space-y-1.5" data-inv="INV-08">
            <div class="font-bold text-sm text-forest-950">Loi 3 · Ratissage sur la dernière parcelle survivante</div>
            <p>
              Au ménage, toute machine mobile terminant sur la <strong>dernière parcelle survivante</strong> de son rayon (la parcelle non devenue Route Forestière la plus proche du cœur) glisse son jeton Machine sous elle (hors sac), conserve tous ses jetons Puissance et reçoit <strong>+1 jeton Rouge physique</strong> (convertible en Bleu). Elle agit après les rangs 1–6 en <strong>Assaut permanent</strong> sur place, immobile (hors Twist <em>L’Anaconda vert</em>), rend sa parcelle ciblée avant frappe et tourne à <strong>90°</strong> sur place jusqu’au ménage si elle est Étouffée.
            </p>
          </div>

          <div class="livret-law-card space-y-1.5" data-inv="INV-14">
            <div class="font-bold text-sm text-forest-950">Loi 4 · Zéro écrasement hors Route &amp; Vidage sur Route</div>
            <p>
              Déplacer une machine sur une parcelle laisse Nids, Insectes, Pièges, Croc et jeton Duel <strong>intacts</strong>. Seule la création d’une <strong>Route Forestière</strong> (0 Arbre et 0 Souche) vide la case : tout Nid retourne côté Recto sur sa frontière d’origine (reconstructible), les Défenseurs reviennent en main, et Piège, Croc, Insectes et Duel retournent en réserve. Toute machine sur la case rasée se replie sur la 1<sup>re</sup> parcelle vers la bordure (sinon vers le cœur, ou quitte le plateau si le rayon est 100 % Routes). Le <strong>saut radial</strong> standard des Routes s’applique partout (sauf blocage pré-frappe d’un Défenseur debout sur Route via <em>Le Tapir</em>).
            </p>
          </div>
        </div>
      </div>

      <!-- LES 8 VERBES DU CŒUR -->
      <div id="bloc-huit-verbes" class="rounded-2xl border-2 border-emerald-300 bg-emerald-50/60 p-5 space-y-3">
        <div>
          <span class="brique-badge bg-emerald-100 text-emerald-950 border-emerald-300">Lexique officiel des cartes</span>
          <h3 class="text-xl font-bold text-forest-950 mt-1.5">Les 8 Verbes du Cœur</h3>
          <p class="text-xs text-slate-600 mt-0.5">Huit raccourcis uniformes définis une fois pour toutes et employés à l’identique sur les 30 Tuiles de Synergie :</p>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-2.5 text-xs text-slate-700">
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-sky-900 mb-1">1. 🔵 Refroidir</div>
            <p>Retournez <strong>1 jeton Rouge existant</strong> d’une machine (mobile ou Ratissage) sur sa face <strong>Bleu Surchauffe</strong> (−1 en tous modes ; zéro Bleu à sec hors Twist <em>Le Serpent Corail</em>).</p>
          </div>
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-purple-900 mb-1">2. 🌀 Altérer</div>
            <p>Posez <strong>1 jeton d’Altération</strong> (réserve Entités) sur une machine mobile qui n’en porte pas encore (max 1 par mobile ; jamais en Ratissage).</p>
          </div>
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-amber-900 mb-1">3. ⏪ Reculer</div>
            <p>Déplacez une machine mobile d’<strong>1 parcelle vers la bordure</strong> en sautant les Routes (sans sortir du plateau ; sans effet en Ratissage hors Twist <em>L’Anaconda vert</em>).</p>
          </div>
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-rose-900 mb-1">4. 🚫 Étouffer</div>
            <p>Neutralisez toute l’activation restante d’une machine : jeton mobile incliné à <strong>90° + dé retiré</strong> de la Réglette, ou Ratissage tourné à 90° sur place jusqu’au ménage.</p>
          </div>
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-emerald-900 mb-1">5. 💥 Semer au sac</div>
            <p>Glissez <strong>1 jeton disponible</strong> (<em>Écaille</em> de la réserve Reptiles ou <em>Sabotage</em> du Dépôt) dans le sac opaque sans allumer d’icône.</p>
          </div>
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-indigo-900 mb-1">6. ⬅️ Glisser un Rêve</div>
            <p>Déplacez une tuile Rêve vers un rang libre de Rêve de la Réglette 1–6 avec ses Défenseurs dans leur posture actuelle (sans déplacer les Insectes).</p>
          </div>
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-teal-900 mb-1">7. 🧍 Relever</div>
            <p>Remettez <strong>debout</strong> un Défenseur <strong>couché</strong> (combattant en forêt, rêveur sur Rêve résolu, ou bâtisseur/saboteur couché <em>en attente</em>).</p>
          </div>
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-orange-900 mb-1">8. ↻ Redresser</div>
            <p>Remettez <strong>droit</strong> un Gardien <strong>incliné à 90°</strong> sur la Piste-horloge (lui offrant une seconde activation potentielle ce tour si son icône se rallume).</p>
          </div>
        </div>
      </div>

      <!-- BIJECTION LEXICALE & GOUVERNANCE UNITAIRE -->
      <div class="grid grid-cols-1 md:grid-cols-2 gap-3.5 text-xs">
        <div class="callout-principe">
          <div class="callout-title">📖 Un mot = un seul sens (Lexique clair)</div>
          <ul class="list-disc pl-4 space-y-1 mt-1">
            <li><strong>Rayon</strong> = la piste de forêt d’un joueur (5 parcelles gravées 1-2-2-3-3).</li>
            <li><strong>Rang (1 à 6)</strong> = un emplacement de la <em>Réglette des Tactiques</em>.</li>
            <li><strong>Icône</strong> = une des 6 cases de la <em>Piste-horloge</em> (Aube : Sabotage, Rêve, Insecte | Bataille : Piégeage, Parade, Alerte).</li>
            <li><strong>Parcelle</strong> = une case de forêt non devenue <em>Route Forestière</em>.</li>
            <li><strong>Debout / Couché</strong> = posture d’un Défenseur (seuls les Défenseurs debout créent un <em>Piège d’accalmie</em> ou activent un Rêve).</li>
          </ul>
        </div>
        <div class="callout-principe" data-inv="INV-18">
          <div class="callout-title">✨ Règle d’or — Gouvernance unitaire &amp; ordre fixe sans vote</div>
          <p class="mt-1">
            <strong>Zéro vote</strong> collectif ni débat interminable : chaque <strong>Tuile de Synergie</strong> (Gardien, Rêve ou Nid) est décidée exclusivement par son <strong>Peuple d’origine</strong>, la pose du <strong>Piège d’accalmie</strong> appartient au <strong>propriétaire du rayon</strong>, le bonus du Dépôt à 3 joueurs est tranché par le <strong>2nd poseur</strong>, et tout passage simultané entre rayons suit l’ordre fixe <strong>Mammifères, Reptiles, Humains, Entités, Insectes, Oiseaux</strong> (Abatteuse avant Bulldozer sur un même rayon).
          </p>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- SECTION 3 : DÉROULÉ D'UN TOUR EN 6 ÉTAPES FLUIDES                   -->
    <!-- =================================================================== -->
    <section id="sec-deroule" class="mb-10 scroll-mt-24 space-y-5">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        3. Déroulé d’un Tour en 6 étapes fluides
      </h2>

      <!-- ÉTAPE 1 : BANDELETTE, PIOCHE AU SAC & 2 DÉS SECRETS -->
      <div id="brique-preparation" class="brique-card scroll-mt-24 space-y-3">
        <div class="brique-header">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge">Étape 1</span>
            <h3 class="text-lg font-bold text-forest-950">Bandelette d’Acte, Pioche au Sac &amp; 2 Dés secrets</h3>
          </div>
          <span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-700">🤫 Paravents fermés</span>
        </div>

        <ol class="space-y-2.5 text-sm text-slate-700 list-decimal pl-5">
          <li>
            <strong>Passage à l’Acte 2 (début du Tour 5 uniquement) :</strong> retournez uniquement la <strong>bandelette d’Acte</strong> sous la Réglette sur sa <strong>Face B</strong> (rangs 1–3 en <em>Mode Assaut</em>, rangs 4–6 en <em>Mode Charge</em>). Rêves et Insectes sur la Réglette ne bougent pas.
          </li>
          <li>
            <strong>Pioche secrète dans le sac opaque (Oiseau toujours en dernier) :</strong> chaque joueur pioche secrètement <strong>1 jeton</strong> dans le sac opaque. L’<strong>Oiseau se sert toujours en dernier</strong> : il regarde jusqu’à <strong>2 jetons</strong> du sac, en garde 1 et <strong>remet le second dans le sac</strong>. Les jetons restés dans le sac ne sont jamais consultés.
            <div class="mt-1 text-xs text-slate-600">
              <em>En cas d’extrême pénurie (&lt; N jetons dans le sac) :</em> servez par ordre croissant du nombre de machines en Ratissage sur le rayon, puis du nombre d’Arbres debout sur le rayon, puis dans l’ordre fixe <strong>Mammifères, Reptiles, Humains, Entités, Insectes</strong> (l’Oiseau restant toujours en dernier).
            </div>
          </li>
          <li>
            <strong>Lancer universel des 2 dés standards :</strong> sous paravent fermé, <strong>tous les joueurs lancent leurs 2 dés standards 1–6</strong>, même sur Sabotage ou Écaille (jet ignoré pour empêcher toute <strong>fuite sonore</strong>). Sur un jeton Machine, l’<strong>Oiseau</strong> choisit librement lequel de ses 2 dés il retient ; tous les autres Peuples retiennent le <strong>plus petit</strong>. Le second dé reste intact sous le paravent comme <strong>dé écarté</strong> (il sera révélé à l’ouverture et gardé visible devant son porteur jusqu’au ménage).
          </li>
        </ol>

        <div class="callout-principe">
          <div class="callout-title">✨ Règle d’or — Zéro fuite sonore</div>
          <p>En lançant tous les 2 mêmes dés standards ensemble, personne ne peut deviner à l’oreille qui a pioché un Sabotage ou une Écaille.</p>
        </div>
      </div>

      <!-- ÉTAPE 2 : POSE MUETTE DES 2 DÉFENSEURS -->
      <div id="brique-pose" class="brique-card scroll-mt-24 space-y-3">
        <div class="brique-header">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge">Étape 2</span>
            <h3 class="text-lg font-bold text-forest-950">Pose muette des 2 Défenseurs (Réflexion → Définitif)</h3>
          </div>
          <span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-700">🤫 Silence tactique absolu</span>
        </div>

        <p class="text-sm text-slate-700">
          Paravents toujours fermés et sans un mot, chaque joueur déploie ses <strong>2 pions Défenseurs</strong> debout en deux temps :
        </p>

        <ol class="space-y-3 text-sm text-slate-700 list-decimal pl-5">
          <li>
            <strong>1<sup>er</sup> temps en temps réel libre (posé directement face <em>Définitif</em>) :</strong> sans ordre de tour, chacun pose à son rythme son premier pion face <strong>Définitif</strong> sur l’une des destinations suivantes :
            <ul class="list-disc pl-5 mt-1 space-y-0.5 text-slate-600 text-xs sm:text-sm">
              <li>une parcelle de <strong>son propre rayon</strong> (ou d’un rayon allié si son rayon est 100 % Routes ; le <em>Tambour</em> des Humains accède à tout rayon dès ce 1<sup>er</sup> temps) ;</li>
              <li>une tuile non construite de <strong>ses 2 frontières</strong> (interdit si son emplacement d’accueil sur le plateau est indisponible) ;</li>
              <li ${_livretModAttrs('REVES', showReves, '')}>un <strong>Rêve</strong> présent sur la Réglette ;</li>
              <li>une place libre du <strong>Dépôt de Sabotage</strong> (s’il porte au moins 1 jeton Sabotage).</li>
            </ul>
          </li>
          <li>
            <strong>Temps suivant global (posé face <em>Réflexion</em> → validé face <em>Définitif</em>) :</strong> chaque joueur place son autre pion face <strong>Réflexion</strong> sur <strong>toute parcelle</strong> du plateau, toute tuile constructible autour de la table, <span ${_livretModAttrs('REVES', showReves, '')}>tout Rêve en piste</span> ou une place libre du <strong>Dépôt de Sabotage</strong>. Tant qu’il reste face <em>Réflexion</em>, vous pouvez l’ajuster librement (ainsi que le <em>Duel</em> des Mammifères ou la <em>Vigie</em> des Oiseaux). Retourner votre pion sur <strong>Définitif</strong> est irréversible et fige simultanément votre jeton <em>Duel</em> ou votre <em>Vigie</em>. Dès que <strong>N − 1 joueurs</strong> ont validé, le dernier joueur dispose d’au plus <strong>1 ultime ajustement</strong> avant de valider.
          </li>
        </ol>

        <div class="callout-gardefou space-y-2" data-inv="INV-15">
          <div class="callout-title">🛡️ Garde-fous de légalité, attente &amp; bonus 3 joueurs</div>
          <p>
            <strong>Zéro coup stérile :</strong> il est strictement interdit de poser sur une tuile actuellement <strong>impossible à placer</strong> sur le plateau (par exemple un Gardien dont l’icône est déjà occupée, ou un Nid sans parcelle libre) ou sur un <strong>Dépôt de Sabotage</strong> vide (0 Sabotage restant).
          </p>
          <p>
            <strong>Sort des bâtisseurs et saboteurs :</strong> sitôt résolus à l’étape suivante, bâtisseurs et saboteurs sont couchés <strong>en attente</strong> devant leurs propriétaires — sauf sur une table à <strong>3 joueurs</strong>, où construire une tuile libère immédiatement 1 des 2 bâtisseurs debout sur l’un des 2 rayons de cette frontière, et compléter le Dépôt à 2 Défenseurs permet au <strong>2nd poseur</strong> de placer son pion debout sur une parcelle de son propre rayon.
          </p>
        </div>

        <div class="callout-exemple">
          <div class="callout-title">💡 Exemple concret — Lecture silencieuse autour de la table</div>
          <p>
            Vous avez pioché un Sabotage ou une machine dangereuse derrière votre paravent : en posant au 1<sup>er</sup> temps votre Défenseur sur le <em>Dépôt de Sabotage</em> ou en laissant 2 Défenseurs debout sur une parcelle protégée, vos alliés comprennent sans un mot si vous préparez un Sabotage au sac ou un <em>Piège d’accalmie</em>.
          </p>
        </div>
      </div>

      <!-- ÉTAPE 3 : CONSTRUCTIONS, DÉPÔT DE SABOTAGE & FIL D'OUVERTURE -->
      <div id="brique-ouverture-reves" class="brique-card scroll-mt-24 space-y-3.5">
        <div class="brique-header">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge">Étape 3</span>
            <h3 class="text-lg font-bold text-forest-950">Constructions, Dépôt de Sabotage &amp; Fil d’ouverture (1 → 4)</h3>
          </div>
          <span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">🗣️ Paravents ouverts · Parole libre</span>
        </div>

        <div id="brique-depot-sabotage" class="rounded-xl border border-emerald-200 bg-emerald-50/50 p-3.5 space-y-2.5 text-xs sm:text-sm text-slate-700">
          <div class="font-bold text-forest-950">1. Avant l’ouverture des paravents — Constructions &amp; Dépôt de Sabotage</div>
          <ul class="list-disc pl-5 space-y-1.5">
            <li>
              <strong>Constructions obligatoires (2 Défenseurs sur une tuile, dans l’ordre M, R, H, E, I, O entre Peuples) :</strong>
              <span ${_livretModAttrs('GARDIENS', showGardiens, '')}><strong>Gardien</strong> posé droit sur son icône libre (sur une passerelle à 2 icônes, son Peuple d’origine choisit l’icône libre d’accueil) ;</span>
              <span ${_livretModAttrs('REVES', showReves, '')}><strong>Rêve</strong> posé sur le rang libre de Rêve le plus à droite (<code>6, 5…</code>) sans déplacer les Insectes ;</span>
              <span ${_livretModAttrs('ESSAIM', showEssaim, '')}><strong>Nid</strong> posé sur une parcelle sans machine ni autre Nid de l’un des 2 rayons de sa frontière.</span>
              Ses 2 bâtisseurs sont couchés <strong>en attente</strong> devant leurs propriétaires — <span class="dyn-span"><strong>sauf à 3 joueurs</strong></span>, où le gouverneur de la tuile place immédiatement <strong>1 des 2 bâtisseurs debout</strong> sur une parcelle de l’un des 2 rayons de cette frontière.
            </li>
            <li>
              <strong>Dépôt de Sabotage (2 places · pile finie de 4 Sabotages) :</strong> si les 2 places du Dépôt sont occupées, <strong>Semez au sac 1 Sabotage du Dépôt</strong> (sans allumer l’icône <em>Sabotage</em>), défaussez tout Insecte présent au Dépôt (<em>Le Singe-Capucin</em>) et couchez les saboteurs <strong>en attente</strong> — <span class="dyn-span"><strong>sauf à 3 joueurs</strong></span> lorsque 2 Défenseurs occupent le Dépôt, où le <strong>2nd poseur</strong> place aussitôt son pion <strong>debout</strong> sur une parcelle de son propre rayon. <em>(Un Défenseur isolé à 1/2 sur une tuile ou au Dépôt reste sans effet jusqu’au ménage ; un Insecte seul à 1/2 au Dépôt y demeure d’un tour sur l’autre.)</em>
            </li>
          </ul>
        </div>

        <div data-inv="INV-13" class="space-y-2 text-sm text-slate-700">
          <p>
            <strong>2. Ouverture des paravents &amp; Fil d’ouverture imprimé (1 → 4) :</strong> tous les paravents s’ouvrent ! Révélez vos jetons piochés et vos <strong>dés écartés</strong> (gardés visibles devant chaque porteur), placez les dés retenus des machines mobiles sur les rangs <code>1–6</code> de la Réglette, puis résolvez dans cet ordre strict :
          </p>
          <ol class="list-decimal pl-5 space-y-2 text-xs sm:text-sm">
            <li>
              <strong>Altérations :</strong> retirez l’<strong>Altération</strong> de chaque machine mobile révélée qui en porte une (rendue à la réserve Entités) ; elle <strong>Recule</strong> d’1 parcelle et est <strong>Étouffée</strong> (jeton incliné à 90°, dé retiré).
            </li>
            <li>
              <strong>Sabotages &amp; Écailles (un par un, dans l’ordre M, R, H, E, I, O) :</strong> chacun allume l’icône <strong>Sabotage</strong>. Un <em>Sabotage ordinaire</em> vise 1 machine du rayon du tireur ou d’un rayon voisin : si elle porte ≥ 1 Rouge (mobile ou Ratissage), <strong>Refroidissez-la</strong> ; sinon, si elle est mobile, faites-la <strong>Reculer</strong> d’1 parcelle. Une <em>Écaille</em> permet aux Reptiles de poser ou déplacer le <strong>Croc</strong> sur n’importe quelle parcelle du plateau.
            </li>
            <li ${_livretModAttrs('ESSAIM', showEssaim, '')}>
              <strong>Déviations d’Insectes ±1 (une par une, au plus 1 déviation par machine mobile et par tour) :</strong> les Insectes peuvent défausser 1 Insecte situé sur le rang d’une machine mobile active pour décaler son dé de <strong>−1 ou +1 rang</strong> (entre 1 et 6), allumant l’icône <strong>Insecte</strong> à chaque déviation.
            </li>
            <li ${_livretModAttrs('REVES', showReves, '')}>
              <strong>Rêves défendus (toujours celui portant ≥ 1 Défenseur debout le plus à gauche) :</strong> tant qu’il existe au moins un Rêve portant un Défenseur debout (y compris si un relais du <em>Tambour</em> vient d’y poser un Défenseur debout), prenez le <strong>plus à gauche</strong> : son Peuple d’origine choisit de 0 jusqu’à 1 machine mobile active de ce rang par Défenseur debout pour l’<strong>Étouffer</strong> (90° + dé retiré), résout intégralement le pouvoir du Rêve, applique le glissement du <strong>Chant</strong> s’il y figure et qu’il ne reste aucune machine mobile active sur ce rang (même à 0 machine étouffée), couche ses Défenseurs à plat (<strong>couchés</strong>, sauf bond debout du <em>Chamane-Jaguar</em>), puis allume l’icône <strong>Rêve</strong>.
            </li>
          </ol>
        </div>
      </div>

      <!-- ÉTAPE 4 : PRODUCTION DES NIDS DE L'ESSAIM -->
      <div id="brique-nids-production" ${_livretModAttrs('ESSAIM', showEssaim, 'brique-card brique-card-lime scroll-mt-24 space-y-3')}>
        <div class="brique-header border-lime-200">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge bg-lime-100 text-lime-950 border-lime-300">Étape 4 · Module Essaim</span>
            <h3 class="text-lg font-bold text-lime-950">Production des Nids de l’Essaim (uniquement si les Insectes jouent)</h3>
          </div>
          <span class="px-2.5 py-0.5 rounded-full text-xs font-semibold ${tableEssaimActif ? 'bg-lime-200 text-lime-950' : 'bg-slate-200 text-slate-600'}">
            ${tableEssaimActif ? '🐜 Actif sur votre table' : '🐜 Actif uniquement avec les Insectes'}
          </span>
        </div>

        <ol class="space-y-2 text-sm text-slate-700 list-decimal pl-5">
          <li>
            <strong>Production directe (+1 / +2 Insectes) :</strong> dans l’ordre choisi par le joueur Insectes, chaque Nid portant <strong>au moins 1 Défenseur</strong> (les Défenseurs sur le Nid gardent leur posture debout !) produit <strong>+1 Insecte</strong> (si 0–1 Insecte présent sur sa parcelle) ou <strong>+2 Insectes</strong> (si ≥ 2 présents).
          </li>
          <li>
            <strong>Pose immédiate, pouvoir propre &amp; icône Insecte :</strong> chaque Insecte créé est aussitôt posé au choix sur ce Nid, sur une parcelle adjacente de son rayon (saut radial des Routes) ou — si ce Nid occupe la <strong>dernière parcelle survivante</strong> de son rayon (ou via <em>La Souche-lanterne</em>) — sur un <strong>rang 1–6</strong> de la Réglette. Résolvez ensuite le pouvoir propre du Nid, puis allumez l’icône <strong>Insecte</strong>.
          </li>
        </ol>
      </div>

      <!-- ÉTAPE 5 : ATTAQUES, PIÈGES D'ACCALMIE & TEST DE FIN -->
      <div id="brique-attaques-piegeages" class="brique-card scroll-mt-24 space-y-4">
        <div class="brique-header">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge">Étape 5</span>
            <h3 class="text-lg font-bold text-forest-950">Attaques (1 → 6 puis Ratissages), Pièges d’accalmie &amp; Test de Fin</h3>
          </div>
          <span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-rose-100 text-rose-800">⚔️ Rangs 1 → 6 puis Ratissage</span>
        </div>

        <p class="text-sm text-slate-700">
          Résolvez les dés restants sur les rangs <strong>1 à 6</strong> (dans l’ordre fixe <strong>M, R, H, E, I, O</strong> entre rayons et Abatteuse avant Bulldozer sur un même rayon ; chaque dé quitte la Réglette sitôt résolu), puis toutes les machines en <strong>Ratissage</strong> non Étouffées (dans le même ordre). Si la frappe ou l’avancée prévue d’une machine tente de sauter une Route gardée par un Défenseur debout (<em>Le Tapir</em>), toute l’activation est annulée avant toute frappe (0 dégât, 0 Rouge, 0 avancée, 0 icône, marqueur de Tour laissé droit) et ce Défenseur se couche sur la Route.
        </p>

        <div class="bg-amber-50/70 border border-amber-300 rounded-xl p-3.5 space-y-1.5 text-xs sm:text-sm text-slate-800" data-inv="INV-07">
          <div class="font-bold text-amber-950">1. Formule unifiée du Seuil de Parade</div>
          <p class="font-medium">
            <strong>Seuil de Parade</strong> = <strong>chiffre gravé de la parcelle</strong> (<span class="dyn-span">${dotationStr}</span>)
            <strong>+ Rouges</strong> <em>(en Mode Assaut et Ratissage uniquement ; ignorés en Mode Charge)</em>
            <strong>− Bleus Surchauffe</strong> <em>(actifs dans tous les modes : Mode Charge, Mode Assaut et Ratissage)</em>,
            <strong>minimum 1</strong> et zéro modificateur de rang.
          </p>
        </div>

        <div class="bg-slate-50 border border-slate-200 rounded-xl p-3.5 space-y-2 text-xs sm:text-sm text-slate-700">
          <div class="font-bold text-forest-900">2. Chaîne des parades sur une parcelle réelle</div>
          <ol class="list-decimal pl-5 space-y-1.5">
            <li><strong>Croc (Reptiles) :</strong> pare seul 1 frappe, allume <strong>Piégeage</strong>, retourne en réserve Reptiles (Défenseurs et Insectes intacts).</li>
            <li><strong>Piège personnel du rayon :</strong> pare seul 1 frappe, allume <strong>Piégeage</strong>, retourne dans la réserve personnelle de son rayon (Défenseurs et Insectes intacts).</li>
            <li><strong>Parade classique :</strong> si <code>Défenseurs (debout ou déjà couchés)${showEssaim ? ' + Insectes' : ''} ≥ Seuil de Parade</code>, <span ${_livretModAttrs('ESSAIM', showEssaim, '')}>défaussez <code>max(0, Seuil − Défenseurs)</code> Insectes,</span> <strong>couchez à plat sur place tous les Défenseurs de la parcelle</strong> (sauf <em>Le Jaguar</em> ; couchés, ils continuent de tenir la parcelle contre une 2<sup>e</sup> frappe ce tour !), et allumez <strong>Parade</strong> (0 Insecte défaussé) <span ${_livretModAttrs('ESSAIM', showEssaim, '')}>ou <strong>Insecte</strong> (≥ 1 Insecte défaussé)</span>.</li>
          </ol>
          <p class="text-xs text-slate-600">
            <strong>Duel unifié (Mammifères) :</strong> toute frappe parée ou piégée par n’importe quel moyen sur la parcelle du <em>Duel</em> le retourne aussitôt sur <strong>Territoire tenu</strong> (interdit uniquement les avancées vers le cœur des rangs 3 et 6, sans bloquer les Reculs). Seule une frappe ni parée ni piégée (ou la création d’une Route) le renvoie en réserve.
          </p>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
          <div class="bg-white border border-slate-200 rounded-xl p-3.5 space-y-1">
            <div class="font-bold text-slate-900">🪓 Frappe ni parée ni piégée</div>
            <ul class="list-disc pl-4 space-y-1 text-slate-700">
              <li><strong>Abatteuse :</strong> retourne <strong>tous les Arbres debout</strong> de la parcelle en Souches (ne touche jamais aux Souches).</li>
              <li><strong>Bulldozer :</strong> retourne 1 Arbre debout en Souche puis retire toutes les Souches (0 Arbre et 0 Souche → <strong>Route Forestière</strong>).</li>
              <li><strong>Charge, Marqueur de Tour &amp; Alerte :</strong> ajoutez <strong>+1 Rouge</strong> en <em>Mode Charge</em> ; aux <strong>Tours 5–7</strong>, <strong>inclinez le marqueur de Tour à 90°</strong> s’il était encore droit ; puis allumez <strong>Alerte</strong>.</li>
            </ul>
          </div>
          <div class="bg-white border border-slate-200 rounded-xl p-3.5 space-y-1.5">
            <div>
              <span class="font-bold text-emerald-900">🪤 3. Pièges d’accalmie (fin d’attaques) :</span>
              sur chaque rayon dont l’unique <strong>Piège personnel</strong> est disponible en réserve, s’il existe au moins une parcelle <strong>sans aucune machine</strong> portant <strong>au moins 2 Défenseurs encore debout</strong> (Insectes comptés sur <em>L’Entonnoir des Fourmis-lions</em>), le propriétaire du rayon y pose son Piège personnel.
            </div>
            <div>
              <span class="font-bold text-indigo-900">➡️ Avancée (rangs 3 et 6) :</span>
              après une frappe réelle sur <em>Devant (+ avancée)</em>, la machine avance d’1 parcelle vers le cœur par saut radial des Routes (sauf blocage par <em>Territoire tenu</em> ou Défenseur sur Route via <em>Le Tapir</em>).
            </div>
          </div>
        </div>
      </div>

      <!-- ÉTAPE 6 : MÉNAGE & REPOUSSE EN FRONTIÈRE -->
      <div id="brique-menage" class="brique-card scroll-mt-24 space-y-3" data-inv="INV-12">
        <div class="brique-header">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge">Étape 6</span>
            <h3 class="text-lg font-bold text-forest-950">Ménage &amp; Repousse en frontière (Tours 1 à 7 si la partie continue)</h3>
          </div>
          <span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-700">🌱 Transition</span>
        </div>

        <ol class="space-y-2 text-sm text-slate-700 list-decimal pl-5">
          <li><strong>Retours &amp; redressements :</strong> reprenez en main tous les Défenseurs ; redressez droits tous les Gardiens inclinés sur la Piste-horloge et remettez droites les machines en Ratissage Étouffées à 90° (les Insectes sur parcelles, rangs 1–6 ou Dépôt 1/2, ainsi que la <em>Vigie</em> sur son rayon ou son rang, restent en place).</li>
          <li><strong>Repousse volontaire en frontière :</strong> chaque joueur peut choisir <strong>au plus 1 tuile construite</strong> gouvernée par son Peuple (Gardien, Rêve ou Nid), la retirer du plateau (en laissant sur place les éventuels Insectes d’un Nid) et la reposer <strong>irréversiblement sur sa frontière d’origine, retournée sur sa face Repousse purement visuelle sans texte</strong> (<code>[1]</code>, <code>[2]</code> ou <code>[1+1]</code> partagé). Retourner un Rêve en Repousse n’interdit jamais le Sommeil par principe, mais retire cette tuile de la Réglette (de même qu’un Gardien retiré quitte la Piste-horloge).</li>
          <li><strong>Passage en Ratissage :</strong> toute machine mobile terminant sur la <strong>dernière parcelle survivante</strong> de son rayon glisse son jeton Machine sous elle (hors sac) et gagne <strong>+1 jeton Rouge physique</strong>.</li>
          <li><strong>Remise au sac &amp; Tour suivant :</strong> remettez tous les jetons révélés ce tour dans le sac opaque et avancez le <strong>marqueur de Tour</strong> sur la case suivante <strong>en le redressant droit</strong>.</li>
        </ol>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- SECTION 4 : LES 3 MODULES DE FAMILLES & FINS DE PARTIE              -->
    <!-- =================================================================== -->
    <section id="sec-modules" class="mb-10 scroll-mt-24 space-y-5">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        4. Les 3 Modules de Familles &amp; Fins de Partie
      </h2>

      <!-- MODULE GARDIENS & ÉVEIL -->
      <div id="brique-gardiens-eveil" ${_livretModAttrs('GARDIENS', showGardiens, 'brique-card brique-card-amber scroll-mt-24 space-y-3.5')}>
        <div class="brique-header border-amber-200">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge bg-amber-100 text-amber-950 border-amber-300">Module Gardiens</span>
            <h3 class="text-lg font-bold text-amber-950">Piste-horloge &amp; Éveil « La Forêt tient » (🐆 Mammifères, 🦎 Reptiles, 🦜 Oiseaux)</h3>
          </div>
          <span class="px-2.5 py-0.5 rounded-full text-xs font-bold ${tableGardiensActif ? 'bg-amber-200 text-amber-950' : 'bg-slate-200 text-slate-600'}">
            ${tableGardiensActif ? `Seuil d’Éveil : ≥ ${tableEveilTarget} Gardiens (A + 1)` : 'Inactif sur votre table'}
          </span>
        </div>

        <p class="text-sm text-slate-700">
          ${tableGardiensActif
            ? `<span class="dyn-span">Votre table compte <strong>${tableNbAnimaux} Peuple(s) Animal Sauvage</strong> (${tableEveilPool} Gardiens disponibles). Aux Tours 5 à 7 (Acte 2), vous remportez l’<strong>Éveil « La Forêt tient »</strong> dès qu’au moins <strong>${tableEveilTarget} Gardiens</strong> (formule <strong>A + 1</strong>) sont présents sur la <strong>Piste-horloge</strong> ET que le <strong>marqueur de Tour est resté droit</strong>.</span>`
            : '<span class="dyn-span">Condition inactive dans cette partie (aucun Peuple Animal Sauvage autour de la table).</span>'}
        </p>

        <ul class="space-y-2 text-sm text-slate-700 list-disc pl-5">
          <li><strong>Piste-horloge directe (une seule face de pouvoir) :</strong> 11 Gardiens ont une icône fixe, et 4 Gardiens passerelles choisissent entre 2 icônes libres (<em>Aube | Bataille</em>) à leur construction. Maximum 1 Gardien par icône.</li>
          <li><strong>Inclinaison à 90° :</strong> à la 1<sup>re</sup> activation de son icône, le Gardien droit applique son pouvoir puis s’incline à <strong>90°</strong> jusqu’au ménage (1 activation max par tour, sauf s’il est <em>Redressé</em> par <em>L’Ara rouge</em>).</li>
        </ul>

        <div>
          <h4 class="text-xs font-bold uppercase tracking-wider text-amber-900 mb-2">Les 6 icônes de la Piste-horloge (de gauche à droite)</h4>
          <div class="overflow-x-auto border border-amber-200 rounded-xl bg-white">
            <table class="w-full text-xs text-left border-collapse">
              <thead class="bg-amber-900 text-white">
                <tr>
                  <th class="p-2 w-32">Icône</th>
                  <th class="p-2 w-28">Temps</th>
                  <th class="p-2">Condition exacte d’allumage</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-amber-100 text-slate-700">
                <tr>
                  <td class="p-2 font-bold text-amber-950">💥 Sabotage</td>
                  <td class="p-2">Aube (Ouverture)</td>
                  <td class="p-2">Révélation d’un jeton <strong>Sabotage</strong> ordinaire ou d’une <strong>Écaille</strong> à l’ouverture.</td>
                </tr>
                <tr ${_livretModAttrs('REVES', showReves, '')}>
                  <td class="p-2 font-bold text-amber-950">🌙 Rêve</td>
                  <td class="p-2">Aube (Ouverture)</td>
                  <td class="p-2">Résolution d’un <strong>Rêve défendu</strong> à l’ouverture (même à 0 machine étouffée).</td>
                </tr>
                <tr ${_livretModAttrs('ESSAIM', showEssaim, '')}>
                  <td class="p-2 font-bold text-amber-950">🐜 Insecte</td>
                  <td class="p-2">Aube / Bataille</td>
                  <td class="p-2">Déviation <strong>±1</strong> à l’ouverture, <strong>Production</strong> d’un Nid défendu, ou Parade classique consommant ≥ 1 Insecte. <em>(Inactif sans les Insectes.)</em></td>
                </tr>
                <tr>
                  <td class="p-2 font-bold text-amber-950">🪤 Piégeage</td>
                  <td class="p-2">Bataille (Attaques)</td>
                  <td class="p-2">Frappe parée par le <strong>Croc</strong> ou par un <strong>Piège personnel</strong>.</td>
                </tr>
                <tr>
                  <td class="p-2 font-bold text-amber-950">🛡️ Parade</td>
                  <td class="p-2">Bataille (Attaques)</td>
                  <td class="p-2">Parade classique réussie avec <strong>0 Insecte</strong> défaussé.</td>
                </tr>
                <tr>
                  <td class="p-2 font-bold text-amber-950">🚨 Alerte</td>
                  <td class="p-2">Bataille (Attaques)</td>
                  <td class="p-2">Frappe sur une parcelle réelle qui n’est <strong>ni parée ni piégée</strong> (aux Tours 5–7, incline simultanément le marqueur de Tour à 90°).</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- MODULE RÊVES & SOMMEIL -->
      <div id="brique-reves-sommeil" ${_livretModAttrs('REVES', showReves, 'brique-card brique-card-purple scroll-mt-24 space-y-3')}>
        <div class="brique-header border-purple-200">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge bg-purple-100 text-purple-950 border-purple-300">Module Rêves</span>
            <h3 class="text-lg font-bold text-purple-950">Rêves &amp; Sommeil du Contremaître (🏹 Humains, ✨ Entités Magiques)</h3>
          </div>
          <span class="px-2.5 py-0.5 rounded-full text-xs font-bold ${tableNbReves > 0 ? 'bg-purple-200 text-purple-950' : 'bg-slate-200 text-slate-600'}">
            ${tableNbReves > 0 ? `${tableNbReves} Rêves · Sommeil ${tableSommeilRangs}` : 'Inactif sur votre table'}
          </span>
        </div>

        <p class="text-sm text-slate-700">
          ${tableNbReves > 0
            ? `<span class="dyn-span">Votre table compte <strong>${tableNbReves} tuiles Rêve</strong>. En <strong>Acte 2 (Tours 5 à 7)</strong>, vous remportez le <strong>Sommeil du Contremaître</strong> dès que <strong>${tableSommeilRequis}</strong> occupent les <strong>${tableSommeilRangs}</strong> de la Réglette en fin d’attaques.</span>`
            : '<span class="dyn-span">Condition inactive dans cette partie (aucun Peuple Onirique autour de la table).</span>'}
        </p>

        <ul class="space-y-2 text-sm text-slate-700 list-disc pl-5">
          <li><strong>Pose à droite sans éjection :</strong> tout Rêve construit se pose sur le rang libre le plus à droite (<code>6, 5…</code>) sans déplacer les Insectes présents.</li>
          <li><strong>Résolution toujours la plus à gauche &amp; icône Rêve :</strong> à l’ouverture, on résout toujours le Rêve portant ≥ 1 Défenseur debout le <strong>plus à gauche</strong> (Étouffer de 0 jusqu’à 1 machine mobile active par Défenseur debout, pouvoir du Rêve, glissement du <em>Chant</em> si rang vide, coucher les Défenseurs, puis allumer <strong>Rêve</strong> même à 0 machine étouffée).</li>
          <li><strong>Sommeil harmonisé en Acte 2 :</strong> <strong>rangs 1–2</strong> (≥ 2 Rêves) avec 1 Peuple Onirique, ou <strong>rangs 1–2–3</strong> (3 Rêves) avec 2 Peuples Oniriques. Retourner un Rêve en <em>Repousse</em> ne bloque jamais le Sommeil par principe si suffisamment d’autres Rêves restent disponibles.</li>
        </ul>
      </div>

      <!-- MODULE ESSAIM -->
      <div id="brique-peuple-insectes" ${_livretModAttrs('ESSAIM', showEssaim, 'brique-card brique-card-lime scroll-mt-24 space-y-3.5')}>
        <div class="brique-header border-lime-200">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge bg-lime-100 text-lime-950 border-lime-300">Module Essaim</span>
            <h3 class="text-lg font-bold text-lime-950">Module Essaim (🐜 Insectes — Exclusif à ce Peuple)</h3>
          </div>
          <span class="px-2.5 py-0.5 rounded-full text-xs font-bold ${tableEssaimActif ? 'bg-lime-200 text-lime-950' : 'bg-slate-200 text-slate-600'}">
            ${tableEssaimActif ? 'Actif sur votre table' : 'Inactif sans les Insectes'}
          </span>
        </div>

        <p class="text-sm text-slate-700" data-inv="INV-17">
          <strong>Clôture stricte du Module Essaim :</strong> les jetons <strong>Insectes</strong> et les 5 Nids sont strictement exclusifs aux 10 tuiles des 5 frontières des Insectes et restent dans la <strong>boîte</strong> dès que ce Peuple ne joue pas (icône <em>Insecte</em> inactive). Quand les Insectes jouent, les Insectes n’occupent que la <strong>forêt</strong> et les <strong>rangs 1–6</strong> (plus le Dépôt via <em>Le Singe-Capucin</em> ; jamais la <strong>Piste-horloge</strong>). L’<strong>Amorçage natif</strong> fournit 1 Insecte de la réserve si 0 Insecte est en jeu lors d’un déplacement/prélèvement de tuile, et le <strong>Déménagement unifié</strong> d’un Nid emporte Défenseurs (dans leur posture) et Insectes de sa parcelle.
        </p>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-xs">
          <div class="bg-white border border-lime-200 rounded-xl p-3">
            <div class="font-bold text-lime-950 mb-1">1. 🍯 Production &amp; Icône</div>
            <p class="text-slate-700">Nid défendu = <code>+1</code> (0–1 présent) ou <code>+2</code> (≥ 2 présents), posés sur ce Nid, parcelle adjacente ou rang 1–6 depuis la dernière parcelle survivante, puis allume <em>Insecte</em>.</p>
          </div>
          <div class="bg-white border border-lime-200 rounded-xl p-3">
            <div class="font-bold text-lime-950 mb-1">2. 🌱 Amorçage &amp; Déménagement</div>
            <p class="text-slate-700"><strong>Amorçage natif</strong> en réserve si 0 Insecte en jeu ; <strong>Déménagement unifié</strong> emportant Défenseurs et Insectes.</p>
          </div>
          <div class="bg-white border border-lime-200 rounded-xl p-3">
            <div class="font-bold text-lime-950 mb-1">3. 🎲 Déviation ±1</div>
            <p class="text-slate-700">À l’ouverture, défaussez 1 Insecte du rang d’une machine mobile active pour décaler son dé de −1 ou +1 rang (max 1 par mobile/tour) → allume <em>Insecte</em>.</p>
          </div>
          <div class="bg-white border border-lime-200 rounded-xl p-3">
            <div class="font-bold text-lime-950 mb-1">4. 🛡️ Parade Insecte</div>
            <p class="text-slate-700">Défaussés à la volée pendant une attaque pour compléter le Seuil de Parade → allume <em>Insecte</em>.</p>
          </div>
        </div>
      </div>

      <!-- FIN DE PARTIE & REPOUSSE FINALE -->
      <div id="sec-fin" class="brique-card scroll-mt-24 space-y-3.5" data-inv="INV-11">
        <div class="brique-header">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge">Fin de partie · Acte 2</span>
            <h3 class="text-lg font-bold text-forest-950">Fins anticipées harmonisées (Tours 5–8) &amp; Décompte final</h3>
          </div>
          <span class="text-xs font-mono text-forest-700">Score collectif en % d’Arbres debout</span>
        </div>

        <p class="text-sm text-slate-700">
          La fin de partie se teste uniquement en fin d’attaques durant l’<strong>Acte 2 (Tours 5 à 8 inclus)</strong> :
        </p>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-2.5 text-xs">
          <div class="p-3 rounded-xl bg-slate-50 border border-slate-200">
            <div class="font-bold text-slate-900">1. Fin du 8<sup>e</sup> tour</div>
            <p class="text-slate-600 mt-0.5">La partie prend toujours fin au terme des attaques du Tour 8.</p>
          </div>
          <div ${_livretModAttrs('REVES', showReves, 'p-3 rounded-xl bg-purple-50/70 border border-purple-200')}>
            <div class="font-bold text-purple-950">2. Sommeil du Contremaître (Tours 5–7)</div>
            <p class="text-slate-700 mt-0.5">
              ${tableNbReves > 0
                ? `<span class="dyn-span">Prioritaire sur l’Éveil : <strong>${tableSommeilRequis}</strong> sur les <strong>${tableSommeilRangs}</strong> de la Réglette.</span>`
                : '<span class="dyn-span">Condition inactive dans cette partie (aucun Peuple Onirique autour de la table).</span>'}
            </p>
          </div>
          <div ${_livretModAttrs('GARDIENS', showGardiens, 'p-3 rounded-xl bg-amber-50/70 border border-amber-200')}>
            <div class="font-bold text-amber-950">3. Éveil « La Forêt tient » (Tours 5–7)</div>
            <p class="text-slate-700 mt-0.5">
              ${tableGardiensActif
                ? `<span class="dyn-span">Au moins <strong>${tableEveilTarget} Gardiens</strong> présents sur la Piste-horloge (formule <strong>A + 1</strong>, droits ou inclinés) <strong>ET marqueur de Tour resté droit</strong> (0 frappe ni parée ni piégée ce tour).</span>`
                : '<span class="dyn-span">Condition inactive dans cette partie (aucun Peuple Animal Sauvage autour de la table).</span>'}
            </p>
          </div>
        </div>

        <div class="bg-emerald-50 border-2 border-emerald-300 rounded-xl p-4 text-sm text-emerald-950 space-y-1.5">
          <div class="font-bold text-emerald-900">🌱 Décompte final &amp; Versos Repousse</div>
          <p class="text-xs sm:text-sm leading-relaxed">
            Avant de compter vos arbres, appliquez chaque tuile retournée sur sa face <strong>Repousse</strong> en frontière : retournez <code>1</code>, <code>2</code> ou <code>1 + 1</code> Souches survivantes en <strong>Arbres debout</strong> sur le ou les rayons indiqués visuellement par son verso. Additionnez enfin tous les <strong>Arbres encore debout</strong> sur le plateau : votre score collectif est le nombre et le pourcentage d’Arbres sauvés sur <span class="dyn-span"><strong>${totalArbres} Arbres</strong></span> initiaux !
          </p>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- SECTION 5 : LES 6 PEUPLES — ASYMÉTRIE HYBRIDE 3 + 3                 -->
    <!-- =================================================================== -->
    <section id="sec-peuples" class="mb-10 scroll-mt-24 space-y-5" data-inv="INV-16">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        5. Les 6 Peuples : Asymétrie Hybride 3 + 3
      </h2>

      <p class="text-sm text-slate-700 leading-relaxed">
        Chaque Peuple possède une identité matérielle épurée selon un équilibre <strong>3 + 3</strong> : trois Peuples entrent en jeu dès le Tour 1 avec un accessoire actif (<strong>Humains</strong>, <strong>Mammifères</strong>, <strong>Oiseaux</strong>), et trois Peuples montent en puissance via leurs tuiles (<strong>Entités Magiques</strong>, <strong>Reptiles</strong>, <strong>Insectes</strong>).
      </p>

      <!-- GROUPE A : ACTIFS TOUR 1 -->
      <div class="${showGroupTour1 ? 'space-y-3' : 'hidden livret-hidden'}">
        <h3 class="text-base font-bold text-forest-900 flex items-center gap-2">
          <span class="px-2 py-0.5 rounded-full text-xs bg-emerald-100 text-emerald-900">Groupe 1</span>
          <span>3 Peuples actifs dès le Tour 1</span>
        </h3>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-3.5 text-xs text-slate-700">
          <div ${_livretPeupleAttrs('H', isPeupleVisible('H'), 'livret-peuple-card border-t-4 border-t-rose-500 space-y-2')}>
            <div class="flex items-center justify-between">
              <div class="font-bold text-sm text-rose-950">🏹 Humains</div>
              <span class="px-2 py-0.5 rounded bg-rose-100 text-rose-900 font-semibold">Onirique · Rêves</span>
            </div>
            <p class="text-slate-600"><strong>Matériel :</strong> 2 pions Chamanes recto-verso auto-vérifiants — <strong>1 Tambour</strong> et <strong>1 Chant</strong>.</p>
            <ul class="list-disc pl-4 space-y-1">
              <li><strong>Tambour :</strong> posable sur tout rayon allié dès le 1<sup>er</sup> temps de pose.</li>
              <li><strong>Chant :</strong> à la fin de la résolution d’un Rêve portant le Chant, s’il ne reste <strong>aucune machine mobile active sur son rang</strong>, Glissez ce Rêve d’1 rang libre vers la gauche (même s’il n’y avait 0 machine au départ).</li>
            </ul>
          </div>

          <div ${_livretPeupleAttrs('M', isPeupleVisible('M'), 'livret-peuple-card border-t-4 border-t-amber-500 space-y-2')}>
            <div class="flex items-center justify-between">
              <div class="font-bold text-sm text-amber-950">🐆 Mammifères</div>
              <span class="px-2 py-0.5 rounded bg-amber-100 text-amber-900 font-semibold">Animal · Gardiens</span>
            </div>
            <p class="text-slate-600"><strong>Matériel :</strong> 1 jeton <strong>Duel</strong> recto-verso (<em>Défi ↔ Territoire tenu</em>).</p>
            <ul class="list-disc pl-4 space-y-1">
              <li><strong>Pose :</strong> posé ou déplacé face <em>Défi</em> avec un Défenseur Mammifère en forêt (figé avec votre validation finale).</li>
              <li><strong>Territoire tenu :</strong> toute frappe parée ou piégée sur sa parcelle retourne le Duel sur <strong>Territoire tenu</strong>, qui interdit à toute machine mobile d’avancer sur sa parcelle ou d’en sortir pour avancer vers le cœur (sans bloquer les Reculs).</li>
            </ul>
          </div>

          <div ${_livretPeupleAttrs('O', isPeupleVisible('O'), 'livret-peuple-card border-t-4 border-t-sky-500 space-y-2')}>
            <div class="flex items-center justify-between">
              <div class="font-bold text-sm text-sky-950">🦜 Oiseaux</div>
              <span class="px-2 py-0.5 rounded bg-sky-100 text-sky-900 font-semibold">Animal · Gardiens</span>
            </div>
            <p class="text-slate-600"><strong>Matériel :</strong> 1 <strong>Vigie</strong> mobile sans polarité pointant un rayon ou un rang 1–6 (ajustable durant l’Étape 2, figée avec votre validation finale et conservée en place au ménage).</p>
            <ul class="list-disc pl-4 space-y-1">
              <li><strong>Pioche &amp; Dés :</strong> servi en dernier (regarde 2 jetons, garde 1, <strong>remet le second dans le sac</strong>) et choisit librement lequel de ses 2 dés standards il retient.</li>
              <li><strong>« désigné par la Vigie » :</strong> si la Vigie pointe un rayon, ce rayon, ses parcelles et ses machines ; si elle pointe un rang 1–6, ce rang, toute machine active sur ce rang, son rayon et la parcelle qu’elle vise.</li>
            </ul>
          </div>
        </div>
      </div>

      <!-- GROUPE B : PROGRESSIFS VIA TUILES -->
      <div class="${showGroupProgressif ? 'space-y-3' : 'hidden livret-hidden'}">
        <h3 class="text-base font-bold text-forest-900 flex items-center gap-2">
          <span class="px-2 py-0.5 rounded-full text-xs bg-purple-100 text-purple-900">Groupe 2</span>
          <span>3 Peuples progressifs via leurs Tuiles de Synergie</span>
        </h3>

        <div class="grid grid-cols-1 md:grid-cols-3 gap-3.5 text-xs text-slate-700">
          <div ${_livretPeupleAttrs('E', isPeupleVisible('E'), 'livret-peuple-card border-t-4 border-t-purple-500 space-y-2')}>
            <div class="flex items-center justify-between">
              <div class="font-bold text-sm text-purple-950">✨ Entités Magiques</div>
              <span class="px-2 py-0.5 rounded bg-purple-100 text-purple-900 font-semibold">Onirique · Rêves</span>
            </div>
            <p class="text-slate-600"><strong>Matériel :</strong> jetons d’<strong>Altération</strong> en réserve.</p>
            <ul class="list-disc pl-4 space-y-1">
              <li><strong>Altérer :</strong> max 1 par machine mobile (jamais en Ratissage).</li>
              <li><strong>Déclenchement :</strong> retirée en tête d’ouverture lorsque cette machine est révélée → la machine <strong>Recule</strong> d’1 parcelle et est <strong>Étouffée</strong> (jeton à 90°, dé retiré). Rendue en réserve si passage en Ratissage ou rayon 100 % Routes.</li>
            </ul>
          </div>

          <div ${_livretPeupleAttrs('R', isPeupleVisible('R'), 'livret-peuple-card border-t-4 border-t-emerald-600 space-y-2')}>
            <div class="flex items-center justify-between">
              <div class="font-bold text-sm text-emerald-950">🦎 Reptiles</div>
              <span class="px-2 py-0.5 rounded bg-emerald-100 text-emerald-900 font-semibold">Animal · Gardiens</span>
            </div>
            <p class="text-slate-600"><strong>Matériel :</strong> <strong>4 Écailles</strong> (même gabarit que les jetons du sac) et <strong>1 Croc</strong> réutilisable.</p>
            <ul class="list-disc pl-4 space-y-1">
              <li><strong>Écaille :</strong> révélée à l’ouverture, allume <em>Sabotage</em> et permet de poser ou déplacer le <strong>Croc</strong> sur toute parcelle du plateau.</li>
              <li><strong>Croc :</strong> cohabite avec un Piège personnel, pare en premier 1 frappe (allume <em>Piégeage</em>) puis revient en réserve Reptiles.</li>
            </ul>
          </div>

          <div ${_livretPeupleAttrs('I', isPeupleVisible('I'), 'livret-peuple-card border-t-4 border-t-lime-600 space-y-2')}>
            <div class="flex items-center justify-between">
              <div class="font-bold text-sm text-lime-950">🐜 Insectes</div>
              <span class="px-2 py-0.5 rounded bg-lime-100 text-lime-900 font-semibold">Symbiotique · Essaim</span>
            </div>
            <p class="text-slate-600"><strong>Matériel :</strong> jetons <strong>Insectes</strong> et 5 Nids sur les 10 tuiles des 5 frontières des Insectes.</p>
            <ul class="list-disc pl-4 space-y-1">
              <li><strong>Essaim exclusif :</strong> gouverne la Production des Nids (+1/+2, allumant <em>Insecte</em>), l’<strong>Amorçage natif</strong>, le <strong>Déménagement unifié</strong>, la Déviation ±1 et la Parade Insecte.</li>
              <li><strong>Zones autorisées :</strong> forêt et rangs 1–6 (plus le Dépôt via <em>Le Singe-Capucin</em>).</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- SECTION 6 : MÉMENTO DE TABLE & ARBITRAGES DE RÉFÉRENCE              -->
    <!-- =================================================================== -->
    <section id="sec-memento" class="page-break mb-4 scroll-mt-24 space-y-4">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        6. Mémento de table &amp; Arbitrages de référence
      </h2>

      <div id="brique-memento" class="brique-card scroll-mt-24 space-y-4">
        <div class="brique-header">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge">Aide de jeu</span>
            <h3 class="text-lg font-bold text-forest-950">Mémento de table imprimable (v7.0)</h3>
          </div>
          <span class="text-xs font-mono text-forest-700">Fiche synthèse · Table à ${n} joueurs</span>
        </div>

        <!-- SYNTHÈSE ULTRA-RAPIDE D'UN TOUR -->
        <div class="bg-forest-50/70 border border-forest-200 rounded-xl p-3 text-xs">
          <div class="font-bold uppercase tracking-wider text-forest-900 mb-1.5">⏱️ Rythme d’un tour en 6 étapes</div>
          <ol class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-1.5 list-decimal pl-4 text-slate-700">
            <li><strong>Pioche &amp; Dés :</strong> bandelette Face B au Tour 5 · pioche (Oiseau dernier, remet le 2<sup>e</sup>) · tous lancent 2 dés standards.</li>
            <li><strong>Pose muette :</strong> 1<sup>er</sup> pion face <em>Définitif</em> · autre pion <em>Réflexion → Définitif</em> (clôture N−1).</li>
            <li><strong>Ouverture :</strong> constructions (bonus 3J) + Dépôt · 1. Altérations → 2. Sabotages/Écailles<span ${_livretModAttrs('ESSAIM', showEssaim, '')}> → 3. Déviations ±1</span><span ${_livretModAttrs('REVES', showReves, '')}> → 4. Rêves le plus à gauche</span>.</li>
            <li ${_livretModAttrs('ESSAIM', showEssaim, '')}><strong>Production Nids :</strong> +1/+2 Insectes, pouvoir du Nid, puis allumage icône <em>Insecte</em>.</li>
            <li><strong>Attaques &amp; Fin :</strong> rangs 1–6 puis Ratissage · Pièges d’accalmie · fin en Acte 2 (Tours 5–8).</li>
            <li><strong>Ménage :</strong> retours &amp; redressements · Repousse irréversible en frontière · Ratissage (+1 Rouge) · remise au sac.</li>
          </ol>
        </div>

        <!-- RÉGLETTE DES TACTIQUES v7.0 + BANDELETTE + RATISSAGE -->
        <div>
          <h4 class="text-xs font-bold uppercase tracking-wider text-forest-800 mb-1.5">Réglette canonique v7.0 (1–6), bandelette d’Acte (Face A / Face B) &amp; Ratissage</h4>
          <div class="overflow-x-auto border border-slate-200 rounded-xl">
            <table class="w-full text-xs text-left border-collapse">
              <thead class="bg-forest-900 text-white">
                <tr>
                  <th class="p-2">Rang</th>
                  <th class="p-2">Action fixe (v7.0)</th>
                  <th class="p-2">Cible unique</th>
                  <th class="p-2">Avancée</th>
                  <th class="p-2">Acte 1 (Tours 1–4 · Face A)</th>
                  <th class="p-2">Acte 2 (Tours 5–8 · Face B)</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200 text-slate-700">
                <tr>
                  <td class="p-1.5 font-bold">1</td>
                  <td class="p-1.5 font-semibold">Sur place</td>
                  <td class="p-1.5">Parcelle occupée</td>
                  <td class="p-1.5">—</td>
                  <td class="p-1.5 font-semibold text-amber-800 bg-amber-50/70">⚡ Mode Charge</td>
                  <td class="p-1.5 font-semibold text-rose-800 bg-rose-50/70">🔥 Mode Assaut</td>
                </tr>
                <tr>
                  <td class="p-1.5 font-bold">2</td>
                  <td class="p-1.5 font-semibold">Derrière</td>
                  <td class="p-1.5">1<sup>re</sup> parcelle vers la bordure (saut Routes)</td>
                  <td class="p-1.5">—</td>
                  <td class="p-1.5 font-semibold text-amber-800 bg-amber-50/70">⚡ Mode Charge</td>
                  <td class="p-1.5 font-semibold text-rose-800 bg-rose-50/70">🔥 Mode Assaut</td>
                </tr>
                <tr>
                  <td class="p-1.5 font-bold">3</td>
                  <td class="p-1.5 font-semibold">Devant (+ avancée)</td>
                  <td class="p-1.5">1<sup>re</sup> parcelle vers le cœur (saut Routes)</td>
                  <td class="p-1.5">+1 parcelle vers le cœur</td>
                  <td class="p-1.5 font-semibold text-amber-800 bg-amber-50/70">⚡ Mode Charge</td>
                  <td class="p-1.5 font-semibold text-rose-800 bg-rose-50/70">🔥 Mode Assaut</td>
                </tr>
                <tr>
                  <td class="p-1.5 font-bold">4</td>
                  <td class="p-1.5 font-semibold">Sur place</td>
                  <td class="p-1.5">Parcelle occupée</td>
                  <td class="p-1.5">—</td>
                  <td class="p-1.5 font-semibold text-rose-800 bg-rose-50/70">🔥 Mode Assaut</td>
                  <td class="p-1.5 font-semibold text-amber-800 bg-amber-50/70">⚡ Mode Charge</td>
                </tr>
                <tr>
                  <td class="p-1.5 font-bold">5</td>
                  <td class="p-1.5 font-semibold">Derrière</td>
                  <td class="p-1.5">1<sup>re</sup> parcelle vers la bordure (saut Routes)</td>
                  <td class="p-1.5">—</td>
                  <td class="p-1.5 font-semibold text-rose-800 bg-rose-50/70">🔥 Mode Assaut</td>
                  <td class="p-1.5 font-semibold text-amber-800 bg-amber-50/70">⚡ Mode Charge</td>
                </tr>
                <tr>
                  <td class="p-1.5 font-bold">6</td>
                  <td class="p-1.5 font-semibold">Devant (+ avancée)</td>
                  <td class="p-1.5">1<sup>re</sup> parcelle vers le cœur (saut Routes)</td>
                  <td class="p-1.5">+1 parcelle vers le cœur</td>
                  <td class="p-1.5 font-semibold text-rose-800 bg-rose-50/70">🔥 Mode Assaut</td>
                  <td class="p-1.5 font-semibold text-amber-800 bg-amber-50/70">⚡ Mode Charge</td>
                </tr>
                <tr class="bg-slate-100/90 border-t-2 border-slate-300">
                  <td class="p-1.5 font-bold text-slate-900">★</td>
                  <td class="p-1.5 font-bold text-slate-900">Ratissage <em>(hors sac)</em></td>
                  <td class="p-1.5">Sur place (dernière parcelle survivante)</td>
                  <td class="p-1.5">—</td>
                  <td class="p-1.5 font-bold text-rose-900 bg-rose-100/70" colspan="2">🔥 Assaut permanent (+1 jeton Rouge physique à l’entrée, 0 gain)</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- TABLEAU DES ARBITRAGES DE RÉFÉRENCE -->
        <div>
          <h4 class="text-xs font-bold uppercase tracking-wider text-forest-800 mb-1.5">⚖️ Tableau des arbitrages de référence</h4>
          <div class="overflow-x-auto border border-slate-200 rounded-xl">
            <table class="w-full text-xs text-left border-collapse">
              <thead class="bg-slate-800 text-white">
                <tr>
                  <th class="p-2 w-48">Situation à la table</th>
                  <th class="p-2">Arbitrage officiel v7.0</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200 text-slate-700">
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Pénurie dans le sac opaque</td>
                  <td class="p-2">Ordre croissant du nombre de machines en Ratissage, puis d’Arbres debout, puis ordre fixe <em>M, R, H, E, I</em> — <strong>Oiseau toujours servi en dernier</strong>.</td>
                </tr>
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Parade classique &amp; 2<sup>e</sup> frappe</td>
                  <td class="p-2">Les Défenseurs de la parcelle se <strong>couchent sur place</strong>, mais tiennent toujours la parcelle contre une éventuelle 2<sup>e</sup> frappe ce tour (en revanche ils ne comptent plus comme debout pour un Piège d’accalmie).</td>
                </tr>
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Piège d’accalmie en fin d’attaques</td>
                  <td class="p-2">1 Piège personnel par rayon : si disponible en réserve et qu’une parcelle <strong>sans machine</strong> porte ≥ 2 Défenseurs encore debout (Insectes comptés sur <em>L’Entonnoir des Fourmis-lions</em>), le propriétaire du rayon l’y pose.</td>
                </tr>
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Frappe dans le vide</td>
                  <td class="p-2">Aucune parcelle dans la direction visée → 0 dégât, 0 Rouge, 0 avancée, 0 icône <em>Alerte</em> et <strong>marqueur de Tour laissé droit</strong>.</td>
                </tr>
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Repousse en frontière</td>
                  <td class="p-2">Au ménage (Tours 1–7), max 1 tuile construite/joueur retournée <strong>irréversiblement</strong> sur sa frontière d’origine face visuelle sans texte (<code>[1]</code>, <code>[2]</code> ou <code>[1+1]</code>). N’interdit jamais le Sommeil par principe.</td>
                </tr>
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Sommeil et Éveil au même tour</td>
                  <td class="p-2">Aux Tours 5 à 7 (Acte 2), le <strong>Sommeil</strong> l’emporte sur l’<strong>Éveil « La Forêt tient »</strong>. Au Tour 8, la fin temporelle a toujours priorité absolue.</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>
  `;

  const container = typeof document.getElementById === 'function'
    ? document.getElementById('rulebook-article')
    : null;
  if (container) {
    container.innerHTML = html;
  }
  return html;
}
