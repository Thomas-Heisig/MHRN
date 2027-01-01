/** Presentation taxonomy only. Existing AREAS routes own all view and API contracts. */
export const COCKPIT_LAYOUT = Object.freeze([
  {
    "id": "cockpit",
    "label": "Lagebild",
    "labelEn": "Situation overview",
    "subtitle": "Systemstatus & nächste Schritte",
    "default": "dashboard/overview",
    "sections": [
      [
        "Lagebild",
        [
          "dashboard/overview"
        ]
      ],
      [
        "Funktionsübersicht",
        [
          "old/overview"
        ]
      ]
    ]
  },
  {
    "id": "simulation",
    "label": "Simulation & Lernen",
    "labelEn": "Simulation & learning",
    "subtitle": "Neuronen, Dynamik, Plastizität",
    "default": "old/science-network",
    "sections": [
      [
        "Netzwerk & Dynamik",
        [
          "old/science-network",
          "old/science-dynamics",
          "old/science-inspect",
          "old/dashboard-vitals"
        ]
      ],
      [
        "Zellmodelle & SNN",
        [
          "old/science-cellmodel",
          "old/science-snn",
          "old/science-recurrent",
          "old/wesen-neuron",
          "old/wesen-snn",
          "old/wesen-recurrent"
        ]
      ],
      [
        "Plastizität & Struktur",
        [
          "old/dashboard-structure",
          "control/structural",
          "old/control-snn",
          "old/control-recurrent"
        ]
      ]
    ]
  },
  {
    "id": "being",
    "label": "Körper & Umwelt",
    "labelEn": "Body & environment",
    "subtitle": "Sensorik, I/O, Kognition mit Status",
    "default": "wesen/overview",
    "sections": [
      [
        "Körper & Beobachtung",
        [
          "wesen/overview",
          "old/wesen-live",
          "old/wesen-anatomy",
          "old/wesen-clock"
        ]
      ],
      [
        "Sensoren & Signalkanäle",
        [
          "old/wesen-connections",
          "old/wesen-pipeline",
          "old/wesen-symbiosis",
          "old/wesen-gateways"
        ]
      ],
      [
        "Kognition & Selbstmodell",
        [
          "old/wesen-self",
          "old/wesen-cognition"
        ]
      ]
    ]
  },
  {
    "id": "research",
    "label": "Forschung",
    "labelEn": "Research",
    "subtitle": "Fragen, Protokolle, Läufe, Daten",
    "default": "science/overview",
    "sections": [
      [
        "Fragen & Protokolle",
        [
          "science/overview",
          "old/science-registry"
        ]
      ],
      [
        "Läufe & Evidenz",
        [
          "science/experiments",
          "old/control-experiments",
          "science/observatory",
          "old/science-data"
        ]
      ],
      [
        "Wissenschaftliche Arbeit",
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
    "id": "review",
    "label": "Prüfung & Grenzen",
    "labelEn": "Verification & boundaries",
    "subtitle": "Review, Gates, negative Befunde",
    "default": "review/overview",
    "sections": [
      [
        "Methoden & Entscheidungen",
        [
          "review/overview",
          "review/inbox",
          "review/ai",
          "review/method"
        ]
      ],
      [
        "Externe Prüfung",
        [
          "review/external",
          "review/portal"
        ]
      ],
      [
        "Gates & Freigabestatus",
        [
          "release/overview",
          "release/gate",
          "release/science"
        ]
      ]
    ]
  },
  {
    "id": "playground",
    "label": "Werkstatt",
    "labelEn": "Workshop",
    "subtitle": "Explorativ · Modelle, PAN, CUDA",
    "default": "playground/overview",
    "sections": [
      [
        "Modelle & Aufbau",
        [
          "playground/overview",
          "playground/builder",
          "playground/catalog"
        ]
      ],
      [
        "PAN, Feedback & Rechenbackend",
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
  },
  {
    "id": "system",
    "label": "Betrieb & Bestand",
    "labelEn": "Operations & assets",
    "subtitle": "Steuerung, Speicher, Profile, Dateien",
    "default": "control/overview",
    "sections": [
      [
        "Betrieb & Konsole",
        [
          "control/overview",
          "control/console",
          "old/control-runtime",
          "dashboard/sysinfo",
          "old/dashboard-organs"
        ]
      ],
      [
        "Speicher & Profile",
        [
          "old/dashboard-snapshot",
          "old/dashboard-memory",
          "old/wesen-profile"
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
          "settings/network",
          "settings/parameters"
        ]
      ],
      [
        "Dateien & Entwicklung",
        [
          "files/overview",
          "files/browse",
          "release/releases",
          "release/preview",
          "release/timeline",
          "release/development",
          "release/documents"
        ]
      ]
    ]
  }
]);

// Search hints describe existing controls; they never create routes or infer evidence.
const ROUTE_TERMS = Object.freeze({
  "old/science-cellmodel": "Izhikevich LIF AdEx Zellmodell Neuron Parameter Modellgleichung",
  "settings/parameters": "Izhikevich LIF Kalibrierung Konfiguration Modellparameter",
  "old/wesen-pipeline": "Feedback Rückkopplung Open Loop Closed Loop Sensor Aktor",
  "old/wesen-live": "Wesen Live Embodiment Körper Sensoren Aktoren Feedback",
  "science/experiments": "Forschungsworkflow Preregistration Kontrollbedingungen Kalibrierung",
  "playground/builder": "Izhikevich Open Loop Openloop Closed Loop Closedloop Feedback PAN neuron models Presets Reiz Lernen Neural I/O",
  "playground/pan": "PAN Hyperstate Open Loop Openloop Closed Loop Closedloop Feedback Rückkopplung Dg",
  "playground/cuda": "CUDA FE-3 Parität Rechenbackend GPU CPU Diagnostik",
  "playground/pan-live": "PAN Live Monitor Telemetrie Rückkopplung Signal",
  "playground/run": "Laufauswertung Replay Analyse Neuronen Netzwerk Feedback",
  "playground/catalog": "Modelle Izhikevich PAN Katalog Neuron Synapse Plastizität",
});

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
        entries.push({ ...route, key, group: group.id, groupLabel: group.label, section, searchTerms: ROUTE_TERMS[key] || "",
          label: route.route === "overview" && route.area !== "publication" ? `${route.originalArea} · Übersicht` : route.label });
      }
    }
  }
  // Fail closed on authority, but keep any newly registered view discoverable.
  // CI requires this fallback to remain empty: new modules need a reviewed home.
  const unmapped = [...all.keys()].filter((key) => !used.has(key));
  unmapped.forEach((key) => entries.push({ ...all.get(key), key, group: "system", groupLabel: "Betrieb & Bestand", section: "Noch nicht eingeordnet" }));
  return { entries, unmapped, groups: COCKPIT_LAYOUT };
}

export function routeHash(area, route) { return `#mhrn/${encodeURIComponent(area)}/${encodeURIComponent(route)}`; }

export function parseRouteHash(hash, areas) {
  const match = /^#mhrn\/([a-z0-9-]+)\/([a-z0-9-]+)$/.exec(hash || "");
  if (!match || !areas[match[1]]?.routes.some(([id]) => id === match[2])) return null;
  return { area: match[1], route: match[2] };
}
