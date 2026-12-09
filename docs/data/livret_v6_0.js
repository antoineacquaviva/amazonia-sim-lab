// =========================================================================
// data/livret_v6_0.js — Livret de Règles Modulaire & Synthèse Cœur (Amazonia V8.1)
// Architecture modulaire (Tronc commun + 3 Modules + 6 Peuples actifs T1 + 6 Verbes + 18 Invariants)
// =========================================================================

const LIVRET_SCHEMA_VERSION = "8.1.0";

const REGLES_COEUR_SYNTHESE = {
  "schema_version": "8.1.0",
  "but_et_format": "Jeu coopératif asymétrique à communication muette (3 à 6 joueurs parmi Mammifères, Reptiles, Oiseaux, Humains, Entités, Insectes ; 8 tours maximum découpés en 3 Actes : Acte 1 La Confrontation au Tour 1, Acte 2 Le Patron aux Tours 2 à 5, Acte 3 L'Assaut aux Tours 6 à 8). Objectif commun : maximiser le nombre et le pourcentage d'Arbres encore debout à la fin de la partie (après application des versos Repousse) ou remporter dès les Tours 1 à 7 l'une des deux victoires anticipées (Le Sommeil du Patron ou L'Éveil de la Forêt, voire les deux simultanément). Matériel fini recto-verso : 11 × N pions uniques Arbre debout / Souche sur 5 parcelles 1 - 2 - 2 - 3 - 3, Dernier Rempart dynamique à Coupe rase, Abatteuse en miroir retirant 1 Souche hors Dernier Rempart, piste fixe La fumée du cigare à 6 colonnes orientant 394 assises (197 paires chirales).",
  "six_verbes_du_coeur": {
    "Reculer": "Déplacer 1 machine d'1 parcelle survivante vers la bordure (Routes sautées) ; sans effet s'il n'en existe aucune.",
    "Étouffer": "Retirer le marqueur d'engagement d'1 machine active de La fumée du cigare (jeton vers la Défausse du tour, dé rendu au joueur visité par Le Patron) : elle ne frappe ni n'avance durant le tour en cours (une machine altérée étouffée conserve son jeton d'Altération).",
    "Altérer": "Poser 1 jeton de la Réserve d'Altération sur 1 machine en forêt qui n'en porte pas encore (ignoré si la Réserve est vide ou sans cible ; déclenche la Marche arrière lors de sa prochaine attaque à l'Étape 5).",
    "Semer au sac": "Glisser dans le sac opaque 1 jeton Sabotage disponible au Campement, sans allumer d'icône.",
    "Glisser un Rêve": "Déplacer une tuile Rêve vers une colonne libre de Rêve sur La fumée du cigare, en emportant les Défenseurs présents sur elle.",
    "Pondre k": "Placer jusqu'à k Insectes de la réserve de l'Essaim sur une parcelle survivante désignée ; s'il en manque en réserve, I peut prélever chaque Insecte manquant sur une autre parcelle du plateau (sinon le surplus est ignoré)."
  },
  "quatre_fenetres_tuiles": {
    "Icône": "Gardiens uniquement : à l'allumage de son icône sur La Piste des Gardiens, juste avant d'incliner ce Gardien à 90°.",
    "Éclosion": "Nids uniquement : lors de l'Éclosion du Nid actif au Temps 3a de l'Ouverture (en modifiant ou prolongeant son Pondre 1, sans déplacer le Nid).",
    "Rêve": "Rêves uniquement : à un seul point de sa fiche au Temps 4 (point 1 Action, point 2 Fenêtre Rêve, ou point 3 Dérive — jamais avant le point 1).",
    "Loi passive": "Rêves uniquement (max 2 sur 30 tuiles) : active tant que le Rêve occupe une colonne sur La fumée du cigare."
  },
  "principes_transverses": {
    "ordre_universel_et_gouvernance": "Ordre fixe M → R → H → E → I → O ; sur un même rayon, Abatteuse → Bulldozer. Chaque tuile est décidée exclusivement par son Peuple d'origine (gouverneur), chaque décision de rayon par son propriétaire, chaque accessoire par son seul Peuple.",
    "zero_memoire_et_zero_fouille": "On ne fouille jamais le sac opaque : tout jeton achevé rejoint la Défausse du tour ouverte à côté du sac, et tout jeton d'un rayon rasé pioché à l'Étape 1 ou en tirage bonus est écarté définitivement dans la boîte avec repioche immédiate. Tout état actif est physiquement lisible sur la table (Gardien incliné à 90°, marqueur de Tour incliné à 90°, figurine Le Patron devant le rayon puis devant le paravent, jeton d'Altération sur machine).",
    "principe_unique_sejour_defenseurs": "Un Défenseur n'a aucune posture : jamais allongé. Hors forêt (frontières, Le Campement, Rêves à 2 places max), un Défenseur rentre immédiatement en main dès que son opération est résolue, démontée ou impossible. En forêt, dès qu'une frappe ciblant sa parcelle n'est pas interceptée par un Piège, tous les Défenseurs présents sur cette parcelle rentrent immédiatement en main (Parade classique comme Percée) ; seul un Piège les préserve en place."
  },
  "architecture_modulaire": {
    "tronc_commun": "Forêt finie 11 × N (5 parcelles 1 - 2 - 2 - 3 - 3, Bulldozer sur la parcelle 2 / Abatteuse sur la parcelle 3), Dernier Rempart dynamique (Coupe rase), Abatteuse en miroir retirant 1 Souche hors Dernier Rempart (zéro frappe dans le vide), piste fixe La fumée du cigare (1 Enfoncement · 2 Incursion horaire ↻ · 3 Revers +1 · 4 Pilonnage +1 · 5 Incursion antihoraire ↺ · 6 Pilonnage +1), sac opaque + Défausse du tour + Le Campement (N Sabotages au départ, 0 au sac T1, 2 places), 3 Actes à 2 bascules matérielles (Case 2 jeton Le Patron, Case 6 retrait du second dé hors Oiseaux) avec tirages bonus garantis (1 aux T1–5, 2 aux T6–8), Le Patron plafonné à max 1 tuile par tour avec figurine posée devant le paravent, zéro posture des Défenseurs avec Pièges boucliers (≤ 1 par parcelle), Accalmie (Tours 1 à 7) et décompte final.",
    "module_gardiens": "Actif uniquement si A ≥ 1 (au moins un Peuple Animal Sauvage M, R ou O joue ; si A = 0, aucune icône ne s'allume jamais) : La Piste des Gardiens à 6 icônes (Aube : Sabotage, Rêve, Insecte ; Bataille : Piégeage, Parade, Alerte), inclinaison à 90°, Enracinement d'un Gardien incliné à l'Accalmie, accessoires Duel (M), Croc fondateur (R), Vigie et Ralliement (O), et L'Éveil de la Forêt aux Tours 1 à 7 (G_rep ≥ A + 1 et 0 Percée, sans Nid).",
    "module_reves": "Actif uniquement si o ≥ 1 (au moins un Peuple Onirique H ou E joue) : Rêves construits exclusivement sur la colonne 6, plafond universel de 2 places par Rêve actif, résolution du Rêve défendu le plus à gauche en 4 points (1. 1 pion = Mode Dérive / 2 pions = Mode Étouffement d'exactement 1 machine active sans dériver + Envoûtement si E est présent, ou bascule en Mode Dérive si 0 machine active ; 2. Fenêtre Rêve ; 3. en Mode Dérive : sortie automatique en Repousse en colonne 1 ou glissement en c − 1 libre de Rêve quelles que soient les machines ; 4. Retour des Défenseurs en main + icône Rêve), 2 Chamanes identiques à entraide universelle dès le 1er pion, 3 Altérations en circuit fermé déclenchant la Marche arrière en Étape 5, et Le Sommeil du Patron aux Tours 1 à 7 (R_rep ≥ o + 1, sans Nid).",
    "module_essaim": "Actif uniquement si les Insectes (I) jouent : 5 Insectes en circuit fermé (2 d'Essaim fondateur sur I + 3 en réserve), 5 Nids, Éclosion autonome (Pondre 1) au Temps 3a, Harcèlement ±1 colonne en ordre libre au Temps 3b, appoint en Parade classique, et Enracinement d'un Nid à l'Accalmie pour sa face Repousse (sans compter comme joker dans les fins anticipées)."
  },
  "sequence_tour_6_etapes": {
    "etape_1": "Pioche secrète d'1 jeton au sac (jeton de rayon rasé écarté définitivement + repioche ; ordre M → O en pénurie), lancer de 2 dés cachés derrière son paravent aux Actes 1 et 2 (1 seul dé à l'Acte 3 sauf Oiseaux toujours à 2 dés), puis orientation de la Vigie par O en fin de l'Étape 1.",
    "etape_2": "Pose muette des 2 Défenseurs (plafond 2 pions par emplacement hors forêt, Rêves actifs compris) : 1er pion posé directement face Définitif (son rayon, Ralliement sur le rayon de la Vigie, tuile Recto dont l'accueil est disponible sur ses 2 frontières, Rêve actif ou Le Campement ; H accède à toute la table dès ce 1er pion), puis second pion face Réflexion → Définitif partout (avec Duel de M et clôture à N − 1 + ultime ajustement).",
    "etape_3": "Paravents encore fermés : constructions obligatoires à 2 Défenseurs dans l'ordre M → O (Rêves sur la colonne 6 libre ; retour immédiat des 2 bâtisseurs en main), Le Campement à 2 Défenseurs (Sème au sac 1 Sabotage sans icône, les 2 pions rentrent en main), et retour immédiat en main de tout pion isolé (1/2) ou bloqué.",
    "etape_4": "Ouverture des paravents en 4 Temps : Temps 1 Engagement de toutes les machines appelées, altérées comprises (1a machines des joueurs ; 1b Le Patron dresse sa figurine et engage les machines disponibles du joueur visité, en frappe jumelée à l'Acte 3 ; 1c tirages bonus garantis jusqu'à engager 1 machine disponible aux T1–5 ou 2 aux T6–8 au max de 2 dés en défaussant sans effet Patron, Sabotage et doublons) → Temps 2 Sabotages (Reculer 1 machine locale/voisine + icône Sabotage) → Temps 3 L'Essaim (3a Éclosion Pondre 1 + icône Insecte ; 3b Harcèlement ±1 colonne en ordre libre + icône Insecte) → Temps 4 Rêves défendus en 4 points (Mode Dérive à 1 pion / Mode Étouffement à 2 pions).",
    "etape_5": "Attaques des colonnes 1 à 6 (M → O, Abatteuse → Bulldozer) en 8 points : Cible et Seuil (si machine altérée : Marche arrière Derrière ou Sur place à Seuil +0 ; sinon cible de colonne avec Débordement ↻ / ↺ ou rabattement Sur place et Seuil = gravé + 1 en 3/4/6), Protection (Piège → Piégeage en préservant Défenseurs, Insectes et Duel ; sinon balayage de tous les Défenseurs présents en main et Parade classique si D + I ≥ Seuil), Percée (Coupe rase sur Dernier Rempart ou dégâts en miroir, Route Forestière si 0/0, marqueur de Tour à 90°, Alerte), Mouvement post-frappe (si altérée : Recul d'1 parcelle + retour du jeton d'Altération en réserve ; sinon avancée en 1/2/5 bloquée par le Duel), Icône, Sanction Le Patron (max 1 tuile démontée au 1er Arbre debout abattu + figurine devant le paravent), retrait du marqueur vers la Défausse du tour.",
    "etape_6": "Accalmie (Tours 1 à 7, ≤ 1 action par Peuple : Piège personnel à ≥ 2 Défenseurs présents hors R, Croc agile de R à ≥ 1 Défenseur présent sur n'importe quel rayon, Enraciner 1 Gardien incliné ou 1 Nid actif à 1 Défenseur présent), Bilan (Tours 1–7 Le Sommeil du Patron et/ou L'Éveil de la Forêt sans joker de Nid ; Tour 8 décompte final), puis Ménage (retour des Défenseurs et retrait de la figurine Le Patron, redressement des Gardiens, remise de toute la Défausse du tour au sac, avancée du marqueur de Tour et bascules Case 2 / Case 6)."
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
        showToast('Minimum 3 joueurs', "Une table d'Amazonia compte toujours entre 3 et 6 Peuples.");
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

function _formatV80TileForLivret(tile) {
  if (!tile) return null;
  const cj = tile.carte_joueur || {};
  const tr = cj.texte_regle || {};
  const tp = tile.tuile_plateau || {};
  const parts = [];
  if (tile.famille === 'GARDIEN') {
    const icList = Array.isArray(tile.icones_horloge) ? tile.icones_horloge : [];
    const icLabel = icList.map(ic => _LIVRET_ICON_NAMES[ic] || ic).join(' | ');
    if (icLabel) parts.push(`<strong>Icône d'accueil :</strong> ${_escLivretHtml(icLabel)}`);
  }
  if (tr.face_1) {
    if (tile.nature === 'LOI_PASSIVE') {
      parts.push(`<strong>Loi passive :</strong> ${_escLivretHtml(tr.face_1)}`);
    } else {
      parts.push(_escLivretHtml(tr.face_1));
    }
  } else {
    parts.push('<em>Tuile neutre V8.1-Blanc (sans pouvoir Recto — Cœur V8.1 pur)</em>');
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
    E: { code: 'E', nom: 'Entités', icon: '✨', famille: 'Onirique (Rêve)' },
    M: { code: 'M', nom: 'Mammifères', icon: '🐆', famille: 'Animal Sauvage (Gardien)' },
    R: { code: 'R', nom: 'Reptiles', icon: '🐍', famille: 'Animal Sauvage (Gardien)' },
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

  const n = tablePeoples.length;
  const topoSpec = (typeof TOPOLOGIES_PISTE_SPEC !== 'undefined' && TOPOLOGIES_PISTE_SPEC.P5_12233)
    ? TOPOLOGIES_PISTE_SPEC.P5_12233
    : { code: 'P5_12233', p_max: 5, dotation: [1, 2, 2, 3, 3], somme: 11, arbres_par_rayon: 11 };
  const pMax = topoSpec.p_max || 5;
  const arbresParRayon = topoSpec.arbres_par_rayon || topoSpec.somme || 11;
  const totalArbres = n * arbresParRayon;
  const dotationSpaced = (topoSpec.dotation || [1, 2, 2, 3, 3]).join(' - ');
  const sabotagesAuSacDepart = 0;
  const sabotagesAuCampementDepart = n;

  const tableNbAnimaux = tablePeoples.filter(p => p === 'M' || p === 'R' || p === 'O').length;
  const tableGardiensActif = tableNbAnimaux >= 1;
  const tableEveilTarget = tableNbAnimaux + 1;
  const tableEveilPool = 2 * tableNbAnimaux;
  const tableNbOniriques = tablePeoples.filter(p => p === 'H' || p === 'E').length;
  const tableNbReves = 2 * tableNbOniriques;
  const tableSommeilTarget = tableNbOniriques + 1;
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

  const canonTilesMap = (typeof CANON_V8_1 !== 'undefined' && CANON_V8_1 && CANON_V8_1.tuiles_ciblees)
    ? CANON_V8_1.tuiles_ciblees
    : ((typeof CANON_V8_0 !== 'undefined' && CANON_V8_0 && CANON_V8_0.tuiles_ciblees)
      ? CANON_V8_0.tuiles_ciblees
      : ((typeof CANON_V7_0 !== 'undefined' && CANON_V7_0 && CANON_V7_0.tuiles_ciblees)
        ? CANON_V7_0.tuiles_ciblees
        : null));

  const lisieresRowsHtml = lisieres.map(l => (l.tuiles || []).map((tId, idx) => {
    let resolved = null;
    if (canonTilesMap && canonTilesMap[tId]) {
      resolved = _formatV80TileForLivret(canonTilesMap[tId]);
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
            🧭 Configurer le livret pour ma table (Norme V8.1 scellée)
          </div>
          <p class="text-xs text-slate-600 mt-0.5">
            Lisez le livret complet à 6 Peuples ou adaptez-le instantanément aux Peuples présents autour de votre table (3 à 6 joueurs, 394 assises orientées) pour replier les modules absents ce soir.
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
          <div class="text-[11px] mt-0.5">${isTableMode ? `Table sur-mesure (${n} joueurs : ${tablePeoples.join('–')})` : 'Mode Livret complet · 6 Peuples actifs dès le Tour 1, 6 Verbes officiels &amp; 18 règles de vérification affichés'}</div>
        </div>
        <div class="livret-mod-pill ${showGardiens ? 'livret-mod-pill-on' : 'livret-mod-pill-off'}">
          <div class="font-bold">🐾 Module Gardiens &amp; Éveil · ${showGardiens ? 'Actif' : 'Masqué (sans Animaux)'}</div>
          <div class="text-[11px] mt-0.5">${showGardiens ? "La Piste des Gardiens à 6 icônes (inclinaison 90°), Enracinement à l'Accalmie et L'Éveil de la Forêt (Tours 1–7) affichés." : "Aucun Animal Sauvage (M, R, O) autour de la table : La Piste des Gardiens reste dans la boîte et aucune icône ne s'allume jamais."}</div>
        </div>
        <div class="livret-mod-pill ${showReves ? 'livret-mod-pill-on' : 'livret-mod-pill-off'}">
          <div class="font-bold">🌙 Module Rêves &amp; Sommeil · ${showReves ? 'Actif' : 'Masqué (sans Rêves)'}</div>
          <div class="text-[11px] mt-0.5">${showReves ? "Tuiles Rêve entrant en colonne 6 (Mode Dérive à 1 pion / Mode Étouffement à 2 pions), sortie en Repousse en col. 1 et Le Sommeil du Patron (Tours 1–7) affichés." : 'Aucun Peuple Onirique (H, E) autour de la table : aucune tuile Rêve ni Sommeil dans cette partie.'}</div>
        </div>
        <div class="livret-mod-pill ${showEssaim ? 'livret-mod-pill-on' : 'livret-mod-pill-off'}">
          <div class="font-bold">🐜 Module Essaim · ${showEssaim ? 'Actif' : 'Masqué (sans Insectes)'}</div>
          <div class="text-[11px] mt-0.5">${showEssaim ? "5 Insectes en circuit fermé, 5 Nids, Éclosion autonome (Pondre 1), Harcèlement ±1 colonne et Parade d'appoint affichés." : 'Jetons Insecte et Nids laissés dans la boîte : Temps 3 de l’Ouverture intégralement sauté.'}</div>
        </div>
      </div>
    </div>

    <!-- EN-TÊTE ÉDITORIAL -->
    <header class="border-b-4 border-forest-800 pb-6 mb-8">
      <div class="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div class="text-xs font-semibold uppercase tracking-[0.18em] text-forest-700 mb-1">
            Livret de Règles Officiel · Règles du Cœur V8.1 (Norme Scellée)
          </div>
          <h1 class="text-3xl sm:text-4xl font-bold text-forest-950 tracking-tight">
            AMAZONIA : DERNIER REMPART
          </h1>
          <p class="text-sm text-slate-600 mt-1.5 font-medium">
            Jeu coopératif asymétrique à communication silencieuse · <strong>3 à 6 joueurs</strong> · <strong>8 tours en 3 Actes</strong>
          </p>
        </div>
        <div class="bg-forest-50 border border-forest-200 rounded-xl px-4 py-3 text-xs text-forest-900 space-y-1">
          <div><strong class="text-forest-800">Table configurée :</strong> <span class="dyn-span">Table à ${n} joueurs</span></div>
          <div><strong class="text-forest-800">Forêt initiale :</strong> <span class="dyn-span">${totalArbres} Arbres (${pMax} parcelles : ${dotationSpaced})</span></div>
          <div><strong class="text-forest-800">Standard officiel :</strong> #${configNum} / ${totalConfigs} · Cœur V8.1 scellé</div>
        </div>
      </div>

      <div class="mt-4 bg-slate-50 border border-slate-200 rounded-xl px-4 py-3 text-xs text-slate-700 flex flex-wrap items-center justify-between gap-2">
        <div><strong>Peuples autour de la table (ordre horaire ↻) :</strong> <span class="dyn-span">${tableSummary}</span></div>
        <div class="flex flex-wrap gap-2">
          <span class="px-2 py-0.5 rounded-full ${tableGardiensActif ? 'bg-amber-100 text-amber-900' : 'bg-slate-200 text-slate-600'} font-semibold">
            ${tableGardiensActif ? `🐾 Gardiens &amp; Éveil actifs (≥ ${tableEveilTarget} en Repousse, 0 Percée)` : '🐾 Sans Animaux Sauvages'}
          </span>
          <span class="px-2 py-0.5 rounded-full ${tableNbReves > 0 ? 'bg-purple-100 text-purple-900' : 'bg-slate-200 text-slate-600'} font-semibold">
            ${tableNbReves > 0 ? `🌙 ${tableNbReves} Rêves · Sommeil ≥ ${tableSommeilTarget} en Repousse` : '🌙 Sans Peuples Oniriques'}
          </span>
          <span class="px-2 py-0.5 rounded-full ${tableEssaimActif ? 'bg-lime-100 text-lime-900' : 'bg-slate-200 text-slate-600'} font-semibold">
            ${tableEssaimActif ? '🐜 Essaim présent (5 Insectes &amp; Nids)' : '🐜 Sans Insectes'}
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
        Les engins forestiers de <strong>Le Patron</strong> encerclent la grande forêt amazonienne. Depuis la bordure de chaque rayon, Abatteuses et Bulldozers s'enfoncent vers le cœur sacré, abattant les arbres centenaires en souches puis traçant des Routes Forestières jusqu'au <strong>Dernier Rempart</strong> de chaque territoire. Face à cette offensive en trois Actes, les <strong>six Peuples de la forêt</strong> — Mammifères, Reptiles, Oiseaux, Humains, Entités et Insectes — coordonnent leurs forces dans un silence tendu.
      </p>

      <p class="text-sm text-slate-700 leading-relaxed">
        <strong>Amazonia : Dernier Rempart</strong> est un jeu <strong>100 % coopératif</strong> : vous gagnez et scorez ensemble. Votre <strong>score collectif</strong> est égal au nombre — et au <strong>pourcentage (%)</strong> — d'<strong>Arbres encore debout</strong> à la fin de la partie (après application de vos tuiles retournées sur leur verso <strong>Repousse</strong> en frontière) sur votre capital initial de <span class="dyn-span"><strong>${totalArbres} Arbres</strong></span>. La partie dure <strong>8 tours maximum</strong>, découpés en <strong>trois Actes</strong> scandés par deux bascules matérielles sur la Piste des Tours.
      </p>

      <div>
        <h3 class="text-base font-bold text-forest-900 mb-2">Les trois issues de fin de partie (Victoires anticipées aux Tours 1 à 7 ou tenue du Tour 8)</h3>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-3 text-xs">
          <div class="bg-forest-50 border border-forest-200 rounded-xl p-3.5">
            <div class="font-bold text-forest-900 mb-1">⏳ 1. Tenir l'Assaut jusqu'au Tour 8</div>
            <p class="text-slate-600">Si aucune victoire anticipée n'a été remportée aux Tours 1 à 7, la partie s'achève au Bilan du 8<sup>e</sup> tour (sans Accalmie au Tour 8).</p>
          </div>
          <div ${_livretModAttrs('REVES', showReves, 'bg-purple-50 border border-purple-200 rounded-xl p-3.5')}>
            <div class="font-bold text-purple-900 mb-1">🌙 2. Le Sommeil du Patron (Tours 1 à 7)</div>
            <p class="text-slate-600">
              ${tableNbReves > 0
                ? `<span class="dyn-span">Au Bilan des Tours 1 à 7, réunissez au moins <strong>${tableSommeilTarget} Rêves en Repousse</strong> (formule <strong>o + 1</strong>, exclusivement des tuiles Rêve).</span>`
                : '<span class="dyn-span">Condition inactive dans cette partie (aucun Peuple Onirique autour de la table).</span>'}
            </p>
          </div>
          <div ${_livretModAttrs('GARDIENS', showGardiens, 'bg-amber-50 border border-amber-200 rounded-xl p-3.5')}>
            <div class="font-bold text-amber-900 mb-1">🌿 3. L'Éveil de la Forêt (Tours 1 à 7)</div>
            <p class="text-slate-600">
              ${tableGardiensActif
                ? `<span class="dyn-span">Au Bilan des Tours 1 à 7, réunissez au moins <strong>${tableEveilTarget} Gardiens en Repousse</strong> (formule <strong>A + 1</strong> sur ${tableEveilPool}, exclusivement des Gardiens) <strong>et 0 Percée ce tour</strong> (marqueur de Tour resté droit). Les deux victoires peuvent être remportées conjointement !</span>`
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
              <h3 class="text-lg font-bold text-forest-950">Un matériel auto-vérifiant à zéro dette mémoire</h3>
            </div>
            <span class="text-xs font-mono text-forest-700"><span class="dyn-span">${n} rayons · ${totalArbres} Arbres · ${2 * n} tuiles</span></span>
          </div>

          <div class="grid grid-cols-1 md:grid-cols-2 gap-3.5 text-xs text-slate-700">
            <div class="bg-slate-50 border border-slate-200 rounded-xl p-4 space-y-2.5">
              <h4 class="font-bold text-sm text-forest-900">🌳 Forêt, Piste fixe &amp; Sac opaque</h4>
              <ul class="space-y-2 list-disc pl-4">
                <li data-inv="INV-01">
                  <strong>Forêt finie de 11 × N pions (Arbre debout / Souche) sur 5 parcelles 1 - 2 - 2 - 3 - 3 &amp; Dernier Rempart :</strong> les <span class="dyn-span"><strong>${totalArbres} pions</strong></span> posés au départ constituent toute votre forêt. Toute parcelle tombant à 0 Arbre et 0 Souche devient définitivement une <strong>Route Forestière</strong>. Sur chaque rayon non rasé, la parcelle survivante la plus proche du cœur est son unique <strong>Dernier Rempart</strong>, où toute Percée d'Abatteuse ou de Bulldozer inflige une <strong>Coupe rase</strong> (retrait simultané des Arbres et des Souches).
                </li>
                <li data-inv="INV-02">
                  <strong>Piste fixe La fumée du cigare (6 colonnes imprimées en dur) :</strong> les 6 colonnes opposent les trois colonnes de marche à Seuil +0 — <strong>1. Enfoncement</strong> (Sur place + avancée), <strong>2. Incursion</strong> horaire ↻ (Devant + avancée), <strong>5. Incursion</strong> antihoraire ↺ (Devant + avancée) — aux trois colonnes d'ancrage à Seuil +1 sans avancée : <strong>3. Revers</strong> (Derrière, Seuil +1) et <strong>4 &amp; 6. Pilonnage</strong> (Sur place, Seuil +1). Aucun jeton de puissance sur les machines : le Seuil vaut toujours <em>Chiffre gravé + 1 en colonnes 3, 4 et 6</em> (maximum 4 ; +0 en Marche arrière).
                </li>
                <li data-inv="INV-04">
                  <strong>Sac opaque, Défausse du tour &amp; zéro fouille :</strong> on <strong>ne fouille jamais le sac</strong> opaque. Tout jeton révélé dont l'effet ou la frappe s'achève rejoint la <strong>Défausse du tour</strong> ouverte à côté du sac (remise au sac en un seul geste au Ménage). Tout jeton d'un rayon déjà rasé pioché à l'Étape 1 ou en tirage bonus est <strong>écarté définitivement</strong> dans la boîte et immédiatement remplacé ; toute pénurie suit l'ordre universel <strong>M → R → H → E → I → O</strong>.
                </li>
                <li data-inv="INV-05">
                  <strong>Le Campement (N Sabotages au départ, 2 places) :</strong> <strong>Le Campement</strong> débute avec <strong>N</strong> jetons Sabotage (<span class="dyn-span"><strong>${sabotagesAuCampementDepart} au Campement et ${sabotagesAuSacDepart} dans le sac</strong></span> pour votre table à ${n} joueurs) et offre 2 places tant qu'il porte au moins 1 Sabotage. Lorsqu'il réunit 2 Défenseurs à l'Étape 3, on <strong>Sème au sac</strong> 1 Sabotage sans allumer d'icône et les 2 Défenseurs <strong>rentrent en main</strong>.
                </li>
              </ul>
            </div>

            <div class="bg-slate-50 border border-slate-200 rounded-xl p-4 space-y-2.5">
              <h4 class="font-bold text-sm text-forest-900">🛡️ Trois Actes, Défenseurs &amp; Supports centraux</h4>
              <ul class="space-y-2 list-disc pl-4">
                <li data-inv="INV-06">
                  <strong>Piste des Tours en 3 Actes &amp; marqueur d'engagement unique :</strong> la partie traverse l'Acte 1 — <strong>La Confrontation</strong> (Tour 1, jeton Le Patron posé sur la case 2 hors sac), l'Acte 2 — Le Patron (Tours 2 à 5, chacun garde ses 2 dés <strong>cachés derrière son paravent</strong> jusqu'à l'Étape 4, 1 machine bonus garantie) et l'Acte 3 — <strong>L'Assaut</strong> (Tours 6 à 8 : second dé hors Oiseaux rangé dans la boîte sur bascule de la case 6, 2 machines bonus garanties). Chaque machine active reçoit au plus un unique <strong>marqueur d'engagement</strong> sur sa colonne.
                </li>
                <li data-inv="INV-08">
                  <strong>2 Défenseurs (Réflexion / Définitif), zéro posture &amp; retour au premier choc :</strong> 1<sup>er</sup> pion posé face <strong>Définitif</strong>, second pion posé face <strong>Réflexion</strong> puis validé sur Définitif (à N − 1 validés, le dernier joueur dispose d'au plus 1 <strong>ultime ajustement</strong>). Les Défenseurs n'ont aucune posture (jamais inclinés ni renversés en forêt) : hors forêt, ils rentrent en main dès résolution ; en forêt, dès qu'une frappe non interceptée par un Piège cible sa parcelle, <strong>tous les Défenseurs présents rentrent immédiatement en main</strong> (que la Parade réussisse ou que la frappe perce).
                </li>
                <li ${_livretModAttrs('GARDIENS', showGardiens, '')} data-inv="INV-07">
                  <strong>La Piste des Gardiens (active si A ≥ 1) :</strong> de gauche à droite : <strong>Sabotage · Rêve · Insecte</strong> <em>(Aube)</em> | <strong>Piégeage · Parade · Alerte</strong> <em>(Bataille)</em>. Lorsqu'une icône occupée par un Gardien droit s'allume, on applique son éventuelle fenêtre <em>Icône</em> puis on <strong>incline ce Gardien à 90°</strong> jusqu'au Ménage (le rendant éligible à l'Enracinement à l'Accalmie).
                </li>
                <li data-inv="INV-10">
                  <strong>Cycle des tuiles en trois états &amp; 4 Fenêtres :</strong> chaque tuile traverse <strong>trois états</strong> — Recto non construite à 2 places (où l'on ne pose que si son emplacement d'<strong>accueil est disponible</strong> ; colonne 6 libre pour tout Rêve), Construite active (une famille = une fenêtre), puis En Repousse sur sa frontière, définitive et <strong>immunisée contre Le Patron</strong>.
                </li>
              </ul>
            </div>
          </div>

          <div>
            <h4 class="text-sm font-bold text-forest-900 uppercase tracking-wider mb-2">Mise en place en 6 gestes</h4>
            <ol class="space-y-1.5 text-sm text-slate-700 list-decimal pl-5">
              <li><strong>Orientation de la roue (394 assises orientées) :</strong> installez les <span class="dyn-span"><strong>${n} rayons</strong></span> de <strong>${pMax} parcelles</strong> gravées <span class="dyn-span"><strong>${dotationSpaced}</strong></span> (l'ordre horaire ↻ / antihoraire ↺ autour de la table compte pour les Débordements des colonnes 2 et 5 !). Garnissez chaque parcelle de ses pions <strong>Arbre debout</strong> (<span class="dyn-span"><strong>${totalArbres} Arbres</strong></span>) et placez le <strong>Bulldozer sur la parcelle 2</strong> et l'<strong>Abatteuse sur la parcelle 3</strong>.</li>
              <li><strong>Tuiles de frontière :</strong> entre chaque paire de rayons voisins, placez face Recto visible les <span class="dyn-span"><strong>${2 * n} Tuiles de Synergie</strong></span> de vos couples de Peuples (tableau ci-dessous), tout le reste demeurant dans la boîte.</li>
              <li><strong>Supports centraux :</strong> installez <strong>La fumée du cigare</strong>, <strong>Le Campement</strong> garni de <span class="dyn-span"><strong>${sabotagesAuCampementDepart} jeton(s) Sabotage</strong></span> (1 par joueur), la Piste des Tours (marqueur droit en case 1, jeton <strong>Le Patron</strong> posé sur la case 2, figurine Le Patron à côté)<span ${_livretModAttrs('GARDIENS', showGardiens, '')}> et <strong>La Piste des Gardiens</strong></span>.</li>
              <li><strong>Sac opaque initial (Tour 1 sans Le Patron ni Sabotage) :</strong> mettez dans le sac opaque uniquement les <span class="dyn-span"><strong>${2 * n} jetons Machine</strong></span> (${sabotagesAuSacDepart} Sabotage dans le sac au départ), mélangez et laissez l'espace de la <strong>Défausse du tour</strong> vide à côté.</li>
              <li><strong>Dotations personnelles :</strong> chaque joueur prend son paravent, ses 2 dés, ses 2 Défenseurs (<strong>2 figurines Chamanes identiques</strong> pour H) et son <strong>Piège personnel</strong> en réserve (sauf R qui utilise son unique Croc).</li>
              <li><strong>Amorces des 6 Peuples dès la mise en place :</strong> <strong>O</strong> dresse la Vigie devant son rayon ; <strong>R</strong> pose son <strong>Croc fondateur</strong> sur une parcelle de son rayon ; <strong>E</strong> pose 1 <strong>Altération fondatrice</strong> sur l'une de ses machines (+ 2 en réserve) ; <strong>I</strong> répartit 2 Insectes d'<strong>Essaim fondateur</strong> sur son rayon (+ 3 en réserve).</li>
            </ol>
          </div>

          <div>
            <h4 class="text-sm font-bold text-forest-900 uppercase tracking-wider mb-2">Vos <span class="dyn-span">${2 * n} Tuiles de Synergie</span> en frontière pour cette table (V8.1-Blanc)</h4>
            <div class="overflow-x-auto border border-slate-200 rounded-xl">
              <table class="w-full text-xs text-left border-collapse">
                <thead class="bg-forest-900 text-white">
                  <tr>
                    <th class="p-2.5">Frontière</th>
                    <th class="p-2.5">Tuile &amp; Famille</th>
                    <th class="p-2.5">Peuple gouverneur</th>
                    <th class="p-2.5">Icône &amp; Verso Repousse</th>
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
    <!-- SECTION 2 : VUE D'ENSEMBLE, LOIS DU PLATEAU & 6 VERBES DU CŒUR      -->
    <!-- =================================================================== -->
    <section id="sec-vue-tour" class="mb-10 scroll-mt-24 space-y-5">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        2. Vue d'ensemble, Lois Physiques &amp; Les 6 Verbes du Cœur
      </h2>

      <!-- LES 3 ACTES -->
      <div class="rounded-2xl border-2 border-forest-300 bg-gradient-to-r from-emerald-50/70 via-amber-50/60 to-rose-50/70 p-4 text-xs">
        <div class="font-bold uppercase tracking-wider text-forest-900 mb-2">
          🎭 Les Trois Actes de la Piste des Tours — Deux bascules purement matérielles (Cases 2 et 6)
        </div>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
          <div class="bg-white/90 border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-emerald-950 text-sm mb-1">Acte 1 · La Confrontation (Tour 1)</div>
            <p class="text-slate-700">Sans Le Patron ni Sabotage dans le sac. <strong>2 dés par joueur</strong> (plus petit dé sur machine hors Oiseaux) + <strong>1 machine bonus garantie</strong> engagée au max de 2 dés.</p>
          </div>
          <div class="bg-white/90 border border-amber-200 rounded-xl p-3">
            <div class="font-bold text-amber-950 text-sm mb-1">Acte 2 · Le Patron (Tours 2 à 5)</div>
            <p class="text-slate-700"><em>Bascule Case 2 :</em> le jeton <strong>Le Patron</strong> entre au sac. Chacun garde ses <strong>2 dés cachés</strong> derrière son paravent jusqu'à l'Étape 4 + <strong>1 machine bonus garantie</strong>.</p>
          </div>
          <div class="bg-white/90 border border-rose-200 rounded-xl p-3">
            <div class="font-bold text-rose-950 text-sm mb-1">Acte 3 · L'Assaut (Tours 6 à 8)</div>
            <p class="text-slate-700"><em>Bascule Case 6 :</em> chacun hors Oiseaux range son 2<sup>nd</sup> dé dans la boîte (<strong>1 seul dé</strong>, <strong>frappe jumelée</strong> du Patron) + <strong>2 machines bonus garanties</strong> au max de 2 dés.</p>
          </div>
        </div>
      </div>

      <!-- LES 4 LOIS PHYSIQUES PERMANENTES -->
      <div class="rounded-2xl border-2 border-forest-800/20 bg-forest-50/60 p-5 space-y-3.5">
        <div>
          <span class="brique-badge">Règles d'or du plateau</span>
          <h3 class="text-xl font-bold text-forest-950 mt-1.5">Les 4 Lois Physiques permanentes</h3>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs text-slate-700">
          <div class="livret-law-card space-y-1.5">
            <div class="font-bold text-sm text-forest-950">Loi 1 · Parcelle survivante, Route Forestière &amp; Dernier Rempart</div>
            <p>
              Une <strong>parcelle survivante</strong> contient encore au moins 1 Arbre debout ou 1 Souche. Dès qu'elle tombe à 0 Arbre et 0 Souche, elle devient une <strong>Route Forestière</strong> (franchie par saut radial, vidant immédiatement Défenseurs en main, Piège/Croc/Insectes/Duel en réserve, Nid renvoyé Recto en frontière et machines repliées vers la bordure sinon vers le cœur). La parcelle survivante la plus proche du cœur est le <strong>Dernier Rempart</strong> du rayon (Coupe rase sur toute Percée).
            </p>
          </div>

          <div class="livret-law-card space-y-1.5" data-inv="INV-03">
            <div class="font-bold text-sm text-forest-950">Loi 2 · Débordements orientés (↻ / ↺), Rabattement &amp; Dégâts en miroir</div>
            <p>
              Une machine non altérée située sur son Dernier Rempart en colonne 2 (↻) ou 5 (↺) effectue un <strong>Débordement</strong> sans bouger à Seuil +0 sur le Dernier Rempart du 1<sup>er</sup> rayon voisin dans ce sens ; sans parcelle survivante dans la direction visée, la machine <strong>rabat sa frappe Sur place</strong>. Hors Dernier Rempart, l'Abatteuse renverse tous les Arbres en Souches puis <strong>retire définitivement 1 Souche</strong>, en miroir du Bulldozer qui renverse 1 Arbre puis retire toutes les Souches : <strong>toute Percée retire toujours au moins 1 pion de forêt</strong>.
            </p>
          </div>

          <div class="livret-law-card space-y-1.5" data-inv="INV-09">
            <div class="font-bold text-sm text-forest-950">Loi 3 · Unicité stricte des Pièges (≤ 1 par parcelle)</div>
            <p>
              La catégorie des Pièges réunit chaque <strong>Piège personnel</strong> (hors R) et le Croc unique de R : une parcelle ne peut <strong>jamais porter plus d'1 Piège</strong>. Face à toute frappe, le Piège <strong>pare seul la frappe</strong>, retourne dans sa réserve respective, allume <em>Piégeage</em> et préserve intacts Défenseurs et Insectes ; non déclenché, il persiste d'un tour à l'autre.
            </p>
          </div>

          <div class="livret-law-card space-y-1.5">
            <div class="font-bold text-sm text-forest-950">Loi 4 · Ordre universel sans vote &amp; Zéro mémoire cachée</div>
            <p>
              Toute simultanéité suit l'ordre fixe <strong>M → R → H → E → I → O</strong>, et sur un même rayon <strong>Abatteuse → Bulldozer</strong>. Toute impossibilité s'ignore sans compensation. Aucun effet ne crée de modificateur flottant « pour ce tour » non représenté physiquement sur la table.
            </p>
          </div>
        </div>
      </div>

      <!-- LES 6 VERBES DU CŒUR -->
      <div id="bloc-six-verbes" class="rounded-2xl border-2 border-emerald-300 bg-emerald-50/60 p-5 space-y-3">
        <div>
          <span class="brique-badge bg-emerald-100 text-emerald-950 border-emerald-300">Vocabulaire officiel V8.1</span>
          <h3 class="text-xl font-bold text-forest-950 mt-1.5">Les 6 Verbes Officiels du Cœur</h3>
          <p class="text-xs text-slate-600 mt-0.5">Six actions atomiques invariables employées par le Cœur et les Tuiles de Synergie :</p>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2.5 text-xs text-slate-700">
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-amber-900 mb-1">1. ⏪ Reculer</div>
            <p>Déplacer <strong>1 machine</strong> d'1 parcelle survivante vers la bordure (Routes sautées) ; sans effet s'il n'en existe aucune.</p>
          </div>
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-rose-900 mb-1">2. 🚫 Étouffer</div>
            <p>Retirer le <strong>marqueur d'engagement</strong> d'1 machine active de La fumée du cigare (jeton vers la Défausse du tour, dé rendu au joueur visité) : elle ne frappe ni n'avance ce tour.</p>
          </div>
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-purple-900 mb-1">3. 🌀 Altérer</div>
            <p>Poser <strong>1 jeton d'Altération</strong> de la Réserve sur 1 machine en forêt qui n'en porte pas encore (provoque une <strong>Marche arrière</strong> lors de son attaque en Étape 5).</p>
          </div>
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-emerald-900 mb-1">4. 💥 Semer au sac</div>
            <p>Glisser dans le sac opaque <strong>1 jeton Sabotage</strong> disponible au Campement, sans allumer d'icône.</p>
          </div>
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-indigo-900 mb-1">5. ⬅️ Glisser un Rêve</div>
            <p>Déplacer une tuile Rêve d'1 <strong>colonne libre de Rêve</strong> vers la gauche sur La fumée du cigare (ou la sortir automatiquement face <em>Repousse</em> depuis la colonne 1), sans emporter de marqueur machine.</p>
          </div>
          <div class="bg-white border border-emerald-200 rounded-xl p-3">
            <div class="font-bold text-lime-900 mb-1">6. 🐜 Pondre k</div>
            <p>Placer jusqu'à <strong>k Insectes</strong> de la réserve de l'Essaim sur une parcelle survivante désignée (ou prélevés ailleurs sur le plateau par I si la réserve manque).</p>
          </div>
        </div>
      </div>

      <div class="callout-principe">
        <div class="callout-title">📖 Lexique strict V8.1 — Un mot = un seul concept</div>
        <p>
          <strong>Colonne (1 à 6)</strong> désigne une case de <em>La fumée du cigare</em> ; <strong>Marqueur d'engagement</strong> désigne le jeton ou dé posé sur la colonne d'une machine active ; <strong>L'Assaut</strong> désigne exclusivement l'Acte 3 (Tours 6 à 8), tandis que les colonnes s'appellent <em>Enfoncement, Incursion, Revers et Pilonnage</em> ; un Rêve se joue en <strong>Mode Dérive</strong> (1 Défenseur) ou en <strong>Mode Étouffement</strong> (2 Défenseurs).
        </p>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- SECTION 3 : DÉROULÉ D'UN TOUR EN 6 ÉTAPES FLUIDES                   -->
    <!-- =================================================================== -->
    <section id="sec-deroule" class="mb-10 scroll-mt-24 space-y-5">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        3. Déroulé d'un Tour en 6 étapes fluides
      </h2>

      <!-- ÉTAPE 1 : PIOCHE, DÉS SECRETS ET VIGIE -->
      <div id="brique-preparation" class="brique-card scroll-mt-24 space-y-3">
        <div class="brique-header">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge">Étape 1</span>
            <h3 class="text-lg font-bold text-forest-950">Pioche au sac, Dés secrets &amp; Vigie des Oiseaux</h3>
          </div>
          <span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-700">🤫 Paravents fermés</span>
        </div>

        <ol class="space-y-2.5 text-sm text-slate-700 list-decimal pl-5">
          <li>
            <strong>Pioche secrète commune :</strong> chaque joueur pioche secrètement <strong>1 jeton</strong> dans le sac opaque (ordre <strong>M → R → H → E → I → O</strong> en pénurie ; tout jeton d'un rayon déjà rasé est écarté définitivement dans la boîte et immédiatement remplacé).
          </li>
          <li>
            <strong>Lancer secret sous paravent :</strong> aux Actes 1 et 2 (Tours 1 à 5), tous lancent leurs <strong>2 dés</strong> et les gardent tous deux <strong>cachés derrière son paravent</strong> jusqu'à l'Étape 4 (même sur Sabotage ou Le Patron, afin de préserver le mystère sur Le Patron !). À l'Acte 3 (Tours 6 à 8), chacun hors Oiseaux lance son unique dé restant (les Oiseaux lancent toujours 2 dés du Tour 1 au Tour 8).
          </li>
          <li>
            <strong>Orientation de la Vigie :</strong> à la <strong>fin de l'Étape 1</strong>, si les Oiseaux jouent, ils peuvent déplacer la <strong>Vigie</strong> devant n'importe quel rayon survivant (ou la laisser en place), désignant ainsi le point de <strong>Ralliement</strong> collectif.
          </li>
        </ol>
      </div>

      <!-- ÉTAPE 2 : POSE MUETTE -->
      <div id="brique-pose" class="brique-card scroll-mt-24 space-y-3">
        <div class="brique-header">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge">Étape 2</span>
            <h3 class="text-lg font-bold text-forest-950">Pose muette des 2 Défenseurs (Réflexion → Définitif)</h3>
          </div>
          <span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-700">🤫 Silence tactique complet</span>
        </div>

        <ol class="space-y-3 text-sm text-slate-700 list-decimal pl-5">
          <li>
            <strong>Premier Défenseur (posé directement face <em>Définitif</em>) :</strong> en temps réel libre, chacun pose son 1<sup>er</sup> pion face <strong>Définitif</strong> sur :
            <ul class="list-disc pl-5 mt-1 space-y-0.5 text-slate-600 text-xs sm:text-sm">
              <li>une parcelle survivante de <strong>son propre rayon</strong> (ou de n'importe quel rayon si son rayon est rasé) ;</li>
              <li>une parcelle survivante du <strong>rayon de la Vigie</strong> (<strong>Ralliement</strong> ouvert par les Oiseaux) ;</li>
              <li>une tuile Recto non construite de <strong>ses 2 frontières</strong> dont l'accueil est disponible (et comptant 0 ou 1 pion) ;</li>
              <li ${_livretModAttrs('REVES', showReves, '')}>une tuile <strong>Rêve</strong> active sur La fumée du cigare (2 places maximum par Rêve) ;</li>
              <li>une place libre sur <strong>Le Campement</strong> (2 places maximum, s'il porte au moins 1 Sabotage).</li>
              <li><em>Exception des Humains :</em> H (2 Chamanes identiques) a accès à toute cible légale de la table entière dès ce 1<sup>er</sup> pion !</li>
            </ul>
          </li>
          <li>
            <strong>Second Défenseur (face <em>Réflexion</em> → validé face <em>Définitif</em>) :</strong> chacun pose son second pion face <strong>Réflexion</strong> sur toute cible légale de la table (et M peut associer le jeton <em>Duel</em> à l'un de ses pions en forêt), l'ajuste librement, puis le retourne irréversiblement sur <strong>Définitif</strong>. Dès que N − 1 joueurs ont validé, le dernier joueur effectue au plus 1 <strong>ultime ajustement</strong> puis valide.
          </li>
        </ol>

        <div class="callout-exemple">
          <div class="callout-title">💡 Exemple concret — Ralliement muet autour de la Vigie</div>
          <p>
            En fin de l'Étape 1, l'Oiseau a placé la <em>Vigie</em> devant un rayon menacé : dès le 1<sup>er</sup> pion, n'importe quel allié peut venir renforcer ce rayon par <em>Ralliement</em> sans attendre son second pion.
          </p>
        </div>
      </div>

      <!-- ÉTAPE 3 & ÉTAPE 4 : CONSTRUCTIONS, CAMPEMENT & OUVERTURE EN 4 TEMPS -->
      <div id="brique-ouverture-reves" class="brique-card scroll-mt-24 space-y-3.5">
        <div class="brique-header">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge">Étapes 3 &amp; 4</span>
            <h3 class="text-lg font-bold text-forest-950">Constructions, Le Campement &amp; Ouverture des paravents (Temps 1 → 4)</h3>
          </div>
          <span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-emerald-100 text-emerald-800">🗣️ Paravents ouverts à l'Étape 4</span>
        </div>

        <div id="brique-depot-sabotage" class="rounded-xl border border-emerald-200 bg-emerald-50/50 p-3.5 space-y-2 text-xs sm:text-sm text-slate-700">
          <div class="font-bold text-forest-950">Étape 3 (paravents encore fermés) — Constructions &amp; Le Campement (2 places max)</div>
          <ul class="list-disc pl-5 space-y-1.5">
            <li>
              <strong>Constructions à 2 Défenseurs (ordre M → R → H → E → I → O des gouverneurs) :</strong>
              <span ${_livretModAttrs('GARDIENS', showGardiens, '')}><strong>Gardien</strong> posé droit sur une icône libre de La Piste des Gardiens ;</span>
              <span ${_livretModAttrs('REVES', showReves, '')}><strong>Rêve</strong> posé exclusivement en <strong>colonne 6</strong> si elle est libre de Rêve ;</span>
              <span ${_livretModAttrs('ESSAIM', showEssaim, '')}><strong>Nid</strong> posé sur une parcelle survivante sans machine ni autre Nid de l'un des 2 rayons de sa frontière.</span>
              Ses 2 Défenseurs <strong>rentrent en main</strong> immédiatement !
            </li>
            <li>
              <strong>Le Campement à 2 Défenseurs :</strong> on <strong>Sème au sac</strong> 1 Sabotage du Campement (sans allumer d'icône) et les 2 Défenseurs <strong>rentrent en main</strong> (de 3 à 6 joueurs). Tout Défenseur isolé (1/2) ou dont la construction est devenue impossible rentre également en main aussitôt.
            </li>
          </ul>
        </div>

        <div class="space-y-2 text-sm text-slate-700" data-inv="INV-17">
          <p>
            <strong>Étape 4 — Ouverture des paravents en 4 Temps stricts :</strong> tout le monde soulève son paravent (parole libre !).
          </p>
          <ol class="list-decimal pl-5 space-y-2 text-xs sm:text-sm">
            <li>
              <strong>Temps 1 — Engagement des machines :</strong>
              chacun retient le plus petit de ses dés sur sa machine (Oiseaux : choix libre ; tout dé non retenu quitte la table).
              <strong>(1a) Le Patron</strong> (pioché par un joueur P aux Tours 2 à 8) rejoint la Défausse du tour et dresse sa figurine devant le rayon de P : toute machine encore sur le rayon de P dont le jeton n'est révélé chez personne ce tour est engagée par ses dés (Acte 2 : dé le plus fort → Abatteuse, dé le plus faible → Bulldozer ; Acte 3 : <strong>frappe jumelée</strong> des deux machines disponibles sur la même colonne, Oiseaux choisissant librement lequel de leurs 2 dés sert).
              <strong>(1b) Tirages bonus à machines garanties :</strong> piochez au sac jusqu'à engager effectivement <strong>1 machine disponible</strong> (Tours 1–5) ou <strong>2 machines disponibles</strong> (Tours 6–8), ou jusqu'à épuisement du sac, chacune engagée au <strong>plus élevé</strong> de 2 dés lancés publiquement (tout jeton sans effet tiré au passage — Sabotage, Le Patron, machine déjà engagée — rejoint la Défausse du tour).
              <strong>(1c) Pose des marqueurs (ordre M → O) :</strong> <strong>toutes</strong> les machines engagées (même celles portant une Altération !) reçoivent leur <strong>marqueur d'engagement</strong> unique sur leur colonne.
            </li>
            <li>
              <strong>Temps 2 — Sabotages des joueurs (ordre M → O) :</strong> chaque Sabotage révélé derrière un paravent fait <strong>Reculer</strong> d'1 parcelle une machine du rayon du joueur ou d'un rayon voisin, allume <strong>Sabotage</strong>, puis rejoint la Défausse du tour.
            </li>
            <li id="brique-nids-production" ${_livretModAttrs('ESSAIM', showEssaim, 'scroll-mt-24')}>
              <strong>Temps 3 — L'Essaim (uniquement si les Insectes jouent) :</strong>
              <strong>(3a) Éclosion</strong> en ordre libre de chaque Nid actif en forêt : il <strong>Pond 1</strong> Insecte sur sa parcelle ou une parcelle survivante adjacente de son rayon, applique sa fenêtre <em>Éclosion</em> éventuelle, puis allume <strong>Insecte</strong>.
              <strong>(3b) Harcèlement</strong> en ordre libre : pour toute machine active non encore harcelée dont la parcelle porte ≥ 1 Insecte, I peut défausser en réserve 1 Insecte de cette parcelle pour décaler son marqueur de <strong>−1 ou +1 colonne</strong> (borné à 1..6, max 1 par machine/tour), puis allumer <strong>Insecte</strong>.
            </li>
            <li ${_livretModAttrs('REVES', showReves, '')}>
              <strong>Temps 4 — Rêves défendus (de gauche à droite, 1 ou 2 Défenseurs max) :</strong>
              <ul>
                <li><strong>• Mode Dérive (1 Défenseur) :</strong> le Rêve n'étouffe rien et <strong>Glisse</strong> vers la colonne libre de Rêve immédiatement à gauche — ou sort automatiquement sur sa frontière face <em>Repousse</em> s'il occupait déjà la colonne 1 (sa place quitte la piste).</li>
                <li><strong>• Mode Étouffement (2 Défenseurs) :</strong> s'il y a au moins 1 machine active sur sa colonne, le Rêve <strong>Étouffe 1 seule machine active</strong> (<strong>sans dériver</strong>), et déclenche <strong>Envoûtement</strong> si au moins 1 pion de E y participe (Altérer la machine étouffée) ; s'il n'y a aucune machine active sur sa colonne, il bascule en Dérive vers la gauche (ou sort en <em>Repousse</em> depuis la colonne 1).</li>
                <li><strong>• Clôture :</strong> appliquez l'éventuelle fenêtre <em>Rêve</em>, tous les Défenseurs du Rêve <strong>rentrent en main</strong>, puis allumez l'icône <strong>Rêve</strong> (si A ≥ 1).</li>
              </ul>
            </li>
          </ol>
        </div>

        <div class="callout-gardefou">
          <div class="callout-title">🛡️ Garde-fou Le Patron — Sanction plafonnée &amp; repère visuel devant le paravent</div>
          <p>
            Durant les Attaques, dès le 1<sup>er</sup> Arbre debout abattu sur le rayon portant la figurine <strong>Le Patron</strong>, le joueur visité démonte au plus 1 tuile active sur le plateau (<strong>max 1 tuile par tour</strong>, renvoyée Recto sur sa frontière ; les tuiles en Repousse sont intouchables) et pose aussitôt la figurine <strong>devant le paravent</strong> jusqu'au Ménage pour matérialiser que la sanction a déjà frappé.
          </p>
        </div>
      </div>

      <!-- ÉTAPE 5 : ATTAQUES -->
      <div id="brique-attaques-piegeages" class="brique-card scroll-mt-24 space-y-4">
        <div class="brique-header">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge">Étape 5</span>
            <h3 class="text-lg font-bold text-forest-950">Attaques des Machines (Colonnes 1 → 6)</h3>
          </div>
          <span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-rose-100 text-rose-800">⚔️ Ordre M → O · Abatteuse → Bulldozer</span>
        </div>

        <p class="text-sm text-slate-700">
          À l'entrée en Étape 5, 100 % des Défenseurs encore sur le plateau se trouvent en forêt. Parcourez les colonnes <strong>1 à 6</strong> de <strong>La fumée du cigare</strong> ; dans chaque colonne, résolvez les machines actives dans l'ordre <strong>M → R → H → E → I → O</strong> (Abatteuse avant Bulldozer sur un même rayon) selon la fiche en 9 points :
        </p>

        <div class="bg-amber-50/70 border border-amber-300 rounded-xl p-3.5 space-y-1.5 text-xs sm:text-sm text-slate-800">
          <div class="font-bold text-amber-950">Formule unique du Seuil de Parade (sans jeton sur les machines)</div>
          <p class="font-medium">
            <strong>Seuil</strong> = <strong>chiffre gravé de la parcelle ciblée</strong> (<span class="dyn-span">${dotationSpaced}</span>)
            <strong>+ 1 si la machine non altérée attaque depuis les colonnes 3, 4 ou 6</strong> (Revers ou Pilonnage ; toujours <strong>+0 en Marche arrière</strong>) — soit un Seuil compris entre <strong>1 et 4 maximum</strong>.
          </p>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
          <div class="bg-slate-50 border border-slate-200 rounded-xl p-3.5 space-y-1.5 text-slate-700">
            <div class="font-bold text-forest-900">🛡️ Points 1 à 4 — Cible, Marche arrière &amp; Protections</div>
            <ol class="list-decimal pl-4 space-y-1">
              <li><strong>Loi passive préalable</strong> éventuelle sur cette colonne.</li>
              <li><strong>Cible &amp; Seuil :</strong> si la machine porte une <strong>Altération</strong>, elle frappe en <strong>Marche arrière</strong> (<em>Derrière</em>, ou rabattue <em>Sur place</em> sans bordure, toujours à <strong>Seuil +0</strong>) ; sinon : Sur place (1, 4, 6), Devant (2, 5 — ou <strong>Débordement</strong> à Seuil +0 sur le Dernier Rempart du 1<sup>er</sup> voisin ↻ / ↺ si déjà sur son Dernier Rempart), Derrière (3) ; rabattement Sur place s'il n'y a aucune parcelle survivante dans la direction visée.</li>
              <li><strong>Zéro frappe sans dégât :</strong> toute parcelle ciblée étant survivante (≥ 1 Arbre ou 1 Souche), toute Percée retire toujours au moins 1 pion de forêt.</li>
              <li><strong>Protection (Piège ou Parade) :</strong> s'il y a un Piège (personnel ou Croc), il <strong>pare seul la frappe</strong>, regagne sa réserve, retient <em>Piégeage</em> et préserve Défenseurs et Insectes sur place ; sinon, <strong>tous les Défenseurs présents sur la parcelle rentrent aussitôt en main</strong> et si <code>Défenseurs présents${showEssaim ? ' + Insectes' : ''} ≥ Seuil</code>, défaussez <code>max(0, Seuil − Défenseurs)</code> Insectes et retenez <em>Parade</em>.</li>
            </ol>
          </div>
          <div class="bg-white border border-slate-200 rounded-xl p-3.5 space-y-1.5 text-slate-700">
            <div class="font-bold text-rose-900">🪓 Points 5 à 9 — Percée, Mouvement, Icône &amp; Patron</div>
            <ol start="5" class="list-decimal pl-4 space-y-1">
              <li><strong>Percée (non protégée) :</strong> retirez le Duel éventuel ; sur le <strong>Dernier Rempart</strong>, infligez une <strong>Coupe rase</strong> (tous les Arbres et toutes les Souches retirés → Route Forestière) ; ailleurs, l'Abatteuse couche tous les Arbres en Souches puis retire <strong>1 Souche</strong>, et le Bulldozer couche 1 Arbre puis retire toutes les Souches. Aux Tours 1–7, inclinez le <strong>marqueur de Tour à 90°</strong> et retenez <em>Alerte</em>.</li>
              <li><strong>Mouvement post-frappe :</strong> en <strong>Marche arrière</strong>, la machine <strong>Recule</strong> d'1 parcelle survivante vers la bordure (le Duel ne bloque pas le Recul) puis rend son Altération en réserve ; sinon, en colonnes 1, 2, 5 hors Dernier Rempart initial, elle avance d'1 parcelle survivante vers le cœur (bloquée à l'entrée comme à la sortie par le <strong>Duel</strong>).</li>
              <li><strong>Icône (si A ≥ 1) :</strong> allumez l'icône retenue (<em>Piégeage</em>, <em>Parade</em> ou <em>Alerte</em>).</li>
              <li><strong>Sanction Le Patron :</strong> si ≥ 1 Arbre debout a été abattu sur le rayon portant la figurine, démontez au plus 1 tuile active et posez la figurine <strong>devant le paravent</strong>.</li>
              <li><strong>Fin d'activation :</strong> retirez le marqueur d'engagement (jeton vers la <strong>Défausse du tour</strong>).</li>
            </ol>
          </div>
        </div>
      </div>

      <!-- ÉTAPE 6 : ACCALMIE, BILAN & MÉNAGE -->
      <div id="brique-menage" class="brique-card scroll-mt-24 space-y-3" data-inv="INV-18">
        <div class="brique-header">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge">Étape 6</span>
            <h3 class="text-lg font-bold text-forest-950">Accalmie (Tours 1–7), Bilan des Victoires &amp; Ménage</h3>
          </div>
          <span class="px-2 py-0.5 rounded-full text-xs font-semibold bg-slate-100 text-slate-700">🌱 Clôture ou transition</span>
        </div>

        <ol class="space-y-2.5 text-sm text-slate-700 list-decimal pl-5">
          <li>
            <strong>Accalmie (Tours 1 à 7 uniquement — aucune Accalmie au Tour 8) :</strong> tout Défenseur encore présent en forêt est pleinement disponible ; dans l'ordre <strong>M → R → H → E → I → O</strong>, chaque Peuple peut effectuer <strong>au plus 1 action</strong> :
            <ul class="list-disc pl-5 mt-1 space-y-0.5 text-xs sm:text-sm text-slate-600">
              <li><strong>Poser son Piège personnel</strong> (hors R, s'il est en réserve) sur une parcelle survivante de son rayon sans machine ni Piège portant <strong>≥ 2 Défenseurs présents</strong> ;</li>
              <li><strong>Poser ou déplacer le Croc</strong> (exclusif à R, depuis sa réserve ou sa parcelle actuelle) vers une autre parcelle survivante de <strong>n'importe quel rayon</strong> sans machine ni Piège portant <strong>≥ 1 Défenseur présent</strong> ;</li>
              <li ${_livretModAttrs('GARDIENS', showGardiens, '')}><strong>Enraciner 1 Gardien incliné</strong> (jamais un Gardien resté droit !) gouverné par son Peuple, en faisant rentrer en main <strong>1 Défenseur présent</strong> sur l'un des 2 rayons de sa frontière (retourné face <em>Repousse</em> sur sa frontière) ;</li>
              <li ${_livretModAttrs('ESSAIM', showEssaim, '')}><strong>Enraciner 1 Nid actif</strong> (exclusif à I), en faisant rentrer en main <strong>1 Défenseur présent</strong> sur la parcelle même de ce Nid (retourné face <em>Repousse</em> sur sa frontière ; les Insectes restent sur la parcelle).</li>
            </ul>
          </li>
          <li>
            <strong>Bilan (Victoires anticipées aux Tours 1 à 7 ou fin du Tour 8) :</strong> grâce aux Rêves sortis de la colonne 1 (Mode Dérive ou sans machine) au Temps 4 et à l'Enracinement à l'Accalmie, testez aux Tours 1 à 7 <strong>Le Sommeil du Patron</strong> (<code>R_rep ≥ o + 1</code>, exclusivement des Rêves) et <strong>L'Éveil de la Forêt</strong> (<code>G_rep ≥ A + 1</code> et marqueur de Tour resté droit, exclusivement des Gardiens) ; si au moins l'une est remplie (ou au Tour 8), passez au décompte final après application des versos Repousse !
          </li>
          <li>
            <strong>Ménage (Tours 1 à 7 si la partie continue) :</strong> tous les Défenseurs encore en forêt rentrent en main et la figurine Le Patron quitte la table ; tous les Gardiens inclinés se redressent ; toute la <strong>Défausse du tour</strong> rentre dans le sac en un seul geste ; avancez et redressez le marqueur de Tour en exécutant les bascules éventuelles (<strong>Case 2 :</strong> glissez le jeton Le Patron au sac avant de mélanger ; <strong>Case 6 :</strong> chacun hors Oiseaux range son second dé dans la boîte) puis mélangez le sac.
          </li>
        </ol>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- SECTION 4 : LES 3 MODULES DE FAMILLES & DÉCOMPTE FINAL              -->
    <!-- =================================================================== -->
    <section id="sec-modules" class="mb-10 scroll-mt-24 space-y-5">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        4. Les 3 Modules de Familles &amp; Décompte Final
      </h2>

      <!-- MODULE GARDIENS & ÉVEIL -->
      <div id="brique-gardiens-eveil" ${_livretModAttrs('GARDIENS', showGardiens, 'brique-card brique-card-amber scroll-mt-24 space-y-3')}>
        <div class="brique-header border-amber-200">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge bg-amber-100 text-amber-950 border-amber-300">Module Gardiens</span>
            <h3 class="text-lg font-bold text-amber-950">La Piste des Gardiens &amp; L'Éveil de la Forêt (🐆 Mammifères, 🐍 Reptiles, 🦜 Oiseaux)</h3>
          </div>
          <span class="px-2.5 py-0.5 rounded-full text-xs font-bold ${tableGardiensActif ? 'bg-amber-200 text-amber-950' : 'bg-slate-200 text-slate-600'}">
            ${tableGardiensActif ? `Seuil d'Éveil : ≥ ${tableEveilTarget} Gardiens en Repousse (A + 1) &amp; 0 Percée` : 'Inactif sur votre table'}
          </span>
        </div>

        <p class="text-sm text-slate-700">
          ${tableGardiensActif
            ? `<span class="dyn-span">Votre table compte <strong>${tableNbAnimaux} Peuple(s) Animal Sauvage</strong> (${tableEveilPool} Gardiens). Aux Tours 1 à 7, vous remportez <strong>L'Éveil de la Forêt</strong> dès que <code>G_rep ≥ ${tableEveilTarget}</code> (formule <strong>A + 1</strong>, exclusivement des Gardiens) ET que le marqueur de Tour est resté droit (0 Percée ce tour).</span>`
            : '<span class="dyn-span">Condition inactive dans cette partie (aucun Peuple Animal Sauvage autour de la table).</span>'}
        </p>

        <ul class="space-y-1.5 text-xs sm:text-sm text-slate-700 list-disc pl-5">
          <li><strong>Une famille, une fenêtre (Icône) :</strong> 6 icônes (Aube : <em>Sabotage, Rêve, Insecte</em> | Bataille : <em>Piégeage, Parade, Alerte</em>), max 1 Gardien par icône, incliné à 90° après activation.</li>
          <li><strong>Enracinement mérité :</strong> seul un Gardien <strong>incliné</strong> (qui a effectivement servi ce tour) peut être Enraciné à l'Accalmie grâce à 1 Défenseur présent sur l'un des 2 rayons de sa frontière.</li>
        </ul>
      </div>

      <!-- MODULE RÊVES & SOMMEIL -->
      <div id="brique-reves-sommeil" ${_livretModAttrs('REVES', showReves, 'brique-card brique-card-purple scroll-mt-24 space-y-3')}>
        <div class="brique-header border-purple-200">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge bg-purple-100 text-purple-950 border-purple-300">Module Rêves</span>
            <h3 class="text-lg font-bold text-purple-950">Rêves à 2 places, Mode Dérive / Étouffement &amp; Le Sommeil du Patron (🏹 Humains, ✨ Entités)</h3>
          </div>
          <span class="px-2.5 py-0.5 rounded-full text-xs font-bold ${tableNbReves > 0 ? 'bg-purple-200 text-purple-950' : 'bg-slate-200 text-slate-600'}">
            ${tableNbReves > 0 ? `${tableNbReves} Rêves · Sommeil ≥ ${tableSommeilTarget} Rêves en Repousse (o + 1)` : 'Inactif sur votre table'}
          </span>
        </div>

        <p class="text-sm text-slate-700">
          ${tableNbReves > 0
            ? `<span class="dyn-span">Votre table compte <strong>${tableNbReves} tuiles Rêve</strong>. Aux Tours 1 à 7, vous remportez <strong>Le Sommeil du Patron</strong> dès que <code>R_rep ≥ ${tableSommeilTarget}</code> (formule <strong>o + 1</strong>, exclusivement des tuiles Rêve en Repousse).</span>`
            : '<span class="dyn-span">Condition inactive dans cette partie (aucun Peuple Onirique autour de la table).</span>'}
        </p>

        <ul class="space-y-1.5 text-xs sm:text-sm text-slate-700 list-disc pl-5">
          <li><strong>Entrée en colonne 6 &amp; loi des 2 places :</strong> un Rêve ne se construit que si la <strong>colonne 6</strong> est libre de Rêve. Au Temps 4, <strong>1 Défenseur</strong> active le <strong>Mode Dérive</strong> (glissement d'1 colonne libre vers la gauche, ou sortie automatique en <em>Repousse</em> depuis la colonne 1) ; <strong>2 Défenseurs</strong> activent le <strong>Mode Étouffement</strong> (étouffe 1 seule machine active de sa colonne sans dériver, avec <em>Envoûtement</em> si E y participe — ou bascule en Dérive si aucune machine active n'occupe sa colonne).</li>
        </ul>
      </div>

      <!-- MODULE ESSAIM -->
      <div id="brique-peuple-insectes" ${_livretModAttrs('ESSAIM', showEssaim, 'brique-card brique-card-lime scroll-mt-24 space-y-3')} data-inv="INV-16">
        <div class="brique-header border-lime-200">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge bg-lime-100 text-lime-950 border-lime-300">Module Essaim</span>
            <h3 class="text-lg font-bold text-lime-950">Module Essaim en circuit fermé &amp; Nids de Repousse (🐜 Insectes)</h3>
          </div>
          <span class="px-2.5 py-0.5 rounded-full text-xs font-bold ${tableEssaimActif ? 'bg-lime-200 text-lime-950' : 'bg-slate-200 text-slate-600'}">
            ${tableEssaimActif ? '5 Insectes en circuit fermé · Actif' : 'Inactif sans les Insectes'}
          </span>
        </div>

        <p class="text-sm text-slate-700">
          <strong>Circuit fermé de 5 Insectes :</strong> 2 Insectes d'<strong>Essaim fondateur</strong> sur le rayon I au départ + 3 en réserve publique (en forêt + réserve = 5 à tout instant). Uniquement en forêt sur les parcelles survivantes : <strong>Éclosion</strong> autonome (Pondre 1) de chaque Nid actif au Temps 3a, <strong>Harcèlement</strong> ±1 colonne en ordre libre au Temps 3b, appoint de Seuil en Parade classique, et Enracinement d'un Nid à l'Accalmie pour convertir ses Souches survivantes en Arbres debout au décompte final.
        </p>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- SECTION 5 : LES 6 PEUPLES ACTIFS DÈS LE TOUR 1                      -->
    <!-- =================================================================== -->
    <section id="sec-peuples" class="mb-10 scroll-mt-24 space-y-5">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        5. Les 6 Peuples : Identités asymétriques actives dès le Tour 1
      </h2>

      <p class="text-sm text-slate-700 leading-relaxed">
        En Version 8.1, chacun des six Peuples entre immédiatement dans la partie dès la mise en place avec son identité matérielle complète, sans dépendre d'aucune tuile particulière :
      </p>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-3.5 text-xs text-slate-700">
        <div ${_livretPeupleAttrs('M', isPeupleVisible('M'), 'livret-peuple-card border-t-4 border-t-amber-500 space-y-2')} data-inv="INV-11">
          <div class="flex items-center justify-between">
            <div class="font-bold text-sm text-amber-950">🐆 Mammifères</div>
            <span class="px-2 py-0.5 rounded bg-amber-100 text-amber-900 font-semibold">Animal · Gardiens</span>
          </div>
          <p class="text-slate-600"><strong>Matériel :</strong> 1 jeton <strong>Duel</strong> <strong>mono-face</strong>.</p>
          <ul class="list-disc pl-4 space-y-1">
            <li>Posé ou déplacé à l'Étape 2 sur la parcelle d'un Défenseur de M en forêt (figé dès validation de ses 2 pions).</li>
            <li>Lors de l'Avancée (point 6), aucune machine ne peut <strong>entrer sur la parcelle du Duel ni la quitter</strong> cette parcelle pour avancer vers le cœur. Persiste jusqu'à une Percée sur sa parcelle ou une Route.</li>
          </ul>
        </div>

        <div ${_livretPeupleAttrs('R', isPeupleVisible('R'), 'livret-peuple-card border-t-4 border-t-emerald-600 space-y-2')} data-inv="INV-12">
          <div class="flex items-center justify-between">
            <div class="font-bold text-sm text-emerald-950">🐍 Reptiles</div>
            <span class="px-2 py-0.5 rounded bg-emerald-100 text-emerald-900 font-semibold">Animal · Gardiens</span>
          </div>
          <p class="text-slate-600"><strong>Matériel :</strong> 1 jeton Croc unique (posant son <strong>Croc fondateur</strong> sur R à la mise en place ; 0 autre Piège personnel).</p>
          <ul class="list-disc pl-4 space-y-1">
            <li>À l'Accalmie (Tours 1 à 7), R peut poser ou déplacer le Croc (depuis sa réserve ou sa parcelle actuelle) vers toute autre parcelle survivante de <strong>n'importe quel rayon</strong> sans machine ni Piège portant <strong>au moins 1 Défenseur présent</strong>.</li>
          </ul>
        </div>

        <div ${_livretPeupleAttrs('O', isPeupleVisible('O'), 'livret-peuple-card border-t-4 border-t-sky-500 space-y-2')} data-inv="INV-13">
          <div class="flex items-center justify-between">
            <div class="font-bold text-sm text-sky-950">🦜 Oiseaux</div>
            <span class="px-2 py-0.5 rounded bg-sky-100 text-sky-900 font-semibold">Animal · Gardiens</span>
          </div>
          <p class="text-slate-600"><strong>Matériel :</strong> figurine <strong>Vigie</strong> (dressée sur O au départ) &amp; 2 dés permanents T1–T8.</p>
          <ul class="list-disc pl-4 space-y-1">
            <li>Pioche commune d'1 jeton ; conserve 2 dés à l'Acte 3 et choisit librement son dé retenu (y compris sous Le Patron).</li>
            <li>À la <strong>fin de l'Étape 1</strong>, O peut orienter la Vigie devant tout rayon survivant, ouvrant le <strong>Ralliement</strong> du 1<sup>er</sup> Défenseur de tous les joueurs sur ce rayon.</li>
          </ul>
        </div>

        <div ${_livretPeupleAttrs('H', isPeupleVisible('H'), 'livret-peuple-card border-t-4 border-t-rose-500 space-y-2')} data-inv="INV-14">
          <div class="flex items-center justify-between">
            <div class="font-bold text-sm text-rose-950">🏹 Humains</div>
            <span class="px-2 py-0.5 rounded bg-rose-100 text-rose-900 font-semibold">Onirique · Rêves</span>
          </div>
          <p class="text-slate-600"><strong>Matériel :</strong> <strong>2 figurines Chamanes identiques</strong>.</p>
          <ul class="list-disc pl-4 space-y-1">
            <li><strong>Entraide universelle :</strong> ignore toute restriction de rayon et de frontière sur toute la table dès le 1<sup>er</sup> Défenseur (parcelles, frontières, Rêves ou Campement).</li>
            <li>Sur un Rêve, chaque Chamane compte comme 1 Défenseur standard pour déclencher le <strong>Mode Dérive</strong> (1 pion) ou le <strong>Mode Étouffement</strong> (2 pions).</li>
          </ul>
        </div>

        <div ${_livretPeupleAttrs('E', isPeupleVisible('E'), 'livret-peuple-card border-t-4 border-t-purple-500 space-y-2')} data-inv="INV-15">
          <div class="flex items-center justify-between">
            <div class="font-bold text-sm text-purple-950">✨ Entités</div>
            <span class="px-2 py-0.5 rounded bg-purple-100 text-purple-900 font-semibold">Onirique · Rêves</span>
          </div>
          <p class="text-slate-600"><strong>Matériel :</strong> 3 jetons d'Altération en <strong>circuit fermé</strong> (1 <strong>Altération fondatrice</strong> sur E au départ + 2 en réserve).</p>
          <ul class="list-disc pl-4 space-y-1">
            <li><strong>Marche arrière :</strong> une machine altérée s'engage normalement au Temps 1, puis à son tour d'attaquer en Étape 5 frappe <strong>Derrière à Seuil +0</strong>, <strong>Recule</strong> d'1 parcelle et rend son Altération en réserve.</li>
            <li><strong>Envoûtement :</strong> lorsqu'un Rêve en <em>Mode Étouffement</em> portant ≥ 1 pion de E Étouffe 1 machine, E Altère aussitôt la machine tout juste étouffée.</li>
          </ul>
        </div>

        <div ${_livretPeupleAttrs('I', isPeupleVisible('I'), 'livret-peuple-card border-t-4 border-t-lime-600 space-y-2')}>
          <div class="flex items-center justify-between">
            <div class="font-bold text-sm text-lime-950">🐜 Insectes</div>
            <span class="px-2 py-0.5 rounded bg-lime-100 text-lime-900 font-semibold">Symbiotique · Essaim</span>
          </div>
          <p class="text-slate-600"><strong>Matériel :</strong> 5 jetons Insecte en circuit fermé (2 fondateurs sur I + 3 en réserve) &amp; 5 Nids.</p>
          <ul class="list-disc pl-4 space-y-1">
            <li>Gouverne l'Éclosion autonome (Pondre 1 au Temps 3a), le Harcèlement ±1 colonne en ordre libre (Temps 3b), la Parade d'appoint et l'Enracinement de Nid pour convertir ses Souches au décompte final.</li>
          </ul>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- SECTION 6 : MÉMENTO DE TABLE & ARBITRAGES DE RÉFÉRENCE              -->
    <!-- =================================================================== -->
    <section id="sec-memento" class="page-break mb-4 scroll-mt-24 space-y-4">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        6. Mémento de table &amp; Arbitrages de référence (V8.1)
      </h2>

      <div id="brique-memento" class="brique-card scroll-mt-24 space-y-4">
        <div class="brique-header">
          <div class="flex items-center gap-2.5 flex-wrap">
            <span class="brique-badge">Aide de jeu</span>
            <h3 class="text-lg font-bold text-forest-950">Mémento imprimable — La fumée du cigare &amp; 3 Actes</h3>
          </div>
          <span class="text-xs font-mono text-forest-700">Fiche synthèse · Table à ${n} joueurs</span>
        </div>

        <!-- TABLEAU LA FUMÉE DU CIGARE -->
        <div>
          <h4 class="text-xs font-bold uppercase tracking-wider text-forest-800 mb-1.5">La fumée du cigare — 6 colonnes imprimées en dur (hors Marche arrière : Derrière / +0 puis Recul)</h4>
          <div class="overflow-x-auto border border-slate-200 rounded-xl">
            <table class="w-full text-xs text-left border-collapse">
              <thead class="bg-forest-900 text-white">
                <tr>
                  <th class="p-2">Colonne</th>
                  <th class="p-2">Tactique fixe</th>
                  <th class="p-2">Cible</th>
                  <th class="p-2">Seuil</th>
                  <th class="p-2">Avancée (point 6)</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200 text-slate-700">
                <tr>
                  <td class="p-1.5 font-bold">1</td>
                  <td class="p-1.5 font-semibold">Enfoncement</td>
                  <td class="p-1.5">Sur place</td>
                  <td class="p-1.5">Chiffre gravé (+0)</td>
                  <td class="p-1.5">+1 parcelle vers le cœur (hors Dernier Rempart initial)</td>
                </tr>
                <tr>
                  <td class="p-1.5 font-bold">2</td>
                  <td class="p-1.5 font-semibold">Incursion (↻)</td>
                  <td class="p-1.5">Devant (ou Débordement ↻ sur Dernier Rempart voisin)</td>
                  <td class="p-1.5">Chiffre gravé (+0)</td>
                  <td class="p-1.5">+1 parcelle vers le cœur (hors Débordement)</td>
                </tr>
                <tr class="bg-amber-50/40">
                  <td class="p-1.5 font-bold">3</td>
                  <td class="p-1.5 font-semibold">Revers</td>
                  <td class="p-1.5">Derrière (rabattement Sur place si aucune bordure survivante)</td>
                  <td class="p-1.5 font-bold text-amber-900">Chiffre gravé + 1</td>
                  <td class="p-1.5">— (reste sur place)</td>
                </tr>
                <tr class="bg-amber-50/40">
                  <td class="p-1.5 font-bold">4</td>
                  <td class="p-1.5 font-semibold">Pilonnage</td>
                  <td class="p-1.5">Sur place</td>
                  <td class="p-1.5 font-bold text-amber-900">Chiffre gravé + 1</td>
                  <td class="p-1.5">— (reste sur place)</td>
                </tr>
                <tr>
                  <td class="p-1.5 font-bold">5</td>
                  <td class="p-1.5 font-semibold">Incursion (↺)</td>
                  <td class="p-1.5">Devant (ou Débordement ↺ sur Dernier Rempart voisin)</td>
                  <td class="p-1.5">Chiffre gravé (+0)</td>
                  <td class="p-1.5">+1 parcelle vers le cœur (hors Débordement)</td>
                </tr>
                <tr class="bg-amber-50/40">
                  <td class="p-1.5 font-bold">6</td>
                  <td class="p-1.5 font-semibold">Pilonnage</td>
                  <td class="p-1.5">Sur place</td>
                  <td class="p-1.5 font-bold text-amber-900">Chiffre gravé + 1</td>
                  <td class="p-1.5">— (reste sur place)</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- TABLEAU DES ARBITRAGES DE RÉFÉRENCE -->
        <div>
          <h4 class="text-xs font-bold uppercase tracking-wider text-forest-800 mb-1.5">⚖️ Arbitrages rapides de table (V8.1)</h4>
          <div class="overflow-x-auto border border-slate-200 rounded-xl">
            <table class="w-full text-xs text-left border-collapse">
              <thead class="bg-slate-800 text-white">
                <tr>
                  <th class="p-2 w-48">Situation à la table</th>
                  <th class="p-2">Arbitrage officiel V8.1</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200 text-slate-700">
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Coupe rase &amp; Dégâts en miroir</td>
                  <td class="p-2">Sur Dernier Rempart, toute Percée retire tous Arbres et Souches ; hors Dernier Rempart, Abatteuse (tous Arbres → Souches puis −1 Souche) et Bulldozer (1 Arbre → Souche puis toutes Souches) retirent toujours ≥ 1 pion.</td>
                </tr>
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Zéro posture &amp; Piège bouclier</td>
                  <td class="p-2">Hors Piège, tous les Défenseurs présents sur la parcelle ciblée rentrent immédiatement en main après la frappe ; seul un Piège pare devant eux et les préserve sur place jusqu'à l'Accalmie.</td>
                </tr>
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Marche arrière (Altération en Étape 5)</td>
                  <td class="p-2">La machine altérée s'engage normalement au Temps 1, puis en Étape 5 frappe <strong>Derrière à Seuil +0</strong> (ou Sur place sans bordure), <strong>Recule</strong> d'1 parcelle et rend son Altération en réserve.</td>
                </tr>
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Rêves à 2 places &amp; Fin anticipée</td>
                  <td class="p-2">Entrée en colonne 6 libre ; <strong>Mode Dérive</strong> (1 pion) ou <strong>Mode Étouffement</strong> (2 pions, sans dériver sauf colonne vide) ; en col. 1, toute Dérive sort en <em>Repousse</em>. Sommeil et Éveil comptent exclusivement leur propre famille.</td>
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
