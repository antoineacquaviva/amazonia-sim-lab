// =========================================================================
// data/livret_v6_0.js — Livret de Règles Modulaire & Synthèse Cœur (Amazonia V9.0)
// Architecture modulaire (Tronc commun + 3 Modules + 6 Peuples actifs T1 + 5 Verbes + 18 Invariants)
// =========================================================================

const LIVRET_SCHEMA_VERSION = "9.0.0";

const REGLES_COEUR_SYNTHESE = {
  "schema_version": "9.0.0",
  "but_et_format": "Jeu coopératif asymétrique à communication muette (3 à 6 joueurs parmi Mammifères, Reptiles, Oiseaux, Humains, Entités, Insectes ; 7 tours maximum portés par le retournement des 6 tuiles Colonne recto-verso de La fumée du cigare, sans compteur de tours dédié). Objectif commun : maximiser le nombre et le pourcentage d'Arbres debout à la fin de la partie (après application des seules tuiles retournées en Repousse) ou remporter dès les Tours 1 à 6 l'une des deux victoires anticipées (Le Sommeil du Patron ou L'Éveil de la Forêt, voire les deux simultanément). Matériel fini recto-verso : 11 × N pions uniques Arbre debout / Souche sur 5 parcelles 1 - 2 - 2 - 3 - 3, Dernier Rempart dynamique à Coupe rase, dégâts hors Dernier Rempart en un seul geste (aucune frappe sans effet), 6 tuiles Colonne évolutives sans Débordement latéral orientant 394 assises (197 paires chirales).",
  "cinq_verbes_du_coeur": {
    "Reculer": "Déplacer 1 machine d'1 parcelle survivante vers la bordure (Routes Forestières sautées) ; sans effet s'il n'en existe aucune.",
    "Étouffer": "Retirer d'une colonne de La fumée du cigare le jeton Machine d'1 machine active et le remettre directement dans le sac opaque : elle ne frappe ni n'avance durant le tour en cours (une machine altérée étouffée conserve son jeton d'Altération).",
    "Altérer": "Poser 1 jeton de la Réserve d'Altération sur 1 machine en forêt qui n'en porte pas encore (ignoré si la Réserve est vide ou sans cible ; déclenche une Marche arrière lors de sa prochaine attaque).",
    "Glisser un Rêve": "Déplacer une tuile Rêve vers une colonne libre de Rêve sur La fumée du cigare, en emportant les Défenseurs présents sur elle (sortie automatique en Repousse à gauche de la colonne 1).",
    "Pondre k": "Placer jusqu'à k Insectes de la réserve de l'Essaim sur une parcelle survivante désignée ; s'il en manque en réserve, I peut prélever chaque Insecte manquant sur une autre parcelle du plateau (sinon le surplus est ignoré)."
  },
  "quatre_fenetres_tuiles": {
    "Déclencheur": "Gardiens uniquement : lorsque Parade, Furtivité ou Entraide s'allume sur La Piste des Gardiens et incline ce Gardien droit à 90°.",
    "Rêve": "Rêves uniquement : au point 2 de la fiche d'un Rêve défendu lors du passage sur sa colonne.",
    "Loi passive": "Rêves uniquement (max 2 sur 30 tuiles) : active tant que le Rêve occupe une colonne sur La fumée du cigare.",
    "Éclosion": "Nids uniquement : lors de l'Éclosion du Nid actif à l'Engagement (juste après son Pondre 1)."
  },
  "principes_transverses": {
    "ordre_universel_et_gouvernance": "Ordre fixe M → R → H → E → I → O ; sur un même rayon, Abatteuse → Bulldozer. Chaque tuile est décidée exclusivement par son Peuple d'origine (gouverneur), chaque décision de rayon par son propriétaire, chaque accessoire par son seul Peuple.",
    "zero_memoire_et_zero_fouille": "On ne fouille jamais le sac opaque : tout jeton Machine résolu ou étouffé et Le Patron après sanction retournent directement dans le sac opaque, et tout jeton d'un rayon rasé pioché à l'Étape 1 est écarté définitivement dans la boîte avec repioche immédiate. Tout état actif est physiquement lisible sur la table (horloge portée par les 6 tuiles Colonne retournées, Défenseurs en main/plateau/sac, Gardien incliné à 90°, pion Témoin d'Éveil couché après Percée, Le Patron posé à découvert devant le rayon menacé, jeton d'Altération sur machine).",
    "principe_unique_sejour_defenseurs": "Un Défenseur n'a aucune posture : jamais allongé et définitivement posé dès l'Étape 2. Hors forêt (frontières, Rêves à 2 places max), un Défenseur rentre immédiatement en main dès que son opération est résolue, démontée ou impossible. En forêt, dès qu'une frappe ciblant sa parcelle n'est pas interceptée par un Piège, tous les Défenseurs présents sur cette parcelle rentrent immédiatement en main (Parade classique comme Percée) ; seul un Piège les préserve en place."
  },
  "architecture_modulaire": {
    "tronc_commun": "Forêt finie 11 × N (5 parcelles 1 - 2 - 2 - 3 - 3, Bulldozer en 2 / Abatteuse en 3), Dernier Rempart dynamique (Coupe rase), dégâts hors Dernier Rempart en un seul geste (aucune frappe sans effet), 6 tuiles Colonne recto-verso évolutives de La fumée du cigare sans Débordement retournées une à une aux fins des Tours 1 à 6 (7 tours max), sac opaque à retour direct et zéro fouille, 1 seul dé permanent (2 pour O) et 0 tirage bonus, Le Patron dans le sac dès le Tour 1 posé à découvert devant le rayon dès l'Étape 1 avec repioche immédiate et double sanction persistante (Coupe rase + démontage d'1 tuile active au 1er Arbre debout abattu), Pose muette en deux vagues simultanées définitives, Sabotage commun par infiltration d'1 Défenseur saboteur dans le sac à l'Accalmie (au plus 1 par joueur), passage unique des colonnes 1 à 6 sans temps mort, Accalmie (Tours 1 à 6) et décompte final fin Tour 7 sur les seules tuiles en Repousse.",
    "module_gardiens": "Actif uniquement si A ≥ 1 (au moins un Peuple Animal Sauvage M, R ou O joue ; si A = 0, aucun déclencheur ne s'allume jamais) : La Piste des Gardiens à 3 déclencheurs × 2 emplacements (Parade, Furtivité, Entraide) et pion Témoin d'Éveil, inclinaison à 90°, Enracinement d'un Gardien incliné à l'Accalmie, Duel d'entrée seule (M), 2 Pièges répulsifs exclusifs en circuit fermé avec Piège fondateur (R), 2 dés permanents + Vigie ouvrant rayon et 2 frontières dès la 1re vague (O), et L'Éveil de la Forêt aux Tours 1 à 6 (G_rep ≥ A + 1 et 0 Percée, sans Nid).",
    "module_reves": "Actif uniquement si o ≥ 1 (au moins un Peuple Onirique H ou E joue) : Rêves construits exclusivement sur la colonne 6, plafond universel de 2 places par Rêve actif, résolution du Rêve défendu lors du passage sur sa colonne en 4 points (1. 1 pion = Mode Dérive / 2 pions = Mode Étouffement d'1 machine active sans dériver + Envoûtement si E présent, ou Dérive de repli si 0 machine sur la colonne ; 2. Fenêtre Rêve ; 3. Dérive vers la colonne libre à gauche ou sortie automatique en Repousse à gauche de la colonne 1 ; 4. Retour des Défenseurs en main + Entraide si 2 Peuples distincts), 2 Défenseurs universels dès la 1re vague (H), 3 Altérations en circuit fermé déclenchant une Marche arrière (E), et Le Sommeil du Patron aux Tours 1 à 6 (R_rep ≥ o + 1, sans Nid).",
    "module_essaim": "Actif uniquement si les Insectes (I) jouent : 5 Insectes en circuit fermé (2 d'Essaim fondateur sur I + 3 en réserve), 5 Nids, Éclosion autonome (Pondre 1) à l'Engagement, appoint en Parade classique (+ Entraide multi-Peuples), et Enracinement d'un Nid à l'Accalmie pour sa face Repousse (sans compter dans les fins anticipées)."
  },
  "sequence_tour_5_etapes": {
    "etape_1": "Pioche secrète d'1 jeton au sac opaque (jeton de rayon rasé écarté dans la boîte + repioche ; si Le Patron est pioché, révélation immédiate devant son rayon et repioche aussitôt ; ordre M → O en pénurie), lancer d'1 dé permanent sous paravent (2 dés pour O), puis orientation de la Vigie par O.",
    "etape_2": "Pose muette en deux vagues simultanées définitives (max 2 places hors forêt, aucune posture) : 1re vague sur son périmètre (son rayon, tuiles Recto disponibles de ses 2 frontières, Rêve actif, ou Ralliement élargi sur rayon + 2 frontières de la Vigie ; H accède à toute la table dès la 1re vague), puis 2e vague sur toute la table (avec pose/déplacement du Duel de M).",
    "etape_3": "Paravents encore fermés : constructions obligatoires à 2 Défenseurs dans l'ordre M → O (Rêves sur la colonne 6 libre ; Entraide si 2 Peuples distincts bâtissent ; retour immédiat des 2 bâtisseurs en main), et retour immédiat en main de tout pion isolé ou bloqué.",
    "etape_4": "Ouverture des paravents : Engagement unique (jetons Machine posés sur la colonne de leur dé, Défenseurs saboteurs révélés faisant Reculer 1 machine locale/voisine + Furtivité + retour au propriétaire, Éclosion des Nids par Pondre 1) puis passage unique de la colonne 1 à la colonne 6 (sur chaque colonne : Rêve défendu en Mode Dérive / Mode Étouffement + Entraide multi-Peuples, puis frappes des machines restantes avec Piège répulsif allumant Furtivité ou balayage des Défenseurs + Parade classique + Entraide multi-Peuples ou Percée + Le Patron, puis retour direct des jetons Machine dans le sac opaque).",
    "etape_5": "Si les 6 tuiles Colonne sont sur leur face finale (fin du Tour 7) : décompte final immédiat après application des versos Repousse. Sinon (Tours 1 à 6) : Accalmie (≤ 1 action par Peuple : s'infiltrer en Défenseur saboteur dans le sac si son second Défenseur est visible, poser/déplacer 1 Piège pour R, Enraciner 1 Gardien incliné ou 1 Nid actif), Bilan (Sommeil et/ou Éveil), puis Ménage (retour des Défenseurs en main hors Le Patron qui reste devant son rayon, redressement des Gardiens et du Témoin d'Éveil, et retournement de la tuile Colonne non retournée la plus à gauche sur sa face finale)."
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
  ICONE_PARADE: 'Parade',
  ICONE_FURTIVITE: 'Furtivité',
  ICONE_ENTRAIDE: 'Entraide',
  ICONE_REVE: 'Rêve',
  ICONE_INSECTE: 'Insecte',
  ICONE_PIEGEAGE: 'Piégeage',
  ICONE_SABOTAGE: 'Sabotage',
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
    if (icLabel) parts.push(`<strong>Déclencheur d'accueil :</strong> ${_escLivretHtml(icLabel)}`);
  }
  if (tr.face_1) {
    if (tile.nature === 'LOI_PASSIVE') {
      parts.push(`<strong>Loi passive :</strong> ${_escLivretHtml(tr.face_1)}`);
    } else {
      parts.push(_escLivretHtml(tr.face_1));
    }
  } else {
    parts.push('<em>Tuile neutre V9.0-Blanc (sans pouvoir Recto — Cœur V9 pur)</em>');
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
  const deuxNJoueursMachines = 2 * n;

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

  const canonTilesMap = (typeof CANON_V9_0 !== 'undefined' && CANON_V9_0 && CANON_V9_0.tuiles_ciblees)
    ? CANON_V9_0.tuiles_ciblees
    : ((typeof CANON_V8_1 !== 'undefined' && CANON_V8_1 && CANON_V8_1.tuiles_ciblees)
      ? CANON_V8_1.tuiles_ciblees
      : ((typeof CANON_V8_0 !== 'undefined' && CANON_V8_0 && CANON_V8_0.tuiles_ciblees)
        ? CANON_V8_0.tuiles_ciblees
        : ((typeof CANON_V7_0 !== 'undefined' && CANON_V7_0 && CANON_V7_0.tuiles_ciblees)
          ? CANON_V7_0.tuiles_ciblees
          : null)));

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
            🧭 Configurer le livret pour ma table (Norme V9.0 scellée)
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
          <div class="text-[11px] mt-0.5">${isTableMode ? `Table sur-mesure (${n} joueurs : ${tablePeoples.join('–')})` : 'Mode Livret complet · 6 Peuples actifs dès le Tour 1, 5 Verbes officiels &amp; 18 règles de vérification affichés'}</div>
        </div>
        <div class="livret-mod-pill ${showGardiens ? 'livret-mod-pill-on' : 'livret-mod-pill-off'}">
          <div class="font-bold">🐾 Module Gardiens &amp; Éveil · ${showGardiens ? 'Actif' : 'Masqué (sans Animaux)'}</div>
          <div class="text-[11px] mt-0.5">${showGardiens ? "La Piste des Gardiens à 3 déclencheurs × 2 emplacements (Parade, Furtivité, Entraide) + Témoin d'Éveil, Enracinement à l'Accalmie et L'Éveil de la Forêt (Tours 1–6) affichés." : "Aucun Animal Sauvage (M, R, O) autour de la table : La Piste des Gardiens reste dans la boîte et aucun déclencheur ne s'allume jamais."}</div>
        </div>
        <div class="livret-mod-pill ${showReves ? 'livret-mod-pill-on' : 'livret-mod-pill-off'}">
          <div class="font-bold">🌙 Module Rêves &amp; Sommeil · ${showReves ? 'Actif' : 'Masqué (sans Rêves)'}</div>
          <div class="text-[11px] mt-0.5">${showReves ? "Tuiles Rêve entrant en colonne 6 (Mode Dérive à 1 pion / Mode Étouffement à 2 pions), sortie en Repousse à gauche de la colonne 1 et Le Sommeil du Patron (Tours 1–6) affichés." : 'Aucun Peuple Onirique (H, E) autour de la table : aucune tuile Rêve ni Sommeil dans cette partie.'}</div>
        </div>
        <div class="livret-mod-pill ${showEssaim ? 'livret-mod-pill-on' : 'livret-mod-pill-off'}">
          <div class="font-bold">🐜 Module Essaim · ${showEssaim ? 'Actif' : 'Masqué (sans Insectes)'}</div>
          <div class="text-[11px] mt-0.5">${showEssaim ? "5 Insectes en circuit fermé, 5 Nids, Éclosion autonome (Pondre 1) à l'Engagement et appoint en Parade d'appoint (+ Entraide) affichés." : 'Jetons Insecte et Nids laissés dans la boîte : Éclosion de l’Engagement intégralement sautée.'}</div>
        </div>
      </div>
    </div>

    <!-- EN-TÊTE ÉDITORIAL -->
    <header class="border-b-4 border-forest-800 pb-6 mb-8">
      <div class="flex flex-wrap items-start justify-between gap-4">
        <div>
          <div class="text-xs font-semibold uppercase tracking-[0.18em] text-forest-700 mb-1">
            Livret de Règles Officiel · Règles du Cœur V9.0 (Norme Scellée)
          </div>
          <h1 class="text-3xl sm:text-4xl font-bold text-forest-950 tracking-tight">
            AMAZONIA : DERNIER REMPART
          </h1>
          <p class="text-sm text-slate-600 mt-1.5 font-medium">
            Jeu coopératif asymétrique à communication silencieuse · <strong>3 à 6 joueurs</strong> · <strong>7 tours max sur 6 tuiles Colonne évolutives</strong>
          </p>
        </div>
        <div class="bg-forest-50 border border-forest-200 rounded-xl px-4 py-3 text-xs text-forest-900 space-y-1">
          <div><strong class="text-forest-800">Table configurée :</strong> <span class="dyn-span">Table à ${n} joueurs</span></div>
          <div><strong class="text-forest-800">Forêt initiale :</strong> <span class="dyn-span">${totalArbres} Arbres (${pMax} parcelles : ${dotationSpaced})</span></div>
          <div><strong class="text-forest-800">Standard officiel :</strong> #${configNum} / ${totalConfigs} · Cœur V9.0 scellé</div>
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

      <p class="text-sm sm:text-base text-slate-700 leading-relaxed">
        <strong>Amazonia : Dernier Rempart</strong> est un jeu coopératif asymétrique à communication silencieuse pour <span class="dyn-span"><strong>3 à 6 joueurs</strong></span>, joué en <span class="dyn-span"><strong>7 tours</strong> maximum</span> sans aucun compteur de tours séparé. Chaque joueur incarne un Peuple de la forêt et gouverne 1 rayon de <strong>5 parcelles</strong> allant de la bordure (parcelle 1) jusqu'au cœur (parcelle 5). Votre objectif commun est de préserver le plus grand nombre d'<strong>Arbres debout</strong> jusqu'au décompte final du <span class="dyn-span">Tour 7</span>, ou de déclencher plus tôt l'une des victoires anticipées aux Tours 1 à 6.
      </p>

      <div id="sec-materiel" class="scroll-mt-24 space-y-4">
        <div id="brique-mise-en-place" class="brique-card scroll-mt-24 space-y-3">
          <div class="brique-header">
            <span class="brique-badge">Mise en place &amp; Supports</span>
            <h3 class="text-lg font-bold text-forest-950">Matériel intelligent &amp; Mise en place de la table (<span class="dyn-span">Table à ${n} joueurs</span>)</h3>
          </div>

          <ul class="space-y-2.5 text-xs sm:text-sm text-slate-700 leading-relaxed list-disc pl-5">
            <li data-inv="INV-01">
              <strong>Forêt finie &amp; Dernier Rempart :</strong> Placez <span class="dyn-span"><strong>11 × N</strong> (${totalArbres}) pions uniques recto-verso</span> <em>Arbre debout / Souche</em> sur vos <span class="dyn-span">${n} rayons</span> selon la dotation gravée <span class="dyn-span"><strong>${dotationSpaced}</strong></span> (de la bordure vers le cœur ; aucune réserve supplémentaire). Sur chaque rayon, posez le <strong>Bulldozer en 2</strong> et l'<strong>Abatteuse en 3</strong>. La parcelle survivante la plus proche du cœur constitue le <strong>Dernier Rempart</strong> dynamique du rayon : toute Percée non parée ni piégée y inflige une <strong>Coupe rase</strong> (retirant Arbres et Souches en même temps). Dès qu'une parcelle tombe à zéro Arbre debout et zéro Souche, elle devient définitivement une <strong>Route Forestière</strong> (sautée par tout mouvement et toute visée).
            </li>
            <li data-inv="INV-02">
              <strong>La fumée du cigare (horloge en 6 tuiles Colonne évolutives) :</strong> Alignez de gauche à droite les <strong>6 tuiles Colonne recto-verso</strong> (1 à 6) sur leur face initiale. Chaque tuile porte l'une des 4 tactiques équilibrées (zéro débordement latéral) : <strong>Enfoncement</strong> (frappe sur place à Seuil +0, puis avance), <strong>Incursion</strong> (frappe devant à Seuil +0, puis avance), <strong>Pilonnage</strong> (frappe sur place à Seuil +1, reste sur place) ou <strong>Revers</strong> (frappe derrière à Seuil +1, reste sur place). Colonnes au départ : 1 et 2 en Enfoncement (basculant en Incursion fin Tours 1 et 2) ; 3 et 4 en Incursion (basculant en Pilonnage fin Tours 3 et 4) ; 5 en Pilonnage (basculant en Revers fin Tour 5) ; 6 en Revers (basculant en Pilonnage fin Tour 6). Le <strong>Tour 7</strong> se joue avec les 6 colonnes sur leur face finale.
            </li>
            <li data-inv="INV-04">
              <strong>Sac opaque sans fouille &amp; paravents :</strong> Glissez dès le départ dans le <strong>sac opaque</strong> les <span class="dyn-span">${deuxNJoueursMachines} jetons Machine</span> (1 Abatteuse et 1 Bulldozer par rayon) ainsi que le jeton <strong>Le Patron</strong>. Remettez à chaque joueur son paravent, ses 2 Défenseurs identiques en main et 1 seul dé (2 dés pour les Oiseaux). On <strong>ne fouille jamais le sac</strong> : en cas de pénurie théorique ou de conflit simultané, résolvez dans l'ordre universel <strong>M → R → H → E → I → O</strong> (et sur un même rayon, Abatteuse puis Bulldozer). Tout jeton d'un rayon déjà entièrement rasé pioché dans le sac est définitivement <strong>écarté dans la boîte</strong> et le joueur repioche aussitôt.
            </li>
            <li data-inv="INV-06">
              <strong>Le Patron (menace persistante dès le Tour 1) :</strong> Dès qu'un joueur pioche <strong>Le Patron</strong> à l'Étape 1, il le pose immédiatement à découvert devant son rayon et <strong>repioche aussitôt</strong> un jeton pour son paravent. La figurine reste devant ce rayon d'un tour sur l'autre jusqu'à la première Percée qui y abat au moins un Arbre debout : cette Percée déclenche alors une <strong>Coupe rase</strong> de la parcelle ciblée ET le <strong>démontage</strong> d'une tuile construite active de ce Peuple, puis Le Patron retourne dans le sac.
            </li>
            <li data-inv="INV-07" ${_livretModAttrs('GARDIENS', showGardiens, '')}>
              <strong>La Piste des Gardiens (si au moins 1 Animal joue) :</strong> Posez <strong>La Piste des Gardiens</strong> à 3 déclencheurs positifs dotés chacun de 2 emplacements (<strong>Parade</strong> pour Mammifères, <strong>Furtivité</strong> pour Reptiles, <strong>Entraide</strong> pour Oiseaux), ainsi que le pion <strong>Témoin d'Éveil</strong> dressé droit sur son socle (couché à plat dès la première Percée du tour).
            </li>
            <li data-inv="INV-10">
              <strong>Les 2N tuiles de frontière (<span class="dyn-span">${2 * n} tuiles actives</span>) :</strong> Chaque frontière entre deux voisins porte 2 tuiles orientées, posées face visible non construite. Une tuile Rêve ne peut être construite qu'en <strong>colonne 6</strong> libre. Toute tuile traverse exactement <strong>trois états</strong> : non construite sur sa frontière, construite active sur son support, puis retournée en <em>Repousse</em> sur sa frontière — face définitive totalement <strong>immunisée contre Le Patron</strong>.
            </li>
          </ul>

          <div class="callout-principe">
            <strong>Zéro mémoire cachée sur la table :</strong> Le numéro du tour en cours correspond exactement au nombre de tuiles Colonne déjà retournées sur leur face finale (0 au Tour 1 jusqu'à 6 au Tour 7). Tout Gardien déclenché ce tour reste incliné à 90°, le Témoin d'Éveil couché signale une Percée survenue dans le tour, toute Altération reste posée sur sa machine en forêt, et tout jeton Machine résolu ou étouffé retourne directement dans le sac opaque sans pile d'attente externe.
          </div>

          <div class="overflow-x-auto rounded-xl border border-slate-200 mt-3">
            <table class="w-full text-xs text-left border-collapse">
              <thead class="bg-slate-800 text-white">
                <tr>
                  <th class="p-2.5">Frontière</th>
                  <th class="p-2.5">Tuile &amp; Famille</th>
                  <th class="p-2.5">Gouverneur</th>
                  <th class="p-2.5">Détail &amp; Verso Repousse</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200 text-slate-700 bg-white">
                ${lisieresRowsHtml}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- SECTION 2 : VUE D'ENSEMBLE, LOIS PHYSIQUES & LES 5 VERBES           -->
    <!-- =================================================================== -->
    <section id="sec-vue-tour" class="mb-10 scroll-mt-24 space-y-5">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        2. Vue d'ensemble, Lois Physiques &amp; Les 5 Verbes du Cœur
      </h2>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs sm:text-sm">
        <div class="livret-law-card space-y-1.5">
          <div class="font-bold text-forest-900">Règles d'or de résolution</div>
          <p class="text-slate-700">1. Le texte d'une tuile l'emporte sur la règle générale pour sa seule portée. 2. L'impossible s'ignore sans compensation. 3. Une tuile n'agit que depuis son emplacement actif (dès son démontage ou son passage en Repousse, tout effet actif cesse immédiatement). 4. Toute action simultanée entre joueurs suit l'ordre universel <strong>M → R → H → E → I → O</strong>.</p>
        </div>

        <div class="livret-law-card space-y-1.5" data-inv="INV-03">
          <div class="font-bold text-forest-900">Loi Zéro frappe dans le vide &amp; Dégâts</div>
          <p class="text-slate-700">Si une machine sur son Dernier Rempart vise devant, ou vise derrière sans parcelle survivante vers la bordure, elle <strong>rabat sa frappe Sur place</strong> avec le modificateur de sa tactique. Toute <strong>Percée</strong> non parée ni piégée <strong>retire définitivement</strong> au moins un pion de forêt — il n'y a <strong>aucune frappe sans effet</strong>. Hors Dernier Rempart : toute Percée retire d'abord 1 Arbre debout (ou 1 Souche pour l'Abatteuse s'il n'en reste plus), puis l'Abatteuse couche en Souches les Arbres restants et le Bulldozer retire toutes les Souches.</p>
        </div>

        <div class="livret-law-card space-y-1.5" data-inv="INV-09">
          <div class="font-bold text-forest-900">Passage unique de la colonne 1 à 6</div>
          <p class="text-slate-700">Après l'Engagement (Machines révélées, Défenseurs saboteurs et <strong>Éclosion</strong> des Nids), le <strong>passage</strong> balaie les colonnes une seule fois de la colonne <strong>1 à la colonne 6</strong>. Sur chaque colonne, son éventuel Rêve défendu agit, puis ses machines restantes frappent et retournent immédiatement dans le <strong>sac opaque</strong>.</p>
        </div>

        <div class="livret-law-card space-y-1.5">
          <div class="font-bold text-forest-900">Formule unique du Seuil de Parade</div>
          <p class="text-slate-700">Le <strong>Seuil de Parade</strong> vaut le chiffre gravé de la parcelle effectivement ciblée (1, 2 ou 3), augmenté de <strong>+1</strong> si la machine exécute un <strong>Pilonnage</strong> ou un <strong>Revers</strong> (jamais plus de 4, toujours parable même à 3 joueurs). Une <strong>Marche arrière</strong> vise derrière à Seuil <strong>+0</strong>.</p>
        </div>
      </div>

      <div id="bloc-cinq-verbes" class="rounded-2xl border-2 border-emerald-300 bg-emerald-50/60 p-5 space-y-3" data-inv="INV-17">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <span class="brique-badge bg-emerald-100 text-emerald-950 border-emerald-300">Vocabulaire officiel V9.0</span>
          <h3 class="text-base sm:text-lg font-bold text-emerald-950">Les 5 Verbes officiels du Cœur (et les 4 Fenêtres des futures tuiles)</h3>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2.5 text-xs text-slate-700">
          <div class="bg-white rounded-lg p-3 border border-emerald-200">
            <strong class="text-emerald-900">1. Reculer :</strong> Déplacer 1 machine d'1 parcelle survivante vers la bordure (Routes sautées ; sans effet s'il n'y en a aucune).
          </div>
          <div class="bg-white rounded-lg p-3 border border-emerald-200">
            <strong class="text-emerald-900">2. Étouffer :</strong> Retirer d'une colonne le jeton Machine d'1 machine active et le remettre directement dans le sac opaque (elle n'agit pas ce tour ; conserve une Altération).
          </div>
          <div class="bg-white rounded-lg p-3 border border-emerald-200">
            <strong class="text-emerald-900">3. Altérer :</strong> Poser 1 jeton de la Réserve d'Altération sur 1 machine en forêt qui n'en porte pas encore (ignoré si la Réserve est vide ; déclenche une Marche arrière).
          </div>
          <div class="bg-white rounded-lg p-3 border border-emerald-200">
            <strong class="text-emerald-900">4. Glisser un Rêve :</strong> Déplacer un Rêve d'1 colonne libre vers la gauche (ou sortie en Repousse à gauche de la colonne 1), avec ses Défenseurs éventuels.
          </div>
          <div class="bg-white rounded-lg p-3 border border-emerald-200 md:col-span-2">
            <strong class="text-emerald-900">5. Pondre k :</strong> Placer jusqu'à k Insectes de la réserve de l'Essaim sur une parcelle survivante désignée (ou prélevés sur une autre parcelle du plateau si la réserve manque).
          </div>
        </div>
        <p class="text-xs text-emerald-950">
          <strong>4 Fenêtres exclusives :</strong> <em>Déclencheur</em> (Gardiens), <em>Rêve</em> (Rêves), <em>Loi passive</em> (Rêves, max 2) et <em>Éclosion</em> (Nids). Un effet de tuile n'allume jamais en cascade un déclencheur de Gardien.
        </p>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- SECTION 3 : DÉROULÉ D'UN TOUR EN 5 ÉTAPES FLUIDES                   -->
    <!-- =================================================================== -->
    <section id="sec-deroule" class="mb-10 scroll-mt-24 space-y-5">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        3. Déroulé d'un Tour en 5 étapes fluides
      </h2>

      <!-- ÉTAPE 1 -->
      <div id="brique-preparation" class="brique-card scroll-mt-24 space-y-3">
        <div class="brique-header">
          <span class="brique-badge">Étape 1</span>
          <h3 class="text-lg font-bold text-forest-950">Menace secrète : Pioche, Dé &amp; Vigie (paravents fermés)</h3>
        </div>
        <ul class="space-y-1.5 text-xs sm:text-sm text-slate-700 list-disc pl-5">
          <li><strong>Pioche dans le sac :</strong> Chaque joueur pioche secrètement 1 jeton dans le sac opaque. Si le jeton appartient à un rayon entièrement rasé, écartez-le dans la boîte et repiochez. Si vous piochez <strong>Le Patron</strong>, révélez-le immédiatement devant votre propre rayon et repiochez aussitôt un jeton pour votre paravent.</li>
          <li><strong>Jetons saboteurs sous paravent :</strong> Si vous piochez un <strong>Défenseur saboteur</strong> (même le vôtre), gardez-le secret derrière votre paravent jusqu'à l'Étape 4.</li>
          <li><strong>1 seul dé (2 dés pour les Oiseaux) :</strong> Chacun lance secrètement <strong>1 dé</strong> derrière son paravent (les Oiseaux en lancent <strong>2</strong> et choisissent lequel fixe la colonne à l'Engagement).</li>
          <li ${_livretPeupleAttrs('O', isPeupleVisible('O'), '')}><strong>Orientation de la Vigie (Oiseaux) :</strong> À la fin de l'Étape 1, les Oiseaux peuvent déplacer la figurine <strong>Vigie</strong> devant n'importe quel rayon survivant.</li>
        </ul>
      </div>

      <!-- ÉTAPE 2 -->
      <div id="brique-pose" class="brique-card scroll-mt-24 space-y-3" data-inv="INV-08">
        <div class="brique-header">
          <span class="brique-badge">Étape 2</span>
          <h3 class="text-lg font-bold text-forest-950">Pose muette en deux vagues simultanées définitives</h3>
        </div>
        <p class="text-xs sm:text-sm text-slate-700">
          Sans concertation vocale ni gestuelle codifiée, tous les joueurs posent leurs Défenseurs en <strong>deux vagues simultanées</strong>. Les Défenseurs n'ont <strong>aucune posture</strong> : dès qu'un pion est lâché, il est <strong>définitivement posé</strong> pour le tour. Hors forêt (tuiles Recto sur les frontières et Rêves actifs), la capacité maximale est de <strong>2 places</strong> par tuile (priorité à l'ordre M → O si deux pions visent une dernière place libre).
        </p>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs sm:text-sm text-slate-700">
          <div class="bg-slate-50 rounded-xl p-3.5 border border-slate-200 space-y-1.5">
            <div class="font-bold text-forest-900">1re vague simultanée (votre périmètre)</div>
            <ul class="list-disc pl-4 space-y-1">
              <li>Toute parcelle survivante de votre propre rayon (ou de tout rayon si le vôtre est rasé).</li>
              <li>Une place libre sur une tuile Recto constructible de l'une de vos 2 frontières (Rêve : uniquement si la colonne 6 est libre ; Gardien : si au moins 1 place de son déclencheur est libre ; Nid : si une parcelle sans machine ni Nid est libre sur l'un des 2 rayons).</li>
              <li>Une place libre sur un Rêve actif déjà présent sur La fumée du cigare.</li>
              <li><strong>Ralliement (si les Oiseaux jouent) :</strong> Toute parcelle survivante du rayon portant la Vigie AINSI QUE toute tuile Recto constructible des <strong>2 frontières</strong> encadrant ce rayon.</li>
              <li><strong>Humains (H) :</strong> Dès cette 1re vague, les Humains peuvent poser partout sur la table.</li>
            </ul>
          </div>
          <div class="bg-slate-50 rounded-xl p-3.5 border border-slate-200 space-y-1.5">
            <div class="font-bold text-forest-900">2e vague simultanée (table entière)</div>
            <ul class="list-disc pl-4 space-y-1">
              <li>Dès que chacun a posé son premier Défenseur, chaque joueur disposant encore de son second Défenseur en main le pose simultanément sur n'importe quelle cible légale de la table (si votre second pion est infiltré dans le sac opaque, vous passez cette vague).</li>
              <li><strong>Mammifères (M) :</strong> Lorsqu'ils posent un Défenseur en forêt (en 1re ou en 2e vague), les Mammifères peuvent poser ou déplacer leur jeton <strong>Duel</strong> sur sa parcelle.</li>
              <li><strong>Retour immédiat en main :</strong> Hors forêt après résolution (ou dès une frappe non piégée en forêt), tous les Défenseurs concernés <strong>rentrent immédiatement</strong> en main.</li>
            </ul>
          </div>
        </div>
      </div>

      <!-- ÉTAPE 3 & ÉTAPE 4 (ENGAGEMENT & PASSAGE 1..6) -->
      <div id="brique-ouverture-reves" class="brique-card scroll-mt-24 space-y-4">
        <div class="brique-header">
          <span class="brique-badge">Étapes 3 &amp; 4</span>
          <h3 class="text-lg font-bold text-forest-950">Constructions, Engagement &amp; Passage unique des colonnes 1 à 6</h3>
        </div>

        <div class="rounded-xl bg-amber-50/70 border border-amber-200 p-3.5 text-xs sm:text-sm text-slate-700 space-y-1.5">
          <div class="font-bold text-amber-950">Étape 3 — Constructions (paravents encore fermés)</div>
          <p>Dans l'ordre M → O des gouverneurs, toute tuile Recto réunissant 2 Défenseurs est construite sur son support (Rêve en colonne 6 libre ; Gardien sur son déclencheur ; Nid sur une parcelle libre sans machine ni autre Nid) et ses 2 bâtisseurs rentrent en main. Si les 2 bâtisseurs proviennent de 2 Peuples distincts, allumez <strong>Entraide</strong> (si au moins 1 Animal joue). Tout pion resté isolé sur une frontière rentre immédiatement en main.</p>
        </div>

        <div id="brique-depot-sabotage" class="rounded-xl border border-emerald-200 bg-emerald-50/50 p-3.5 space-y-2 text-xs sm:text-sm text-slate-700" data-inv="INV-05">
          <div class="font-bold text-emerald-950">Étape 4 (Temps d'Engagement) — Paravents ouverts : Machines, Défenseur saboteur &amp; Éclosion</div>
          <ul class="list-disc pl-5 space-y-1">
            <li><strong>Jetons Machine :</strong> Chaque joueur ayant pioché une machine place son jeton directement sur la colonne correspondant à son dé (les Oiseaux choisissent l'un de leurs 2 dés).</li>
            <li><strong>Défenseur saboteur :</strong> Dans l'ordre M → O des joueurs qui l'ont révélé, le joueur n'engage aucune machine, fait <strong>Reculer</strong> d'une parcelle survivante vers la bordure une machine de son propre rayon ou d'un rayon voisin, allume le déclencheur <strong>Furtivité</strong> (si au moins 1 Animal joue), et rend immédiatement le Défenseur saboteur dans la <strong>main de son propriétaire</strong> (retiré du <strong>sac opaque</strong> pour ce tour).</li>
            <li id="brique-nids-production" ${_livretModAttrs('ESSAIM', showEssaim, 'scroll-mt-24')}><strong>Éclosion des Nids (Insectes) :</strong> Dans l'ordre choisi par I, chaque Nid actif en forêt applique son <em>Pondre 1</em> (sur sa parcelle ou une parcelle survivante adjacente du rayon, Routes sautées) puis son éventuelle fenêtre Éclosion.</li>
          </ul>
        </div>

        <div id="brique-attaques-piegeages" class="rounded-xl border border-rose-200 bg-rose-50/40 p-4 space-y-3 text-xs sm:text-sm text-slate-700">
          <div class="font-bold text-rose-950">Étape 4 (Passage unique des colonnes 1 à 6) — Rêves puis Frappes par colonne</div>
          <p>
            Parcourez une seule fois les colonnes de <strong>1 à 6</strong>. Sur chaque colonne :
          </p>
          <ol class="list-decimal pl-5 space-y-1.5">
            <li>
              <strong>Rêve défendu sur la colonne :</strong> Avec <strong>1 Défenseur</strong> (<strong>Mode Dérive</strong>), il ne détruit rien et glisse sur la colonne libre immédiatement à gauche — ou quitte la piste en face <em>Repousse</em> s'il se trouve déjà en <strong>colonne 1</strong>. Avec <strong>2 Défenseurs</strong> (<strong>Mode Étouffement</strong>), s'il y a au moins 1 jeton Machine sur cette colonne, le gouverneur du Rêve en <strong>Étouffe</strong> 1 directement dans le sac opaque (déclenchant l'<strong>Envoûtement</strong> si un Défenseur d'Entités est présent) et le Rêve reste sur sa colonne ; s'il n'y a aucune machine sur la colonne, il bascule en Mode Dérive. Ses Défenseurs rentrent ensuite en main (allumant <strong>Entraide</strong> s'ils provenaient de 2 Peuples distincts).
            </li>
            <li>
              <strong>Frappes des machines restantes de la colonne</strong> (ordre M → O des rayons, puis Abatteuse → Bulldozer) :
              <ul class="list-disc pl-5 mt-1 space-y-1">
                <li><strong>Cible &amp; Seuil :</strong> Si la machine porte une <strong>Altération</strong>, elle frappe en <strong>Marche arrière</strong> (Derrière à Seuil +0, rabattu Sur place sans bordure). Sinon, elle applique la tactique de la face visible de sa colonne (avec rabattement Sur place sur Dernier Rempart ou sans bordure).</li>
                <li><strong>Piège de Reptiles (R) :</strong> Si la parcelle ciblée porte un Piège, la frappe est annulée, le Piège retourne en réserve de R, la machine <strong>Recule</strong> d'une parcelle survivante vers la bordure (rendant une éventuelle Altération sans reculer une seconde fois), tous les Défenseurs, Insectes et Duel présents restent intacts sur place, et <strong>Furtivité</strong> s'allume. Fin de la frappe.</li>
                <li><strong>Balayage &amp; Parade classique :</strong> Sinon, tous les Défenseurs présents sur la parcelle ciblée <strong>rentrent immédiatement dans la main de leurs propriétaires</strong>. Si la somme Défenseurs présents + Insectes présents atteint au moins le Seuil, la <strong>Parade</strong> réussit : défaussez juste les Insectes manquants pour atteindre le Seuil, exécutez le mouvement éventuel (avancée vers le cœur sur Enfoncement/Incursion si hors Dernier Rempart et sans Duel, ou Recul d'une parcelle + retour de l'Altération en Marche arrière), puis allumez <strong>Parade</strong> (et <strong>Entraide</strong> si au moins 2 Peuples distincts ont contribué effectivement par leurs Défenseurs et/ou Insectes défaussés).</li>
                <li><strong>Percée :</strong> Sinon, la machine frappe : retirez un éventuel Duel en réserve de M, appliquez la <strong>Coupe rase</strong> (si Dernier Rempart ou déclenchement du Patron avec ≥ 1 Arbre debout) ou les dégâts en un seul geste hors Dernier Rempart, ouvrez une Route Forestière si 0/0, couchez le <strong>Témoin d'Éveil</strong>, résolvez le démontage éventuel du <strong>Patron</strong> (puis retour au sac), et exécutez le mouvement post-frappe.</li>
              </ul>
            </li>
            <li>
              <strong>Nettoyage immédiat de la colonne :</strong> Remettez tous les jetons Machine restants de la colonne directement dans le sac opaque et passez à la colonne suivante.
            </li>
          </ol>
        </div>

        <div class="callout-exemple">
          <strong>Exemple rapide d'Entraide sur une Parade :</strong> Un Défenseur des Mammifères et 1 Insecte défaussé arrêtent ensemble un Bulldozer en Pilonnage sur une parcelle gravée 1 (Seuil 2). Les deux pions proviennent de 2 Peuples distincts : l'équipe allume successivement le déclencheur <strong>Parade</strong> puis le déclencheur <strong>Entraide</strong>.
        </div>
      </div>

      <!-- ÉTAPE 5 -->
      <div id="brique-menage" class="brique-card scroll-mt-24 space-y-3" data-inv="INV-18">
        <div class="brique-header">
          <span class="brique-badge">Étape 5</span>
          <h3 class="text-lg font-bold text-forest-950">Accalmie, Bilan, Ménage &amp; Retournement de Colonne</h3>
        </div>
        <ul class="space-y-1.5 text-xs sm:text-sm text-slate-700 list-disc pl-5">
          <li><strong>Fin directe du Tour 7 :</strong> Si les 6 tuiles Colonne se trouvent déjà toutes sur leur face finale après le passage de la colonne 6, passez directement au décompte final (aucune Accalmie ni Ménage).</li>
          <li><strong>Accalmie (Tours 1 à 6, ordre M → O, au plus 1 action par Peuple) :</strong>
            <ul class="list-disc pl-5 mt-1 space-y-1">
              <li><em>S'infiltrer en saboteur (tout Peuple) :</em> Glisser dans le sac opaque 1 de ses propres Défenseurs encore présent en forêt, à condition que son second Défenseur reste visible (en main ou en forêt).</li>
              <li><em>Poser ou déplacer 1 Piège (Reptiles uniquement) :</em> Prendre 1 Piège (en réserve ou déjà en forêt) et le poser sur une autre parcelle survivante sans machine ni Piège de n'importe quel rayon portant au moins 1 Défenseur présent (ce Défenseur reste sur place).</li>
              <li><em>Enraciner 1 Gardien incliné (gouverneur animal) :</em> Rentrer en main 1 Défenseur présent sur l'un des 2 rayons bordant la frontière d'un Gardien incliné à 90°, et retourner ce Gardien sur sa face <em>Repousse</em> définitive.</li>
              <li><em>Enraciner 1 Nid actif (Insectes uniquement) :</em> Rentrer en main 1 Défenseur présent sur la parcelle même de ce Nid, et retourner ce Nid sur sa face <em>Repousse</em> définitive.</li>
            </ul>
          </li>
          <li><strong>Bilan (Tours 1 à 6) :</strong> Vérifiez <strong>Le Sommeil du Patron</strong> (prioritaire, sans condition sur les Percées : Rêves en Repousse ≥ nombre de Peuples oniriques + 1), puis <strong>L'Éveil de la Forêt</strong> (si le Témoin d'Éveil est resté droit : Gardiens en Repousse ≥ nombre de Peuples animaux + 1).</li>
          <li><strong>Ménage &amp; Horloge :</strong> Si la partie continue, rentrez les Défenseurs encore en forêt (Le Patron reste devant son rayon s'il n'a pas sanctionné), redressez tous les Gardiens inclinés et le Témoin d'Éveil, puis retournez sur sa face finale la tuile Colonne non retournée la plus à gauche (1 fin Tour 1 jusqu'à 6 fin Tour 6).</li>
        </ul>

        <div class="callout-gardefou">
          <strong>Garde-fou d'infiltration :</strong> Un joueur ne peut jamais avoir ses 2 Défenseurs simultanément dans le sac opaque. Si votre second Défenseur est déjà infiltré au sac (ou encore secret sous le paravent d'un allié avant l'Étape 4), vous ne pouvez pas infiltrer l'autre à l'Accalmie.
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- SECTION 4 : LES 3 MODULES DE FAMILLES & DÉCOMPTE FINAL              -->
    <!-- =================================================================== -->
    <section id="sec-modules" class="mb-10 scroll-mt-24 space-y-5">
      <h2 class="text-2xl font-bold text-forest-900 border-b-2 border-forest-200 pb-1.5">
        4. Les 3 Modules de Familles &amp; Décompte Final
      </h2>

      <!-- MODULE GARDIENS -->
      <div id="brique-gardiens-eveil" ${_livretModAttrs('GARDIENS', showGardiens, 'brique-card brique-card-amber scroll-mt-24 space-y-3')}>
        <div class="brique-header border-amber-200">
          <span class="brique-badge bg-amber-100 text-amber-950 border-amber-300">Module Gardiens</span>
          <h3 class="text-lg font-bold text-amber-950">La Piste des Gardiens (3 déclencheurs × 2 places) &amp; L'Éveil de la Forêt</h3>
        </div>
        ${tableGardiensActif ? `
          <p class="text-sm text-slate-700">
            Actif autour de cette table (<span class="dyn-span">${tableNbAnimaux} Peuple(s) Animal Sauvage</span>) : chaque déclencheur (<strong>Parade</strong>, <strong>Furtivité</strong>, <strong>Entraide</strong>) possède 2 emplacements. Un allumage incline à 90° au plus 1 Gardien droit posé sur ce déclencheur (ordre M → R → O si deux Peuples distincts gouvernent les 2 places ; au choix sinon), ce qui le rend éligible à l'Enracinement à l'Accalmie. L'équipe remporte <strong>L'Éveil de la Forêt</strong> aux Tours 1 à 6 s'il y a au moins <strong>${tableEveilTarget}</strong> Gardien(s) en <em>Repousse</em> (A + 1) à l'issue d'un tour à zéro Percée (Témoin d'Éveil resté droit).
          </p>
        ` : `
          <p class="text-sm text-slate-600 italic">Condition inactive dans cette partie (aucun Peuple Animal Sauvage autour de la table).</p>
        `}
      </div>

      <!-- MODULE RÊVES -->
      <div id="brique-reves-sommeil" ${_livretModAttrs('REVES', showReves, 'brique-card brique-card-purple scroll-mt-24 space-y-3')}>
        <div class="brique-header border-purple-200">
          <span class="brique-badge bg-purple-100 text-purple-950 border-purple-300">Module Rêves</span>
          <h3 class="text-lg font-bold text-purple-950">Rêves en colonne 6, Mode Dérive / Étouffement &amp; Le Sommeil du Patron</h3>
        </div>
        ${tableNbOniriques >= 1 ? `
          <p class="text-sm text-slate-700">
            Actif autour de cette table (<span class="dyn-span">${tableNbOniriques} Peuple(s) Onirique(s)</span> ; ${tableNbReves} tuiles Rêve en jeu) : tout Rêve construit entre en <strong>colonne 6</strong> (max 2 places). Lors du passage sur sa colonne : 1 Défenseur active le <strong>Mode Dérive</strong> (glisse d'une colonne libre vers la gauche, ou sort en face <em>Repousse</em> depuis la colonne 1) ; 2 Défenseurs activent le <strong>Mode Étouffement</strong> (renvoient 1 machine de la colonne directement dans le sac sans dériver, ou basculent en Dérive si la colonne est vide). L'équipe remporte <strong>Le Sommeil du Patron</strong> aux Tours 1 à 6 dès qu'elle réunit au moins <strong>${tableSommeilTarget}</strong> Rêve(s) en <em>Repousse</em> (o + 1), quelle que soit l'issue des combats du tour.
          </p>
        ` : `
          <p class="text-sm text-slate-600 italic">Condition inactive dans cette partie (aucun Peuple Onirique autour de la table).</p>
        `}
      </div>

      <!-- MODULE ESSAIM -->
      <div id="brique-peuple-insectes" ${_livretModAttrs('ESSAIM', showEssaim, 'brique-card brique-card-lime scroll-mt-24 space-y-3')} data-inv="INV-16">
        <div class="brique-header border-lime-200">
          <span class="brique-badge bg-lime-100 text-lime-950 border-lime-300">Module Essaim</span>
          <h3 class="text-lg font-bold text-lime-950">Circuit fermé de 5 Insectes, Nids, Éclosion &amp; Parade</h3>
        </div>
        ${tableEssaimActif ? `
          <p class="text-sm text-slate-700">
            <strong>Circuit fermé de 5 Insectes :</strong> 2 Insectes d'<strong>Essaim fondateur</strong> sur le rayon des Insectes au départ + 3 en réserve publique (en forêt + réserve = 5 à tout instant). Uniquement en forêt sur les parcelles survivantes : <strong>Éclosion</strong> autonome (Pondre 1) de chaque Nid actif à l'Engagement, appoint de Seuil en <strong>Parade</strong> classique (allumant <strong>Entraide</strong> si au moins 1 Insecte défaussé complète le Défenseur d'un allié), et Enracinement d'un Nid à l'Accalmie pour convertir ses Souches survivantes en Arbres debout au décompte final (sans compter dans les victoires anticipées).
          </p>
        ` : `
          <p class="text-sm text-slate-600 italic">Condition inactive dans cette partie (les Insectes ne sont pas autour de la table).</p>
        `}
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
        Chacun des six Peuples entre immédiatement dans la partie dès la mise en place avec son identité matérielle complète :
      </p>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-3.5 text-xs text-slate-700">
        <div ${_livretPeupleAttrs('M', isPeupleVisible('M'), 'livret-peuple-card border-t-4 border-t-amber-500 space-y-2')} data-inv="INV-11">
          <div class="flex items-center justify-between">
            <div class="font-bold text-sm text-amber-950">🐆 Mammifères</div>
            <span class="px-2 py-0.5 rounded bg-amber-100 text-amber-900 font-semibold">Animal · Gardiens</span>
          </div>
          <p class="text-slate-600"><strong>Matériel :</strong> 1 jeton <strong>Duel</strong> mono-face (débute en réserve devant M).</p>
          <ul class="list-disc pl-4 space-y-1">
            <li>Lorsqu'ils posent un Défenseur en forêt à l'Étape 2, les Mammifères peuvent y poser ou déplacer leur Duel.</li>
            <li>Aucune machine ne peut <strong>avancer sur la parcelle du Duel</strong> (une machine déjà présente peut en revanche la <strong>quitter</strong>). Persiste après Parade, Piège et Ménage ; retourne en réserve uniquement sur Percée ou Route.</li>
          </ul>
        </div>

        <div ${_livretPeupleAttrs('R', isPeupleVisible('R'), 'livret-peuple-card border-t-4 border-t-emerald-600 space-y-2')} data-inv="INV-12">
          <div class="flex items-center justify-between">
            <div class="font-bold text-sm text-emerald-950">🐍 Reptiles</div>
            <span class="px-2 py-0.5 rounded bg-emerald-100 text-emerald-900 font-semibold">Animal · Gardiens</span>
          </div>
          <p class="text-slate-600"><strong>Matériel :</strong> 2 Pièges répulsifs exclusifs en circuit fermé (1 <strong>Piège fondateur</strong> sur R au départ + 1 en réserve ; max 1 par parcelle).</p>
          <ul class="list-disc pl-4 space-y-1">
            <li>À l'Accalmie (Tours 1 à 6), R pose ou redéploie 1 Piège sur toute parcelle survivante sans machine ni Piège de n'importe quel rayon portant ≥ 1 Défenseur présent.</li>
            <li>Lorsqu'une machine vise une parcelle piégée, sa frappe est annulée, elle <strong>Recule</strong> d'1 parcelle, tous les pions présents restent intacts, <strong>Furtivité</strong> s'allume et le Piège retourne en réserve (un Défenseur sur place <strong>reste sur place</strong>).</li>
          </ul>
        </div>

        <div ${_livretPeupleAttrs('O', isPeupleVisible('O'), 'livret-peuple-card border-t-4 border-t-sky-500 space-y-2')} data-inv="INV-13">
          <div class="flex items-center justify-between">
            <div class="font-bold text-sm text-sky-950">🦜 Oiseaux</div>
            <span class="px-2 py-0.5 rounded bg-sky-100 text-sky-900 font-semibold">Animal · Gardiens</span>
          </div>
          <p class="text-slate-600"><strong>Matériel :</strong> <strong>2 dés</strong> permanents (Tours 1 à 7) + figurine <strong>Vigie</strong> devant le rayon O au départ.</p>
          <ul class="list-disc pl-4 space-y-1">
            <li>Au choix parmi leurs 2 dés secrets pour fixer la colonne de la machine piochée.</li>
            <li>Fin de l'Étape 1, O déplace la Vigie devant n'importe quel rayon survivant : en <strong>1re vague</strong> de pose, tout joueur accède à ce rayon ET à ses <strong>2 frontières</strong> (Ralliement élargi).</li>
          </ul>
        </div>

        <div ${_livretPeupleAttrs('H', isPeupleVisible('H'), 'livret-peuple-card border-t-4 border-t-rose-500 space-y-2')} data-inv="INV-14">
          <div class="flex items-center justify-between">
            <div class="font-bold text-sm text-rose-950">🏹 Humains</div>
            <span class="px-2 py-0.5 rounded bg-rose-100 text-rose-900 font-semibold">Onirique · Rêves</span>
          </div>
          <p class="text-slate-600"><strong>Matériel :</strong> 2 Défenseurs identiques à entraide universelle.</p>
          <ul class="list-disc pl-4 space-y-1">
            <li>Accès libre à toute cible légale de la table dès la 1re vague de l'Étape 2.</li>
            <li>Sur un Rêve : 1 pion active le <strong>Mode Dérive</strong> (ou sortie en Repousse en <strong>colonne 1</strong>), 2 pions activent le <strong>Mode Étouffement</strong>, et l'aide multi-Peuples allume <strong>Entraide</strong>.</li>
          </ul>
        </div>

        <div ${_livretPeupleAttrs('E', isPeupleVisible('E'), 'livret-peuple-card border-t-4 border-t-purple-500 space-y-2')} data-inv="INV-15">
          <div class="flex items-center justify-between">
            <div class="font-bold text-sm text-purple-950">✨ Entités</div>
            <span class="px-2 py-0.5 rounded bg-purple-100 text-purple-900 font-semibold">Onirique · Rêves</span>
          </div>
          <p class="text-slate-600"><strong>Matériel :</strong> <strong>Circuit fermé</strong> de 3 jetons d'Altération (1 <strong>Altération fondatrice</strong> posée sur une machine de E + 2 en réserve).</p>
          <ul class="list-disc pl-4 space-y-1">
            <li><strong>Envoûtement :</strong> lorsqu'un Rêve en Mode Étouffement contenant au moins 1 Défenseur de E étouffe 1 machine, E lui pose aussitôt 1 Altération de sa réserve.</li>
            <li>Toute machine altérée exécute une <strong>Marche arrière</strong> (Derrière à Seuil +0, puis Recul d'1 parcelle) et rend son Altération en réserve.</li>
          </ul>
        </div>

        <div ${_livretPeupleAttrs('I', isPeupleVisible('I'), 'livret-peuple-card border-t-4 border-t-lime-600 space-y-2')}>
          <div class="flex items-center justify-between">
            <div class="font-bold text-sm text-lime-950">🐜 Insectes</div>
            <span class="px-2 py-0.5 rounded bg-lime-100 text-lime-900 font-semibold">Symbiotique · Essaim</span>
          </div>
          <p class="text-slate-600"><strong>Matériel :</strong> Circuit fermé de 5 jetons Insecte (2 fondateurs sur I + 3 en réserve).</p>
          <ul class="list-disc pl-4 space-y-1">
            <li>Chaque Nid actif en forêt produit 1 Insecte à l'Engagement (Pondre 1) sur sa parcelle ou une adjacente survivante.</li>
            <li>Complète la Parade en défaussant uniquement les Insectes manquants, et Enracine ses Nids actifs à l'Accalmie pour convertir ses Souches au décompte final.</li>
          </ul>
        </div>
      </div>
    </section>

    <!-- =================================================================== -->
    <!-- SECTION 6 : MÉMENTO DE TABLE & ARBITRAGES DE RÉFÉRENCE V9.0         -->
    <!-- =================================================================== -->
    <section id="sec-memento" class="page-break mb-4 scroll-mt-24 space-y-4">
      <div id="brique-memento" class="brique-card scroll-mt-24 space-y-4">
        <div class="brique-header">
          <span class="brique-badge">Aide de jeu</span>
          <h2 class="text-xl font-bold text-forest-950">6. Mémento de table &amp; Arbitrages de référence (V9.0)</h2>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
          <div class="rounded-xl border border-slate-200 overflow-hidden">
            <table class="w-full text-left border-collapse">
              <thead class="bg-forest-900 text-white">
                <tr>
                  <th class="p-2">Étape</th>
                  <th class="p-2">Actions clés du tour</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200 text-slate-700 bg-white">
                <tr>
                  <td class="p-2 font-bold">1. Menace</td>
                  <td class="p-2">1 jeton du sac (Le Patron → posé devant rayon + repioche ; rayon rasé → boîte + repioche), 1 dé (2 pour O), Vigie.</td>
                </tr>
                <tr>
                  <td class="p-2 font-bold">2. Pose muette</td>
                  <td class="p-2">1re vague périmètre (+ Vigie + 2 frontières, H partout), puis 2e vague table entière ; Duel sur pion de M.</td>
                </tr>
                <tr>
                  <td class="p-2 font-bold">3. Constructions</td>
                  <td class="p-2">Ordre M → O à 2 pions (Rêve col. 6 ; + Entraide si multi-Peuples), retour des isolés en main.</td>
                </tr>
                <tr>
                  <td class="p-2 font-bold">4. Engagement &amp; 1 → 6</td>
                  <td class="p-2">Machines sur colonne, Saboteurs (Recul + Furtivité + main), Éclosion Nids ; passage unique 1 → 6 puis retour direct au sac.</td>
                </tr>
                <tr>
                  <td class="p-2 font-bold">5. Fin de tour</td>
                  <td class="p-2">Si 6 colonnes retournées (Tour 7) : décompte final. Sinon Accalmie, Bilan (Sommeil / Éveil), Ménage &amp; bascule de colonne.</td>
                </tr>
              </tbody>
            </table>
          </div>

          <div class="rounded-xl border border-slate-200 overflow-hidden">
            <table class="w-full text-xs text-left border-collapse">
              <thead class="bg-slate-800 text-white">
                <tr>
                  <th class="p-2 w-48">Situation à la table</th>
                  <th class="p-2">Arbitrage officiel V9.0</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-200 text-slate-700 bg-white">
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Coupe rase &amp; Dégâts</td>
                  <td class="p-2">Sur Dernier Rempart ou Le Patron (≥ 1 Arbre), Coupe rase totale ; ailleurs retrait d'1 Arbre (ou 1 Souche pour Abatteuse si 0 Arbre), puis Arbres couchés (Abatteuse) ou toutes Souches retirées (Bulldozer).</td>
                </tr>
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Pièges R &amp; Retour</td>
                  <td class="p-2">Hors Piège, les Défenseurs ciblés rentrent immédiatement en main ; un Piège annule la frappe, fait Reculer la machine, allume Furtivité et préserve les pions sur place.</td>
                </tr>
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Marche arrière</td>
                  <td class="p-2">En Étape 4, la machine altérée frappe Derrière à Seuil +0 (ou Sur place sans bordure), Recule d'1 parcelle et rend son Altération en réserve.</td>
                </tr>
                <tr>
                  <td class="p-2 font-semibold text-slate-900">Décompte final Tour 7</td>
                  <td class="p-2">Fin du Tour 7 : seules les tuiles retournées en <em>Repousse</em> convertissent leurs Souches en Arbres debout ; les tuiles restées actives ne convertissent rien.</td>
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
