"""Tests headless Node vm & pont Python dédiés à l'Explorateur & Atelier Bi-Composant v9.0.0.

Vérifie sans dépendance npm :
1. Encodage UTF-8 sans BOM, fins LF, compilation `docs/data/canon_v9_0_data.js` et
   `docs/data/panels_v6_3_data.js` (y compris embarquement optionnel de `author_workspace_v6_3.json`
   & filtrage dans `audit_panels_directory`), et validation syntaxique stricte via `new vm.Script()`.
2. Bascule par défaut sur le Canon v9.0 (Cœur Blanc) :
   - Entrée par défaut sur `Canon v9.0 (Cœur Blanc)` (`mode = 'list'`, `listSource = 'canon_v9_0'`,
     `simSource = 'canon_v9_0'`, `radarTarget = 'canon_v9_0'`), tous tiroirs fermés, 30 Mini-Tuiles
     + 30 Grandes Cartes + 30 versos Repousse, pastille Santé consolidée `✅ Équilibre OK` (394 assises
     orientées / 197 paires, 3×2 déclencheurs Gardiens, Symétrie Repousse);
   - Repli automatique du bandeau global Studio au clic sur l'onglet Catalogue (`switchTab('catalogue')`)
     et restauration de la préférence utilisateur sur les autres onglets ;
   - Guide des **24 pictogrammes officiels v9.0** (`PIC_CHAMANE`, `PIC_VIGIE`, `PIC_FURTIVITE`,
     `PIC_SABOTEUR_SAC`), édition live sur `canon_v9_0` + export `buildCandidateCanonV90()` validé
     en strict par `validate_tiles_canon_v9_0` et `audit_tiles_catalog_394_v8` ;
   - Archives lecture seule (`Archive v8.1`, `Archive v8.0`, `Archive v7.0`, `Archive v6.5`,
     `Archive v6.4`, `Archive v6.3 (Passe 1)` et `Archive v6.2`) et Simulateur de Table
     `3..6` Peuples sur `canon_v9_0`.
3. Préservation complète du Banc de montage Duel `P1 | P2 | P3` (`setMode('arbitrate')`) :
   - 1 emplacement à la fois (`G1`), `<details>` replié par défaut, trio d'annotation,
     navigation clavier `ArrowRight`/`ArrowLeft`/`Escape`, Index 30 emplacements, Radar mixte 2K3,
     Hybrideur, Briefs Markdown Gemini (4 périmètres), persistance `amazonia_atelier_v9_0_workspace_v1`
     (`9.0.0-workspace`) et export strict `buildCandidateCanonV63('panel_1')`.
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

from scripts.audit_197 import audit_panels_directory, audit_tiles_catalog_197
from scripts.audit_394_v8 import audit_tiles_catalog_394_v8
from scripts.build_studio_artifacts import compile_panels_v6_3_js
from scripts.tiles_v6_3_schema import (
    PANELS_DIR,
    validate_tiles_canon_v6_3,
    validate_tiles_canon_v9_0,
)

ROOT = Path(__file__).resolve().parent.parent
STUDIO_INDEX = ROOT / "docs" / "index.html"
STUDIO_DATA = ROOT / "docs" / "data" / "amazonia_data_v6_0.js"
CANON_V8_0_JS = ROOT / "docs" / "data" / "canon_v8_0_data.js"
CANON_V8_1_JS = ROOT / "docs" / "data" / "canon_v8_1_data.js"
CANON_V9_0_JS = ROOT / "docs" / "data" / "canon_v9_0_data.js"
STUDIO_LIVRET = ROOT / "docs" / "data" / "livret_v6_0.js"
ILLUSTRATIONS_JS = ROOT / "docs" / "tile_illustrations_v6_2.js"
EXPLORER_V6_2_JS = ROOT / "docs" / "explorer_v6_2.js"
PANELS_V6_3_JS = ROOT / "docs" / "data" / "panels_v6_3_data.js"
EXPLORER_V6_3_JS = ROOT / "docs" / "explorer_v6_3.js"
EXPLORER_V6_3_CSS = ROOT / "docs" / "explorer_v6_3.css"


_NODE_V63_HARNESS = r"""
const fs = require('fs');
const vm = require('vm');

const [indexPath, dataPath, canon90Path, livretPath, illPath, exp62Path, panels63Path, exp63Path] = process.argv.slice(1);
const html = fs.readFileSync(indexPath, 'utf8');
const dataJs = fs.readFileSync(dataPath, 'utf8');
const canon90Js = fs.readFileSync(canon90Path, 'utf8');
const livretJs = fs.readFileSync(livretPath, 'utf8');
const illJs = fs.readFileSync(illPath, 'utf8');
const exp62Js = fs.readFileSync(exp62Path, 'utf8');
const panels63Js = fs.readFileSync(panels63Path, 'utf8');
const exp63Js = fs.readFileSync(exp63Path, 'utf8');

// Validation syntaxique stricte via new vm.Script()
new vm.Script(canon90Js, { filename: canon90Path });
new vm.Script(panels63Js, { filename: panels63Path });
new vm.Script(exp63Js, { filename: exp63Path });

const inlineScripts = [];
for (const m of html.matchAll(/<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/g)) {
  inlineScripts.push(m[1]);
}

