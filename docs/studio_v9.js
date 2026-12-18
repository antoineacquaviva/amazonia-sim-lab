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
    MENAGE: "Ménage (fin de tour)",
    FIN_TOUR_7: "Fin du Tour 7",
    DECOMPTE_FINAL: "Décompte final / Bilan",
    SAC: "Infiltration Sac"
  };

  const PASSE_4B_LOCKED_21 = {
    G1: "B",
    G2: "A",
    G3: "A",
    G4: "A",
    G6: "A",
    G7: "B",
    R3: "A",
    G8: "B",
    R7: "C",
    G9: "B",
    R8: "B",
    G11: "A",
    G12: "C",
    R9: "A",
    R1: "C",
    R2: "B",
    G13: "A",
    M2: "A",
    G15: "A",
    R6: "A",
    M5: "B"
  };

  const PASSE_4B_REOPENED_9_OPTIONS = {
    R10: ["A", "B", "C"],
    M3: ["B", "C"],
    M4: ["A", "B"],
    M1: ["B", "C"],
    R4: ["A", "B"],
    G5: ["A", "B"],
    G10: ["A", "B"],
    G14: ["B", "C"],
    R5: ["A", "B"]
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

  const VALID_ARB_STATUSES = {
    locked: true,
    rework: true,
    discarded: true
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

  function fmtFr(val, decimals, signed) {
    if (val === null || val === undefined || Number.isNaN(Number(val))) {
      return "—";
    }
    const dec = decimals === undefined ? 1 : decimals;
    const num = Number(val);
    let rounded = Number(num.toFixed(dec));
    if (Object.is(rounded, -0) || rounded === 0) rounded = 0;
    const txt = rounded.toFixed(dec).replace(".", ",");
    if (signed && rounded > 0) return "+" + txt;
    return txt;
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

  // Arbitration storage (4 states: open [absent], locked, rework, discarded)
  function normalizeArbPayload(parsed) {
    const clean = { statuses: {}, notes: {}, currentTileId: "G1" };
    if (!parsed || typeof parsed !== "object") return clean;

    const rawStatuses =
      parsed.statuses && typeof parsed.statuses === "object"
        ? parsed.statuses
        : parsed.s && typeof parsed.s === "object"
        ? parsed.s
        : {};

    Object.keys(rawStatuses).forEach(function (rawKey) {
      const val = rawStatuses[rawKey];
      if (val && typeof val === "object" && !Array.isArray(val) && tileById[rawKey]) {
        Object.keys(val).forEach(function (pid) {
          const st = val[pid];
          if (VALID_ARB_STATUSES[st]) {
            clean.statuses[profileKey(rawKey, pid)] = st;
          }
        });
        return;
      }
      let tid = null;
      let pid = null;
      if (rawKey.indexOf(":") !== -1) {
        const parts = rawKey.split(":");
        tid = parts[0];
        pid = parts[1];
      } else if (rawKey.indexOf("_") !== -1) {
        const parts = rawKey.split("_");
        tid = parts[0];
        pid = parts[1];
      }
      if (tid && pid && tileById[tid] && VALID_ARB_STATUSES[val]) {
        const hasProf = tileById[tid].profiles.some(function (pr) {
          return pr.profile_id === pid;
        });
        if (hasProf) {
          clean.statuses[profileKey(tid, pid)] = val;
        }
      }
    });

    // Enforce at most one "locked" per tile
    DATA.tiles.forEach(function (tile) {
      let seenLocked = false;
      tile.profiles.forEach(function (pr) {
        const k = profileKey(tile.tile_id, pr.profile_id);
        if (clean.statuses[k] === "locked") {
          if (seenLocked) {
            delete clean.statuses[k];
          } else {
            seenLocked = true;
          }
        }
      });
    });

    const rawNotes =
      parsed.notes && typeof parsed.notes === "object"
        ? parsed.notes
        : parsed.n && typeof parsed.n === "object"
        ? parsed.n
        : {};

    Object.keys(rawNotes).forEach(function (tid) {
      if (tileById[tid] && typeof rawNotes[tid] === "string" && rawNotes[tid].trim()) {
        clean.notes[tid] = rawNotes[tid];
      }
    });

    const candTile =
      typeof parsed.currentTileId === "string"
        ? parsed.currentTileId
        : typeof parsed.c === "string"
        ? parsed.c
        : "G1";
    clean.currentTileId = tileById[candTile] ? candTile : "G1";
    return clean;
  }

  function loadArbitrations() {
    try {
      const raw = window.localStorage.getItem(STORAGE_KEY);
      if (!raw) return { statuses: {}, notes: {}, currentTileId: "G1" };
      return normalizeArbPayload(JSON.parse(raw));
    } catch (_err) {
      return { statuses: {}, notes: {}, currentTileId: "G1" };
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
    if (VALID_ARB_STATUSES[st]) return st;
    return "open";
  }

  function setProfileStatus(tileId, profileId, status) {
    const tile = tileById[tileId];
    if (!tile) return "open";
    if (status === "locked") {
      tile.profiles.forEach(function (pr) {
        if (pr.profile_id !== profileId) {
          const k = profileKey(tileId, pr.profile_id);
          if (arbState.statuses[k] === "locked") {
            delete arbState.statuses[k];
          }
        }
      });
    }
    const key = profileKey(tileId, profileId);
    if (!VALID_ARB_STATUSES[status]) {
      delete arbState.statuses[key];
    } else {
      arbState.statuses[key] = status;
    }
    saveArbitrations();
    updateHeaderCounts();
    return getProfileStatus(tileId, profileId);
  }

  function toggleProfileStatus(tileId, profileId, targetStatus) {
    const cur = getProfileStatus(tileId, profileId);
    const next = cur === targetStatus ? "open" : targetStatus;
    return setProfileStatus(tileId, profileId, next);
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

  function getReworkProfileIds(tileId) {
    const tile = tileById[tileId];
    if (!tile) return [];
    return tile.profiles
      .filter(function (pr) {
        return getProfileStatus(tileId, pr.profile_id) === "rework";
      })
      .map(function (pr) {
        return pr.profile_id;
      });
  }

  function getDefaultProfileId(tileId) {
    const locked = getLockedProfileId(tileId);
    if (locked) return locked;
    const reworks = getReworkProfileIds(tileId);
    if (reworks.length > 0) return reworks[0];
    return "A";
  }

  function isTileAllDiscarded(tile) {
    return tile.profiles.every(function (pr) {
      return getProfileStatus(tile.tile_id, pr.profile_id) === "discarded";
    });
  }

  function isTileUntranched(tile) {
    const hasLock = !!getLockedProfileId(tile.tile_id);
    const hasRework = getReworkProfileIds(tile.tile_id).length > 0;
    return (!hasLock && !hasRework) || isTileAllDiscarded(tile);
  }

  function computeArbSummary() {
    let tilesLocked = 0;
    let tilesRework = 0;
    let tilesOpen = 0;
    let varLocked = 0;
    let varRework = 0;
    let varOpen = 0;
    let varDiscarded = 0;
    const alertTiles = [];

    DATA.tiles.forEach(function (tile) {
      let hasLocked = false;
      let hasRework = false;
      let allDisc = true;
      tile.profiles.forEach(function (pr) {
        const s = getProfileStatus(tile.tile_id, pr.profile_id);
        if (s === "locked") {
          varLocked += 1;
          hasLocked = true;
          allDisc = false;
        } else if (s === "rework") {
          varRework += 1;
          hasRework = true;
          allDisc = false;
        } else if (s === "discarded") {
          varDiscarded += 1;
        } else {
          varOpen += 1;
          allDisc = false;
        }
      });
      if (allDisc) {
        alertTiles.push(tile.tile_id);
      } else if (hasLocked) {
        tilesLocked += 1;
      } else if (hasRework) {
        tilesRework += 1;
      } else {
        tilesOpen += 1;
      }
    });

    return {
      tilesLocked: tilesLocked,
      tilesRework: tilesRework,
      tilesOpen: tilesOpen,
      varLocked: varLocked,
      varRework: varRework,
      varOpen: varOpen,
      varDiscarded: varDiscarded,
      alertTiles: alertTiles
    };
  }

  function updateHeaderCounts() {
    const s = computeArbSummary();
    const total = Math.max(1, DATA.tiles.length);
    const arbPill = document.getElementById("meta-arb-pill");
    if (arbPill) {
      let txt =
        "★ " +
        s.tilesLocked +
        " retenue" +
        (s.tilesLocked > 1 ? "s" : "") +
        " · 🛠 " +
        s.tilesRework +
        " à retravailler · " +
        s.tilesOpen +
        " ouverte" +
        (s.tilesOpen > 1 ? "s" : "") +
        " / " +
        DATA.tiles.length;
      if (s.alertTiles.length > 0) {
        arbPill.className = "meta-pill meta-pill-danger";
        txt += " · ⚠ " + s.alertTiles.length + " alerte(s)";
      } else {
        arbPill.className = "meta-pill meta-pill-accent";
      }
      arbPill.textContent = txt;
    }

    const bar = document.getElementById("meta-progress-bar");
    if (bar) {
      const segL = bar.querySelector(".seg-locked");
      const segR = bar.querySelector(".seg-rework");
      const segA = bar.querySelector(".seg-alert");
      if (segL) segL.style.width = ((100 * s.tilesLocked) / total).toFixed(1) + "%";
      if (segR) segR.style.width = ((100 * s.tilesRework) / total).toFixed(1) + "%";
      if (segA) {
        segA.style.width = ((100 * s.alertTiles.length) / total).toFixed(1) + "%";
      }
    }
  }

  // App UI State
  const uiState = {
    activeTab: "trancher",
    openDrawers: {},
    trancher: {
      groupMode: "piles",
      filter: "ALL",
      highlightNoteForTile: null,
      focusNoteOnce: false,
      confirmResetUntil: 0,
      resetTimerId: null
    },
    exp: {
      lot: "ALL",
      peuple: "ALL",
      peupleMode: "frontiers",
      famille: "ALL",
      nature: "ALL",
      verdict: "ALL",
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

  function renderGaugeBars(level) {
    const lvl = Math.max(0, Math.min(3, Number(level || 0)));
    let bars = "";
    for (let i = 1; i <= 3; i += 1) {
      bars += '<span class="gauge-bar' + (i <= lvl ? " is-on" : "") + '"></span>';
    }
    return '<span class="gauge-bars lvl-' + lvl + '" aria-hidden="true">' + bars + "</span>";
  }

  function renderDetailedNumbersDrawer(tile, prof, drawerId) {
    const m = prof.metrics;
    if (!m) return "";
    const isOpen = !!uiState.openDrawers[drawerId];
    const ciTxt = Array.isArray(m.ci95)
      ? "[" + fmtFr(m.ci95[0], 2, true) + " ; " + fmtFr(m.ci95[1], 2, true) + " pt]"
      : "—";
    const builtRate =
      m.eco_built_rate !== undefined && m.eco_built_rate !== null
        ? m.eco_built_rate
        : m.built_rate;
    const meanTurn =
      m.eco_mean_build_turn !== undefined && m.eco_mean_build_turn !== null
        ? m.eco_mean_build_turn
        : m.mean_build_turn;
    const matActs =
      m.material_acts_per_game !== undefined && m.material_acts_per_game !== null
        ? m.material_acts_per_game
        : m.acts_per_game;
    const rooted =
      m.rooted_rate !== undefined && m.rooted_rate !== null
        ? m.rooted_rate
        : m.eco_rooted_rate;

    const rows = [
      [
        "Écart vs tuile étalon (vraie fin)",
        fmtFr(m.delta_vs_etalon_pct, 2, true) + " pt · IC95 " + ciTxt
      ],
      [
        "Écart à l'horizon Tour 7",
        m.delta_t7_pct !== undefined && m.delta_t7_pct !== null
          ? fmtFr(m.delta_t7_pct, 2, true) + " pt"
          : "—"
      ],
      [
        "Contraste interne entre variantes",
        tile.internal_contrast_pt !== undefined && tile.internal_contrast_pt !== null
          ? fmtFr(tile.internal_contrast_pt, 2) + " pt d'amplitude sur cette tuile"
          : "—"
      ],
      [
        "Construction (% et tour moyen)",
        fmtFr(builtRate, 1) +
          " % des parties" +
          (meanTurn !== undefined && meanTurn !== null
            ? " · vers le tour " + fmtFr(meanTurn, 2)
            : "")
      ],
      ["Effets matériels par partie", fmtFr(matActs, 2) + " / partie"],
      ["Taux d'enracinement", fmtFr(rooted, 1) + " %"],
      [
        "Valeur de décision (bifurcations)",
        m.vlp_pt !== undefined && m.vlp_pt !== null
          ? fmtFr(m.vlp_pt, 2) + " pt"
          : "—"
      ],
      [
        "Placements muets modifiés",
        m.silent_agency_pct !== undefined && m.silent_agency_pct !== null
          ? fmtFr(m.silent_agency_pct, 1) + " %"
          : "—"
      ]
    ];

    if (prof.nature === "TWIST") {
      rows.push([
        "Twist vécu à temps",
        m.tve_profile_pct !== undefined && m.tve_profile_pct !== null
          ? fmtFr(m.tve_profile_pct, 1) + " %"
          : "Non mesuré"
      ]);
    }

    rows.push([
      "Impact arrêts BGA / tour",
      fmtFr(m.delta_bga_pt, 2, true) + " arrêt / tour"
    ]);

    const listHtml = rows
      .map(function (r) {
        return (
          "<li><span>" +
          escapeHtml(r[0]) +
          "</span><strong>" +
          escapeHtml(r[1]) +
          "</strong></li>"
        );
      })
      .join("");

    return (
      '<details class="chiffres-drawer" data-drawer-id="' +
      escapeHtml(drawerId) +
      '"' +
      (isOpen ? " open" : "") +
      ">" +
      "<summary>Chiffres détaillés de la campagne</summary>" +
      '<ul class="chiffres-list">' +
      listHtml +
      "</ul></details>"
    );
  }

  function renderBoussoleHtml(tile, prof, drawerId) {
    const ed = prof.editorial;
    if (!prof.metrics || !ed) {
      return (
        '<div class="boussole-box">' +
        '<div class="metrics-cartouche">' +
        "<strong>Boussole d'Auteur :</strong> <em>En attente du tir complet (Passe 3ter)</em> · " +
        "Protocole : <code>" +
        escapeHtml(DATA.scanner_protocol.solo_background) +
        "</code> (" +
        DATA.scanner_protocol.frontier_pairs_count +
        " paires 2×2)" +
        "</div></div>"
      );
    }

    const thinkControl =
      ed.think_level === -1
        ? '<span class="gauge-question" title="À éprouver entre joueurs humains">?</span>'
        : renderGaugeBars(ed.think_level);

    const bgaWarnHtml = ed.bga_warning
      ? '<div class="bga-warn-pill">⏱ ' + escapeHtml(ed.bga_warning) + "</div>"
      : "";

    const allianceHtml = ed.alliance_text
      ? '<div class="alliance-pill">🤝 ' + escapeHtml(ed.alliance_text) + "</div>"
      : "";

    return (
      '<div class="boussole-box">' +
      '<div class="boussole-verdict-row">' +
      '<span class="verdict-badge verdict-' +
      escapeHtml(ed.verdict_key) +
      '">' +
      escapeHtml(ed.verdict_label) +
      "</span>" +
      '<p class="boussole-why">' +
      escapeHtml(ed.why) +
      "</p>" +
      "</div>" +
      '<div class="boussole-gauges">' +
      '<div class="boussole-repere">' +
      '<div class="repere-title">Agit en partie ?</div>' +
      '<div class="repere-body">' +
      '<div class="repere-top"><strong class="repere-val">' +
      escapeHtml(ed.presence_label) +
      "</strong>" +
      renderGaugeBars(ed.presence_level) +
      "</div>" +
      '<div class="repere-sub">' +
      escapeHtml(ed.presence_detail) +
      "</div></div></div>" +
      '<div class="boussole-repere">' +
      '<div class="repere-title">Fait réfléchir ?</div>' +
      '<div class="repere-body">' +
      '<div class="repere-top"><strong class="repere-val">' +
      escapeHtml(ed.think_label) +
      "</strong>" +
      thinkControl +
      "</div>" +
      '<div class="repere-sub">' +
      escapeHtml(ed.think_detail) +
      "</div></div></div>" +
      '<div class="boussole-repere">' +
      '<div class="repere-title">Équilibre</div>' +
      '<div class="repere-body">' +
      '<div class="repere-top"><strong class="repere-val">' +
      escapeHtml(ed.balance_label) +
      "</strong></div>" +
      '<div class="balance-track" title="Axe centré sur [-5 ; +5 pt] · plage verte centrale [-1 ; +1 pt]">' +
      '<span class="balance-green-zone"></span>' +
      '<span class="balance-zero-tick"></span>' +
      '<span class="balance-thumb tone-' +
      escapeHtml(ed.balance_tone) +
      '" style="left:' +
      escapeHtml(ed.balance_pos_pct) +
      '%"></span>' +
      "</div>" +
      '<div class="repere-sub">' +
      escapeHtml(ed.balance_detail) +
      "</div></div></div>" +
      "</div>" +
      bgaWarnHtml +
      allianceHtml +
      renderDetailedNumbersDrawer(tile, prof, drawerId) +
      "</div>"
    );
  }

  function renderArbButtonsHtml(tileId, profileId, large) {
    const st = getProfileStatus(tileId, profileId);
    const clsBase = large ? "tr-arb-btn" : "arb-btn";
    return (
      '<div class="' +
      (large ? "tr-var-actions" : "arb-btn-group") +
      '">' +
      '<button type="button" class="' +
      clsBase +
      (st === "locked" ? " is-locked" : "") +
      '" data-arb-tile="' +
      escapeHtml(tileId) +
      '" data-arb-prof="' +
      escapeHtml(profileId) +
      '" data-arb-val="locked">' +
      (st === "locked" ? "★ Retenue" : "★ Retenir") +
      "</button>" +
      '<button type="button" class="' +
      clsBase +
      (st === "rework" ? " is-rework" : "") +
      '" data-arb-tile="' +
      escapeHtml(tileId) +
      '" data-arb-prof="' +
      escapeHtml(profileId) +
      '" data-arb-val="rework">🛠 À retravailler</button>' +
      '<button type="button" class="' +
      clsBase +
      (st === "discarded" ? " is-discarded" : "") +
      '" data-arb-tile="' +
      escapeHtml(tileId) +
      '" data-arb-prof="' +
      escapeHtml(profileId) +
      '" data-arb-val="discarded">' +
      (st === "discarded" ? "✕ Écartée" : "✕ Écarter") +
      "</button>" +
      "</div>"
    );
  }

  function renderProfileBadgesHtml(tile, prof, includeFam) {
    const natureLabel =
      prof.nature === "BRIQUE" ? "Brique de moteur" : "Twist singulier";
    const winLabel = WINDOW_LABELS[prof.window_tag] || prof.window_tag;
    let badges = includeFam
      ? '<span class="badge badge-fam-' +
        escapeHtml(tile.famille) +
        '">' +
        escapeHtml(FAM_LABELS[tile.famille] || tile.famille) +
        "</span>"
      : "";
    badges +=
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
    return badges;
  }

  // ==================== ONGLET 1 : TRANCHER LES 30 TUILES ====================
  function getTrancherOrderedGroups() {
    const mode = uiState.trancher.groupMode;
    if (mode === "peuple") {
      return DATA.order_families.map(function (pCode) {
        const meta = DATA.peuples_meta[pCode];
        return {
          key: "peuple-" + pCode,
          title: meta.name + " (5 tuiles gouvernées)",
          subtitle: meta.family + " · " + meta.asset,
          tiles: DATA.tiles.filter(function (t) {
            return t.gouverneur === pCode;
          })
        };
      });
    }
    if (mode === "lot") {
      return DATA.lots.map(function (lotObj) {
        return {
          key: "lot-" + lotObj.lot,
          title: "Lot " + lotObj.lot + " — " + lotObj.title,
          subtitle: lotObj.subtitle,
          tiles: DATA.tiles.filter(function (t) {
            return Number(t.lot) === Number(lotObj.lot);
          })
        };
      });
    }

    // Mode par defaut : 4 piles par facilite de choix
    const pilesMeta =
      Array.isArray(DATA.editorial_piles_meta) &&
      DATA.editorial_piles_meta.length > 0
        ? DATA.editorial_piles_meta
        : [
            {
              key: "clair",
              title: "1. Une piste se détache",
              subtitle: "Choix rapide à confirmer."
            },
            {
              key: "gouts",
              title: "2. À départager selon votre goût",
              subtitle: "Au moins deux pistes solides."
            },
            {
              key: "table_ou_bridee",
              title: "3. Pistes humaines ou idées bridées à sauver",
              subtitle: "À tester autour de la table ou assouplir."
            },
            {
              key: "revoir",
              title: "4. Variantes sobres ou en retrait",
              subtitle: "À retoucher ou départager selon votre envie."
            }
          ];

    const groups = pilesMeta.map(function (pm) {
      return {
        key: pm.key,
        title: pm.title,
        subtitle: pm.subtitle,
        tiles: DATA.tiles.filter(function (t) {
          return (t.editorial_pile || "revoir") === pm.key;
        })
      };
    });
    return groups.filter(function (g) {
      return g.tiles.length > 0;
    });
  }

  function getTrancherFlatOrder() {
    const out = [];
    getTrancherOrderedGroups().forEach(function (g) {
      g.tiles.forEach(function (t) {
        out.push(t);
      });
    });
    return out;
  }

  function getCurrentTile() {
    const tid = arbState.currentTileId;
    return tileById[tid] || DATA.tiles[0];
  }

  function setCurrentTile(tileId, shouldScroll) {
    if (!tileById[tileId]) return;
    arbState.currentTileId = tileId;
    uiState.trancher.highlightNoteForTile = null;
    uiState.trancher.focusNoteOnce = false;
    saveArbitrations();
    renderTrancher();
    if (shouldScroll) {
      const zoneA = document.getElementById("trancher-zone-a");
      if (zoneA && zoneA.scrollIntoView) {
        zoneA.scrollIntoView({ behavior: "smooth", block: "start" });
      }
    }
  }

  function moveCurrentTile(delta) {
    const flat = getTrancherFlatOrder();
    if (flat.length === 0) return;
    const curId = getCurrentTile().tile_id;
    let idx = flat.findIndex(function (t) {
      return t.tile_id === curId;
    });
    if (idx === -1) idx = 0;
    const nextIdx = (idx + delta + flat.length) % flat.length;
    setCurrentTile(flat[nextIdx].tile_id, false);
  }

  function jumpToNextUntranched() {
    const flat = getTrancherFlatOrder();
    if (flat.length === 0) return;
    const curId = getCurrentTile().tile_id;
    let startIdx = flat.findIndex(function (t) {
      return t.tile_id === curId;
    });
    if (startIdx === -1) startIdx = 0;
    for (let step = 1; step <= flat.length; step += 1) {
      const cand = flat[(startIdx + step) % flat.length];
      if (isTileUntranched(cand)) {
        setCurrentTile(cand.tile_id, true);
        return;
      }
    }
    showTrancherFeedback(
      "Toutes les 30 tuiles ont déjà un choix ★ Retenue ou 🛠 À retravailler."
    );
  }

  function renderTriggersInline(tile) {
    if (tile.famille === "GARDIEN") {
      return (
        '<span class="tr-triggers-inline">' +
        tile.triggers
          .map(function (tr, idx) {
            return (
              '<span class="trig-strip trig-' +
              escapeHtml(tr) +
              '">' +
              (idx === 0 ? "1er : " : "2e : ") +
              escapeHtml(TRIG_LABELS[tr] || tr) +
              "</span>"
            );
          })
          .join("") +
        "</span>"
      );
    }
    if (tile.famille === "REVE") {
      return '<span class="tr-triggers-inline"><span class="trig-strip trig-REVE">Piste des Tactiques 6 → 1</span></span>';
    }
    return '<span class="tr-triggers-inline"><span class="trig-strip trig-NID">Forêt (parcelle sans Nid)</span></span>';
  }

  function renderTrancherZoneA() {
    const zoneA = document.getElementById("trancher-zone-a");
    if (!zoneA) return;
    const tile = getCurrentTile();
    const tid = tile.tile_id;
    const flat = getTrancherFlatOrder();
    const flatIdx = flat.findIndex(function (t) {
      return t.tile_id === tid;
    });
    const posLabel = (flatIdx >= 0 ? flatIdx + 1 : 1) + " / " + flat.length;
    const allDisc = isTileAllDiscarded(tile);
    const questionText =
      tile.question || (DATA.tile_questions && DATA.tile_questions[tid]) || "";
    const adviceText =
      tile.editorial_advice ||
      "Comparez le texte complet des variantes côte à côte.";
    const noteVal = arbState.notes[tid] || "";
    const isHighlighted = uiState.trancher.highlightNoteForTile === tid;

    const alertHtml = allDisc
      ? '<div class="wb-alert-banner">⚠ Alerte : toutes les variantes de ' +
        escapeHtml(tid + " (" + tile.name + ")") +
        " sont marquées ✕ Écartée ! Rétablissez au moins une piste ou utilisez 🛠 À retravailler.</div>"
      : "";

    const variantsHtml = tile.profiles
      .map(function (pr) {
        const st = getProfileStatus(tid, pr.profile_id);
        const stCls =
          st === "locked"
            ? " is-locked"
            : st === "rework"
            ? " is-rework"
            : st === "discarded"
            ? " is-discarded"
            : "";
        const kickerRole =
          pr.nature === "BRIQUE" ? "Brique de moteur" : "Twist singulier";
        const drawerId = "tr:" + tid + ":" + pr.profile_id;

        return (
          '<article class="trancher-variant-card' +
          stCls +
          '">' +
          '<div class="trancher-variant-body">' +
          '<div class="tr-var-head">' +
          '<div class="tr-var-kicker-row">' +
          '<span class="tr-var-kicker">Variante ' +
          escapeHtml(pr.profile_id) +
          " · " +
          escapeHtml(kickerRole) +
          "</span>" +
          '<span class="tile-id-tag">' +
          escapeHtml(tid + ":" + pr.profile_id) +
          "</span>" +
          "</div>" +
          '<h3 class="tr-var-title">' +
          escapeHtml(pr.title) +
          "</h3>" +
          '<div class="grande-carte-badges">' +
          renderProfileBadgesHtml(tile, pr, false) +
          "</div>" +
          '<div class="tr-var-minisum">' +
          escapeHtml(pr.mini_summary) +
          "</div>" +
          "</div>" +
          '<p class="tr-var-rule">' +
          formatRuleText(pr.rule_text) +
          "</p>" +
          renderBoussoleHtml(tile, pr, drawerId) +
          "</div>" +
          renderArbButtonsHtml(tid, pr.profile_id, true) +
          "</article>"
        );
      })
      .join("");

    zoneA.innerHTML =
      alertHtml +
      '<div class="tr-fiche-top">' +
      '<div class="tr-fiche-main-id">' +
      '<div class="tr-identity-line">' +
      '<span class="tile-id-tag">' +
      escapeHtml(tid) +
      "</span>" +
      "<span>Lot " +
      escapeHtml(tile.lot) +
      " · Frontière " +
      escapeHtml(tile.frontier_id) +
      "</span>" +
      peupleBadge(tile.gouverneur, true) +
      "<span>▸</span>" +
      peupleBadge(tile.voisin, true) +
      renderTriggersInline(tile) +
      "</div>" +
      '<div class="tr-fiche-title-row">' +
      '<h2 class="tr-fiche-title">' +
      escapeHtml(tile.name) +
      "</h2>" +
      '<div class="tr-nav-controls">' +
      '<button type="button" class="ui-btn ui-btn-secondary" id="tr-prev-btn">← Précédente</button>' +
      '<span class="tr-nav-counter">' +
      escapeHtml(posLabel) +
      "</span>" +
      '<button type="button" class="ui-btn ui-btn-secondary" id="tr-next-btn">Suivante →</button>' +
      '<button type="button" class="ui-btn ui-btn-primary" id="tr-next-open-btn">Suivante à trancher ⏭</button>' +
      "</div>" +
      "</div>" +
      '<p class="tr-fiche-question">' +
      escapeHtml(questionText) +
      "</p>" +
      "</div>" +
      '<div class="tr-repousse-compact" title="Verso Repousse">' +
      '<div class="repousse-motif-pill">REPOUSSE ' +
      escapeHtml(tile.repousse_motif) +
      "</div>" +
      renderRepousseArrowsSvg(tile) +
      '<div class="repousse-legend">' +
      escapeHtml(repousseLegendText(tile)) +
      "</div>" +
      "</div>" +
      "</div>" +
      '<div class="tr-advice-banner"><strong>Conseil synthétique :</strong> ' +
      escapeHtml(adviceText) +
      "</div>" +
      '<div class="tr-variants-grid">' +
      variantsHtml +
      "</div>" +
      '<div class="tr-note-panel' +
      (isHighlighted ? " is-highlighted" : "") +
      '">' +
      '<label class="filter-label" for="trancher-note-input">Note d\'auteur pour ' +
      escapeHtml(tid + " · " + tile.name) +
      "</label>" +
      '<textarea id="trancher-note-input" class="ui-textarea" rows="2" data-tr-note="' +
      escapeHtml(tid) +
      '" placeholder="Précisez votre intention, le texte à retoucher ou le motif de votre choix (sauvegarde instantanée)...">' +
      escapeHtml(noteVal) +
      "</textarea>" +
      "</div>";

    if (uiState.trancher.focusNoteOnce) {
      uiState.trancher.focusNoteOnce = false;
      const ta = document.getElementById("trancher-note-input");
      if (ta) {
        ta.focus();
      }
    }
  }

  function tileMatchesMapFilter(tile) {
    const f = uiState.trancher.filter;
    if (f === "ALL") return true;
    const hasLock = !!getLockedProfileId(tile.tile_id);
    const hasRework = getReworkProfileIds(tile.tile_id).length > 0;
    const allDisc = isTileAllDiscarded(tile);
    if (f === "ALERTS") return allDisc;
    if (f === "LOCKED") return hasLock;
    if (f === "REWORK") return hasRework;
    if (f === "TO_DECIDE") return !hasLock && !hasRework && !allDisc;
    return true;
  }

  function renderTrancherZoneB() {
    document
      .querySelectorAll("#tr-group-mode [data-tr-group]")
      .forEach(function (btn) {
        btn.classList.toggle(
          "is-active",
          btn.getAttribute("data-tr-group") === uiState.trancher.groupMode
        );
      });

    const s = computeArbSummary();
    const filterItems = [
      { val: "ALL", label: "Toutes (" + DATA.tiles.length + ")" },
      { val: "TO_DECIDE", label: "À trancher (" + s.tilesOpen + ")" },
      { val: "REWORK", label: "À retravailler (" + s.tilesRework + ")" },
      { val: "LOCKED", label: "Retenues (" + s.tilesLocked + ")" },
      { val: "ALERTS", label: "Alertes (" + s.alertTiles.length + ")" }
    ];
    const filterEl = document.getElementById("tr-filter-chips");
    if (filterEl) {
      filterEl.innerHTML = filterItems
        .map(function (it) {
          return (
            '<button type="button" class="chip-btn' +
            (uiState.trancher.filter === it.val ? " is-active" : "") +
            '" data-tr-filter="' +
            escapeHtml(it.val) +
            '">' +
            escapeHtml(it.label) +
            "</button>"
          );
        })
        .join("");
    }

    const groups = getTrancherOrderedGroups();
    const curId = getCurrentTile().tile_id;
    const mapEl = document.getElementById("tr-map-content");
    if (!mapEl) return;

    let html = "";
    groups.forEach(function (grp) {
      const visibleTiles = grp.tiles.filter(tileMatchesMapFilter);
      if (visibleTiles.length === 0) return;

      const rowsHtml = visibleTiles
        .map(function (tile) {
          const tid = tile.tile_id;
          const isCur = tid === curId;
          const allDisc = isTileAllDiscarded(tile);
          const hasNote = !!(arbState.notes[tid] && arbState.notes[tid].trim());

          const pillsHtml = tile.profiles
            .map(function (pr) {
              const st = getProfileStatus(tid, pr.profile_id);
              const vKey =
                pr.editorial && pr.editorial.verdict_key
                  ? pr.editorial.verdict_key
                  : "retrait";
              const stCls = st !== "open" ? " st-" + st : "";
              const mark =
                st === "locked"
                  ? "★"
                  : st === "rework"
                  ? "🛠"
                  : st === "discarded"
                  ? "✕"
                  : "";
              return (
                '<span class="var-square-pill vp-' +
                escapeHtml(vKey) +
                stCls +
                '" title="' +
                escapeHtml(pr.profile_id + " · " + pr.title) +
                '">' +
                escapeHtml((mark ? mark + " " : "") + pr.profile_id) +
                "</span>"
              );
            })
            .join("");

          return (
            '<button type="button" class="tile-map-row' +
            (isCur ? " is-current" : "") +
            (allDisc ? " is-alert" : "") +
            '" data-select-tile="' +
            escapeHtml(tid) +
            '">' +
            '<span class="tile-map-left">' +
            '<span class="tile-id-tag">' +
            escapeHtml(tid) +
            "</span>" +
            peupleBadge(tile.gouverneur, false) +
            peupleBadge(tile.voisin, false) +
            '<span class="tile-map-name">' +
            escapeHtml(tile.name) +
            "</span>" +
            (hasNote
              ? '<span class="tile-map-note-flag" title="Note enregistrée">📝</span>'
              : "") +
            "</span>" +
            '<span class="tile-map-pills">' +
            pillsHtml +
            "</span>" +
            "</button>"
          );
        })
        .join("");

      html +=
        '<div class="tr-pile-group">' +
        '<div class="tr-pile-head">' +
        "<h3>" +
        escapeHtml(grp.title) +
        " (" +
        visibleTiles.length +
        ")</h3>" +
        "<span>" +
        escapeHtml(grp.subtitle) +
        "</span>" +
        "</div>" +
        '<div class="tr-pile-rows">' +
        rowsHtml +
        "</div></div>";
    });

    if (!html) {
      html =
        '<div class="panel-sub">Aucune tuile ne correspond à ce filtre rapide.</div>';
    }
    mapEl.innerHTML = html;
  }

  function renderTrancherZoneC() {
    const s = computeArbSummary();
    const el = document.getElementById("tr-dashboard-stats");
    if (el) {
      el.innerHTML =
        '<span class="meta-pill meta-pill-accent">★ ' +
        s.tilesLocked +
        " / " +
        DATA.tiles.length +
        " tuiles retenues</span>" +
        '<span class="meta-pill">🛠 ' +
        s.tilesRework +
        " tuiles à retravailler (" +
        s.varRework +
        " variantes)</span>" +
        '<span class="meta-pill">✓ ' +
        s.tilesOpen +
        " tuiles ouvertes à l'optimiseur (" +
        s.varOpen +
        " variantes)</span>" +
        '<span class="meta-pill">✕ ' +
        s.varDiscarded +
        " variantes écartées</span>" +
        (s.alertTiles.length > 0
          ? '<span class="meta-pill meta-pill-danger">⚠ ' +
            s.alertTiles.length +
            " alerte(s) : " +
            escapeHtml(s.alertTiles.join(", ")) +
            "</span>"
          : '<span class="diag-badge-ok">0 alerte de tuile vide</span>');
    }
  }

  function getPasse4BLockedMap() {
    if (DATA.catalogs_4b && DATA.catalogs_4b.locked_21) {
      return DATA.catalogs_4b.locked_21;
    }
    return PASSE_4B_LOCKED_21;
  }

  function getPasse4BReopenedMap() {
    if (
      DATA.catalogs_4b &&
      DATA.catalogs_4b.cercle_1_options &&
      DATA.catalogs_4b.cercle_2_options
    ) {
      return Object.assign(
        {},
        DATA.catalogs_4b.cercle_1_options,
        DATA.catalogs_4b.cercle_2_options
      );
    }
    return PASSE_4B_REOPENED_9_OPTIONS;
  }

  function applyPasse4BFrame() {
    const locked21 = getPasse4BLockedMap();
    const reopened9 = getPasse4BReopenedMap();
    arbState.statuses = {};
    DATA.tiles.forEach(function (tile) {
      const tid = tile.tile_id;
      if (locked21[tid]) {
        const pid = locked21[tid];
        arbState.statuses[profileKey(tid, pid)] = "locked";
        uiState.sim.profileByTile[tid] = pid;
        uiState.exp.activeProfileByTile[tid] = pid;
      } else if (reopened9[tid]) {
        const allowed = reopened9[tid];
        tile.profiles.forEach(function (pr) {
          if (allowed.indexOf(pr.profile_id) === -1) {
            arbState.statuses[profileKey(tid, pr.profile_id)] = "discarded";
          }
        });
        uiState.sim.profileByTile[tid] = allowed[0];
        uiState.exp.activeProfileByTile[tid] = allowed[0];
      }
    });
    saveArbitrations();
    updateHeaderCounts();
    renderTrancher();
    showTrancherFeedback(
      "Cadre Passe 4B chargé : 21 tuiles retenues (★) et 9 tuiles réouvertes (19 variantes actives)."
    );
  }

  function loadFinalistInSimulator(idx) {
    const cat4b = DATA.catalogs_4b;
    if (!cat4b || !Array.isArray(cat4b.finalists) || !cat4b.finalists[idx]) return;
    const finalist = cat4b.finalists[idx];
    const t30 = finalist.tiles_30 || {};
    Object.keys(t30).forEach(function (tid) {
      uiState.sim.profileByTile[tid] = t30[tid];
    });
    switchTab("simulator");
  }

  function applySealedCatalogV9(fromTab) {
    const sealed = DATA.sealed_catalog_v9;
    if (!sealed || !sealed.tiles) return;
    const t30 = sealed.tiles;
    arbState.statuses = {};
    DATA.tiles.forEach(function (tile) {
      const tid = tile.tile_id;
      const pid = t30[tid];
      if (pid) {
        arbState.statuses[profileKey(tid, pid)] = "locked";
        uiState.sim.profileByTile[tid] = pid;
        uiState.exp.activeProfileByTile[tid] = pid;
      }
    });
    saveArbitrations();
    updateHeaderCounts();
    if (fromTab === "simulator") {
      renderSimulator();
    } else {
      renderTrancher();
      showTrancherFeedback(
        "Catalogue Scellé V9 chargé : 30 variantes officielles retenues (★) et appliquées au simulateur."
      );
    }
  }

  function loadSealedCatalogInSimulator() {
    const sealed = DATA.sealed_catalog_v9;
    if (!sealed || !sealed.tiles) return;
    const t30 = sealed.tiles;
    Object.keys(t30).forEach(function (tid) {
      uiState.sim.profileByTile[tid] = t30[tid];
    });
    switchTab("simulator");
  }

  function retainFinalistInArb(idx) {
    const cat4b = DATA.catalogs_4b;
    if (!cat4b || !Array.isArray(cat4b.finalists) || !cat4b.finalists[idx]) return;
    const finalist = cat4b.finalists[idx];
    const t30 = finalist.tiles_30 || {};
    arbState.statuses = {};
    DATA.tiles.forEach(function (tile) {
      const tid = tile.tile_id;
      const pid = t30[tid];
      if (pid) {
        arbState.statuses[profileKey(tid, pid)] = "locked";
        uiState.sim.profileByTile[tid] = pid;
        uiState.exp.activeProfileByTile[tid] = pid;
      }
    });
    saveArbitrations();
    updateHeaderCounts();
    renderTrancher();
    showTrancherFeedback(
      "30 variantes retenues (★) depuis « " +
        finalist.title +
        " ». Vous pouvez ajuster 1 ou 2 tuiles puis cliquer sur « Copier mes choix pour Gemini »."
    );
  }

  function renderTrancherCatalogs4B() {
    const container = document.getElementById("trancher-catalogs-4b");
    if (!container) return;
    const verif = DATA.verif_catalogue_scelle;
    const hasVerif = !!(
      verif &&
      typeof verif === "object" &&
      verif.difficulties &&
      verif.difficulties.NORMAL
    );
    const cat4b = DATA.catalogs_4b;
    const hasCat4b = !!(
      cat4b &&
      Array.isArray(cat4b.finalists) &&
      cat4b.finalists.length > 0
    );
    if (!hasVerif && !hasCat4b) {
      container.hidden = true;
      container.innerHTML = "";
      return;
    }
    container.hidden = false;

    let verifBannerHtml = "";
    if (hasVerif) {
      const diffs = verif.difficulties || {};
      const vDec = diffs.DECOUVERTE || {};
      const vNor = diffs.NORMAL || {};
      const vTen = diffs.TENDU || {};
      const vExp = diffs.EXPERT || {};
      const v2Arms = (verif.volet2 && verif.volet2.arms) || {};
      const rushEv = (v2Arms.S2_RUSH_EVEIL && v2Arms.S2_RUSH_EVEIL.eveil_pct);
      const rushSom = (v2Arms.S3_RUSH_SOMMEIL && v2Arms.S3_RUSH_SOMMEIL.sommeil_pct);
      const pil4 = (verif.volet3 && verif.volet3.piliers_4) || {};
      const pace6j =
        (vNor.bga_by_n && vNor.bga_by_n["6"]) !== undefined
          ? vNor.bga_by_n["6"]
          : vNor.bga_6j_p95;
      const rushPart =
        rushEv !== undefined && rushSom !== undefined
          ? " · Stratégie dédiée : Éveil " +
            fmtFr(rushEv, 1) +
            " % · Sommeil " +
            fmtFr(rushSom, 1) +
            " %"
          : "";
      const hasSealed = !!(DATA.sealed_catalog_v9 && DATA.sealed_catalog_v9.tiles);
      const bannerBtns = hasSealed
        ? '<div class="verif-scelle-actions">' +
          '<button type="button" class="ui-btn ui-btn-secondary" data-sealed-sim="1">Tester sur la Roue (Onglet 3)</button>' +
          '<button type="button" class="ui-btn ui-btn-primary" data-sealed-lock="1">Charger le Catalogue Scellé V9 (30 ★)</button>' +
          "</div>"
        : "";
      const min3pTxt = pil4.tve_3p_min_key
        ? " (" + escapeHtml(pil4.tve_3p_min_key) + ")"
        : "";
      const modePill = verif.fast_mode
        ? '<span class="meta-pill">Tir rapide de contrôle</span>'
        : '<span class="meta-pill meta-pill-accent">Certification complète · ' +
          escapeHtml(String(verif.games_total || "")) +
          " parties</span>";

      verifBannerHtml =
        '<div class="verif-scelle-banner">' +
        '<div class="verif-scelle-head">' +
        "<div>" +
        "<h2>Catalogue Scellé V9 — Bilan de Vérification Complet</h2>" +
        '<p class="panel-sub">Synthèse des 30 tuiles scellées (14 retournements, 16 briques, 5 lois continues) avant le réglage d\'horlogerie final.</p>' +
        "</div>" +
        modePill +
        "</div>" +
        '<div class="verif-scelle-grid">' +
        '<div class="verif-scelle-item">' +
        '<span class="verif-scelle-k">Survie sur les 4 difficultés</span>' +
        '<span class="verif-scelle-v">Découverte ' +
        escapeHtml(fmtFr(vDec.mean_ed_pct, 1)) +
        " % → Normal " +
        escapeHtml(fmtFr(vNor.mean_ed_pct, 1)) +
        " % → Tendu " +
        escapeHtml(fmtFr(vTen.mean_ed_pct, 1)) +
        " % → Expert " +
        escapeHtml(fmtFr(vExp.mean_ed_pct, 1)) +
        " %</span>" +
        "</div>" +
        '<div class="verif-scelle-item">' +
        '<span class="verif-scelle-k">20 % de parties les plus rudes (Normal)</span>' +
        '<span class="verif-scelle-v">' +
        escapeHtml(fmtFr(vNor.cvar20_games_pct, 1)) +
        " % des arbres sauvés en moyenne</span>" +
        "</div>" +
        '<div class="verif-scelle-item">' +
        '<span class="verif-scelle-k">Écart entre les 6 Peuples (Normal)</span>' +
        '<span class="verif-scelle-v">' +
        escapeHtml(fmtFr(vNor.spread_team_pt, 2)) +
        " pt d'amplitude max autour de la table</span>" +
        "</div>" +
        '<div class="verif-scelle-item">' +
        '<span class="verif-scelle-k">Tables à 3 joueurs vivant un twist à temps</span>' +
        '<span class="verif-scelle-v">Moyenne : ' +
        escapeHtml(fmtFr(pil4.tve_3p_mean_pct, 1)) +
        " % des trios · trio le plus sobre : " +
        escapeHtml(fmtFr(pil4.tve_3p_min_pct, 1)) +
        " %" +
        min3pTxt +
        "</span>" +
        "</div>" +
        '<div class="verif-scelle-item">' +
        '<span class="verif-scelle-k">Accès à L\'Éveil &amp; au Sommeil</span>' +
        '<span class="verif-scelle-v">Jeu courant : Éveil ' +
        escapeHtml(fmtFr(vNor.eveil_pct, 1)) +
        " % · Sommeil " +
        escapeHtml(fmtFr(vNor.sommeil_pct, 1)) +
        " %" +
        escapeHtml(rushPart) +
        "</span>" +
        "</div>" +
        '<div class="verif-scelle-item">' +
        '<span class="verif-scelle-k">Rythme sur Board Game Arena</span>' +
        '<span class="verif-scelle-v">' +
        escapeHtml(fmtFr(vNor.bga_pt_mean, 2)) +
        " arrêts/tour en moyenne · à 6 joueurs : " +
        escapeHtml(fmtFr(pace6j, 2)) +
        " arrêts/tour</span>" +
        "</div>" +
        "</div>" +
        bannerBtns +
        "</div>";
    }

    let cat4bHtml = "";
    if (hasCat4b) {
      const cardsHtml = cat4b.finalists
        .map(function (fin, idx) {
          const nc = fin.normal_cert || {};
          const d4 = fin.difficulties_4 || {};
          const doc = fin.doctrines || {};
          const cnt = fin.counts_nature || {};
          const diffs = Array.isArray(fin.diffs_vs_initial) ? fin.diffs_vs_initial : [];
          const diffHtml =
            diffs.length === 0
              ? '<span class="cat4b-ref-pill">0 échange · votre panel 25 + 5 de référence</span>'
              : '<div class="cat4b-diff-pills">' +
                diffs
                  .map(function (d) {
                    return (
                      '<button type="button" class="cat4b-diff-pill" data-cat4b-jump-tile="' +
                      escapeHtml(d.tile_id) +
                      '" title="Ouvrir la tuile ' +
                      escapeHtml(d.tile_id) +
                      ' en haut">' +
                      escapeHtml(
                        d.tile_id + " : " + d.from_profile + " → " + d.to_profile
                      ) +
                      "</button>"
                    );
                  })
                  .join("") +
                "</div>";

          const dDec = (d4.DECOUVERTE && d4.DECOUVERTE.mean_ed_pct) || 0;
          const dNor = (d4.NORMAL && d4.NORMAL.mean_ed_pct) || nc.mean_ed_pct || 0;
          const dTen = (d4.TENDU && d4.TENDU.mean_ed_pct) || 0;
          const dExp = (d4.EXPERT && d4.EXPERT.mean_ed_pct) || 0;
          const rushEv = (doc.RUSH_EVEIL && doc.RUSH_EVEIL.eveil_pct) || 0;
          const rushSom = (doc.RUSH_SOMMEIL && doc.RUSH_SOMMEIL.sommeil_pct) || 0;

          return (
            '<article class="cat4b-card is-rank-' +
            escapeHtml(String(fin.rank || idx + 1)) +
            '">' +
            "<div>" +
            '<div class="cat4b-card-top">' +
            '<h3 class="cat4b-card-title">' +
            escapeHtml(fin.title) +
            "</h3>" +
            '<span class="meta-pill">' +
            escapeHtml(fmtFr(fin.j_score, 1) + " / 100") +
            "</span>" +
            "</div>" +
            '<p class="cat4b-card-spirit">' +
            escapeHtml(fin.editorial_spirit || fin.subtitle || "") +
            "</p>" +
            diffHtml +
            '<ul class="cat4b-metrics-list">' +
            '<li><span class="cat4b-metric-k">Arbres sauvés en mode Normal</span>' +
            '<span class="cat4b-metric-v">Moyenne ' +
            escapeHtml(fmtFr(nc.mean_ed_pct, 1)) +
            " % · 20 % des parties les plus dures : " +
            escapeHtml(fmtFr(nc.cvar20_pct, 1)) +
            " %</span></li>" +
            '<li><span class="cat4b-metric-k">Échelonnement des 4 difficultés</span>' +
            '<span class="cat4b-metric-v">Découverte ' +
            escapeHtml(fmtFr(dDec, 1)) +
            " % → Normal " +
            escapeHtml(fmtFr(dNor, 1)) +
            " % → Tendu " +
            escapeHtml(fmtFr(dTen, 1)) +
            " % → Expert " +
            escapeHtml(fmtFr(dExp, 1)) +
            " %</span></li>" +
            '<li><span class="cat4b-metric-k">Équilibre des 6 Peuples &amp; profil</span>' +
            '<span class="cat4b-metric-v">Écart max entre Peuples : ' +
            escapeHtml(fmtFr(nc.peuple_team_spread_pt, 2)) +
            " pt · " +
            escapeHtml(String(cnt.twists || 0)) +
            " retournements / " +
            escapeHtml(String(cnt.briques || 0)) +
            " briques (dont " +
            escapeHtml(String(cnt.continus || 0)) +
            " lois continues)</span></li>" +
            '<li><span class="cat4b-metric-k">Tables à 3 joueurs vivant un retournement à temps</span>' +
            '<span class="cat4b-metric-v">Moyenne : ' +
            escapeHtml(fmtFr(nc.tve_3p_mean_pct, 1)) +
            " % des trios · table la plus sobre : " +
            escapeHtml(fmtFr(nc.tve_3p_min_pct, 1)) +
            " %</span></li>" +
            '<li><span class="cat4b-metric-k">Participation autour de la table</span>' +
            '<span class="cat4b-metric-v">' +
            escapeHtml(fmtFr(nc.spectator_mean_pct, 1)) +
            " % peu sollicités en moyenne (pire Peuple : " +
            escapeHtml(fmtFr(nc.spectator_worst_peuple_pct, 1)) +
            " %)</span></li>" +
            '<li><span class="cat4b-metric-k">Ouverture des victoires anticipées</span>' +
            '<span class="cat4b-metric-v">Jeu courant : Éveil ' +
            escapeHtml(fmtFr(nc.eveil_pct, 1)) +
            " % · Sommeil " +
            escapeHtml(fmtFr(nc.sommeil_pct, 1)) +
            " % — objectif ciblé : Éveil " +
            escapeHtml(fmtFr(rushEv, 1)) +
            " % · Sommeil " +
            escapeHtml(fmtFr(rushSom, 1)) +
            " %</span></li>" +
            '<li><span class="cat4b-metric-k">Rythme sur Board Game Arena</span>' +
            '<span class="cat4b-metric-v">' +
            escapeHtml(fmtFr(nc.bga_pt_mean, 2)) +
            " arrêts/tour en moyenne · à 6 joueurs : " +
            escapeHtml(fmtFr(nc.bga_6j_mean, 2)) +
            " arrêts/tour</span></li>" +
            "</ul>" +
            "</div>" +
            '<div class="cat4b-actions">' +
            '<button type="button" class="ui-btn ui-btn-secondary" data-cat4b-sim="' +
            idx +
            '">Tester sur la Roue (Onglet 3)</button>' +
            '<button type="button" class="ui-btn ui-btn-primary" data-cat4b-lock="' +
            idx +
            '">Retenir ces 30 tuiles (★)</button>' +
            "</div>" +
            "</article>"
          );
        })
        .join("");

      cat4bHtml =
        '<div class="cat4b-head">' +
        "<div>" +
        "<h2>Comparateur des 3 Catalogues Complets (Passe 4B)</h2>" +
        '<p class="panel-sub">' +
        escapeHtml(String(cat4b.total_catalogs_scanned || 768)) +
        " catalogues complets évalués sur vos 9 emplacements réouverts : cliquez sur une pastille de variante pour l'inspecter en haut, testez la table sur la Roue ou retenez ses 30 choix." +
        "</p>" +
        "</div>" +
        "</div>" +
        '<div class="cat4b-grid">' +
        cardsHtml +
        "</div>";
    }

    container.innerHTML = verifBannerHtml + cat4bHtml;
  }

  function renderTrancher() {
    renderTrancherZoneA();
    renderTrancherZoneB();
    renderTrancherCatalogs4B();
    renderTrancherZoneC();
  }

  function showTrancherFeedback(msg) {
    const el = document.getElementById("tr-feedback");
    if (!el) return;
    el.textContent = msg;
    el.hidden = false;
  }

  // ==================== ONGLET 2 : EXPLORATEUR ====================
  function renderGrandeCarteHtml(tile, prof, options) {
    const opts = options || {};
    const hideArb = !!opts.hideArb;
    const hideMetrics = !!opts.hideMetrics;
    const drawerId = "exp:" + tile.tile_id + ":" + prof.profile_id;

    const arbRow = hideArb
      ? ""
      : '<div class="grande-carte-arb-row">' +
        renderArbButtonsHtml(tile.tile_id, prof.profile_id, false) +
        '<code class="effect-key-code">' +
        escapeHtml(prof.effect_key) +
        "</code>" +
        "</div>";

    const boussoleBox = hideMetrics
      ? ""
      : renderBoussoleHtml(tile, prof, drawerId);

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
      renderProfileBadgesHtml(tile, prof, true) +
      "</div>" +
      '<p class="grande-carte-rule">' +
      formatRuleText(prof.rule_text) +
      "</p>" +
      arbRow +
      boussoleBox +
      "</div>"
    );
  }

  function renderFrontierDuelsMatrix(fr) {
    const dm = fr && fr.duels_matrix;
    if (!dm || !dm.cells || !Array.isArray(dm.p0_ids) || !Array.isArray(dm.p1_ids)) {
      return "";
    }
    const drawerId = "frontier-duel:" + fr.frontier_id;
    const isOpen = !!uiState.openDrawers[drawerId];
    let out =
      '<details class="frontier-duel-drawer" data-drawer-id="' +
      escapeHtml(drawerId) +
      '"' +
      (isOpen ? " open" : "") +
      ">" +
      "<summary>Affinités chiffrées de cette frontière (" +
      dm.p0_ids.length +
      "×" +
      dm.p1_ids.length +
      ")</summary>" +
      '<div class="frontier-duel-matrix">' +
      '<div class="duel-matrix-head">Matrice de synergie (' +
      escapeHtml(dm.t0) +
      " × " +
      escapeHtml(dm.t1) +
      " — Écart duo vs tuile générique &amp; synergie nette)</div>" +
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
          escapeHtml(fmtFr(c.delta_both_pct, 2, true) + " pt") +
          "</span>" +
          '<span class="duel-syn">syn ' +
          escapeHtml(fmtFr(c.synergy_2x2_pct, 2, true) + " pt") +
          "</span>" +
          "</div></td>";
      });
      out += "</tr>";
    });
    out += "</tbody></table></div></details>";
    return out;
  }

  function tileMatchesFilters(tile, prof) {
    const f = uiState.exp;
    if (f.famille !== "ALL" && tile.famille !== f.famille) return false;
    if (f.nature !== "ALL" && prof.nature !== f.nature) return false;
    if (f.verdict !== "ALL") {
      const vk = prof.editorial && prof.editorial.verdict_key;
      if (vk !== f.verdict) return false;
    }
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
        const mark =
          st === "locked"
            ? "★ "
            : st === "rework"
            ? "🛠 "
            : st === "discarded"
            ? "✕ "
            : "";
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
      '<div class="tile-shell-right">' +
      '<span class="meta-pill">Repousse ' +
      escapeHtml(tile.repousse_motif) +
      "</span>" +
      '<button type="button" class="mini-toggle-btn" data-open-trancher="' +
      escapeHtml(tid) +
      '">Trancher →</button>' +
      "</div>" +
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

  // ==================== ONGLET 3 : SIMULATEUR DE TABLE & IMPRESSION A4 ====================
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

    for (let i = 0; i < n; i += 1) {
      const pCode = seats[i];
      const pMeta = DATA.peuples_meta[pCode];
      const angleDeg = -90 + (360 * i) / n;
      const rad = (angleDeg * Math.PI) / 180;
      const cosA = Math.cos(rad);
      const sinA = Math.sin(rad);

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

    document.querySelectorAll("#sim-n-players .seg-btn").forEach(function (btn) {
      btn.classList.toggle("is-active", Number(btn.getAttribute("data-n")) === n);
    });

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
            const st = getProfileStatus(tid, pr.profile_id);
            const favMark =
              st === "locked" ? "★ " : st === "rework" ? "🛠 " : "";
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

    // (c) Continuous effects counter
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

    // (d) Eveil & Sommeil levers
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

    // (f) Expérience de table en français simple (zéro sigle brut)
    const expSum = DATA.experience_summary || null;
    const baseSum = DATA.baseline_summary || null;
    const twistActive = activeEntries.filter(function (e) {
      return e.prof.nature === "TWIST";
    });
    const continuousCount = activeEntries.filter(function (e) {
      return e.prof.is_continuous;
    }).length;
    let twistExpText = "En attente de campagne";
    let twistExpSub =
      twistActive.length +
      " Twist(s) sur la table · " +
      continuousCount +
      " effet(s) continu(s) sans clic";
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
        twistExpText = fmtFr(meanTwistTve, 1) + " % (Twists actifs)";
        twistExpSub =
          "Repère sur les tables à " +
          seats.length +
          " joueurs : " +
          fmtFr(compTve, 1) +
          " %";
      } else {
        twistExpText = fmtFr(compTve, 1) + " % sur cette table";
        twistExpSub =
          twistActive.length === 0
            ? "Aucun Twist sélectionné sur cette table"
            : twistActive.length + " Twist(s) sur la table";
      }
    }

    let bgaMain = "En attente de campagne";
    let bgaSub =
      activeEntries.length -
      continuousCount +
      " tuile(s) à cliquer · " +
      continuousCount +
      " sans clic";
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
      bgaMain = fmtFr(estBga, 1) + " arrêts / tour";
      bgaSub =
        "Écart dû aux tuiles : " +
        fmtFr(deltaBgaSum, 1, true) +
        " / tour" +
        (shownP95 != null
          ? " · Pic observé à 6 joueurs : " + fmtFr(shownP95, 1) + " / tour"
          : "");
    }

    const reworkEntries = activeEntries.filter(function (e) {
      return getProfileStatus(e.tile.tile_id, e.prof.profile_id) === "rework";
    });
    const reworkBlock =
      reworkEntries.length === 0
        ? '<div class="panel-sub" style="margin-top:0.4rem;"><strong>Variantes marquées « À retravailler » présentes sur cette table :</strong> aucune.</div>'
        : '<div class="panel-sub" style="margin-top:0.4rem;"><strong>Variantes marquées « À retravailler » présentes sur cette table (' +
          reworkEntries.length +
          ") :</strong> " +
          escapeHtml(
            reworkEntries
              .map(function (e) {
                return (
                  e.tile.tile_id +
                  ":" +
                  e.prof.profile_id +
                  " (" +
                  e.tile.name +
                  " — " +
                  e.prof.title +
                  ")"
                );
              })
              .join(" · ")
          ) +
          "</div>";

    let specLine = "";
    if (DATA.metrics_loaded && expSum && expSum.spectator_rate_by_peuple) {
      const specParts = seats.map(function (p) {
        const v = expSum.spectator_rate_by_peuple[p];
        const pName = DATA.peuples_meta[p] ? DATA.peuples_meta[p].short : p;
        return pName + " : " + (v != null ? fmtFr(v, 1) + " %" : "—");
      });
      specLine =
        '<div class="panel-sub" style="margin-top:0.35rem;">Risque qu\'un joueur reste peu sollicité autour de la table : ' +
        escapeHtml(specParts.join(" · ")) +
        "</div>";
    }

    const blockF =
      '<div class="diag-card">' +
      '<div class="diag-card-head"><span>(f) Ressenti de partie autour de la table</span></div>' +
      '<div class="metrics-grid">' +
      '<div class="metric-item">' +
      "<span>Probabilité de vivre un twist à temps</span>" +
      "<strong>" +
      escapeHtml(twistExpText) +
      "</strong>" +
      '<span class="metric-sub">' +
      escapeHtml(twistExpSub) +
      "</span>" +
      "</div>" +
      '<div class="metric-item">' +
      "<span>Rythme estimé sur Board Game Arena</span>" +
      "<strong>" +
      escapeHtml(bgaMain) +
      "</strong>" +
      '<span class="metric-sub">' +
      escapeHtml(bgaSub) +
      "</span>" +
      "</div>" +
      "</div>" +
      reworkBlock +
      specLine +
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

  // ==================== EXPORT MARKDOWN POUR GEMINI ====================
  function buildGeminiMarkdown() {
    const s = computeArbSummary();
    const lines = [
      "# Arbitrages d'Auteur — Amazonia V9 (Catalogue 30 tuiles / 74 profils)",
      "",
      "- **★ Retenues :** " + s.tilesLocked + "/30",
      "- **🛠 À retravailler :** " + s.tilesRework + " tuile(s) (" + s.varRework + " variante(s))",
      "- **Tuiles laissées ouvertes à l'optimiseur :** " + s.tilesOpen,
      "- **✕ Variantes écartées :** " + s.varDiscarded,
      "- **Alertes (toutes variantes écartées) :** " +
        (s.alertTiles.length > 0 ? s.alertTiles.join(", ") : "Aucune"),
      "",
      "## Pistes marquées 🛠 À retravailler & Notes d'auteur",
      ""
    ];

    const priorityTiles = DATA.tiles.filter(function (tile) {
      const hasRework = getReworkProfileIds(tile.tile_id).length > 0;
      const hasNote = !!(arbState.notes[tile.tile_id] && arbState.notes[tile.tile_id].trim());
      return hasRework || hasNote;
    });

    if (priorityTiles.length === 0) {
      lines.push("_Aucune variante marquée « 🛠 À retravailler » ni note d'auteur enregistrée._", "");
    } else {
      priorityTiles.forEach(function (tile) {
        const tid = tile.tile_id;
        const reworks = tile.profiles.filter(function (pr) {
          return getProfileStatus(tid, pr.profile_id) === "rework";
        });
        const lockedPid = getLockedProfileId(tid);
        const note = (arbState.notes[tid] || "").trim();
        let summaryPart = "";
        if (reworks.length > 0) {
          summaryPart =
            "🛠 À retravailler : " +
            reworks
              .map(function (pr) {
                return pr.profile_id + " — " + pr.title;
              })
              .join(", ");
        } else if (lockedPid) {
          const lp = tile.profiles.find(function (pr) {
            return pr.profile_id === lockedPid;
          });
          summaryPart = "★ Retenue (avec note) : " + lockedPid + " — " + lp.title;
        } else {
          summaryPart = "Note d'auteur (tuile ouverte)";
        }
        lines.push("- **" + tid + " — " + tile.name + "** : " + summaryPart);
        if (note) {
          lines.push("  - *Note :* " + note.replace(/\n+/g, " "));
        }
      });
      lines.push("");
    }

    lines.push("## Liste complète des 30 tuiles par Lot", "");

    DATA.lots.forEach(function (lotObj) {
      lines.push("### Lot " + lotObj.lot + " — " + lotObj.title, "");
      lotObj.frontier_ids.forEach(function (fid) {
        const fr = frontierById[fid];
        fr.tile_ids.forEach(function (tid) {
          const tile = tileById[tid];
          const lockedPid = getLockedProfileId(tid);
          const allDisc = isTileAllDiscarded(tile);
          const discPids = [];
          const openPids = [];
          const reworkPids = [];
          tile.profiles.forEach(function (pr) {
            const st = getProfileStatus(tid, pr.profile_id);
            const lbl = pr.profile_id + " (" + pr.title + ")";
            if (st === "discarded") discPids.push(lbl);
            else if (st === "rework") reworkPids.push(lbl);
            else if (st === "open") openPids.push(lbl);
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
            head += "⚠ Alerte (toutes variantes écartées)";
          } else if (lockedPid) {
            const lp = tile.profiles.find(function (pr) {
              return pr.profile_id === lockedPid;
            });
            head += "★ Retenue : " + lockedPid + " — " + lp.title;
            if (reworkPids.length > 0) {
              head += " · 🛠 À retravailler : " + reworkPids.join(", ");
            }
          } else if (reworkPids.length > 0) {
            head += "🛠 À retravailler : " + reworkPids.join(", ");
            if (openPids.length > 0) {
              head += " · Ouverte entre : " + openPids.join(", ");
            }
          } else {
            head += "Ouverte entre : " + openPids.join(", ");
          }

          if (discPids.length > 0 && !allDisc) {
            head += " · ✕ Écartées : " + discPids.join(", ");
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

  // ==================== ONGLET 4 : LIVRET MARKDOWN RENDERER ====================
  function formatInlineMd(text) {
    let s = escapeHtml(text);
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

      if (
        isTableLine(trimmed) &&
        i + 1 < lines.length &&
        /^\|\s*[:\-| ]+\|$/.test(lines[i + 1].trim())
      ) {
        const headers = parseTableRow(trimmed);
        i += 2;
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

    if (tabName === "trancher") renderTrancher();
    else if (tabName === "explorer") renderExplorer();
    else if (tabName === "simulator") renderSimulator();
    else if (tabName === "livret") renderLivretOnce();
  }

  document.addEventListener(
    "toggle",
    function (ev) {
      const target = ev.target;
      if (!(target instanceof HTMLDetailsElement)) return;
      const did = target.getAttribute("data-drawer-id");
      if (did) {
        uiState.openDrawers[did] = target.open;
      }
    },
    true
  );

  document.addEventListener("keydown", function (ev) {
    if (uiState.activeTab !== "trancher") return;
    if (ev.altKey || ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
    const activeEl = document.activeElement;
    if (activeEl instanceof Element) {
      const tag = activeEl.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") {
        return;
      }
    }
    if (ev.key === "ArrowLeft") {
      ev.preventDefault();
      moveCurrentTile(-1);
    } else if (ev.key === "ArrowRight") {
      ev.preventDefault();
      moveCurrentTile(1);
    }
  });

  document.addEventListener("click", function (ev) {
    const target = ev.target;
    if (!(target instanceof Element)) return;

    const navBtn = target.closest("[data-tab]");
    if (navBtn) {
      switchTab(navBtn.getAttribute("data-tab"));
      return;
    }

    // Trancher Zone A navigation buttons
    if (target.closest("#tr-prev-btn")) {
      moveCurrentTile(-1);
      return;
    }
    if (target.closest("#tr-next-btn")) {
      moveCurrentTile(1);
      return;
    }
    if (target.closest("#tr-next-open-btn")) {
      jumpToNextUntranched();
      return;
    }

    // Trancher Zone B controls
    const grpBtn = target.closest("#tr-group-mode [data-tr-group]");
    if (grpBtn) {
      uiState.trancher.groupMode = grpBtn.getAttribute("data-tr-group");
      renderTrancherZoneA();
      renderTrancherZoneB();
      return;
    }

    const trFiltBtn = target.closest("#tr-filter-chips [data-tr-filter]");
    if (trFiltBtn) {
      uiState.trancher.filter = trFiltBtn.getAttribute("data-tr-filter");
      renderTrancherZoneB();
      return;
    }

    const catJumpBtn = target.closest("[data-cat4b-jump-tile]");
    if (catJumpBtn) {
      const jumpTid = catJumpBtn.getAttribute("data-cat4b-jump-tile");
      if (jumpTid) setCurrentTile(jumpTid, true);
      return;
    }

    const catSimBtn = target.closest("[data-cat4b-sim]");
    if (catSimBtn) {
      const simIdx = Number(catSimBtn.getAttribute("data-cat4b-sim"));
      loadFinalistInSimulator(simIdx);
      return;
    }

    const catLockBtn = target.closest("[data-cat4b-lock]");
    if (catLockBtn) {
      const lockIdx = Number(catLockBtn.getAttribute("data-cat4b-lock"));
      retainFinalistInArb(lockIdx);
      return;
    }

    if (target.closest("[data-sealed-sim]")) {
      loadSealedCatalogInSimulator();
      return;
    }
    if (target.closest("[data-sealed-lock]")) {
      applySealedCatalogV9("trancher");
      return;
    }

    const selectTileBtn = target.closest("[data-select-tile]");
    if (selectTileBtn) {
      setCurrentTile(selectTileBtn.getAttribute("data-select-tile"), true);
      return;
    }

    // Explorer jump to Trancher
    const openTrBtn = target.closest("[data-open-trancher]");
    if (openTrBtn) {
      const tid = openTrBtn.getAttribute("data-open-trancher");
      if (tileById[tid]) {
        arbState.currentTileId = tid;
        saveArbitrations();
        switchTab("trancher");
        const zoneA = document.getElementById("trancher-zone-a");
        if (zoneA && zoneA.scrollIntoView) {
          zoneA.scrollIntoView({ behavior: "smooth", block: "start" });
        }
      }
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

    // Arbitration toggle button (Tab 1 Trancher or Tab 2 Explorer)
    const arbBtn = target.closest("[data-arb-tile]");
    if (arbBtn) {
      const tid = arbBtn.getAttribute("data-arb-tile");
      const pid = arbBtn.getAttribute("data-arb-prof");
      const val = arbBtn.getAttribute("data-arb-val");
      const newStatus = toggleProfileStatus(tid, pid, val);
      if (newStatus === "locked") {
        uiState.exp.activeProfileByTile[tid] = pid;
        uiState.sim.profileByTile[tid] = pid;
      }
      if (newStatus === "rework") {
        uiState.trancher.highlightNoteForTile = tid;
        uiState.trancher.focusNoteOnce = uiState.activeTab === "trancher";
      } else {
        uiState.trancher.highlightNoteForTile = null;
        uiState.trancher.focusNoteOnce = false;
      }
      if (uiState.activeTab === "trancher") renderTrancher();
      else if (uiState.activeTab === "explorer") renderExplorer();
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

  // Trancher live note input (updates without destroying focus/cursor in Zone A)
  document.addEventListener("input", function (ev) {
    const target = ev.target;
    if (!(target instanceof HTMLTextAreaElement)) return;
    const tid = target.getAttribute("data-tr-note");
    if (!tid) return;
    setTileNote(tid, target.value);
    renderTrancherZoneB();
    renderTrancherZoneC();
  });

  // Explorer select / input listeners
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
    .getElementById("exp-verdict-select")
    .addEventListener("change", function (ev) {
      uiState.exp.verdict = ev.target.value;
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
      uiState.exp.verdict = "ALL";
      uiState.exp.search = "";
      uiState.exp.expandAll = false;
      uiState.exp.flipAll = false;
      uiState.exp.expandedTiles = {};
      uiState.exp.versoTiles = {};
      document.getElementById("exp-famille-select").value = "ALL";
      document.getElementById("exp-nature-select").value = "ALL";
      document.getElementById("exp-verdict-select").value = "ALL";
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

  // Trancher Zone C export / import / reset listeners
  document
    .getElementById("tr-copy-gemini-btn")
    .addEventListener("click", function () {
      const md = buildGeminiMarkdown();
      const fallbackBox = document.getElementById("tr-clipboard-fallback");
      const fallbackTa = document.getElementById("tr-fallback-text");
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
        showTrancherFeedback(
          copied
            ? "Choix copiés dans le presse-papiers (format Markdown pour Gemini)."
            : "Récapitulatif Markdown prêt ci-dessous : utilisez Ctrl+C pour le copier."
        );
      }

      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard
          .writeText(md)
          .then(function () {
            showTrancherFeedback(
              "Choix copiés dans le presse-papiers (format Markdown pour Gemini)."
            );
          })
          .catch(legacyCopy);
      } else {
        legacyCopy();
      }
    });

  document
    .getElementById("tr-close-fallback-btn")
    .addEventListener("click", function () {
      document.getElementById("tr-clipboard-fallback").hidden = true;
    });

  document
    .getElementById("tr-export-json-btn")
    .addEventListener("click", function () {
      const payload = {
        schema_version: DATA.schema_version,
        exported_at: new Date().toISOString(),
        currentTileId: arbState.currentTileId,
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
      showTrancherFeedback("Fichier JSON des choix exporté.");
    });

  document
    .getElementById("tr-import-json-input")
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
          arbState = normalizeArbPayload(parsed);
          saveArbitrations();
          DATA.tiles.forEach(function (tile) {
            uiState.sim.profileByTile[tile.tile_id] = getDefaultProfileId(
              tile.tile_id
            );
          });
          updateHeaderCounts();
          renderTrancher();
          showTrancherFeedback("Choix et notes importés avec succès.");
        } catch (_err) {
          showTrancherFeedback("Erreur : fichier JSON d'arbitrages invalide.");
        } finally {
          input.value = "";
        }
      };
      reader.readAsText(file, "utf-8");
    });

  const hasSealedCatalog = !!(
    DATA.sealed_catalog_v9 && DATA.sealed_catalog_v9.tiles
  );
  const trLoadSealedBtn = document.getElementById("tr-load-sealed-btn");
  if (trLoadSealedBtn) {
    trLoadSealedBtn.hidden = !hasSealedCatalog;
    trLoadSealedBtn.addEventListener("click", function () {
      applySealedCatalogV9("trancher");
    });
  }
  const simLoadSealedBtn = document.getElementById("sim-load-sealed-btn");
  if (simLoadSealedBtn) {
    simLoadSealedBtn.hidden = !hasSealedCatalog;
    simLoadSealedBtn.addEventListener("click", function () {
      applySealedCatalogV9("simulator");
    });
  }

  const load4bFrameBtn = document.getElementById("tr-load-4b-frame-btn");
  if (load4bFrameBtn) {
    load4bFrameBtn.addEventListener("click", function () {
      applyPasse4BFrame();
    });
  }

  function disarmResetBtn() {
    uiState.trancher.confirmResetUntil = 0;
    if (uiState.trancher.resetTimerId) {
      window.clearTimeout(uiState.trancher.resetTimerId);
      uiState.trancher.resetTimerId = null;
    }
    const btn = document.getElementById("tr-reset-btn");
    if (btn) {
      btn.className = "ui-btn ui-btn-danger-ghost";
      btn.textContent = "Tout effacer";
    }
  }

  document
    .getElementById("tr-reset-btn")
    .addEventListener("click", function () {
      const btn = document.getElementById("tr-reset-btn");
      const now = Date.now();
      if (uiState.trancher.confirmResetUntil <= now) {
        uiState.trancher.confirmResetUntil = now + 4500;
        btn.className = "ui-btn ui-btn-confirm-danger";
        btn.textContent = "Confirmer : Tout effacer ?";
        if (uiState.trancher.resetTimerId) {
          window.clearTimeout(uiState.trancher.resetTimerId);
        }
        uiState.trancher.resetTimerId = window.setTimeout(disarmResetBtn, 4500);
        return;
      }

      disarmResetBtn();
      arbState = {
        statuses: {},
        notes: {},
        currentTileId: arbState.currentTileId || "G1"
      };
      uiState.trancher.highlightNoteForTile = null;
      uiState.trancher.focusNoteOnce = false;
      saveArbitrations();
      DATA.tiles.forEach(function (tile) {
        uiState.sim.profileByTile[tile.tile_id] = "A";
        uiState.exp.activeProfileByTile[tile.tile_id] = "A";
      });
      updateHeaderCounts();
      renderTrancher();
      showTrancherFeedback("Tous vos choix et notes ont été effacés.");
    });

  // Initial mount on Tab 1 (Trancher)
  updateHeaderCounts();
  renderTrancher();
})();
