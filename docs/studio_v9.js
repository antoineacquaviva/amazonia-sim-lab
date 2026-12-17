(function () {
  "use strict";

  const DATA = window.AMAZONIA_STUDIO_V9;
  if (!DATA) {
    document.body.innerHTML =
      '<div style="padding:2rem;font-family:sans-serif;color:#b91c1c;">' +
      "<h2>Erreur de chargement du Studio V9</h2>" +
      "<p>Le fichier <code>./data/studio_bundle_v9.js</code> est introuvable ou invalide. " +
      "Exécutez <code>uv run python scripts/build_studio_v9.py</code>.</p></div>";
    return;
  }

  const STORAGE_KEY = "amazonia_studio_v9_arbitrages_v1";

  const WINDOW_LABELS = {
    ACTIVATION_BANDEAU: "Activation bandeau",
    REVE_RESOLUTION: "Résolution Rêve",
    NID_ECLOSION: "Éclosion Nid",
    CONTINU: "Effet continu / contact",
    POSE_MUETTE: "Pose muette",
    FIN_TOUR_7: "Fin du Tour 7",
    DECOMPTE_FINAL: "Décompte final / Bilan",
    SAC: "Infiltration Sac"
  };

  const TRIG_LABELS = {
    PARADE: "Parade",
    FURTIVITE: "Furtivité",
    ENTRAIDE: "Entraide"
  };

  const FAM_LABELS = {
    GARDIEN: "Gardien",
    REVE: "Rêve",
    CROISSANCE: "Nid"
  };

  // Index structures
  const tileById = Object.create(null);
  DATA.tiles.forEach(function (t) {
    tileById[t.tile_id] = t;
  });

  const frontierById = Object.create(null);
  DATA.frontiers.forEach(function (f) {
    frontierById[f.frontier_id] = f;
  });

  const assiseByIndex = Object.create(null);
  const assiseByKey = Object.create(null);
  DATA.assises_394.forEach(function (a) {
    assiseByIndex[a.index] = a;
    assiseByKey[a.key] = a;
  });

  // Inline SVG icons per Peuple
  const PEUPLE_SVG = {
    M: '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><circle cx="7" cy="7" r="2.2"/><circle cx="12" cy="5.5" r="2.2"/><circle cx="17" cy="7" r="2.2"/><path d="M12 10c-3.5 0-6 2.7-6 5.5 0 1.9 1.5 3.3 3.4 3.3 1.1 0 1.8-.4 2.6-.4s1.5.4 2.6.4c1.9 0 3.4-1.4 3.4-3.3 0-2.8-2.5-5.5-6-5.5z"/></svg>',
    R: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 16c4-8 12-10 16-10-1 6-5 12-12 12-1.5 0-3-.5-4-2z"/><path d="M9 14l5-4"/></svg>',
    O: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 14c4-5 8-6 12-5l6-4-3 6c-2 4-6 7-11 7-1.6 0-3-.5-4-1.5"/><path d="M9 12l4 2"/></svg>',
    H: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="7" r="3.2"/><path d="M6 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><path d="M8.5 14.5l7 0"/></svg>',
    E: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>',
    I: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="12,3 19,7.5 19,16.5 12,21 5,16.5 5,7.5"/><circle cx="12" cy="12" r="2.2"/></svg>'
  };

  function escapeHtml(text) {
    return String(text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function normSearch(str) {
    return String(str || "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "");
  }

  function formatRuleText(text) {
    const safe = escapeHtml(text);
    const verbsRe =
      /(^|[^A-Za-zÀ-ÖØ-öø-ÿ])(Avancer|Avance|Avancent|Reculer|Recule|Reculent|Reculez|Étouffer|Étouffe|Étouffé|Étouffée|Étouffés|Altérer|Altère|Altérez|Altérée|Altérées|Altéré|Altérés|Glisser|Glisse|Pondre|Pondez|Pond|Démonter|Démonte|Démonté|Démontée|Enraciner|Enracine|Enracinez|Enraciné|Enracinée|Tendre un Piège|S&#39;infiltrer)(?![A-Za-zÀ-ÖØ-öø-ÿ])/g;
    const kwRe =
      /(^|[^A-Za-zÀ-ÖØ-öø-ÿ])(Parade|Furtivité|Entraide|Repousse|Percée|Coupe rase|Dernier Rempart|Le Patron|Duel|Tambour|Piège|Pièges)(?![A-Za-zÀ-ÖØ-öø-ÿ])/g;
    return safe
      .replace(verbsRe, '$1<span class="v9-verb">$2</span>')
      .replace(kwRe, '$1<span class="v9-keyword">$2</span>');
  }

  function peupleBadge(code, withName) {
    const meta = DATA.peuples_meta[code];
    const icon = '<span class="p-icon">' + (PEUPLE_SVG[code] || "") + "</span>";
    const label = withName ? escapeHtml(meta.short) : escapeHtml(code);
    return (
      '<span class="peuple-badge peuple-badge-' +
      escapeHtml(code) +
      '">' +
      icon +
      label +
      "</span>"
    );
  }

  function profileKey(tileId, profileId) {
    return tileId + ":" + profileId;
  }

  // Arbitration storage
  function loadArbitrations() {
    const empty = { statuses: {}, notes: {} };
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      if (!raw) return empty;
      const parsed = JSON.parse(raw);
      if (!parsed || typeof parsed !== "object") return empty;
      return {
        statuses:
          parsed.statuses && typeof parsed.statuses === "object"
            ? parsed.statuses
            : {},
        notes:
          parsed.notes && typeof parsed.notes === "object" ? parsed.notes : {}
      };
    } catch (_err) {
      return empty;
    }
  }

  let arbState = loadArbitrations();

  function saveArbitrations() {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(arbState));
    } catch (_err) {
      // Ignore storage quota / private mode failures gracefully
    }
  }

  function getProfileStatus(tileId, profileId) {
    const st = arbState.statuses[profileKey(tileId, profileId)];
    if (st === "locked" || st === "open" || st === "discarded") return st;
    return "open";
  }

  function setProfileStatus(tileId, profileId, status) {
    const tile = tileById[tileId];
    if (!tile) return;
    if (status === "locked") {
      tile.profiles.forEach(function (pr) {
        if (pr.profile_id !== profileId) {
          const k = profileKey(tileId, pr.profile_id);
          if (arbState.statuses[k] === "locked") {
            arbState.statuses[k] = "open";
          }
        }
      });
    }
    const key = profileKey(tileId, profileId);
    if (status === "open") {
      delete arbState.statuses[key];
    } else {
      arbState.statuses[key] = status;
    }
    saveArbitrations();
    updateHeaderCounts();
  }

  function setTileNote(tileId, note) {
    const clean = String(note || "");
    if (!clean.trim()) {
      delete arbState.notes[tileId];
    } else {
      arbState.notes[tileId] = clean;
    }
    saveArbitrations();
  }

  function getLockedProfileId(tileId) {
    const tile = tileById[tileId];
    if (!tile) return null;
    for (let i = 0; i < tile.profiles.length; i += 1) {
      const pid = tile.profiles[i].profile_id;
      if (getProfileStatus(tileId, pid) === "locked") return pid;
    }
    return null;
  }

  function getDefaultProfileId(tileId) {
    return getLockedProfileId(tileId) || "A";
  }

  function isTileAllDiscarded(tile) {
    return tile.profiles.every(function (pr) {
      return getProfileStatus(tile.tile_id, pr.profile_id) === "discarded";
    });
  }

  function computeArbSummary() {
    let locked = 0;
    let open = 0;
    let discarded = 0;
    const alertTiles = [];
    DATA.tiles.forEach(function (tile) {
      let allDisc = true;
      tile.profiles.forEach(function (pr) {
        const s = getProfileStatus(tile.tile_id, pr.profile_id);
        if (s === "locked") {
          locked += 1;
          allDisc = false;
        } else if (s === "discarded") {
          discarded += 1;
        } else {
          open += 1;
          allDisc = false;
        }
      });
      if (allDisc) alertTiles.push(tile.tile_id);
    });
    return {
      locked: locked,
      open: open,
      discarded: discarded,
      alertTiles: alertTiles
    };
  }

  function updateHeaderCounts() {
    const s = computeArbSummary();
    const arbPill = document.getElementById("meta-arb-pill");
    if (arbPill) {
      if (s.alertTiles.length > 0) {
        arbPill.className = "meta-pill meta-pill-danger";
        arbPill.textContent =
          "★ " +
          s.locked +
          "/30 verrouillés · ⚠ " +
          s.alertTiles.length +
          " alerte(s)";
      } else {
        arbPill.className = "meta-pill meta-pill-accent";
        arbPill.textContent = "★ " + s.locked + "/30 verrouillés";
      }
    }
  }

  // App UI State
  const uiState = {
    activeTab: "explorer",
    exp: {
      lot: "ALL",
      peuple: "ALL",
      peupleMode: "frontiers",
      famille: "ALL",
      nature: "ALL",
      search: "",
      expandAll: false,
      flipAll: false,
      activeProfileByTile: {},
      expandedTiles: {},
      versoTiles: {}
    },
    sim: {
      nPlayers: 4,
      assiseIndex: (function () {
        const found = DATA.assises_394.find(function (a) {
          return a.n_players === 4;
        });
        return found ? found.index : 1;
      })(),
      seats: null,
      difficulty: "NORMAL",
      profileByTile: {},
      printScope: "table",
      showPrintPreview: false
    },
    wb: {
      filter: "ALL"
    }
  };

  function initSimStateFromAssise(assise) {
    uiState.sim.nPlayers = assise.n_players;
    uiState.sim.assiseIndex = assise.index;
    uiState.sim.seats = assise.peuples.slice();
    assise.frontier_slots.forEach(function (tid) {
      if (!uiState.sim.profileByTile[tid]) {
        uiState.sim.profileByTile[tid] = getDefaultProfileId(tid);
      }
    });
  }
  initSimStateFromAssise(assiseByIndex[uiState.sim.assiseIndex]);

  // Mini-Tuile rendering
  function renderRepousseArrowsSvg(tile) {
    const gColor = DATA.peuples_meta[tile.gouverneur].color;
    const vColor = DATA.peuples_meta[tile.voisin].color;
    const m = tile.repousse_motif;
    if (m === "[1]") {
      return (
        '<svg viewBox="0 0 120 44" width="110" height="40" aria-hidden="true">' +
        '<path d="M52 22 L18 22 M26 14 L16 22 L26 30" stroke="#86efac" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' +
        '<circle cx="90" cy="22" r="14" fill="' +
        gColor +
        '" stroke="#ffffff" stroke-width="2"/>' +
        '<text x="90" y="26" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="700">' +
        escapeHtml(tile.gouverneur) +
        "</text></svg>"
      );
    }
    if (m === "[2]") {
      return (
        '<svg viewBox="0 0 120 52" width="110" height="46" aria-hidden="true">' +
        '<path d="M52 15 L18 15 M26 9 L16 15 L26 21" stroke="#86efac" stroke-width="3.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' +
        '<path d="M52 37 L18 37 M26 31 L16 37 L26 43" stroke="#86efac" stroke-width="3.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' +
        '<circle cx="90" cy="26" r="15" fill="' +
        gColor +
        '" stroke="#ffffff" stroke-width="2"/>' +
        '<text x="90" y="30" text-anchor="middle" fill="#ffffff" font-size="12" font-weight="700">' +
        escapeHtml(tile.gouverneur) +
        "</text></svg>"
      );
    }
    // [1+1]
    return (
      '<svg viewBox="0 0 132 48" width="122" height="44" aria-hidden="true">' +
      '<circle cx="20" cy="24" r="13" fill="' +
      gColor +
      '" stroke="#ffffff" stroke-width="2"/>' +
      '<text x="20" y="28" text-anchor="middle" fill="#ffffff" font-size="11" font-weight="700">' +
      escapeHtml(tile.gouverneur) +
      "</text>" +
      '<path d="M60 24 L37 24 M44 17 L36 24 L44 31" stroke="#86efac" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' +
      '<path d="M72 24 L95 24 M88 17 L96 24 L88 31" stroke="#86efac" stroke-width="3.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>' +
      '<circle cx="112" cy="24" r="13" fill="' +
      vColor +
      '" stroke="#ffffff" stroke-width="2"/>' +
      '<text x="112" y="28" text-anchor="middle" fill="#ffffff" font-size="11" font-weight="700">' +
      escapeHtml(tile.voisin) +
      "</text></svg>"
    );
  }

  function repousseLegendText(tile) {
    if (tile.repousse_motif === "[2]") {
      return "+2 Arbres → " + DATA.peuples_meta[tile.gouverneur].short;
    }
    if (tile.repousse_motif === "[1+1]") {
      return (
        "+1 Arbre → " +
        tile.gouverneur +
        " · +1 Arbre → " +
        tile.voisin
      );
    }
    return "+1 Arbre → " + DATA.peuples_meta[tile.gouverneur].short;
  }

  function renderMiniTileHtml(tile, prof, options) {
    const opts = options || {};
    const isVerso = !!opts.isVerso;
    const hideFlip = !!opts.hideFlip;
    const flipKey = tile.tile_id + ":" + prof.profile_id;

    let bodyHtml = "";
    if (!isVerso) {
      let placeHtml = "";
      if (tile.famille === "GARDIEN") {
        placeHtml =
          '<div class="mini-tile-triggers">' +
          tile.triggers
            .map(function (tr, idx) {
              return (
                '<div class="trig-strip trig-' +
                escapeHtml(tr) +
                '">' +
                (idx === 0 ? "1er : " : "2e : ") +
                escapeHtml(TRIG_LABELS[tr] || tr) +
                "</div>"
              );
            })
            .join("") +
          "</div>";
      } else if (tile.famille === "REVE") {
        placeHtml =
          '<div class="mini-tile-triggers"><div class="trig-strip trig-REVE">Piste Tactiques (6 → 1)</div></div>';
      } else {
        placeHtml =
          '<div class="mini-tile-triggers"><div class="trig-strip trig-NID">Forêt (parcelle sans Nid)</div></div>';
      }
      const sacBadge = prof.bag_compatible
        ? '<div class="mini-tile-sac-badge">SAC · Glissable au sac</div>'
        : "";
      bodyHtml =
        '<div class="mini-tile-slots">' +
        '<span class="def-circle" title="Emplacement Défenseur 1">○</span>' +
        '<span class="def-circle" title="Emplacement Défenseur 2">○</span>' +
        "</div>" +
        placeHtml +
        sacBadge +
        '<div class="mini-tile-summary">' +
        escapeHtml(prof.mini_summary) +
        "</div>";
    } else {
      const actRep = prof.active_in_repousse
        ? '<div class="repousse-active-ribbon">Actif même en Repousse</div>'
        : "";
      bodyHtml =
        '<div class="repousse-arrows-box">' +
        '<div class="repousse-motif-pill">REPOUSSE ' +
        escapeHtml(tile.repousse_motif) +
        "</div>" +
        renderRepousseArrowsSvg(tile) +
        '<div class="repousse-legend">' +
        escapeHtml(repousseLegendText(tile)) +
        "</div>" +
        actRep +
        "</div>";
    }

    const flipBtn = hideFlip
      ? ""
      : '<button type="button" class="flip-btn" data-flip-tile="' +
        escapeHtml(flipKey) +
        '">' +
        (isVerso ? "Voir Recto" : "Voir Verso Repousse (" + escapeHtml(tile.repousse_motif) + ")") +
        "</button>";

    return (
      '<div class="mini-tile-wrap">' +
      '<div class="mini-tile' +
      (isVerso ? " is-verso" : "") +
      '">' +
      '<div class="mini-tile-crest">' +
      '<span class="mini-tile-crest-pair">' +
      peupleBadge(tile.gouverneur, false) +
      "<span>▸</span>" +
      peupleBadge(tile.voisin, false) +
      "</span>" +
      '<span class="tile-id-tag">' +
      escapeHtml(tile.tile_id) +
      ":" +
      escapeHtml(prof.profile_id) +
      "</span>" +
      "</div>" +
      bodyHtml +
      "</div>" +
      flipBtn +
      "</div>"
    );
  }

  function fmtSigned(v, suf) {
    if (v === null || v === undefined || Number.isNaN(Number(v))) return "—";
    const num = Number(v);
    return (num > 0 ? "+" : "") + String(v) + (suf || "");
  }

  function signClass(v) {
    if (v === null || v === undefined || Number.isNaN(Number(v))) return "";
    const num = Number(v);
    if (num > 0) return " is-pos";
    if (num < 0) return " is-neg";
    return "";
  }

  const CHOICE_CLS_META = {
    VRAI_DILEMME: { label: "Vrai dilemme", css: "choice-VRAI_DILEMME" },
    CHOIX_NUANCE: { label: "Choix à nuance", css: "choice-CHOIX_NUANCE" },
    RAIL_OU_TIRAGE_BOT: { label: "Rail / tirage", css: "choice-RAIL_OU_TIRAGE_BOT" },
    EVIDENCE_TRIVIALE: { label: "Évidence", css: "choice-EVIDENCE_TRIVIALE" },
    FAUX_CHOIX: { label: "Faux choix", css: "choice-FAUX_CHOIX" },
    AUTOMATIQUE_SILENCIEUX: { label: "Sans clic", css: "choice-AUTOMATIQUE_SILENCIEUX" },
  };

  function renderMetricsCartouche(prof) {
    if (!prof.metrics) {
      return (
        '<div class="metrics-cartouche">' +
        "<strong>Évaluation :</strong> <em>En attente du tir complet (Passe 3ter)</em> · " +
        "Protocole : <code>" +
        escapeHtml(DATA.scanner_protocol.solo_background) +
        "</code> (" +
        DATA.scanner_protocol.frontier_pairs_count +
        " paires 2×2 · " +
        (DATA.scanner_protocol.ecosystem_catalogs || 300) +
        " catalogues)" +
        "</div>"
      );
    }
    const m = prof.metrics;
    const fmt = function (v, suf) {
      return v === null || v === undefined ? "—" : String(v) + (suf || "");
    };
    const ciTxt = Array.isArray(m.ci95)
      ? "[" + fmtSigned(m.ci95[0], "") + " ; " + fmtSigned(m.ci95[1], "") + "]"
      : fmt(m.ci95, "");
    const t7Sub =
      m.delta_t7_pct !== undefined && m.delta_t7_pct !== null
        ? " · T7 " + fmtSigned(m.delta_t7_pct, " %")
        : "";
    const builtStr =
      fmt(m.built_rate, " %") +
      (m.mean_build_turn !== undefined && m.mean_build_turn !== null
        ? " (T" + String(m.mean_build_turn) + ")"
        : "");
    const matActs =
      m.material_acts_per_game !== undefined && m.material_acts_per_game !== null
        ? m.material_acts_per_game
        : m.acts_per_game;

    const clsCode = String(m.choice_cls || (prof.is_continuous ? "AUTOMATIQUE_SILENCIEUX" : ""));
    const clsMeta = CHOICE_CLS_META[clsCode];
    const choiceBadge = clsMeta
      ? '<span class="choice-badge ' + escapeHtml(clsMeta.css) + '">' + escapeHtml(clsMeta.label) + "</span>"
      : "—";
    let choiceDetail = "";
    if (clsCode === "AUTOMATIQUE_SILENCIEUX") {
      choiceDetail = "Pose muette " + fmt(m.silent_agency_pct, " %");
    } else if (m.vlp_pt !== undefined && m.vlp_pt !== null) {
      choiceDetail = "VLP " + String(m.vlp_pt) + " pt";
      if (m.dom_pct !== undefined && m.dom_pct !== null) {
        choiceDetail += " · dom " + String(m.dom_pct) + "%";
      }
    } else if (m.silent_agency_pct !== undefined && m.silent_agency_pct !== null) {
      choiceDetail = "AS " + String(m.silent_agency_pct) + " %";
    }

    const synPartner =
      m.best_any_partner || m.best_partner_profile || null;
    const synVal =
      m.best_any_synergy_pct !== undefined && m.best_any_synergy_pct !== null
        ? m.best_any_synergy_pct
        : m.synergy_2x2_pct;
    const synTxt = synPartner
      ? String(synPartner) + " (" + fmtSigned(synVal, " %") + ")"
      : "—";

    const tveItem =
      prof.nature === "TWIST"
        ? '<div class="metric-item"><span>Twist vécu</span><strong>' +
          escapeHtml(fmt(m.tve_profile_pct, " %")) +
          "</strong></div>"
        : "";

    return (
      '<div class="metrics-cartouche">' +
      '<div class="metrics-section-head">1. Performance &amp; Rythme</div>' +
      '<div class="metrics-grid">' +
      '<div class="metric-item"><span>Δ Étalon (ED)</span><strong class="' +
      signClass(m.delta_vs_etalon_pct) +
      '">' +
      escapeHtml(fmtSigned(m.delta_vs_etalon_pct, " %")) +
      '</strong><span class="metric-sub">' +
      escapeHtml(ciTxt + t7Sub) +
      "</span></div>" +
      '<div class="metric-item"><span>Δ Écosystème</span><strong class="' +
      signClass(m.delta_eco_pct) +
      '">' +
      escapeHtml(fmtSigned(m.delta_eco_pct, " %")) +
      "</strong></div>" +
      '<div class="metric-item"><span>Bâtie (T moy)</span><strong>' +
      escapeHtml(builtStr) +
      "</strong></div>" +
      '<div class="metric-item"><span>Effets réels/p</span><strong>' +
      escapeHtml(fmt(matActs, "")) +
      "</strong></div>" +
      '<div class="metric-item"><span>Δ BGA/t</span><strong class="' +
      signClass(m.delta_bga_pt) +
      '">' +
      escapeHtml(fmtSigned(m.delta_bga_pt, "")) +
      "</strong></div>" +
      "</div>" +
      '<div class="metrics-section-head metrics-section-head-sep">2. Expérience Joueur (Échelle 5)</div>' +
      '<div class="metrics-grid">' +
      '<div class="metric-item"><span>Nature de choix</span><div class="metric-choice-line">' +
      choiceBadge +
      '</div><span class="metric-sub">' +
      escapeHtml(choiceDetail || "—") +
      "</span></div>" +
      tveItem +
      '<div class="metric-item"><span>Meilleure synergie (toutes frontières)</span><strong class="' +
      signClass(synVal) +
      '">' +
      escapeHtml(synTxt) +
      "</strong></div>" +
      "</div></div>"
    );
  }

  function renderFrontierDuelsMatrix(fr) {
    const dm = fr && fr.duels_matrix;
    if (!dm || !dm.cells || !Array.isArray(dm.p0_ids) || !Array.isArray(dm.p1_ids)) {
      return "";
    }
    let out =
      '<div class="frontier-duel-matrix">' +
      '<div class="duel-matrix-head">Matrice de synergie 2×2 (' +
      escapeHtml(dm.t0) +
      " × " +
      escapeHtml(dm.t1) +
      " — Δ duo vs Étalon &amp; interaction pure)</div>" +
      '<table class="duel-matrix-table"><thead><tr><th>' +
      escapeHtml(dm.t0) +
      " \\ " +
      escapeHtml(dm.t1) +
      "</th>";
    dm.p1_ids.forEach(function (p1) {
      out += "<th>" + escapeHtml(dm.t1 + ":" + p1) + "</th>";
    });
    out += "</tr></thead><tbody>";
    dm.p0_ids.forEach(function (p0) {
      out += "<tr><th>" + escapeHtml(dm.t0 + ":" + p0) + "</th>";
      dm.p1_ids.forEach(function (p1) {
        const c = dm.cells[p0 + "|" + p1];
        if (!c) {
          out += "<td>—</td>";
          return;
        }
        const dCls = Number(c.delta_both_pct) >= 0 ? "duel-pos" : "duel-neg";
        out +=
          '<td><div class="duel-cell">' +
          '<span class="duel-delta ' +
          dCls +
          '">' +
          escapeHtml(fmtSigned(c.delta_both_pct, " %")) +
          "</span>" +
          '<span class="duel-syn">syn ' +
          escapeHtml(fmtSigned(c.synergy_2x2_pct, " %")) +
          "</span>" +
          "</div></td>";
      });
      out += "</tr>";
    });
    out += "</tbody></table></div>";
    return out;
  }

  function renderArbButtonsHtml(tileId, profileId) {
    const st = getProfileStatus(tileId, profileId);
    return (
      '<div class="arb-btn-group">' +
      '<button type="button" class="arb-btn' +
      (st === "locked" ? " is-locked" : "") +
      '" data-arb-tile="' +
      escapeHtml(tileId) +
      '" data-arb-prof="' +
      escapeHtml(profileId) +
      '" data-arb-val="locked">★ Coup de cœur</button>' +
      '<button type="button" class="arb-btn' +
      (st === "open" ? " is-open" : "") +
      '" data-arb-tile="' +
      escapeHtml(tileId) +
      '" data-arb-prof="' +
      escapeHtml(profileId) +
      '" data-arb-val="open">✓ Ouvert</button>' +
      '<button type="button" class="arb-btn' +
      (st === "discarded" ? " is-discarded" : "") +
      '" data-arb-tile="' +
      escapeHtml(tileId) +
      '" data-arb-prof="' +
      escapeHtml(profileId) +
      '" data-arb-val="discarded">✕ Écarté</button>' +
      "</div>"
    );
  }

  function renderGrandeCarteHtml(tile, prof, options) {
    const opts = options || {};
    const hideArb = !!opts.hideArb;
    const hideMetrics = !!opts.hideMetrics;
    const natureLabel =
      prof.nature === "BRIQUE" ? "Brique de moteur" : "Twist singulier";
    const winLabel = WINDOW_LABELS[prof.window_tag] || prof.window_tag;

    let badges =
      '<span class="badge badge-fam-' +
      escapeHtml(tile.famille) +
      '">' +
      escapeHtml(FAM_LABELS[tile.famille] || tile.famille) +
      "</span>" +
      '<span class="badge badge-' +
      escapeHtml(prof.nature) +
      '">' +
      escapeHtml(natureLabel) +
      "</span>" +
      '<span class="badge badge-window">' +
      escapeHtml(winLabel) +
      "</span>";
    if (prof.is_continuous) {
      badges += '<span class="badge badge-cont">Loi continue (Tant que…)</span>';
    }
    if (prof.bag_compatible) {
      badges += '<span class="badge badge-sac">Compatible Sac</span>';
    }
    if (prof.active_in_repousse) {
      badges += '<span class="badge badge-repousse">Actif en Repousse</span>';
    }

    const arbRow = hideArb
      ? ""
      : '<div class="grande-carte-arb-row">' +
        renderArbButtonsHtml(tile.tile_id, prof.profile_id) +
        '<code class="effect-key-code">' +
        escapeHtml(prof.effect_key) +
        "</code>" +
        "</div>";

    const metricsBox = hideMetrics ? "" : renderMetricsCartouche(prof);

    return (
      '<div class="grande-carte">' +
      '<div class="grande-carte-top">' +
      "<div>" +
      '<div class="grande-carte-name">' +
      escapeHtml(tile.name) +
      "</div>" +
      '<div class="grande-carte-subtitle">' +
      escapeHtml(prof.profile_id) +
      " · " +
      escapeHtml(prof.title) +
      "</div>" +
      "</div>" +
      '<span class="tile-id-tag">' +
      escapeHtml(tile.tile_id) +
      ":" +
      escapeHtml(prof.profile_id) +
      "</span>" +
      "</div>" +
      '<div class="grande-carte-badges">' +
      badges +
      "</div>" +
      '<p class="grande-carte-rule">' +
      formatRuleText(prof.rule_text) +
      "</p>" +
      arbRow +
      metricsBox +
      "</div>"
    );
  }

  // ==================== TAB 1 : EXPLORATEUR ====================
  function tileMatchesFilters(tile, prof) {
    const f = uiState.exp;
    if (f.famille !== "ALL" && tile.famille !== f.famille) return false;
    if (f.nature !== "ALL" && prof.nature !== f.nature) return false;
    if (f.search.trim()) {
      const q = normSearch(f.search.trim());
      const blob = normSearch(
        [
          tile.tile_id,
          tile.name,
          tile.gouverneur,
          tile.voisin,
          DATA.peuples_meta[tile.gouverneur].name,
          DATA.peuples_meta[tile.voisin].name,
          tile.triggers.join(" "),
          prof.profile_id,
          prof.title,
          prof.effect_key,
          prof.mini_summary,
          prof.rule_text
        ].join(" ")
      );
      if (blob.indexOf(q) === -1) return false;
    }
    return true;
  }

  function getMatchingProfiles(tile) {
    return tile.profiles.filter(function (pr) {
      return tileMatchesFilters(tile, pr);
    });
  }

  function renderExplorerControls() {
    const lotChips = document.getElementById("exp-lot-chips");
    const lotItems = [{ val: "ALL", label: "Tous les Lots (15)" }].concat(
      DATA.lots.map(function (l) {
        return { val: String(l.lot), label: "Lot " + l.lot + " · " + l.title };
      })
    );
    lotChips.innerHTML = lotItems
      .map(function (it) {
        return (
          '<button type="button" class="chip-btn' +
          (String(uiState.exp.lot) === it.val ? " is-active" : "") +
          '" data-exp-lot="' +
          escapeHtml(it.val) +
          '">' +
          escapeHtml(it.label) +
          "</button>"
        );
      })
      .join("");

    const pChips = document.getElementById("exp-peuple-chips");
    let pHtml =
      '<button type="button" class="chip-btn' +
      (uiState.exp.peuple === "ALL" ? " is-active" : "") +
      '" data-exp-peuple="ALL">Tous (6)</button>';
    DATA.order_families.forEach(function (code) {
      const meta = DATA.peuples_meta[code];
      pHtml +=
        '<button type="button" class="chip-btn' +
        (uiState.exp.peuple === code ? " is-active" : "") +
        '" data-exp-peuple="' +
        escapeHtml(code) +
        '" data-peuple="' +
        escapeHtml(code) +
        '">' +
        '<span class="p-icon">' +
        PEUPLE_SVG[code] +
        "</span>" +
        escapeHtml(meta.short) +
        "</button>";
    });
    pChips.innerHTML = pHtml;

    const modeGroup = document.getElementById("exp-peuple-mode-group");
    modeGroup.hidden = uiState.exp.peuple === "ALL";
    const modeBtns = document.querySelectorAll("#exp-peuple-mode .seg-btn");
    modeBtns.forEach(function (btn) {
      btn.classList.toggle(
        "is-active",
        btn.getAttribute("data-mode") === uiState.exp.peupleMode
      );
    });

    const expBtn = document.getElementById("exp-expand-all-btn");
    expBtn.classList.toggle("is-on", uiState.exp.expandAll);
    expBtn.textContent = uiState.exp.expandAll
      ? "Replier en onglets A/B/C"
      : "Déplier A/B/C côte à côte";

    const flipBtn = document.getElementById("exp-flip-all-btn");
    flipBtn.classList.toggle("is-on", uiState.exp.flipAll);
    flipBtn.textContent = uiState.exp.flipAll
      ? "Tout voir en Recto"
      : "Tout voir en Verso Repousse";
  }

  function renderTileShell(tile, matchingProfiles) {
    const tid = tile.tile_id;
    const expanded = uiState.exp.expandAll || !!uiState.exp.expandedTiles[tid];
    let activePid = uiState.exp.activeProfileByTile[tid] || getDefaultProfileId(tid);
    const matchesActive = matchingProfiles.some(function (pr) {
      return pr.profile_id === activePid;
    });
    if (!matchesActive && matchingProfiles.length > 0) {
      activePid = matchingProfiles[0].profile_id;
    }

    const tabsHtml = tile.profiles
      .map(function (pr) {
        const isMatch = matchingProfiles.some(function (m) {
          return m.profile_id === pr.profile_id;
        });
        if (!isMatch) return "";
        const st = getProfileStatus(tid, pr.profile_id);
        const mark = st === "locked" ? "★ " : st === "discarded" ? "✕ " : "";
        return (
          '<button type="button" class="profile-tab-btn' +
          (!expanded && pr.profile_id === activePid ? " is-active" : "") +
          (st === "discarded" ? " is-discarded" : "") +
          '" data-tile-tab="' +
          escapeHtml(tid) +
          '" data-prof-id="' +
          escapeHtml(pr.profile_id) +
          '">' +
          escapeHtml(mark + "Profil " + pr.profile_id) +
          " (" +
          (pr.nature === "BRIQUE" ? "B" : "T") +
          ")</button>"
        );
      })
      .join("");

    let bodyHtml = "";
    if (expanded) {
      bodyHtml =
        '<div class="profiles-side-by-side">' +
        matchingProfiles
          .map(function (pr) {
            const fKey = tid + ":" + pr.profile_id;
            const isVerso =
              uiState.exp.flipAll || !!uiState.exp.versoTiles[fKey];
            return (
              '<div class="dual-support-view is-stacked">' +
              renderMiniTileHtml(tile, pr, { isVerso: isVerso }) +
              renderGrandeCarteHtml(tile, pr) +
              "</div>"
            );
          })
          .join("") +
        "</div>";
    } else {
      const activeProf =
        matchingProfiles.find(function (pr) {
          return pr.profile_id === activePid;
        }) || matchingProfiles[0];
      const fKey = tid + ":" + activeProf.profile_id;
      const isVerso = uiState.exp.flipAll || !!uiState.exp.versoTiles[fKey];
      bodyHtml =
        '<div class="dual-support-view">' +
        renderMiniTileHtml(tile, activeProf, { isVerso: isVerso }) +
        renderGrandeCarteHtml(tile, activeProf) +
        "</div>";
    }

    return (
      '<div class="tile-card-shell">' +
      '<div class="tile-shell-header">' +
      '<div class="tile-crest">' +
      '<span class="tile-id-tag">' +
      escapeHtml(tid) +
      "</span>" +
      peupleBadge(tile.gouverneur, false) +
      "<span>▸</span>" +
      peupleBadge(tile.voisin, false) +
      "<span>" +
      escapeHtml(tile.name) +
      "</span>" +
      "</div>" +
      '<span class="meta-pill">Repousse ' +
      escapeHtml(tile.repousse_motif) +
      "</span>" +
      "</div>" +
      '<div class="tile-controls-bar">' +
      '<div class="profile-tabs">' +
      tabsHtml +
      "</div>" +
      '<button type="button" class="mini-toggle-btn' +
      (expanded ? " is-on" : "") +
      '" data-toggle-expand="' +
      escapeHtml(tid) +
      '">' +
      (expanded ? "Mode onglets" : "Déplier A/B/C") +
      "</button>" +
      "</div>" +
      bodyHtml +
      "</div>"
    );
  }

  function renderExplorer() {
    renderExplorerControls();
    const container = document.getElementById("exp-content");
    const summaryBar = document.getElementById("exp-summary-bar");
    const f = uiState.exp;

    const isPortrait = f.peuple !== "ALL" && f.peupleMode === "portrait";
    let shownTiles = 0;
    let shownProfiles = 0;

    if (isPortrait) {
      const pMeta = DATA.peuples_meta[f.peuple];
      const govTiles = DATA.tiles.filter(function (t) {
        if (t.gouverneur !== f.peuple) return false;
        if (f.lot !== "ALL" && String(t.lot) !== String(f.lot)) return false;
        return getMatchingProfiles(t).length > 0;
      });
      govTiles.forEach(function (t) {
        shownTiles += 1;
        shownProfiles += getMatchingProfiles(t).length;
      });

      const headerHtml =
        '<div class="portrait-header-card" style="border-left-color:' +
        escapeHtml(pMeta.color) +
        '">' +
        "<div>" +
        "<h3>" +
        peupleBadge(f.peuple, true) +
        " · Portrait des 5 tuiles gouvernées</h3>" +
        '<div class="panel-sub">' +
        escapeHtml(pMeta.family) +
        " · Atout : " +
        escapeHtml(pMeta.asset) +
        " · Répartition Repousse : 2×[1], 2×[1+1], 1×[2]</div>" +
        "</div>" +
        '<span class="meta-pill">' +
        shownTiles +
        " tuile(s) affichée(s) · " +
        shownProfiles +
        " profil(s)</span>" +
        "</div>";

      const cardsHtml =
        govTiles.length === 0
          ? '<div class="toolbar-card">Aucune tuile gouvernée ne correspond aux filtres actifs.</div>'
          : '<div class="portrait-tiles-grid">' +
            govTiles
              .map(function (t) {
                return renderTileShell(t, getMatchingProfiles(t));
              })
              .join("") +
            "</div>";

      container.innerHTML = headerHtml + cardsHtml;
      summaryBar.innerHTML =
        "<span>Mode Portrait : <strong>" +
        escapeHtml(pMeta.name) +
        "</strong> · " +
        shownTiles +
        " tuile(s), " +
        shownProfiles +
        " profil(s)</span>";
      return;
    }

    // Frontiers mode grouped by Lot
    let html = "";
    DATA.lots.forEach(function (lotObj) {
      if (f.lot !== "ALL" && String(lotObj.lot) !== String(f.lot)) return;

      let lotHtml = "";
      lotObj.frontier_ids.forEach(function (fid) {
        const fr = frontierById[fid];
        if (f.peuple !== "ALL" && fr.peuples.indexOf(f.peuple) === -1) return;

        const t0 = tileById[fr.tile_ids[0]];
        const t1 = tileById[fr.tile_ids[1]];
        const m0 = getMatchingProfiles(t0);
        const m1 = getMatchingProfiles(t1);
        if (m0.length === 0 && m1.length === 0) return;

        if (m0.length > 0) {
          shownTiles += 1;
          shownProfiles += m0.length;
        }
        if (m1.length > 0) {
          shownTiles += 1;
          shownProfiles += m1.length;
        }

        const totalPairs = t0.profiles.length * t1.profiles.length;
        const singleCol = m0.length === 0 || m1.length === 0;
        lotHtml +=
          '<div class="frontier-block">' +
          '<div class="frontier-head">' +
          '<div class="frontier-title">' +
          '<span class="frontier-id-pill">Frontière ' +
          fid +
          "</span>" +
          peupleBadge(fr.peuples[0], true) +
          "<span>↔</span>" +
          peupleBadge(fr.peuples[1], true) +
          "</div>" +
          '<span class="panel-sub">' +
          escapeHtml(t0.tile_id) +
          " (" +
          t0.profiles.length +
          ") × " +
          escapeHtml(t1.tile_id) +
          " (" +
          t1.profiles.length +
          ") = " +
          totalPairs +
          " paires 2×2</span>" +
          "</div>" +
          renderFrontierDuelsMatrix(fr) +
          '<div class="frontier-grid' +
          (singleCol ? " single-col" : "") +
          '">' +
          (m0.length > 0 ? renderTileShell(t0, m0) : "") +
          (m1.length > 0 ? renderTileShell(t1, m1) : "") +
          "</div>" +
          "</div>";
      });

      if (lotHtml) {
        html +=
          '<div class="lot-header-banner">' +
          "<h2>Lot " +
          lotObj.lot +
          " — " +
          escapeHtml(lotObj.title) +
          "</h2>" +
          "<span>" +
          escapeHtml(lotObj.subtitle) +
          "</span>" +
          "</div>" +
          lotHtml;
      }
    });

    if (!html) {
      html =
        '<div class="toolbar-card">Aucune frontière ou profil ne correspond à vos filtres actuels.</div>';
    }
    container.innerHTML = html;
    const totalProfiles = DATA.tiles.reduce(function (acc, t) {
      return acc + t.profiles.length;
    }, 0);
    summaryBar.innerHTML =
      "<span>Affichage : <strong>" +
      shownTiles +
      " / " +
      DATA.tiles.length +
      "</strong> tuiles · <strong>" +
      shownProfiles +
      " / " +
      totalProfiles +
      "</strong> profils</span>";
  }

  // ==================== TAB 2 : SIMULATEUR DE TABLE & IMPRESSION A4 ====================
  function canonCyclicKey(peuples) {
    const rankOrder = ["H", "E", "M", "R", "O", "I"];
    const n = peuples.length;
    let best = null;
    let bestRank = null;
    for (let shift = 0; shift < n; shift += 1) {
      const rot = peuples.slice(shift).concat(peuples.slice(0, shift));
      const rk = rot.map(function (p) {
        return rankOrder.indexOf(p);
      });
      let isBetter = !bestRank;
      if (!isBetter) {
        for (let i = 0; i < n; i += 1) {
          if (rk[i] < bestRank[i]) {
            isBetter = true;
            break;
          }
          if (rk[i] > bestRank[i]) {
            break;
          }
        }
      }
      if (isBetter) {
        bestRank = rk;
        best = rot;
      }
    }
    return "N" + n + "-" + best.join("");
  }

  function frontierSlotsOfSeats(seats) {
    const n = seats.length;
    const out = [];
    for (let i = 0; i < n; i += 1) {
      const key = seats[i] + "_" + seats[(i + 1) % n];
      const pair = DATA.matrice_paires[key];
      out.push(pair[0], pair[1]);
    }
    return out;
  }

  function getActiveSimTable() {
    const seats = uiState.sim.seats;
    const cKey = canonCyclicKey(seats);
    const matchedAssise = assiseByKey[cKey] || assiseByIndex[uiState.sim.assiseIndex];
    const diff =
      DATA.difficulties.find(function (d) {
        return d.id === uiState.sim.difficulty;
      }) || DATA.difficulties[1];
    return {
      seats: seats,
      assise: matchedAssise,
      slots: frontierSlotsOfSeats(seats),
      difficulty: diff
    };
  }

  function solveGardienBandeauMatching(gardienTiles) {
    // Backtracking on <= 6 Gardiens across 3 banners of capacity 2 each
    const caps = { PARADE: 2, FURTIVITE: 2, ENTRAIDE: 2 };
    const assign = [];

    function dfs(idx) {
      if (idx === gardienTiles.length) return true;
      const g = gardienTiles[idx];
      for (let i = 0; i < g.triggers.length; i += 1) {
        const tr = g.triggers[i];
        if (caps[tr] > 0) {
          caps[tr] -= 1;
          assign.push({ tile_id: g.tile_id, name: g.name, banner: tr });
          if (dfs(idx + 1)) return true;
          assign.pop();
          caps[tr] += 1;
        }
      }
      return false;
    }

    const ok = dfs(0);
    return { ok: ok, assignment: assign };
  }

  function renderWheelSvg(simTable) {
    const seats = simTable.seats;
    const n = seats.length;
    const diff = simTable.difficulty;
    const cx = 310;
    const cy = 260;
    const rInner = 64;
    const rOuter = 212;
    const stepR = (rOuter - rInner) / 5;

    let svg =
      '<svg viewBox="0 0 620 520" role="img" aria-label="Roue de la Forêt">';
    svg +=
      '<circle cx="' +
      cx +
      '" cy="' +
      cy +
      '" r="46" fill="#edf6f0" stroke="#1f5c3e" stroke-width="2"/>' +
      '<text x="' +
      cx +
      '" y="' +
      (cy - 4) +
      '" text-anchor="middle" font-size="11" font-weight="700" fill="#1f5c3e">CŒUR</text>' +
      '<text x="' +
      cx +
      '" y="' +
      (cy + 12) +
      '" text-anchor="middle" font-size="10" fill="#556159">Face ' +
      diff.face +
      "</text>";

    // Rays
    for (let i = 0; i < n; i += 1) {
      const pCode = seats[i];
      const pMeta = DATA.peuples_meta[pCode];
      const angleDeg = -90 + (360 * i) / n;
      const rad = (angleDeg * Math.PI) / 180;
      const cosA = Math.cos(rad);
      const sinA = Math.sin(rad);

      // Ray spine
      const x1 = cx + rInner * cosA;
      const y1 = cy + rInner * sinA;
      const x2 = cx + rOuter * cosA;
      const y2 = cy + rOuter * sinA;
      svg +=
        '<line x1="' +
        x1.toFixed(1) +
        '" y1="' +
        y1.toFixed(1) +
        '" x2="' +
        x2.toFixed(1) +
        '" y2="' +
        y2.toFixed(1) +
        '" stroke="' +
        pMeta.color +
        '" stroke-width="4" stroke-opacity="0.35"/>';

      // 5 parcels (p=1 near bordure rOuter, p=5 near cœur rInner)
      for (let p = 1; p <= 5; p += 1) {
        const dist = rOuter - (p - 0.5) * stepR;
        const px = cx + dist * cosA;
        const py = cy + dist * sinA;
        const trees = diff.dotation[p - 1];
        const hasBull = p === diff.start_bull_pos;
        const hasAbat = p === diff.start_abat_pos;

        svg +=
          '<circle cx="' +
          px.toFixed(1) +
          '" cy="' +
          py.toFixed(1) +
          '" r="11.5" fill="#ffffff" stroke="' +
          pMeta.color +
          '" stroke-width="2"/>' +
          '<text x="' +
          px.toFixed(1) +
          '" y="' +
          (py + 3.8).toFixed(1) +
          '" text-anchor="middle" font-size="10.5" font-weight="700" fill="#1d2420">' +
          trees +
          "</text>";

        if (hasBull || hasAbat) {
          const badgeTxt = hasBull ? "B" : "A";
          const bx = px + 11 * -sinA;
          const by = py + 11 * cosA;
          svg +=
            '<circle cx="' +
            bx.toFixed(1) +
            '" cy="' +
            by.toFixed(1) +
            '" r="6.5" fill="#1d2420"/>' +
            '<text x="' +
            bx.toFixed(1) +
            '" y="' +
            (by + 2.5).toFixed(1) +
            '" text-anchor="middle" font-size="8" font-weight="700" fill="#ffffff">' +
            badgeTxt +
            "</text>";
        }
      }

      // Peuple seat label outside bordure
      const lx = cx + (rOuter + 28) * cosA;
      const ly = cy + (rOuter + 28) * sinA;
      svg +=
        '<rect x="' +
        (lx - 34).toFixed(1) +
        '" y="' +
        (ly - 13).toFixed(1) +
        '" width="68" height="26" rx="13" fill="' +
        pMeta.color_soft +
        '" stroke="' +
        pMeta.color +
        '" stroke-width="1.8"/>' +
        '<text x="' +
        lx.toFixed(1) +
        '" y="' +
        (ly + 4).toFixed(1) +
        '" text-anchor="middle" font-size="10.5" font-weight="700" fill="' +
        pMeta.color +
        '">' +
        escapeHtml(pCode + " · " + pMeta.short.slice(0, 6)) +
        "</text>";

      // Frontier tiles between ray i and (i+1)%n
      const fDeg = -90 + (360 * (i + 0.5)) / n;
      const fRad = (fDeg * Math.PI) / 180;
      const fDist = 156;
      const fx = cx + fDist * Math.cos(fRad);
      const fy = cy + fDist * Math.sin(fRad);

      const t0 = tileById[simTable.slots[i * 2]];
      const t1 = tileById[simTable.slots[i * 2 + 1]];
      const p0 = uiState.sim.profileByTile[t0.tile_id] || getDefaultProfileId(t0.tile_id);
      const p1 = uiState.sim.profileByTile[t1.tile_id] || getDefaultProfileId(t1.tile_id);

      [
        { t: t0, pid: p0, dy: -11 },
        { t: t1, pid: p1, dy: 11 }
      ].forEach(function (item) {
        const pr =
          item.t.profiles.find(function (x) {
            return x.profile_id === item.pid;
          }) || item.t.profiles[0];
        const fillC = pr.nature === "TWIST" ? "#ede9fe" : "#ccfbf1";
        const strokeC = pr.nature === "TWIST" ? "#6d28d9" : "#0f766e";
        svg +=
          '<rect x="' +
          (fx - 34).toFixed(1) +
          '" y="' +
          (fy + item.dy - 9).toFixed(1) +
          '" width="68" height="18" rx="4" fill="' +
          fillC +
          '" stroke="' +
          strokeC +
          '" stroke-width="1.2"/>' +
          '<text x="' +
          fx.toFixed(1) +
          '" y="' +
          (fy + item.dy + 3.5).toFixed(1) +
          '" text-anchor="middle" font-size="9.2" font-weight="700" fill="#1d2420">' +
          escapeHtml(item.t.tile_id + ":" + item.pid + " " + item.t.repousse_motif) +
          "</text>";
      });
    }

    svg += "</svg>";
    return svg;
  }

  function renderSimulator() {
    const simTable = getActiveSimTable();
    const n = simTable.seats.length;

    // Segmented nPlayers buttons
    document.querySelectorAll("#sim-n-players .seg-btn").forEach(function (btn) {
      btn.classList.toggle("is-active", Number(btn.getAttribute("data-n")) === n);
    });

    // Assises select for nPlayers
    const assiseSel = document.getElementById("sim-assise-select");
    const assisesN = DATA.assises_394.filter(function (a) {
      return a.n_players === n;
    });
    assiseSel.innerHTML = assisesN
      .map(function (a) {
        const dirLbl = a.is_horaire ? "Horaire" : "Antihoraire";
        return (
          '<option value="' +
          a.index +
          '"' +
          (a.index === simTable.assise.index ? " selected" : "") +
          ">#" +
          a.index +
          " · Paire " +
          a.pair_id +
          " (" +
          a.orientation +
          ", " +
          dirLbl +
          ") · " +
          a.peuples.join(" - ") +
          "</option>"
        );
      })
      .join("");

    // Difficulty select
    const diffSel = document.getElementById("sim-diff-select");
    diffSel.innerHTML = DATA.difficulties
      .map(function (d) {
        return (
          '<option value="' +
          escapeHtml(d.id) +
          '"' +
          (d.id === uiState.sim.difficulty ? " selected" : "") +
          ">" +
          escapeHtml(d.label) +
          "</option>"
        );
      })
      .join("");

    // Free circle builder (N seat dropdowns)
    const builderEl = document.getElementById("sim-circle-builder");
    builderEl.innerHTML = simTable.seats
      .map(function (pCode, seatIdx) {
        const opts = DATA.order_families
          .map(function (code) {
            return (
              '<option value="' +
              code +
              '"' +
              (code === pCode ? " selected" : "") +
              ">" +
              escapeHtml(code + " · " + DATA.peuples_meta[code].name) +
              "</option>"
            );
          })
          .join("");
        return (
          '<div class="seat-picker">' +
          '<label class="filter-label" for="sim-seat-' +
          seatIdx +
          '">Rayon ' +
          (seatIdx + 1) +
          "</label>" +
          '<select id="sim-seat-' +
          seatIdx +
          '" class="ui-select" data-sim-seat="' +
          seatIdx +
          '">' +
          opts +
          "</select></div>"
        );
      })
      .join("");

    // Table metadata & wheel
    document.getElementById("sim-table-badge").textContent =
      simTable.seats.join(" → ") +
      " · Paire " +
      simTable.assise.pair_id +
      " (" +
      (simTable.assise.is_horaire ? "Horaire" : "Antihoraire") +
      ")";
    document.getElementById("sim-slot-count").textContent = String(2 * n);
    document.getElementById("sim-wheel-svg-wrap").innerHTML =
      renderWheelSvg(simTable);

    // Active slots list with A/B/C profile dropdowns
    const activeEntries = [];
    const slotsEl = document.getElementById("sim-active-slots-grid");
    slotsEl.innerHTML = simTable.slots
      .map(function (tid, slotIdx) {
        const tile = tileById[tid];
        const pid = uiState.sim.profileByTile[tid] || getDefaultProfileId(tid);
        const prof =
          tile.profiles.find(function (pr) {
            return pr.profile_id === pid;
          }) || tile.profiles[0];
        activeEntries.push({ slotIdx: slotIdx, tile: tile, prof: prof });

        const opts = tile.profiles
          .map(function (pr) {
            const favMark =
              getProfileStatus(tid, pr.profile_id) === "locked" ? "★ " : "";
            return (
              '<option value="' +
              escapeHtml(pr.profile_id) +
              '"' +
              (pr.profile_id === prof.profile_id ? " selected" : "") +
              ">" +
              escapeHtml(
                favMark +
                  "Profil " +
                  pr.profile_id +
                  " — " +
                  pr.title +
                  " (" +
                  (pr.nature === "BRIQUE" ? "Brique" : "Twist") +
                  ")"
              ) +
              "</option>"
            );
          })
          .join("");

        return (
          '<div class="sim-slot-card">' +
          '<div class="sim-slot-top">' +
          "<span>" +
          peupleBadge(tile.gouverneur, false) +
          " ▸ " +
          peupleBadge(tile.voisin, false) +
          " " +
          escapeHtml(tile.tile_id + " · " + tile.name) +
          "</span>" +
          '<span class="meta-pill">' +
          escapeHtml(tile.repousse_motif) +
          "</span>" +
          "</div>" +
          '<select class="ui-select sim-slot-select" data-sim-tile-profile="' +
          escapeHtml(tid) +
          '">' +
          opts +
          "</select>" +
          '<div class="sim-slot-meta">' +
          '<span class="badge badge-' +
          escapeHtml(prof.nature) +
          '">' +
          (prof.nature === "BRIQUE" ? "Brique" : "Twist") +
          "</span>" +
          (prof.is_continuous
            ? '<span class="badge badge-cont">Continu</span>'
            : "") +
          (prof.bag_compatible
            ? '<span class="badge badge-sac">Sac</span>'
            : "") +
          (prof.active_in_repousse
            ? '<span class="badge badge-repousse">Actif Repousse</span>'
            : "") +
          "<span>" +
          escapeHtml(prof.mini_summary) +
          "</span>" +
          "</div>" +
          "</div>"
        );
      })
      .join("");

    // Diagnostics
    renderSimDiagnostics(simTable, activeEntries);
    renderPrintSheet(simTable, activeEntries);
  }

  function renderSimDiagnostics(simTable, activeEntries) {
    const seats = simTable.seats;
    const n = seats.length;
    const a = simTable.assise;
    document.getElementById("sim-diag-assise-meta").textContent =
      n + " joueurs · " + a.nb_animaux + " Animaux · " + a.nb_oniriques + " Oniriques";

    // (a) Gardien banners coverage & collision-free matching
    const gardiens = activeEntries
      .map(function (e) {
        return e.tile;
      })
      .filter(function (t) {
        return t.famille === "GARDIEN";
      });
    const cov = { PARADE: 0, FURTIVITE: 0, ENTRAIDE: 0 };
    gardiens.forEach(function (g) {
      g.triggers.forEach(function (tr) {
        cov[tr] += 1;
      });
    });
    const matchRes = solveGardienBandeauMatching(gardiens);
    let blockA = "";
    if (gardiens.length === 0) {
      blockA =
        '<div class="diag-card">' +
        '<div class="diag-card-head"><span>(a) Piste des Gardiens</span><span class="diag-badge-ok">Sans Animal</span></div>' +
        '<div class="panel-sub">Aucun Peuple Animal autour de la table : la Piste des Gardiens reste dans la boîte.</div>' +
        "</div>";
    } else {
      const assignText = matchRes.assignment
        .map(function (x) {
          return x.tile_id + " → " + TRIG_LABELS[x.banner];
        })
        .join(" · ");
      blockA =
        '<div class="diag-card">' +
        '<div class="diag-card-head"><span>(a) Couverture 3 bandeaux &amp; Accueil Gardiens</span>' +
        '<span class="' +
        (matchRes.ok ? "diag-badge-ok" : "diag-badge-alert") +
        '">' +
        (matchRes.ok
          ? gardiens.length + "/6 placés sans blocage"
          : "Collision d'accueil !") +
        "</span></div>" +
        '<div class="panel-sub">Accès disponibles : Parade (' +
        cov.PARADE +
        ") · Furtivité (" +
        cov.FURTIVITE +
        ") · Entraide (" +
        cov.ENTRAIDE +
        ")</div>" +
        '<div class="panel-sub" style="margin-top:0.25rem;">Placement simultané valide : <strong>' +
        escapeHtml(assignText || "—") +
        "</strong></div>" +
        "</div>";
    }

    // (b) Briques vs Twists
    let briqueCount = 0;
    let twistCount = 0;
    activeEntries.forEach(function (e) {
      if (e.prof.nature === "BRIQUE") briqueCount += 1;
      else twistCount += 1;
    });
    const blockB =
      '<div class="diag-card">' +
      '<div class="diag-card-head"><span>(b) Équilibre Briques vs Twists</span>' +
      '<span class="meta-pill">' +
      briqueCount +
      " Briques · " +
      twistCount +
      " Twists</span></div>" +
      '<div class="panel-sub">Sur ' +
      activeEntries.length +
      " tuiles en jeu : " +
      Math.round((100 * briqueCount) / Math.max(1, activeEntries.length)) +
      " % Briques de moteur / " +
      Math.round((100 * twistCount) / Math.max(1, activeEntries.length)) +
      " % Twists singuliers.</div>" +
      "</div>";

    // (c) Continuous effects counter (0-3 green, >3 amber)
    const contEntries = activeEntries.filter(function (e) {
      return !!e.prof.is_continuous;
    });
    const contClass =
      contEntries.length <= 3 ? "diag-badge-ok" : "diag-badge-warn";
    const contLabel =
      contEntries.length <= 3
        ? contEntries.length + " loi(s) · Fluide (0–3)"
        : contEntries.length + " lois · Dense (> 3)";
    const contList =
      contEntries.length > 0
        ? "<ul class='diag-list'>" +
          contEntries
            .map(function (e) {
              return (
                "<li><strong>" +
                escapeHtml(e.tile.tile_id + ":" + e.prof.profile_id) +
                "</strong> — " +
                escapeHtml(e.prof.title) +
                "</li>"
              );
            })
            .join("") +
          "</ul>"
        : '<div class="panel-sub">Aucun effet passif continu (« Tant que… ») actif sur cette combinaison.</div>';
    const blockC =
      '<div class="diag-card">' +
      '<div class="diag-card-head"><span>(c) Lois continues simultanées</span>' +
      '<span class="' +
      contClass +
      '">' +
      escapeHtml(contLabel) +
      "</span></div>" +
      contList +
      "</div>";

    // (d) Eveil & Sommeil levers (plus E without H indicator)
    const reves = activeEntries.filter(function (e) {
      return e.tile.famille === "REVE";
    });
    const hasE = seats.indexOf("E") !== -1;
    const hasH = seats.indexOf("H") !== -1;
    const hasM4B = activeEntries.some(function (e) {
      return e.tile.tile_id === "M4" && e.prof.profile_id === "B";
    });
    const eveilLine =
      a.nb_animaux === 0
        ? "<li><strong>Éveil de la Forêt :</strong> indisponible (0 Peuple Animal en jeu).</li>"
        : "<li><strong>Éveil de la Forêt :</strong> requiert <strong>" +
          (a.nb_animaux + 1) +
          " Gardiens en Repousse</strong> sur " +
          gardiens.length +
          " en jeu (+ tour sans Percée).</li>";
    const sommeilLine =
      a.nb_oniriques === 0
        ? "<li><strong>Sommeil du Patron :</strong> indisponible (0 Peuple Onirique en jeu).</li>"
        : "<li><strong>Sommeil du Patron :</strong> requiert <strong>" +
          (a.nb_oniriques + 1) +
          " Rêves en Repousse</strong> sur " +
          reves.length +
          " Rêve(s) en jeu" +
          (hasM4B
            ? " (+ <strong>M4:B Miel des songes profonds</strong> comptant comme 1 Rêve si ≥ 3 Insectes)"
            : "") +
          ".</li>";

    let eNoHCallout = "";
    if (hasE && !hasH) {
      const gliders = activeEntries
        .filter(function (e) {
          const k = e.tile.tile_id + ":" + e.prof.profile_id;
          return (
            k === "G7:C" ||
            k === "G12:C" ||
            k === "R7:C" ||
            k === "R10:A" ||
            k === "M5:B" ||
            k === "M4:B" ||
            k === "R8:B"
          );
        })
        .map(function (e) {
          return e.tile.tile_id + ":" + e.prof.profile_id + " (" + e.prof.title + ")";
        });
      eNoHCallout =
        '<div class="wb-alert-banner" style="background:#ede9fe;color:#4c1d95;border-color:#c4b5fd;margin-top:0.45rem;margin-bottom:0;">' +
        "<strong>Entités sans Humains :</strong> seuil Sommeil = <strong>2 Rêves en Repousse</strong> (sans pion Tambour). " +
        "Rêves en jeu : " +
        escapeHtml(
          reves
            .map(function (r) {
              return r.tile.tile_id + " (" + r.tile.name + ")";
            })
            .join(", ")
        ) +
        (gliders.length > 0
          ? ". Leviers oniriques actifs : " + escapeHtml(gliders.join(", "))
          : ". Aucun accélérateur de Glisser externe sélectionné.") +
        "</div>";
    }

    const blockD =
      '<div class="diag-card">' +
      '<div class="diag-card-head"><span>(d) Leviers Éveil &amp; Sommeil</span>' +
      (hasE && !hasH
        ? '<span class="badge badge-TWIST">Entités sans H</span>'
        : "") +
      "</div>" +
      '<ul class="diag-list">' +
      eveilLine +
      sommeilLine +
      "</ul>" +
      eNoHCallout +
      "</div>";

    // (e) Repousse arrows per ray
    const quotas = new Array(n).fill(0);
    const details = new Array(n).fill(null).map(function () {
      return [];
    });
    simTable.slots.forEach(function (tid, slotIdx) {
      const tile = tileById[tid];
      const edgeIdx = Math.floor(slotIdx / 2);
      const rL = edgeIdx;
      const rR = (edgeIdx + 1) % n;
      const rGov = slotIdx % 2 === 0 ? rL : rR;
      const rVois = slotIdx % 2 === 0 ? rR : rL;
      const m = tile.repousse_motif;
      if (m === "[2]") {
        quotas[rGov] += 2;
        details[rGov].push(tid + " (+2)");
      } else if (m === "[1+1]") {
        quotas[rGov] += 1;
        quotas[rVois] += 1;
        details[rGov].push(tid + " (+1)");
        details[rVois].push(tid + " (+1)");
      } else {
        quotas[rGov] += 1;
        details[rGov].push(tid + " (+1)");
      }
    });
    const maxQ = Math.max.apply(null, quotas.concat([1]));
    const repBars = quotas
      .map(function (q, rIdx) {
        const pCode = seats[rIdx];
        const pMeta = DATA.peuples_meta[pCode];
        return (
          '<div class="repousse-bar-row">' +
          peupleBadge(pCode, false) +
          '<div class="repousse-bar-track"><div class="repousse-bar-fill" style="width:' +
          Math.round((100 * q) / maxQ) +
          "%;background:" +
          pMeta.color +
          '"></div></div>' +
          "<strong>" +
          q +
          " flèche(s)</strong>" +
          '<span class="panel-sub">(' +
          escapeHtml(details[rIdx].join(", ")) +
          ")</span>" +
          "</div>"
        );
      })
      .join("");
    const blockE =
      '<div class="diag-card">' +
      '<div class="diag-card-head"><span>(e) Potentiel de flèches Repousse par rayon</span></div>' +
      repBars +
      "</div>";

    const expSum = DATA.experience_summary || null;
    const baseSum = DATA.baseline_summary || null;
    const twistActive = activeEntries.filter(function (e) {
      return e.prof.nature === "TWIST";
    });
    const continuousCount = activeEntries.filter(function (e) {
      return e.prof.is_continuous;
    }).length;
    let tveText = "En attente du tir Passe 3ter";
    let tveSub =
      twistActive.length +
      " Twist(s) posé(s) · " +
      continuousCount +
      " profil(s) continu(s) à 0 clic";
    if (DATA.metrics_loaded && expSum) {
      const canonLetters = ["H", "E", "M", "R", "O", "I"]
        .filter(function (p) {
          return seats.indexOf(p) !== -1;
        })
        .join("");
      const compKey = seats.length === 3 ? "N3-" + canonLetters : null;
      const compTve =
        compKey && expSum.tve_by_3p_comp && expSum.tve_by_3p_comp[compKey] != null
          ? Number(expSum.tve_by_3p_comp[compKey])
          : expSum.tve_by_n && expSum.tve_by_n[String(seats.length)] != null
          ? Number(expSum.tve_by_n[String(seats.length)])
          : Number(expSum.tve_table_pct || 0);
      const measuredTwists = twistActive.filter(function (e) {
        return e.prof.metrics && e.prof.metrics.tve_profile_pct != null;
      });
      if (measuredTwists.length > 0) {
        const meanTwistTve =
          measuredTwists.reduce(function (acc, e) {
            return acc + Number(e.prof.metrics.tve_profile_pct);
          }, 0) / measuredTwists.length;
        tveText = meanTwistTve.toFixed(1) + " % (Twists actifs)";
        tveSub =
          (compKey ? compKey : seats.length + "J") +
          " réf. catalogues : " +
          compTve.toFixed(1) +
          " %";
      } else {
        tveText = compTve.toFixed(1) + " % (" + (compKey || seats.length + "J") + ")";
        tveSub =
          twistActive.length === 0
            ? "Aucun Twist actif sélectionné sur cette table"
            : twistActive.length + " Twist(s) sans sonde TVE";
      }
    }

    let bgaMain = "Non mesuré (pré-tir)";
    let bgaSub =
      activeEntries.length -
      continuousCount +
      " tuile(s) interactive(s) · " +
      continuousCount +
      " à 0 clic";
    if (DATA.metrics_loaded && (baseSum || expSum)) {
      const baseBga =
        baseSum && baseSum.bga_pt != null
          ? Number(baseSum.bga_pt)
          : expSum && expSum.bga_pt_mean != null
          ? Number(expSum.bga_pt_mean)
          : 0;
      let deltaBgaSum = 0;
      let p95TableMax = 0;
      activeEntries.forEach(function (e) {
        if (e.prof.metrics) {
          if (e.prof.metrics.delta_bga_pt != null) {
            deltaBgaSum += Number(e.prof.metrics.delta_bga_pt);
          }
          if (e.prof.metrics.bga_6j_p95 != null) {
            p95TableMax = Math.max(p95TableMax, Number(e.prof.metrics.bga_6j_p95));
          }
        }
      });
      const estBga = Math.max(0, baseBga + deltaBgaSum);
      const refP95 =
        expSum && expSum.bga_6j_p95 != null
          ? Number(expSum.bga_6j_p95)
          : baseSum && baseSum.bga_6j_p95 != null
          ? Number(baseSum.bga_6j_p95)
          : null;
      const shownP95 = p95TableMax > 0 ? p95TableMax : refP95;
      bgaMain = estBga.toFixed(2) + " /tour";
      bgaSub =
        "Δ tuiles : " +
        (deltaBgaSum >= 0 ? "+" : "") +
        deltaBgaSum.toFixed(2) +
        "/t" +
        (shownP95 != null ? " · Repère p95 6J : " + shownP95.toFixed(2) + "/t" : "");
    }

    const flaggedChoices = activeEntries.filter(function (e) {
      const m = e.prof.metrics;
      return (
        m &&
        (m.choice_cls === "FAUX_CHOIX" ||
          m.choice_cls === "EVIDENCE_TRIVIALE" ||
          m.choice_cls === "RAIL_OU_TIRAGE_BOT")
      );
    });
    let alertsHtml = "";
    if (!DATA.metrics_loaded) {
      alertsHtml =
        '<div class="panel-sub">Alertes de faux choix disponibles après exécution du tir Passe 3ter.</div>';
    } else if (flaggedChoices.length === 0) {
      alertsHtml =
        '<div class="panel-sub">Aucune alerte de faux choix ni de rail sur les profils mesurés de cette table.</div>';
    } else {
      alertsHtml = flaggedChoices
        .map(function (e) {
          const m = e.prof.metrics;
          const cls = m.choice_cls;
          const meta = CHOICE_CLS_META[cls] || { label: cls };
          const vlpStr = m.vlp_pt != null ? "VLP " + Number(m.vlp_pt).toFixed(2) + " pt" : "";
          const domStr = m.dom_pct != null ? " · opt dom " + Number(m.dom_pct).toFixed(0) + "%" : "";
          return (
            '<div class="metric-choice-line">' +
            '<span class="choice-badge choice-' +
            escapeHtml(cls) +
            '">' +
            escapeHtml(e.tile.tile_id + ":" + e.prof.profile_id + " · " + meta.label) +
            "</span> " +
            '<span class="panel-sub">' +
            escapeHtml(vlpStr + domStr) +
            "</span>" +
            "</div>"
          );
        })
        .join("");
    }

    let specLine = "";
    if (DATA.metrics_loaded && expSum && expSum.spectator_rate_by_peuple) {
      const specParts = seats.map(function (p) {
        const v = expSum.spectator_rate_by_peuple[p];
        return p + ": " + (v != null ? Number(v).toFixed(1) + "%" : "—");
      });
      specLine =
        '<div class="panel-sub" style="margin-top:0.35rem;">Taux spectateur catalogue par Peuple : ' +
        escapeHtml(specParts.join(" · ")) +
        "</div>";
    }

    const blockF =
      '<div class="diag-card">' +
      '<div class="diag-card-head"><span>(f) Aperçu Expérience Joueur (Échelle 5)</span></div>' +
      '<div class="metrics-grid">' +
      '<div class="metric-chip">' +
      '<span class="metric-k">Twist vécu à temps</span>' +
      '<span class="metric-v">' +
      escapeHtml(tveText) +
      "</span>" +
      '<span class="metric-sub">' +
      escapeHtml(tveSub) +
      "</span>" +
      "</div>" +
      '<div class="metric-chip">' +
      '<span class="metric-k">Budget d\'arrêts BGA</span>' +
      '<span class="metric-v">' +
      escapeHtml(bgaMain) +
      "</span>" +
      '<span class="metric-sub">' +
      escapeHtml(bgaSub) +
      "</span>" +
      "</div>" +
      "</div>" +
      '<div style="margin-top:0.45rem;">' +
      alertsHtml +
      specLine +
      "</div>" +
      "</div>";

    document.getElementById("sim-diagnostics-body").innerHTML =
      blockA + blockB + blockC + blockD + blockE + blockF;
  }

  function renderPrintSheet(simTable, activeEntries) {
    const mount = document.getElementById("print-sheet-mount");
    mount.classList.toggle("is-screen-hidden", !uiState.sim.showPrintPreview);

    document.querySelectorAll("#sim-print-scope .seg-btn").forEach(function (btn) {
      btn.classList.toggle(
        "is-active",
        btn.getAttribute("data-scope") === uiState.sim.printScope
      );
    });

    let items = [];
    let titleTxt = "";
    if (uiState.sim.printScope === "table") {
      items = activeEntries.map(function (e) {
        return { tile: e.tile, prof: e.prof };
      });
      titleTxt =
        "Planche Prototype A4 — Table active " +
        simTable.seats.join("-") +
        " (" +
        items.length +
        " tuiles)";
    } else {
      items = DATA.tiles.map(function (tile) {
        const pid =
          uiState.sim.profileByTile[tile.tile_id] ||
          getDefaultProfileId(tile.tile_id);
        const prof =
          tile.profiles.find(function (pr) {
            return pr.profile_id === pid;
          }) || tile.profiles[0];
        return { tile: tile, prof: prof };
      });
      titleTxt =
        "Planche Prototype A4 — Catalogue complet (30 tuiles sélectionnées)";
    }

    const cardsHtml = items
      .map(function (it) {
        return (
          '<div class="print-tile-item">' +
          renderGrandeCarteHtml(it.tile, it.prof, {
            hideArb: true,
            hideMetrics: true
          }) +
          renderMiniTileHtml(it.tile, it.prof, {
            isVerso: false,
            hideFlip: true
          }) +
          renderMiniTileHtml(it.tile, it.prof, {
            isVerso: true,
            hideFlip: true
          }) +
          "</div>"
        );
      })
      .join("");

    mount.innerHTML =
      '<div class="print-sheet-header">' +
      "<strong>" +
      escapeHtml(titleTxt) +
      "</strong>" +
      "<span>SSOT " +
      escapeHtml(DATA.schema_version) +
      " · Amazonia : Dernier Rempart</span>" +
      "</div>" +
      '<div class="print-tiles-grid">' +
      cardsHtml +
      "</div>";
  }

  // ==================== TAB 3 : ETABLI D'ARBITRAGE ====================
  function showWorkbenchFeedback(msg) {
    const el = document.getElementById("wb-feedback");
    if (!el) return;
    el.textContent = msg;
    el.hidden = false;
  }

  function buildGeminiMarkdown() {
    const s = computeArbSummary();
    const lines = [
      "# Arbitrages d'Auteur — Amazonia V9 (Catalogue 30 tuiles / 74 profils)",
      "",
      "- **Coups de cœur verrouillés (★) :** " + s.locked + " / 30 tuiles",
      "- **Candidats ouverts (✓) :** " + s.open,
      "- **Profils écartés (✕) :** " + s.discarded,
      "- **Alertes (tuiles sans aucun profil conservé) :** " +
        (s.alertTiles.length > 0 ? s.alertTiles.join(", ") : "Aucune"),
      ""
    ];

    DATA.lots.forEach(function (lotObj) {
      lines.push("## Lot " + lotObj.lot + " — " + lotObj.title);
      lines.push("");
      lotObj.frontier_ids.forEach(function (fid) {
        const fr = frontierById[fid];
        fr.tile_ids.forEach(function (tid) {
          const tile = tileById[tid];
          const lockedPid = getLockedProfileId(tid);
          const allDisc = isTileAllDiscarded(tile);
          const discPids = [];
          const openPids = [];
          tile.profiles.forEach(function (pr) {
            const st = getProfileStatus(tid, pr.profile_id);
            if (st === "discarded") discPids.push(pr.profile_id + " (" + pr.title + ")");
            else if (st === "open") openPids.push(pr.profile_id + " (" + pr.title + ")");
          });
          let head =
            "- **" +
            tid +
            " — " +
            tile.name +
            "** (`" +
            tile.gouverneur +
            "▸" +
            tile.voisin +
            "`, " +
            tile.repousse_motif +
            ") : ";
          if (allDisc) {
            head += "⚠️ **ALERTE : tous profils écartés**";
          } else if (lockedPid) {
            const lp = tile.profiles.find(function (pr) {
              return pr.profile_id === lockedPid;
            });
            head += "★ **Verrouillé : " + lockedPid + " — " + lp.title + "**";
          } else {
            head += "Ouvert (" + openPids.join(", ") + ")";
          }
          if (discPids.length > 0 && !allDisc) {
            head += " · Écartés : " + discPids.join(", ");
          }
          lines.push(head);
          const note = (arbState.notes[tid] || "").trim();
          if (note) {
            lines.push("  - *Note d'auteur :* " + note.replace(/\n+/g, " "));
          }
        });
      });
      lines.push("");
    });

    return lines.join("\n");
  }

  function renderWorkbench() {
    const s = computeArbSummary();
    const statsEl = document.getElementById("wb-stats");
    statsEl.innerHTML =
      '<span class="meta-pill meta-pill-accent">★ ' +
      s.locked +
      "/30 verrouillés</span>" +
      '<span class="meta-pill">✓ ' +
      s.open +
      " ouverts</span>" +
      '<span class="meta-pill">✕ ' +
      s.discarded +
      " écartés</span>" +
      (s.alertTiles.length > 0
        ? '<span class="meta-pill meta-pill-danger">⚠ ' +
          s.alertTiles.length +
          " tuile(s) entièrement écartée(s) : " +
          escapeHtml(s.alertTiles.join(", ")) +
          "</span>"
        : '<span class="diag-badge-ok">0 alerte de tuile vide</span>');

    const filt = uiState.wb.filter;
    const tilesFiltered = DATA.tiles.filter(function (tile) {
      const allDisc = isTileAllDiscarded(tile);
      const hasLock = !!getLockedProfileId(tile.tile_id);
      if (filt === "ALERTS") return allDisc;
      if (filt === "LOCKED") return hasLock;
      if (filt === "UNLOCKED") return !hasLock;
      if (filt.indexOf("LOT_") === 0) {
        return String(tile.lot) === filt.slice(4);
      }
      return true;
    });

    const contentEl = document.getElementById("wb-content");
    if (tilesFiltered.length === 0) {
      contentEl.innerHTML =
        '<div class="toolbar-card">Aucune tuile ne correspond à ce filtre dans l\'établi.</div>';
      return;
    }

    contentEl.innerHTML = tilesFiltered
      .map(function (tile) {
        const tid = tile.tile_id;
        const allDisc = isTileAllDiscarded(tile);
        const noteVal = arbState.notes[tid] || "";

        const alertHtml = allDisc
          ? '<div class="wb-alert-banner">⚠ Alerte : tous les profils de ' +
            escapeHtml(tid + " (" + tile.name + ")") +
            " sont marqués ✕ Écarté !</div>"
          : "";

        const rowsHtml = tile.profiles
          .map(function (pr) {
            const st = getProfileStatus(tid, pr.profile_id);
            return (
              '<div class="wb-profile-item status-' +
              escapeHtml(st) +
              '">' +
              '<div class="wb-profile-row status-' +
              escapeHtml(st) +
              '">' +
              "<div>" +
              "<strong>" +
              escapeHtml(tid + ":" + pr.profile_id + " — " + pr.title) +
              "</strong><br>" +
              '<span class="badge badge-' +
              escapeHtml(pr.nature) +
              '">' +
              (pr.nature === "BRIQUE" ? "Brique" : "Twist") +
              "</span> " +
              '<code class="effect-key-code">' +
              escapeHtml(pr.effect_key) +
              "</code>" +
              "</div>" +
              '<div class="panel-sub">' +
              escapeHtml(pr.mini_summary) +
              "</div>" +
              renderArbButtonsHtml(tid, pr.profile_id) +
              "</div>" +
              '<div class="wb-profile-metrics">' +
              renderMetricsCartouche(pr) +
              "</div>" +
              "</div>"
            );
          })
          .join("");

        return (
          '<div class="wb-tile-card' +
          (allDisc ? " has-all-discarded" : "") +
          '">' +
          '<div class="tile-shell-header">' +
          '<div class="tile-crest">' +
          '<span class="tile-id-tag">' +
          escapeHtml(tid) +
          "</span>" +
          peupleBadge(tile.gouverneur, true) +
          "<span>▸</span>" +
          peupleBadge(tile.voisin, true) +
          "<span>" +
          escapeHtml(tile.name) +
          "</span>" +
          "</div>" +
          '<span class="meta-pill">Lot ' +
          tile.lot +
          " · Frontière " +
          tile.frontier_id +
          " · Repousse " +
          escapeHtml(tile.repousse_motif) +
          "</span>" +
          "</div>" +
          alertHtml +
          '<div class="wb-profiles-list">' +
          rowsHtml +
          "</div>" +
          '<div class="wb-note-box">' +
          '<label class="filter-label" for="wb-note-' +
          escapeHtml(tid) +
          '">Note d\'auteur pour ' +
          escapeHtml(tid) +
          "</label>" +
          '<textarea id="wb-note-' +
          escapeHtml(tid) +
          '" class="ui-textarea" rows="2" data-wb-note="' +
          escapeHtml(tid) +
          '" placeholder="Observations d\'équilibrage, choix entre profils, idées de retouche...">' +
          escapeHtml(noteVal) +
          "</textarea>" +
          "</div>" +
          "</div>"
        );
      })
      .join("");
  }

  // ==================== TAB 4 : LIVRET MARKDOWN RENDERER ====================
  function formatInlineMd(text) {
    let s = escapeHtml(text);
    // Allow explicit <br> tags used inside markdown tables of the livret
    s = s.replace(/&lt;br\s*\/?&gt;/gi, "<br>");
    s = s.replace(/`([^`]+)`/g, "<code>$1</code>");
    s = s.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    s = s.replace(/\*([^*]+)\*/g, "<em>$1</em>");
    return s;
  }

  function slugifyHeading(text, usedIds) {
    let base = normSearch(text)
      .replace(/[^a-z0-9]+/g, "-")
      .replace(/^-+|-+$/g, "");
    if (!base) base = "section";
    let id = "sec-" + base;
    let n = 2;
    while (usedIds[id]) {
      id = "sec-" + base + "-" + n;
      n += 1;
    }
    usedIds[id] = true;
    return id;
  }

  function renderLivretOnce() {
    const tocEl = document.getElementById("livret-toc");
    const bodyEl = document.getElementById("livret-body");
    if (!tocEl || !bodyEl || bodyEl.getAttribute("data-rendered") === "1") return;

    const lines = DATA.livret_markdown.split("\n");
    const tocItems = [];
    const usedIds = Object.create(null);
    const out = [];
    let i = 0;

    function isTableLine(line) {
      return line.trim().indexOf("|") === 0;
    }

    function parseTableRow(line) {
      let trimmed = line.trim();
      if (trimmed.charAt(0) === "|") trimmed = trimmed.slice(1);
      if (trimmed.charAt(trimmed.length - 1) === "|") {
        trimmed = trimmed.slice(0, -1);
      }
      return trimmed.split("|").map(function (c) {
        return c.trim();
      });
    }

    function flushList(stack) {
      let res = "";
      while (stack.length > 0) {
        const top = stack.pop();
        res += "</" + top.tag + ">";
      }
      return res;
    }

    while (i < lines.length) {
      const line = lines[i];
      const trimmed = line.trim();

      if (!trimmed) {
        i += 1;
        continue;
      }

      if (/^---+$/.test(trimmed)) {
        out.push("<hr>");
        i += 1;
        continue;
      }

      const hMatch = /^(#{1,4})\s+(.+)$/.exec(trimmed);
      if (hMatch) {
        const lvl = hMatch[1].length;
        const rawTitle = hMatch[2].trim();
        const id = slugifyHeading(rawTitle, usedIds);
        out.push(
          "<h" +
            lvl +
            ' id="' +
            escapeHtml(id) +
            '">' +
            formatInlineMd(rawTitle) +
            "</h" +
            lvl +
            ">"
        );
        if (lvl >= 2) {
          tocItems.push({
            id: id,
            lvl: lvl,
            text: rawTitle.replace(/\*\*/g, "").replace(/\*/g, "")
          });
        }
        i += 1;
        continue;
      }

      // Blockquote
      if (trimmed.charAt(0) === ">") {
        const qLines = [];
        while (i < lines.length && lines[i].trim().charAt(0) === ">") {
          qLines.push(lines[i].trim().replace(/^>\s?/, ""));
          i += 1;
        }
        out.push(
          "<blockquote><p>" +
            qLines.map(formatInlineMd).join("<br>") +
            "</p></blockquote>"
        );
        continue;
      }

      // Table
      if (
        isTableLine(trimmed) &&
        i + 1 < lines.length &&
        /^\|\s*[:\-| ]+\|$/.test(lines[i + 1].trim())
      ) {
        const headers = parseTableRow(trimmed);
        i += 2; // skip header and separator
        let tbl = "<table><thead><tr>";
        headers.forEach(function (h) {
          tbl += "<th>" + formatInlineMd(h) + "</th>";
        });
        tbl += "</tr></thead><tbody>";
        while (i < lines.length && isTableLine(lines[i].trim())) {
          const cells = parseTableRow(lines[i].trim());
          tbl += "<tr>";
          for (let c = 0; c < headers.length; c += 1) {
            tbl += "<td>" + formatInlineMd(cells[c] || "") + "</td>";
          }
          tbl += "</tr>";
          i += 1;
        }
        tbl += "</tbody></table>";
        out.push(tbl);
        continue;
      }

      // Lists (supports indentation for nested bullets)
      const listRe = /^(\s*)(\*|-|\d+\.)\s+(.+)$/;
      if (listRe.test(line)) {
        const stack = [];
        while (i < lines.length && listRe.test(lines[i])) {
          const m = listRe.exec(lines[i]);
          const indent = m[1].length;
          const tag = /\d+\./.test(m[2]) ? "ol" : "ul";
          const content = m[3];

          if (stack.length === 0) {
            stack.push({ tag: tag, indent: indent });
            out.push("<" + tag + ">");
          } else {
            const top = stack[stack.length - 1];
            if (indent > top.indent) {
              stack.push({ tag: tag, indent: indent });
              out.push("<" + tag + ">");
            } else {
              while (
                stack.length > 1 &&
                stack[stack.length - 1].indent > indent
              ) {
                const popped = stack.pop();
                out.push("</" + popped.tag + ">");
              }
              if (stack[stack.length - 1].tag !== tag) {
                const popped2 = stack.pop();
                out.push("</" + popped2.tag + ">");
                stack.push({ tag: tag, indent: indent });
                out.push("<" + tag + ">");
              }
            }
          }
          out.push("<li>" + formatInlineMd(content) + "</li>");
          i += 1;
        }
        out.push(flushList(stack));
        continue;
      }

      // Paragraph
      const pLines = [];
      while (
        i < lines.length &&
        lines[i].trim() &&
        !/^(#{1,4})\s+/.test(lines[i].trim()) &&
        !/^---+$/.test(lines[i].trim()) &&
        lines[i].trim().charAt(0) !== ">" &&
        !isTableLine(lines[i].trim()) &&
        !listRe.test(lines[i])
      ) {
        pLines.push(lines[i].trim());
        i += 1;
      }
      out.push("<p>" + pLines.map(formatInlineMd).join(" ") + "</p>");
    }

    bodyEl.innerHTML = out.join("\n");
    bodyEl.setAttribute("data-rendered", "1");

    tocEl.innerHTML = tocItems
      .map(function (it) {
        return (
          '<a class="toc-link lvl-' +
          it.lvl +
          '" href="#' +
          escapeHtml(it.id) +
          '">' +
          escapeHtml(it.text) +
          "</a>"
        );
      })
      .join("");
  }

  // ==================== NAVIGATION & EVENT DELEGATION ====================
  function switchTab(tabName) {
    uiState.activeTab = tabName;
    document.querySelectorAll(".nav-tab").forEach(function (btn) {
      btn.classList.toggle("is-active", btn.getAttribute("data-tab") === tabName);
    });
    document.querySelectorAll(".tab-panel").forEach(function (panel) {
      panel.classList.toggle("is-active", panel.id === "tab-" + tabName);
    });

    if (tabName === "explorer") renderExplorer();
    else if (tabName === "simulator") renderSimulator();
    else if (tabName === "workbench") renderWorkbench();
    else if (tabName === "livret") renderLivretOnce();
  }

  document.addEventListener("click", function (ev) {
    const target = ev.target;
    if (!(target instanceof Element)) return;

    // Nav tabs
    const navBtn = target.closest("[data-tab]");
    if (navBtn) {
      switchTab(navBtn.getAttribute("data-tab"));
      return;
    }

    // Explorer lot chip
    const lotBtn = target.closest("[data-exp-lot]");
    if (lotBtn) {
      uiState.exp.lot = lotBtn.getAttribute("data-exp-lot");
      renderExplorer();
      return;
    }

    // Explorer peuple chip
    const pBtn = target.closest("[data-exp-peuple]");
    if (pBtn) {
      uiState.exp.peuple = pBtn.getAttribute("data-exp-peuple");
      renderExplorer();
      return;
    }

    // Explorer peuple mode
    const modeBtn = target.closest("#exp-peuple-mode [data-mode]");
    if (modeBtn) {
      uiState.exp.peupleMode = modeBtn.getAttribute("data-mode");
      renderExplorer();
      return;
    }

    // Explorer tile profile tab
    const tileTabBtn = target.closest("[data-tile-tab]");
    if (tileTabBtn) {
      const tid = tileTabBtn.getAttribute("data-tile-tab");
      const pid = tileTabBtn.getAttribute("data-prof-id");
      uiState.exp.activeProfileByTile[tid] = pid;
      renderExplorer();
      return;
    }

    // Explorer toggle expand per tile
    const expTileBtn = target.closest("[data-toggle-expand]");
    if (expTileBtn) {
      const tid = expTileBtn.getAttribute("data-toggle-expand");
      uiState.exp.expandedTiles[tid] = !uiState.exp.expandedTiles[tid];
      renderExplorer();
      return;
    }

    // Flip Mini-Tuile Recto/Verso
    const flipBtn = target.closest("[data-flip-tile]");
    if (flipBtn) {
      const fk = flipBtn.getAttribute("data-flip-tile");
      uiState.exp.versoTiles[fk] = !uiState.exp.versoTiles[fk];
      renderExplorer();
      return;
    }

    // Arbitration button (in Tab 1 or Tab 3)
    const arbBtn = target.closest("[data-arb-tile]");
    if (arbBtn) {
      const tid = arbBtn.getAttribute("data-arb-tile");
      const pid = arbBtn.getAttribute("data-arb-prof");
      const val = arbBtn.getAttribute("data-arb-val");
      setProfileStatus(tid, pid, val);
      if (val === "locked") {
        uiState.exp.activeProfileByTile[tid] = pid;
        uiState.sim.profileByTile[tid] = pid;
      }
      if (uiState.activeTab === "explorer") renderExplorer();
      else if (uiState.activeTab === "workbench") renderWorkbench();
      else if (uiState.activeTab === "simulator") renderSimulator();
      return;
    }

    // Simulator N players
    const nBtn = target.closest("#sim-n-players [data-n]");
    if (nBtn) {
      const newN = Number(nBtn.getAttribute("data-n"));
      const firstMatch = DATA.assises_394.find(function (a) {
        return a.n_players === newN;
      });
      if (firstMatch) {
        initSimStateFromAssise(firstMatch);
        renderSimulator();
      }
      return;
    }

    // Simulator print scope
    const scopeBtn = target.closest("#sim-print-scope [data-scope]");
    if (scopeBtn) {
      uiState.sim.printScope = scopeBtn.getAttribute("data-scope");
      renderSimulator();
      return;
    }
  });

  // Select / Input listeners
  document
    .getElementById("exp-famille-select")
    .addEventListener("change", function (ev) {
      uiState.exp.famille = ev.target.value;
      renderExplorer();
    });

  document
    .getElementById("exp-nature-select")
    .addEventListener("change", function (ev) {
      uiState.exp.nature = ev.target.value;
      renderExplorer();
    });

  document
    .getElementById("exp-search-input")
    .addEventListener("input", function (ev) {
      uiState.exp.search = ev.target.value;
      renderExplorer();
    });

  document
    .getElementById("exp-expand-all-btn")
    .addEventListener("click", function () {
      uiState.exp.expandAll = !uiState.exp.expandAll;
      renderExplorer();
    });

  document
    .getElementById("exp-flip-all-btn")
    .addEventListener("click", function () {
      uiState.exp.flipAll = !uiState.exp.flipAll;
      renderExplorer();
    });

  document
    .getElementById("exp-reset-filters-btn")
    .addEventListener("click", function () {
      uiState.exp.lot = "ALL";
      uiState.exp.peuple = "ALL";
      uiState.exp.peupleMode = "frontiers";
      uiState.exp.famille = "ALL";
      uiState.exp.nature = "ALL";
      uiState.exp.search = "";
      uiState.exp.expandAll = false;
      uiState.exp.flipAll = false;
      uiState.exp.expandedTiles = {};
      uiState.exp.versoTiles = {};
      document.getElementById("exp-famille-select").value = "ALL";
      document.getElementById("exp-nature-select").value = "ALL";
      document.getElementById("exp-search-input").value = "";
      renderExplorer();
    });

  // Simulator listeners
  document
    .getElementById("sim-assise-select")
    .addEventListener("change", function (ev) {
      const idx = Number(ev.target.value);
      const a = assiseByIndex[idx];
      if (a) {
        initSimStateFromAssise(a);
        renderSimulator();
      }
    });

  document
    .getElementById("sim-diff-select")
    .addEventListener("change", function (ev) {
      uiState.sim.difficulty = ev.target.value;
      renderSimulator();
    });

  document
    .getElementById("sim-mirror-btn")
    .addEventListener("click", function () {
      const simTable = getActiveSimTable();
      const reversed = [simTable.seats[0]].concat(
        simTable.seats.slice(1).reverse()
      );
      const cKey = canonCyclicKey(reversed);
      const mirrorA = assiseByKey[cKey] || assiseByKey[simTable.assise.mirror_key];
      if (mirrorA) {
        uiState.sim.assiseIndex = mirrorA.index;
      }
      uiState.sim.seats = reversed;
      frontierSlotsOfSeats(reversed).forEach(function (tid) {
        if (!uiState.sim.profileByTile[tid]) {
          uiState.sim.profileByTile[tid] = getDefaultProfileId(tid);
        }
      });
      renderSimulator();
    });

  document
    .getElementById("sim-apply-favs-btn")
    .addEventListener("click", function () {
      DATA.tiles.forEach(function (tile) {
        uiState.sim.profileByTile[tile.tile_id] = getDefaultProfileId(tile.tile_id);
      });
      renderSimulator();
    });

  document
    .getElementById("sim-circle-builder")
    .addEventListener("change", function (ev) {
      const sel = ev.target;
      if (!(sel instanceof HTMLSelectElement)) return;
      const seatAttr = sel.getAttribute("data-sim-seat");
      if (seatAttr === null) return;
      const seatIdx = Number(seatAttr);
      const newCode = sel.value;
      const seats = uiState.sim.seats.slice();
      const oldCode = seats[seatIdx];
      const existingIdx = seats.indexOf(newCode);
      if (existingIdx !== -1 && existingIdx !== seatIdx) {
        seats[existingIdx] = oldCode;
      }
      seats[seatIdx] = newCode;
      const cKey = canonCyclicKey(seats);
      const a = assiseByKey[cKey];
      if (a) uiState.sim.assiseIndex = a.index;
      uiState.sim.seats = seats;
      frontierSlotsOfSeats(seats).forEach(function (tid) {
        if (!uiState.sim.profileByTile[tid]) {
          uiState.sim.profileByTile[tid] = getDefaultProfileId(tid);
        }
      });
      renderSimulator();
    });

  document
    .getElementById("sim-active-slots-grid")
    .addEventListener("change", function (ev) {
      const sel = ev.target;
      if (!(sel instanceof HTMLSelectElement)) return;
      const tid = sel.getAttribute("data-sim-tile-profile");
      if (!tid) return;
      uiState.sim.profileByTile[tid] = sel.value;
      renderSimulator();
    });

  document
    .getElementById("sim-print-btn")
    .addEventListener("click", function () {
      window.print();
    });

  document
    .getElementById("sim-toggle-print-preview")
    .addEventListener("click", function () {
      uiState.sim.showPrintPreview = !uiState.sim.showPrintPreview;
      renderSimulator();
    });

  // Workbench listeners
  document
    .getElementById("wb-filter-select")
    .addEventListener("change", function (ev) {
      uiState.wb.filter = ev.target.value;
      renderWorkbench();
    });

  document
    .getElementById("wb-content")
    .addEventListener("input", function (ev) {
      const ta = ev.target;
      if (!(ta instanceof HTMLTextAreaElement)) return;
      const tid = ta.getAttribute("data-wb-note");
      if (!tid) return;
      setTileNote(tid, ta.value);
    });

  document
    .getElementById("wb-copy-gemini-btn")
    .addEventListener("click", function () {
      const md = buildGeminiMarkdown();
      const fallbackBox = document.getElementById("wb-clipboard-fallback");
      const fallbackTa = document.getElementById("wb-fallback-text");
      fallbackTa.value = md;

      function legacyCopy() {
        fallbackBox.hidden = false;
        fallbackTa.select();
        let copied = false;
        try {
          copied = document.execCommand("copy");
        } catch (_e) {
          copied = false;
        }
        showWorkbenchFeedback(
          copied
            ? "Arbitrages copiés dans le presse-papiers (format Markdown pour Gemini)."
            : "Récapitulatif Markdown prêt ci-dessous : utilisez Ctrl+C pour le copier."
        );
      }

      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard
          .writeText(md)
          .then(function () {
            showWorkbenchFeedback(
              "Arbitrages copiés dans le presse-papiers (format Markdown pour Gemini)."
            );
          })
          .catch(legacyCopy);
      } else {
        legacyCopy();
      }
    });

  document
    .getElementById("wb-close-fallback-btn")
    .addEventListener("click", function () {
      document.getElementById("wb-clipboard-fallback").hidden = true;
    });

  document
    .getElementById("wb-export-json-btn")
    .addEventListener("click", function () {
      const payload = {
        schema_version: DATA.schema_version,
        exported_at: new Date().toISOString(),
        statuses: arbState.statuses,
        notes: arbState.notes
      };
      const blob = new Blob([JSON.stringify(payload, null, 2) + "\n"], {
        type: "application/json"
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "amazonia_arbitrages_v9.json";
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      showWorkbenchFeedback("Fichier JSON des arbitrages exporté.");
    });

  document
    .getElementById("wb-import-json-input")
    .addEventListener("change", function (ev) {
      const input = ev.target;
      const file = input.files && input.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = function () {
        try {
          const parsed = JSON.parse(String(reader.result || "{}"));
          if (!parsed || typeof parsed !== "object") {
            throw new Error("Format invalide");
          }
          arbState = {
            statuses:
              parsed.statuses && typeof parsed.statuses === "object"
                ? parsed.statuses
                : {},
            notes:
              parsed.notes && typeof parsed.notes === "object"
                ? parsed.notes
                : {}
          };
          saveArbitrations();
          DATA.tiles.forEach(function (tile) {
            uiState.sim.profileByTile[tile.tile_id] = getDefaultProfileId(
              tile.tile_id
            );
          });
          updateHeaderCounts();
          renderWorkbench();
          showWorkbenchFeedback("Arbitrages importés avec succès.");
        } catch (_err) {
          showWorkbenchFeedback("Erreur : fichier JSON d'arbitrages invalide.");
        } finally {
          input.value = "";
        }
      };
      reader.readAsText(file, "utf-8");
    });

  document
    .getElementById("wb-reset-btn")
    .addEventListener("click", function () {
      if (
        !window.confirm(
          "Réinitialiser tous vos statuts (★ / ✓ / ✕) et toutes vos notes d'auteur ?"
        )
      ) {
        return;
      }
      arbState = { statuses: {}, notes: {} };
      saveArbitrations();
      DATA.tiles.forEach(function (tile) {
        uiState.sim.profileByTile[tile.tile_id] = "A";
        uiState.exp.activeProfileByTile[tile.tile_id] = "A";
      });
      updateHeaderCounts();
      renderWorkbench();
      showWorkbenchFeedback("Arbitrages et notes réinitialisés.");
    });

  // Initial mount
  updateHeaderCounts();
  renderExplorer();
})();