function makeElement(id) {
  const classes = new Set();
  return {
    id,
    _innerHTML: '',
    _textContent: '',
    value: id === 'changelog-filter-select' ? 'ALL'
         : id === 'diff-version-select' ? 'v7.0'
         : id === 'filter-family' || id === 'filter-peuple' || id === 'filter-scope' ? 'ALL'
         : id === 'filter-profile-letter' ? 'ALL_COMPARE'
         : '',
    className: '',
    options: [],
    style: {},
    classList: {
      add: (...cs) => cs.forEach(c => classes.add(c)),
      remove: (...cs) => cs.forEach(c => classes.delete(c)),
      toggle: (c) => (classes.has(c) ? classes.delete(c) : classes.add(c)),
      contains: (c) => classes.has(c),
    },
    get innerHTML() { return this._innerHTML; },
    set innerHTML(v) { this._innerHTML = String(v); },
    get textContent() { return this._textContent; },
    set textContent(v) { this._textContent = String(v); },
    addEventListener: () => {},
    querySelectorAll: () => [],
    querySelector: () => null,
    focus: () => {},
    select: () => {},
    setSelectionRange: () => {},
    scrollIntoView: () => {},
    click: () => {},
  };
}

const elements = new Map();
function getEl(id) {
  if (!elements.has(id)) elements.set(id, makeElement(id));
  return elements.get(id);
}

const storageMap = {};
const docListeners = {};
const clipboardWrites = [];
const sandbox = {
  console,
  Math,
  JSON,
  Object,
  Array,
  String,
  Number,
  Boolean,
  Set,
  Map,
  RegExp,
  Date,
  Error,
  TypeError,
  parseInt,
  parseFloat,
  isNaN,
  encodeURIComponent,
  decodeURIComponent,
  setTimeout: () => 1,
  clearTimeout: () => {},
  localStorage: {
    getItem: (k) => (Object.prototype.hasOwnProperty.call(storageMap, k) ? storageMap[k] : null),
    setItem: (k, v) => { storageMap[k] = String(v); },
  },
  navigator: {
    clipboard: {
      writeText: (txt) => {
        clipboardWrites.push(txt);
        return Promise.resolve();
      },
    },
  },
  location: { protocol: 'file:', href: 'file:///docs/index.html' },
  fetch: async () => ({ ok: false, json: async () => ({}) }),
  tailwind: {},
  document: {
    getElementById: (id) => getEl(id),
    addEventListener: (ev, fn) => { docListeners[ev] = fn; },
    querySelector: () => null,
    querySelectorAll: () => [],
    createElement: (tag) => makeElement(tag),
    body: { appendChild: () => {}, removeChild: () => {} },
    execCommand: () => true,
  },
  window: {},
};
sandbox.window = sandbox;
sandbox.globalThis = sandbox;
vm.createContext(sandbox);

// Ordre exact du navigateur dans docs/index.html
vm.runInContext(dataJs, sandbox, { filename: dataPath });
vm.runInContext(canon90Js, sandbox, { filename: canon90Path });
vm.runInContext(livretJs, sandbox, { filename: livretPath });
vm.runInContext(illJs, sandbox, { filename: illPath });
vm.runInContext(exp62Js, sandbox, { filename: exp62Path });
vm.runInContext(panels63Js, sandbox, { filename: panels63Path });
vm.runInContext(exp63Js, sandbox, { filename: exp63Path });
for (let i = 0; i < inlineScripts.length; i++) {
  vm.runInContext(inlineScripts[i], sandbox, { filename: `docs/index.html#script${i}` });
}

const exp = sandbox.AmazoniaExplorerV63;
if (!exp) throw new Error('AmazoniaExplorerV63 non exposé sur window');
if (sandbox.AmazoniaExplorerV64 !== exp) throw new Error('AmazoniaExplorerV64 doit aliaser AmazoniaExplorerV63');
if (sandbox.AmazoniaExplorerV65 !== exp) throw new Error('AmazoniaExplorerV65 doit aliaser AmazoniaExplorerV63');
if (sandbox.AmazoniaExplorerV70 !== exp) throw new Error('AmazoniaExplorerV70 doit aliaser AmazoniaExplorerV63');
if (sandbox.AmazoniaExplorerV80 !== exp) throw new Error('AmazoniaExplorerV80 doit aliaser AmazoniaExplorerV63');
if (sandbox.AmazoniaExplorerV81 !== exp) throw new Error('AmazoniaExplorerV81 doit aliaser AmazoniaExplorerV63');
if (sandbox.AmazoniaExplorerV90 !== exp) throw new Error('AmazoniaExplorerV90 doit aliaser AmazoniaExplorerV63');

const badTokenRe = /\b(?:NaN|undefined)\b/;
function stripTags(htmlStr) {
  return String(htmlStr || '')
    .replace(/<script[\s\S]*?<\/script>/gi, ' ')
    .replace(/<style[\s\S]*?<\/style>/gi, ' ')
    .replace(/<[^>]+>/g, ' ');
}

sandbox.refreshAllUI();

