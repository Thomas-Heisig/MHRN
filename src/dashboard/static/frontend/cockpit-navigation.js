/** Presentation taxonomy only. Existing AREAS routes own all view and API contracts. */
export const COCKPIT_LAYOUT = Object.freeze([
  {
    "id": "cockpit",
    "number": "01",
    "label": "Cockpit",
    "subtitle": "Übersicht & nächste Schritte",
    "default": "dashboard/overview",
    "sections": [
      [
        "Übersicht",
        [
          "dashboard/overview"
        ]
      ]
    ]
  },
  {
    "id": "system",
    "number": "02",
    "label": "System & Steuerung",
    "subtitle": "Betrieb, Konfiguration",
    "default": "control/overview",
    "sections": [
      [
        "Betrieb",
        [
          "control/overview",
          "dashboard/sysinfo",
          "old/dashboard-vitals",
          "control/console",
          "old/control-runtime",
          "old/dashboard-snapshot"
        ]
      ],
      [
        "Einstellungen",
        [
          "settings/overview",
          "settings/appearance",
          "settings/ai",
          "settings/integrations",
          "settings/boundaries",
          "settings/network"
        ]
      ],
      [
        "Parameter & Freigaben",
        [
          "settings/parameters",
          "old/control-snn",
          "old/control-recurrent"
        ]
      ]
    ]
  },
  {
    "id": "being",
    "number": "03",
    "label": "Wesen & Netzwerk",
    "subtitle": "Körper, Neuronen, Lernen",
    "default": "wesen/overview",
    "sections": [
      [
        "Körper & Embodiment",
        [
          "wesen/overview",
          "old/wesen-live",
          "old/wesen-anatomy",
          "old/wesen-connections",
          "old/wesen-pipeline",
          "old/wesen-clock",
          "old/wesen-self",
          "old/dashboard-organs"
        ]
      ],
      [
        "Netzwerk & Dynamik",
        [
          "old/science-network",
          "old/science-cellmodel",
          "old/science-dynamics",
          "old/science-inspect",
          "old/science-snn",
          "old/science-recurrent",
          "old/wesen-neuron",
          "old/wesen-snn",
          "old/wesen-recurrent"
        ]
      ],
      [
        "Gedächtnis, Kognition & Struktur",
        [
          "old/dashboard-memory",
          "old/dashboard-structure",
          "control/structural",
          "old/wesen-cognition",
          "old/wesen-profile"
        ]
      ],
      [
        "Symbiosis & Gateways",
        [
          "old/wesen-symbiosis",
          "old/wesen-gateways"
        ]
      ]
    ]
  },
  {
    "id": "research",
    "number": "04",
    "label": "Forschung & Evidenz",
    "subtitle": "Fragen, Experimente, DATA",
    "default": "science/overview",
    "sections": [
      [
        "Forschungsstand",
        [
          "science/overview",
          "old/science-registry",
          "release/science"
        ]
      ],
      [
        "Messung & Analyse",
        [
          "science/observatory",
          "old/science-data"
        ]
      ],
      [
        "Experimente",
        [
          "science/experiments",
          "old/control-experiments"
        ]
      ]
    ]
  },
  {
    "id": "review",
    "number": "05",
    "label": "Review & Ethik",
    "subtitle": "Menschen, Methoden, Grenzen",
    "default": "review/overview",
    "sections": [
      [
        "Entscheidungen",
        [
          "review/overview",
          "review/inbox",
          "review/ai"
        ]
      ],
      [
        "Externe Prüfung & Ethik",
        [
          "review/external",
          "review/portal",
          "review/method"
        ]
      ]
    ]
  },
  {
    "id": "development",
    "number": "06",
    "label": "Entwicklung & Dokumente",
    "subtitle": "Release, Dateien, Publikation",
    "default": "release/overview",
    "sections": [
      [
        "Entwicklung & Gate",
        [
          "release/overview",
          "release/gate",
          "release/releases",
          "release/preview",
          "release/timeline",
          "release/development",
          "release/documents"
        ]
      ],
      [
        "Dokumente & Archiv",
        [
          "files/overview",
          "files/browse",
          "old/overview"
        ]
      ],
      [
        "Publikation & Open Science",
        [
          "release/publication",
          "publication/overview",
          "publication/reader",
          "publication/paper",
          "publication/openscience",
          "publication/imprint"
        ]
      ]
    ]
  },
  {
    "id": "playground",
    "number": "07",
    "label": "Playground",
    "subtitle": "Exploration · keine EVID",
    "default": "playground/overview",
    "sections": [
      [
        "Baukasten",
        [
          "playground/overview",
          "playground/builder",
          "playground/catalog"
        ]
      ],
      [
        "PAN & CUDA",
        [
          "playground/pan",
          "playground/cuda",
          "playground/pan-live"
        ]
      ],
      [
        "Läufe & Sessions",
        [
          "playground/run",
          "playground/sessions"
        ]
      ]
    ]
  }
]);

export function buildCockpitRegistry(areas) {
  const all = new Map(Object.entries(areas).flatMap(([area, definition]) =>
    definition.routes.map((route) => [`${area}/${route[0]}`, { area, route: route[0], label: route[1], owner: route[2], action: route[3], argument: route[4], originalArea: definition.label }])));
  const entries = [];
  const used = new Set();
  for (const group of COCKPIT_LAYOUT) {
    for (const [section, keys] of group.sections) {
      for (const key of keys) {
        if (!all.has(key) || used.has(key)) throw new Error(`Invalid cockpit route: ${key}`);
        used.add(key);
        const route = all.get(key);
        entries.push({ ...route, key, group: group.id, groupLabel: group.label, section,
          label: route.route === "overview" && route.area !== "publication" ? `${route.originalArea} · Übersicht` : route.label });
      }
    }
  }
  // Fail closed on authority, but keep any newly registered view discoverable.
  // CI requires this fallback to remain empty: new modules need a reviewed home.
  const unmapped = [...all.keys()].filter((key) => !used.has(key));
  unmapped.forEach((key) => entries.push({ ...all.get(key), key, group: "development", groupLabel: "Entwicklung & Dokumente", section: "Noch nicht eingeordnet" }));
  return { entries, unmapped, groups: COCKPIT_LAYOUT };
}

export function routeHash(area, route) { return `#mhrn/${encodeURIComponent(area)}/${encodeURIComponent(route)}`; }

export function parseRouteHash(hash, areas) {
  const match = /^#mhrn\/([a-z0-9-]+)\/([a-z0-9-]+)$/.exec(hash || "");
  if (!match || !areas[match[1]]?.routes.some(([id]) => id === match[2])) return null;
  return { area: match[1], route: match[2] };
}