// 0. État initial v9.0.0 : ouverture par défaut sur Canon v9.0 (Cœur Blanc), 30 cartes, versos Repousse, tiroirs fermés
const initTb = getEl('explorer-v6-3-toolbar').innerHTML;
const initGd = getEl('catalogue-grid').innerHTML;
const initState = exp.getState();
const initProse = stripTags(initTb + '\n' + initGd);
const v90Radar = exp.computeHealthRadar('canon_v9_0');
const v81Radar = exp.computeHealthRadar('archive_v8_1');
const v80Radar = exp.computeHealthRadar('archive_v8_0');
const v70Radar = exp.computeHealthRadar('archive_v7_0');
const initCheck = {
  version: exp.VERSION,
  mode: initState.mode,
  listSource: initState.listSource,
  simSource: initState.simSource,
  radarTarget: initState.radarTarget,
  activeDrawer: initState.activeDrawer,
  hasSingleHealthPill: initTb.includes('data-health-pill="true"'),
  healthStatusOk: initTb.includes('data-health-status="ok"') || v90Radar.overallStatus === 'ok',
  miniCount: (initGd.match(/data-component="mini-tuile"/g) || []).length,
  grandeCount: (initGd.match(/data-component="grande-carte"/g) || []).length,
  versoRepousseCount: (initGd.match(/data-component="verso-repousse"/g) || []).length,
  loiCards: (initGd.match(/data-nature="LOI_PASSIVE"/g) || []).length,
  twistCards: (initGd.match(/data-twist="true"/g) || []).length,
  hasBad: badTokenRe.test(initTb + '\n' + initGd),
  hasSnake: (initTb + initGd).includes('\u{1F40D}'),
  hasRawPic: /\bPIC_[A-Z0-9_]+\b/.test(initProse),
  hasRawIcon: /\bICONE_[A-Z_]+\b/.test(initProse),
  hasPlumbing: /\b(?:engine_sync_status|COEUR_BLANC_V9_0|COEUR_BLANC_V8_1|COEUR_BLANC_V8_0|REFINED_V7_0|REFINED_V6_5|REFINED_V6_4|DESIGNED_V6_3|PASSE_2_AFFINE|PASSE_1_CREATIF|A_CODER|transition_python|mots_par_face)\b/.test(initProse),
};

const canonV90RadarReport = {
  elected: v90Radar.electedCount,
  overallStatus: v90Radar.overallStatus,
  isV8Blanc: Boolean(v90Radar.isV8Blanc),
  repousseCount: v90Radar.enrac.count,
  repousseErrors: v90Radar.enrac.repousseErrors.length,
  a0Status: v90Radar.a0.status,
  orphans: v90Radar.synergies.orphans.length,
};

const archiveV81RadarReport = {
  elected: v81Radar.electedCount,
  overallStatus: v81Radar.overallStatus,
};

const archiveV80RadarReport = {
  elected: v80Radar.electedCount,
  overallStatus: v80Radar.overallStatus,
};

const archiveV70RadarReport = {
  elected: v70Radar.electedCount,
  overallStatus: v70Radar.overallStatus,
  twistsCount: v70Radar.twists.count,
  twistsForts: v70Radar.twists.fortsCount,
  twistsLegers: v70Radar.twists.legersCount,
  twists2K3: Boolean(v70Radar.twists.triangles2K3),
  loisCount: v70Radar.lois.count,
};

// Repli automatique du bandeau global Studio sur switchTab('catalogue') puis restauration sur 'livret'
sandbox.switchTab('catalogue');
const headerCollapsedOnCatalogue = getEl('header-collapsible-body').classList.contains('hidden');
const headerBtnOnCatalogue = getEl('btn-toggle-header').textContent;
sandbox.switchTab('livret');
const headerRestoredOnLivret = !getEl('header-collapsible-body').classList.contains('hidden');
sandbox.switchTab('catalogue');

// Guide des 24 pictogrammes v9.0 (PIC_CHAMANE, PIC_VIGIE, PIC_FURTIVITE, PIC_SABOTEUR_SAC présents)
exp.openPictoGuide();
const guideHtmlV90 = getEl('catalogue-grid').innerHTML;
const guideV90Check = {
  cards_count: (guideHtmlV90.match(/class="x3-picto-guide-card"/g) || []).length,
  has_bad: badTokenRe.test(guideHtmlV90),
  has_plume: guideHtmlV90.includes('PIC_PLUME'),
  has_perchoir: guideHtmlV90.includes('PIC_PERCHOIR'),
  has_ecaille: guideHtmlV90.includes('PIC_ECAILLE'),
  has_surchauffe: guideHtmlV90.includes('PIC_SURCHAUFFE'),
  has_chamane: guideHtmlV90.includes('PIC_CHAMANE'),
  has_vigie: guideHtmlV90.includes('PIC_VIGIE'),
  has_furtivite: guideHtmlV90.includes('PIC_FURTIVITE'),
  has_saboteur_sac: guideHtmlV90.includes('PIC_SABOTEUR_SAC'),
};
exp.closePictoGuide();
exp.resetFilters();

const canonV70ArchiveGlobal = vm.runInContext('CANON_V7_0_ARCHIVE', sandbox);

// Focus Ressource / Icône 1 clic (testé sur Archive v7.0 pour producteurs/consommateurs riches)
exp.focusResource('VIGIE', 'archive_v7_0');
const vigieIndex = exp.computeResourceIndex('VIGIE', canonV70ArchiveGlobal.tuiles_ciblees, 'archive_v7_0');
exp.focusResource('BLEU', 'archive_v7_0');
const bleuIndex = exp.computeResourceIndex('BLEU', canonV70ArchiveGlobal.tuiles_ciblees, 'archive_v7_0');
const bleuHtml = getEl('catalogue-grid').innerHTML;
const bleuHasPanel = bleuHtml.includes('data-resource-focus="BLEU"') && bleuHtml.includes('Producteurs') && bleuHtml.includes('Consommateurs');
exp.focusResource('ICONE_PIEGEAGE', 'archive_v7_0');
const piegIndex = exp.computeResourceIndex('ICONE_PIEGEAGE', canonV70ArchiveGlobal.tuiles_ciblees, 'archive_v7_0');
exp.clearResourceFocus();

// Édition live sur Canon v9.0 + restauration + export strict buildCandidateCanonV90()
exp.openListView('canon_v9_0');
exp.openEditor('G1', 'canon_v9_0');
exp.updateEditorField('carte_joueur.titre_complet', 'Le Jaguar retouché v9.0');
exp.saveEditorToCanon();
const v90EditedHtml = getEl('catalogue-grid').innerHTML;
const v90EditShowsModified = v90EditedHtml.includes('Le Jaguar retouché v9.0') && v90EditedHtml.includes('Modifié');
exp.restoreOriginalSlot('G1', 'canon_v9_0');
const candidateCanonV90Strict = exp.buildCandidateCanonV90();

// Simulateur de Table 3..6 Peuples par défaut sur Canon v9.0
exp.setMode('simulator');
const simResults = {};
for (const preset of ['N3-HEI', 'N3-ERO', 'N3-MRO', 'N6-HEMROI']) {
  exp.setSimPreset(preset);
  const s = exp.analyzeTableSimulation(exp.getState().simPeuples, 'canon_v9_0');
  const sHtml = getEl('catalogue-grid').innerHTML;
  simResults[preset] = {
    canonKey: s.canonKey,
    tilesCount: s.tileEntries.length,
    modules: s.modules,
    accessoriesCount: s.accessories.length,
    chainsCount: s.completeChains.length,
    isolatedCount: s.isolatedAmplifiers.length,
    loisCount: s.metrics.loisCount,
    twistsCount: s.metrics.twistsCount,
    hasBad: badTokenRe.test(sHtml),
    hasWheelSvg: sHtml.includes('class="x3-wheel-svg"'),
    hasVigie: sHtml.includes('Vigie'),
  };
}

// Archives lecture seule : Archive v8.1, Archive v8.0, Archive v7.0, Archive v6.5, Archive v6.4, Archive v6.3 (Passe 1) & Archive v6.2
exp.openListView('archive_v8_1');
const archiveV81Html = getEl('catalogue-grid').innerHTML;
const archiveV81Ok = archiveV81Html.includes('Archive v8.1') && archiveV81Html.includes('lecture seule') && !badTokenRe.test(archiveV81Html) && (archiveV81Html.match(/data-component="grande-carte"/g) || []).length === 30;
exp.openListView('archive_v8_0');
const archiveV80Html = getEl('catalogue-grid').innerHTML;
const archiveV80Ok = archiveV80Html.includes('Archive v8.0') && archiveV80Html.includes('lecture seule') && !badTokenRe.test(archiveV80Html) && (archiveV80Html.match(/data-component="grande-carte"/g) || []).length === 30;
exp.openListView('archive_v7_0');
const archiveV70Html = getEl('catalogue-grid').innerHTML;
const archiveV70Ok = archiveV70Html.includes('Archive v7.0') && archiveV70Html.includes('lecture seule') && !badTokenRe.test(archiveV70Html) && (archiveV70Html.match(/data-component="grande-carte"/g) || []).length === 30;
exp.openListView('archive_v6_5');
const archiveV65Html = getEl('catalogue-grid').innerHTML;
const archiveV65Ok = archiveV65Html.includes('Archive v6.5') && archiveV65Html.includes('lecture seule') && !badTokenRe.test(archiveV65Html) && (archiveV65Html.match(/data-component="grande-carte"/g) || []).length === 30;
exp.openListView('archive_v6_4');
const archiveV64Html = getEl('catalogue-grid').innerHTML;
const archiveV64Ok = !badTokenRe.test(archiveV64Html) && (archiveV64Html.match(/data-component="grande-carte"/g) || []).length === 30;
exp.openListView('archive_v6_3');
const archiveV63Html = getEl('catalogue-grid').innerHTML;
const archiveV63Ok = !badTokenRe.test(archiveV63Html) && (archiveV63Html.match(/data-component="grande-carte"/g) || []).length === 30;
exp.openListView('archive_v6_2');
const archiveV62Html = getEl('catalogue-grid').innerHTML;
const archiveV62Ok = archiveV62Html.includes('Archive v6.2') && !badTokenRe.test(archiveV62Html) && (archiveV62Html.match(/data-component="grande-carte"/g) || []).length === 30;

// Bascule vers Banc de montage Duel P1 | P2 | P3 (préservé à 100 %)
exp.setMode('arbitrate');
exp.goToSlot('G1');
const duelTb = getEl('explorer-v6-3-toolbar').innerHTML;
const duelGd = getEl('catalogue-grid').innerHTML;
const duelCheck = {
  mode: exp.getState().mode,
  slot: exp.getState().currentSlotId,
  hasArbitrateSlotG1: duelGd.includes('data-arbitrate-slot="G1"'),
  duelCols: Array.from(duelGd.matchAll(/data-duel-col="([^"]+)"/g)).map(m => m[1]),
  detailsFoldClosed: duelGd.includes('<details class="x3-details-fold"') && !duelGd.includes('<details class="x3-details-fold" open'),
  hasTrioBar: duelGd.includes('data-trio-bar="G1"') && duelGd.includes('data-review-btn="true"'),
  hasBad: badTokenRe.test(duelTb + '\n' + duelGd),
};

// Navigation clavier en mode Duel : ArrowRight -> G2, ArrowLeft -> G1, Escape ferme tiroir
if (typeof docListeners.keydown === 'function') {
  docListeners.keydown({ key: 'ArrowRight', target: { tagName: 'BODY' } });
}
const afterArrowRightSlot = exp.getState().currentSlotId;
if (typeof docListeners.keydown === 'function') {
  docListeners.keydown({ key: 'ArrowLeft', target: { tagName: 'BODY' } });
}
const afterArrowLeftSlot = exp.getState().currentSlotId;

// Tiroir Santé consolidé (dépliable) + 197 paires chirales
exp.toggleDrawer('health');
const healthDrawerHtml = getEl('explorer-v6-3-toolbar').innerHTML;
const healthDrawerCheck = {
  opened: healthDrawerHtml.includes('data-drawer="health"'),
  radarPillsCount: (healthDrawerHtml.match(/data-radar-pill="/g) || []).length,
  hasBad: badTokenRe.test(healthDrawerHtml),
};
if (typeof docListeners.keydown === 'function') {
  docListeners.keydown({ key: 'Escape', target: { tagName: 'BODY' } });
}
const drawerClosedByEscape = exp.getState().activeDrawer === null;

// Modèle 197 assises & Rendu Bi-Composant + Zéro plomberie sur les 3 panels en archive
const all197 = exp.enumerateAll197Assises();
const countsByN = { 3: 0, 4: 0, 5: 0, 6: 0 };
for (const a of all197) countsByN[a.n]++;

const panelRadars = {};
const panelRenders = {};
for (const pid of ['panel_1', 'panel_2', 'panel_3']) {
  const r = exp.computeHealthRadar(pid);
  exp.openListView(pid);
  const tb = getEl('explorer-v6-3-toolbar').innerHTML;
  const gd = getEl('catalogue-grid').innerHTML;
  const visibleProse = stripTags(tb + '\n' + gd);
  panelRadars[pid] = {
    elected: r.electedCount,
    overallStatus: r.overallStatus,
    twistsCount: r.twists.count,
    twists2K3: Boolean(r.twists.triangles2K3),
    twistsStatus: r.twists.status,
    loisCount: r.lois.count,
    loisMax: r.lois.maxPerAssise,
    loisStatus: r.lois.status,
    eveilCount: r.eveil.count,
    eveilStatus: r.eveil.status,
    sommeilBorders: r.sommeil.coveredEBorders.length,
    sommeilStatus: r.sommeil.status,
    enracCount: r.enrac.count,
    enracStatus: r.enrac.status,
    a0Status: r.a0.status,
    orphans: r.synergies.orphans.length,
  };
  panelRenders[pid] = {
    miniCount: (gd.match(/data-component="mini-tuile"/g) || []).length,
    grandeCount: (gd.match(/data-component="grande-carte"/g) || []).length,
    loiCards: (gd.match(/data-nature="LOI_PASSIVE"/g) || []).length,
    twistCards: (gd.match(/data-twist="true"/g) || []).length,
    hasBad: badTokenRe.test(tb + '\n' + gd),
    hasSnake: (tb + gd).includes('\u{1F40D}'),
    proseSampleHasRawPic: /\bPIC_[A-Z0-9_]+\b/.test(visibleProse),
    proseSampleHasRawIcon: /\bICONE_[A-Z_]+\b/.test(visibleProse),
    proseSampleHasPlumbing: /\b(?:engine_sync_status|DESIGNED_V6_3|PASSE_1_CREATIF|A_CODER|transition_python|mots_par_face)\b/.test(visibleProse),
  };
}

// Trio d'annotation, Index 30 emplacements, Radar mixte, Hybridation & Exports
exp.setMode('arbitrate');
exp.goToSlot('G1');
exp.keepSlot('G1', 'panel_1');
const nextPendingAfterG1 = exp.goToNextPending();
exp.goToSlot('G1');

exp.toggleDrawer('index30');
const indexDrawerHtml = getEl('explorer-v6-3-toolbar').innerHTML;
const indexDrawerSlotsCount = (indexDrawerHtml.match(/data-index-slot="/g) || []).length;
exp.fillUnelectedFrom('panel_1');
const canonRadarFullP1 = exp.computeHealthRadar('canon');

exp.keepSlot('G2', 'panel_2');
const canonRadarMixedTwist = exp.computeHealthRadar('canon');
exp.keepSlot('G2', 'panel_1');

exp.toggleSlotReview('G1');
exp.setSlotCommentLive('G1', 'Combiner Face 1 de P1 avec Face 2 de P2');
exp.toggleSlotReview('R4');
exp.setSlotCommentLive('R4', 'Arbitrer le Twist H>R entre P1 et P3');

exp.openEditor('G1', 'panel_1');
exp.importEditorFromPanel('panel_2', 'face_2');
exp.updateEditorField('carte_joueur.titre_complet', 'Le Jaguar hybride des rives');
exp.saveEditorToCanon();

exp.openListView('canon');
const canonListHtml = getEl('catalogue-grid').innerHTML;
const canonShowsModifiedBadge = canonListHtml.includes('Modifié') && canonListHtml.includes('Le Jaguar hybride des rives');

// Exports Gemini Markdown (4 périmètres)
const geminiBriefs = {};
for (const sc of ['to_arbitrate', 'active_context', 'notes_and_edits', 'canon_summary']) {
  const b = exp.buildGeminiMarkdownBrief(sc);
  geminiBriefs[sc] = {
    words: b.words,
    tileCount: b.tileCount,
    comfort: b.comfort,
    hasRawPic: /\bPIC_[A-Z0-9_]+\b/.test(b.markdown),
    hasPlumbing: /\b(?:engine_sync_status|A_CODER|transition_python)\b/.test(b.markdown),
    containsG1Note: b.markdown.includes('Combiner Face 1 de P1'),
  };
}

// Export & ré-import Workspace Antigravity v9.0 + Export candidat strict v6.3
const exportedWorkspace = exp.buildAuthorWorkspaceExport();
const storedRaw = storageMap['amazonia_atelier_v9_0_workspace_v1'] || null;
exp.restoreOriginalSlot('G1');
const candidateCanonStrict = exp.buildCandidateCanonV63('panel_1');

exp.importWorkspaceObject(exportedWorkspace);
const reimportedG1Modified = exp.getWorkspace().slots.G1.is_modified;
const reimportedG1Title = exp.getWorkspace().slots.G1.custom_tile.carte_joueur.titre_complet;

console.log(JSON.stringify({
  ok: true,
  init_check: initCheck,
  canon_v90_radar: canonV90RadarReport,
  archive_v81_radar: archiveV81RadarReport,
  archive_v80_radar: archiveV80RadarReport,
  archive_v70_radar: archiveV70RadarReport,
  v90_edit_shows_modified: v90EditShowsModified,
  duel_check: duelCheck,
  header_auto_collapse: {
    collapsed_on_catalogue: headerCollapsedOnCatalogue,
    btn_on_catalogue: headerBtnOnCatalogue,
    restored_on_livret: headerRestoredOnLivret,
  },
  keyboard: {
    after_arrow_right: afterArrowRightSlot,
    after_arrow_left: afterArrowLeftSlot,
    drawer_closed_by_escape: drawerClosedByEscape,
  },
  health_drawer: healthDrawerCheck,
  index_drawer_slots_count: indexDrawerSlotsCount,
  next_pending_after_g1: nextPendingAfterG1,
  total_assises: all197.length,
  counts_by_n: countsByN,
  panel_radars: panelRadars,
  panel_renders: panelRenders,
  picto_guide_v90: guideV90Check,
  resource_focus: {
    vigie_consumers_or_producers: vigieIndex.producers.length + vigieIndex.consumersFloor.length + vigieIndex.consumersSynergy.length,
    bleu_has_panel: bleuHasPanel,
    bleu_producers: bleuIndex.producers.length,
    piegeage_producers: piegIndex.producers.length,
    piegeage_guardians: piegIndex.consumersIcon.length,
  },
  simulator: simResults,
  archive_v81_ok: archiveV81Ok,
  archive_v80_ok: archiveV80Ok,
  archive_v70_ok: archiveV70Ok,
  archive_v65_ok: archiveV65Ok,
  archive_v64_ok: archiveV64Ok,
  archive_v63_ok: archiveV63Ok,
  archive_v62_ok: archiveV62Ok,
  canon_radar_full_p1: {
    elected: canonRadarFullP1.electedCount,
    overallStatus: canonRadarFullP1.overallStatus,
    twists2K3: Boolean(canonRadarFullP1.twists.triangles2K3),
    loisMax: canonRadarFullP1.lois.maxPerAssise,
    eveil: canonRadarFullP1.eveil.status,
    sommeil: canonRadarFullP1.sommeil.status,
    enrac: canonRadarFullP1.enrac.status,
    a0: canonRadarFullP1.a0.status,
  },
  canon_radar_mixed_twist_2k3: Boolean(canonRadarMixedTwist.twists.triangles2K3),
  canon_shows_modified_badge: canonShowsModifiedBadge,
  gemini_briefs: geminiBriefs,
  workspace_saved_in_localstorage: Boolean(storedRaw),
  workspace_schema: exportedWorkspace.schema_version,
  workspace_reimported_g1_modified: reimportedG1Modified,
  workspace_reimported_g1_title: reimportedG1Title,
  candidate_canon_v90_strict: candidateCanonV90Strict,
  candidate_canon_strict: candidateCanonStrict,
}));
"""


def _run_v63_harness() -> dict[str, Any]:
    proc = subprocess.run(
        [
            "node",
            "-e",
            _NODE_V63_HARNESS,
            str(STUDIO_INDEX),
            str(STUDIO_DATA),
            str(CANON_V9_0_JS),
            str(STUDIO_LIVRET),
            str(ILLUSTRATIONS_JS),
            str(EXPLORER_V6_2_JS),
            str(PANELS_V6_3_JS),
            str(EXPLORER_V6_3_JS),
        ],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, (
        f"Échec du harnais Node vm Explorateur v9.0.0 :\n"
        f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
    )
    lines = [line for line in proc.stdout.strip().splitlines() if line.strip()]
    return dict(json.loads(lines[-1]))


def test_v63_studio_files_utf8_lf_and_index_wiring() -> None:
    """Vérifie UTF-8 sans BOM, fins LF et branchement propre (v9.0 + archives sans doublon) dans docs/index.html."""
    for path in (CANON_V9_0_JS, CANON_V8_1_JS, CANON_V8_0_JS, PANELS_V6_3_JS, EXPLORER_V6_3_JS, EXPLORER_V6_3_CSS, STUDIO_INDEX):
        assert path.is_file(), f"Fichier attendu manquant : {path}"
        raw = path.read_bytes()
        assert not raw.startswith(b"\xef\xbb\xbf"), f"BOM UTF-8 interdit dans {path.name}"
        assert b"\r\n" not in raw, f"CRLF interdit dans {path.name}"
        raw.decode("utf-8")

    html = STUDIO_INDEX.read_text(encoding="utf-8")
    assert 'href="explorer_v6_3.css"' in html
    assert 'id="explorer-v6-3-toolbar"' in html
    canon90_tag = '<script src="data/canon_v9_0_data.js"></script>'
    canon81_tag = '<script src="data/canon_v8_1_data.js"></script>'
    canon80_tag = '<script src="data/canon_v8_0_data.js"></script>'
    livret_tag = '<script src="data/livret_v6_0.js"></script>'
    panels_tag = '<script src="data/panels_v6_3_data.js"></script>'
    exp_tag = '<script src="explorer_v6_3.js"></script>'
    assert canon90_tag in html
    assert canon81_tag not in html
    assert canon80_tag not in html
    assert livret_tag in html
    assert panels_tag in html
    assert exp_tag in html
    assert html.index(canon90_tag) < html.index(livret_tag)
    assert html.index(panels_tag) < html.index(exp_tag)
    assert "AmazoniaExplorerV63" in html


def test_compile_panels_embeds_initial_workspace_and_audit_ignores_it(tmp_path: Path) -> None:
    """Vérifie l'embarquement optionnel de author_workspace_v6_3.json et son exclusion de audit_panels_directory."""
    for pid in ("panel_1", "panel_2", "panel_3"):
        src = PANELS_DIR / f"{pid}.json"
        (tmp_path / f"{pid}.json").write_text(src.read_text(encoding="utf-8"), encoding="utf-8")

    ws_payload = {
        "schema_version": "6.3.1-workspace",
        "updated_at": "2026-11-26T12:00:00Z",
        "slots": {"G1": {"selected_source": "panel_2", "comment": "Test seed"}},
    }
    ws_path = tmp_path / "author_workspace_v6_3.json"
    ws_path.write_text(json.dumps(ws_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    js_src, meta = compile_panels_v6_3_js(panels_dir=tmp_path)
    assert meta["panels_count"] == 3
    assert meta["pictograms_count"] == 32
    assert meta["workspace_file"] == ws_path
    assert '"Test seed"' in js_src
    assert re.search(r"const AUTHOR_WORKSPACE_INITIAL_V6_3\s*=\s*\{", js_src)

    # audit_panels_directory doit ignorer author_workspace_v6_3.json et valider les 3 panels
    batch = audit_panels_directory(tmp_path, allow_draft=False)
    assert batch["panels_count"] == 3
    assert batch["all_ok"] is True


def test_explorer_v63_streamlined_atelier_radar_simulator_and_strict_export() -> None:
    """Valide l'Explorateur v9.0.0 (Canon v9.0 Cœur Blanc par défaut, 24 pictos, versos Repousse, Simulateur, Archive v8.1..v6.2, Duel & exports stricts)."""
    payload = _run_v63_harness()
    assert payload["ok"] is True

    # 0. Entrée par défaut = Canon v9.0 (Cœur Blanc), 30 cartes + 30 versos Repousse, tiroirs fermés, zéro plomberie
    ic = payload["init_check"]
    assert ic["version"] == "9.0.0"
    assert ic["mode"] == "list"
    assert ic["listSource"] == "canon_v9_0"
    assert ic["simSource"] == "canon_v9_0"
    assert ic["radarTarget"] == "canon_v9_0"
    assert ic["activeDrawer"] is None
    assert ic["hasSingleHealthPill"] is True
    assert ic["healthStatusOk"] is True
    assert ic["miniCount"] == 30
    assert ic["grandeCount"] == 30
    assert ic["versoRepousseCount"] == 30
    assert ic["loiCards"] == 0
    assert ic["twistCards"] == 0
    assert ic["hasBad"] is False
    assert ic["hasSnake"] is False
    assert ic["hasRawPic"] is False
    assert ic["hasRawIcon"] is False
    assert ic["hasPlumbing"] is False

    r90 = payload["canon_v90_radar"]
    assert r90["elected"] == 30
    assert r90["overallStatus"] == "ok"
    assert r90["repousseCount"] == 30
    assert r90["repousseErrors"] == 0
    assert r90["a0Status"] == "ok"
    assert r90["orphans"] == 0
    assert payload["v90_edit_shows_modified"] is True

    r81 = payload["archive_v81_radar"]
    assert r81["elected"] == 30
    assert r81["overallStatus"] == "ok"

    r80 = payload["archive_v80_radar"]
    assert r80["elected"] == 30
    assert r80["overallStatus"] == "ok"

    r70 = payload["archive_v70_radar"]
    assert r70["elected"] == 30
    assert r70["overallStatus"] == "ok"
    assert r70["twistsCount"] == 12
    assert r70["twistsForts"] == 6
    assert r70["twistsLegers"] == 6
    assert r70["twists2K3"] is True
    assert r70["loisCount"] == 2

    # Repli bandeau auto
    hac = payload["header_auto_collapse"]
    assert hac["collapsed_on_catalogue"] is True
    assert "Afficher le bandeau" in hac["btn_on_catalogue"]
    assert hac["restored_on_livret"] is True

    # Guide des 24 pictogrammes v9.0
    pg = payload["picto_guide_v90"]
    assert pg["cards_count"] == 24
    assert pg["has_bad"] is False
    assert pg["has_plume"] is False
    assert pg["has_perchoir"] is False
    assert pg["has_ecaille"] is False
    assert pg["has_surchauffe"] is False
    assert pg["has_chamane"] is True
    assert pg["has_vigie"] is True
    assert pg["has_furtivite"] is True
    assert pg["has_saboteur_sac"] is True

    # Focus Ressource / Icône sur Archive v7.0
    rf = payload["resource_focus"]
    assert rf["vigie_consumers_or_producers"] >= 1
    assert rf["bleu_has_panel"] is True
    assert rf["bleu_producers"] >= 1
    assert rf["piegeage_producers"] >= 1
    assert rf["piegeage_guardians"] >= 1

    # Simulateur de Table 3..6 Peuples sur Canon v9.0 (Cœur Blanc)
    sim = payload["simulator"]
    assert sim["N3-HEI"]["tilesCount"] == 6
    assert sim["N3-HEI"]["modules"] == {"gardiens": False, "reves": True, "essaim": True}
    assert sim["N3-HEI"]["accessoriesCount"] == 3
    assert sim["N3-HEI"]["hasWheelSvg"] is True
    assert sim["N3-HEI"]["hasBad"] is False

    assert sim["N3-ERO"]["tilesCount"] == 6
    assert sim["N3-ERO"]["hasVigie"] is True
    assert sim["N3-ERO"]["hasBad"] is False

    assert sim["N3-MRO"]["tilesCount"] == 6
    assert sim["N3-MRO"]["modules"] == {"gardiens": True, "reves": False, "essaim": False}

    assert sim["N6-HEMROI"]["tilesCount"] == 12
    assert sim["N6-HEMROI"]["accessoriesCount"] == 6
    assert sim["N6-HEMROI"]["hasVigie"] is True
    assert sim["N6-HEMROI"]["hasBad"] is False

    # Archives lecture seule (v8.1 + v8.0 + v7.0 + v6.5 + v6.4 + v6.3 Passe 1 + v6.2)
    assert payload["archive_v81_ok"] is True
    assert payload["archive_v80_ok"] is True
    assert payload["archive_v70_ok"] is True
    assert payload["archive_v65_ok"] is True
    assert payload["archive_v64_ok"] is True
    assert payload["archive_v63_ok"] is True
    assert payload["archive_v62_ok"] is True

    # Mode Duel P1 | P2 | P3 préservé + clavier + tiroirs
    dc = payload["duel_check"]
    assert dc["mode"] == "arbitrate"
    assert dc["slot"] == "G1"
    assert dc["hasArbitrateSlotG1"] is True
    assert dc["duelCols"] == ["panel_1", "panel_2", "panel_3"]
    assert dc["detailsFoldClosed"] is True
    assert dc["hasTrioBar"] is True
    assert dc["hasBad"] is False

    kb = payload["keyboard"]
    assert kb["after_arrow_right"] == "G2"
    assert kb["after_arrow_left"] == "G1"
    assert kb["drawer_closed_by_escape"] is True

    hd = payload["health_drawer"]
    assert hd["opened"] is True
    assert hd["radarPillsCount"] == 7
    assert hd["hasBad"] is False
    assert payload["index_drawer_slots_count"] == 30
    assert payload["next_pending_after_g1"] == "G2"

    # Modèle exact des 197 paires chirales (394 assises orientées)
    assert payload["total_assises"] == 197
    assert payload["counts_by_n"] == {"3": 20, "4": 45, "5": 72, "6": 60}

    # Rendu Bi-Composant + Zéro plomberie + Radar 100 % OK sur les 3 panels archivés
    for pid in ("panel_1", "panel_2", "panel_3"):
        rad = payload["panel_radars"][pid]
        assert rad["elected"] == 30
        assert rad["overallStatus"] == "ok"
        assert rad["twistsCount"] == 6
        assert rad["twists2K3"] is True, f"{pid} doit valider 2 triangles orientés 2K3"
        assert rad["twistsStatus"] == "ok"
        assert rad["loisCount"] <= 5
        assert rad["loisMax"] <= 2
        assert rad["loisStatus"] == "ok"
        assert rad["eveilStatus"] == "ok"
        assert rad["sommeilStatus"] == "ok"
        assert rad["enracStatus"] == "ok"
        assert rad["a0Status"] == "ok"
        assert rad["orphans"] == 0

        rnd = payload["panel_renders"][pid]
        assert rnd["miniCount"] == 30
        assert rnd["grandeCount"] == 30
        assert rnd["loiCards"] == rad["loisCount"]
        assert rnd["twistCards"] == 6
        assert rnd["hasBad"] is False
        assert rnd["hasSnake"] is False
        assert rnd["proseSampleHasRawPic"] is False, f"Code brut PIC_* visible sur {pid}"
        assert rnd["proseSampleHasRawIcon"] is False, f"Code brut ICONE_* visible sur {pid}"
        assert rnd["proseSampleHasPlumbing"] is False, f"Plomberie technique visible sur {pid}"

    # Radar Mon Canon (y compris détection 2K3 cassée en mixant)
    assert payload["canon_radar_full_p1"]["elected"] == 30
    assert payload["canon_radar_full_p1"]["overallStatus"] == "ok"
    assert payload["canon_radar_full_p1"]["twists2K3"] is True
    assert payload["canon_radar_mixed_twist_2k3"] is False
    assert payload["canon_shows_modified_badge"] is True

    # Briefs Gemini (4 périmètres, zéro code brut) & Persistance Workspace v9.0
    gb = payload["gemini_briefs"]
    for sc in ("to_arbitrate", "active_context", "notes_and_edits", "canon_summary"):
        assert gb[sc]["words"] > 20
        assert gb[sc]["hasRawPic"] is False
        assert gb[sc]["hasPlumbing"] is False
    assert gb["to_arbitrate"]["tileCount"] == 2
    assert gb["to_arbitrate"]["containsG1Note"] is True
    assert gb["notes_and_edits"]["containsG1Note"] is True

    assert payload["workspace_saved_in_localstorage"] is True
    assert payload["workspace_schema"] == "9.0.0-workspace"
    assert payload["workspace_reimported_g1_modified"] is True
    assert payload["workspace_reimported_g1_title"] == "Le Jaguar hybride des rives"

    # Pont Antigravity v9.0 : export navigateur tiles_canon_v9_0.json passe strict Python + audit_394_v8 !
    cand90 = payload["candidate_canon_v90_strict"]
    schema90_errs = validate_tiles_canon_v9_0(cand90, strict=True)
    assert schema90_errs == [], f"Export tiles_canon_v9_0.json invalide : {schema90_errs}"
    audit90_rep = audit_tiles_catalog_394_v8(cand90, include_nid_joker=False)
    assert audit90_rep["verdict_global"] == "OK", f"Audit 394 v9.0 échoué : {audit90_rep['errors']}"

    # Pont Antigravity v6.3 archive : export navigateur tiles_canon_v6_3.json toujours strictement valide
    cand = payload["candidate_canon_strict"]
    schema_errs = validate_tiles_canon_v6_3(cand, strict=True)
    assert schema_errs == [], f"Export tiles_canon_v6_3.json invalide : {schema_errs}"
    audit_rep = audit_tiles_catalog_197(cand, allow_draft=False)
    assert audit_rep["verdict_global"] == "OK", f"Audit 197 échoué sur export candidat : {audit_rep['errors']}"
