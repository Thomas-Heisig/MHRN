/** On-demand public registry projection; no external authentication or operations. */
import { ciPresentation } from "./core/ci-presentation.js";

const REPO = "https://github.com/Thomas-Heisig/MHRN";
const HOSTS = new Set(["github.com", "orcid.org", "osf.io", "zenodo.org", "doi.org", "huggingface.co",
  "api.datacite.org", "explore.openaire.eu", "openalex.org", "archive.softwareheritage.org",
  "neurostars.org", "workflowhub.org", "joss.theoj.org", "www.thomas-heisig.de"]);
const STATE = {
  ACTIVE: ["Öffentliche Route im Register", "Public route recorded"],
  CONFIGURED: ["Konfiguriert; Aktivierung offen", "Configured; activation pending"],
  HARVEST_TARGET: ["Metadaten-Ziel", "Metadata harvest target"],
  SUBMISSION_TARGET: ["Einreichung offen", "Submission target"],
  OPTIONAL_DISCOVERY: ["Optional; kein belegtes Profil", "Optional; no verified profile"],
  ARCHIVAL_TARGET: ["Archivierungsziel", "Archival target"],
  OUTREACH_TARGET: ["Kontaktziel", "Outreach target"],
};
const de = () => document.documentElement.lang === "de";
const local = (g, e) => de() ? g : e;
const msg = (value) => typeof value === "string" && value.trim() ? value : null;
const el = (tag, text, cls) => {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
};
const unknown = () => local("Unbekannt", "Unknown");
const doiURL = value => /^10\.5281\/zenodo\.\d+$/.test(value || "") ? "https://doi.org/" + value : null;
const sha = value => /^[0-9a-f]{40}$/i.test(value || "") ? value : null;
const safeURL = value => {
  if (!msg(value)) return null;
  try {
    const url = new URL(value);
    if (url.protocol !== "https:" || !HOSTS.has(url.hostname) || url.username || url.password || url.port) return null;
    // GitHub links are confined to the canonical repository and its owner profile.
    if (url.hostname === "github.com" && !(url.href === "https://github.com/Thomas-Heisig" ||
      url.href === REPO || url.href.startsWith(REPO + "/"))) return null;
    return url.href;
  } catch (_) { return null; }
};
function link(label, url) {
  const href = safeURL(url);
  if (!href) return el("span", label + " · " + local("Keine bestätigte Adresse", "No confirmed address"), "quick-muted");
  const a = el("a", label); a.href = href; a.target = "_blank"; a.rel = "noopener noreferrer"; return a;
}
function card(title) { const node = el("article", undefined, "quick-network-card"); node.append(el("h3", title)); return node; }
function details(parent, label, value) { if (msg(value)) parent.append(el("p", label + ": " + value)); }
function links(parent, items) {
  const list = el("div", undefined, "quick-network-links");
  for (const [label, url] of items) list.append(link(label, url));
  parent.append(list);
}

export function createResearchNetworkPanel(panel, openRoute) {
  let payload = null;
  let loadState = "idle";
  let gate = null;
  let gateAt = 0;
  let open = false;
  let expiry = null;
  function updateSource() {
    if (expiry !== null) clearTimeout(expiry);
    expiry = null;
    if (!open) return;
    const source = panel.querySelector(".quick-network-source");
    if (!source) return;
    const focused = document.activeElement?.href;
    source.replaceChildren();
    const now = Date.now();
    const fresh = gate?.source === "live_backend" && Number.isFinite(gateAt) && gateAt > 0 && now >= gateAt && now - gateAt <= 30_000;
    const commit = fresh && sha(gate.source_freeze?.current_commit);
    const ci = ciPresentation(fresh ? gate : null);
    details(source, local("Lokaler Quellstand", "Local source revision"), commit || unknown());
    if (commit) {
      links(source, [[local("Commit auf GitHub (falls vorhanden)", "Commit on GitHub (if available)"), REPO+"/commit/"+commit]]);
      details(source, local("Letzter Abruf", "Last observation"), new Date(gateAt).toLocaleString());
      details(source, local("CI am aktuellen SHA", "CI at current SHA"), ci.headStatus);
    } else source.append(el("p", local("Kein frischer lokaler Quellnachweis.", "No fresh local source receipt."), "quick-muted"));
    details(source, local("GitHub-Verbindung / Sitzung", "GitHub connection / session"), unknown());
    if (fresh) expiry = setTimeout(updateSource, gateAt + 30_001 - now);
    if (focused) [...source.querySelectorAll("a")].find(a => a.href === focused)?.focus({preventScroll:true});
  }
  const draw = () => {
    if (expiry !== null) clearTimeout(expiry);
    expiry = null;
    if (!open) return;
    panel.replaceChildren();
    panel.append(el("h3", local("Forschungsnetzwerke & Git", "Research networks & Git")));
    panel.append(el("p", local("Öffentliche Registerangaben, keine Anmeldung oder Live-Verbindung zu externen Diensten. Externe Links öffnen einen neuen Tab.",
      "Public registry records, not sign-in or live external service connections. External links open in a new tab."), "quick-muted"));
    const git = card("Git · MHRN");
    links(git, [[local("Repository", "Repository"), REPO], [local("Branches", "Branches"), REPO+"/branches"],
      ["Pull requests", REPO+"/pulls"], ["Issues", REPO+"/issues"], ["Actions / CI", REPO+"/actions"], ["Releases", REPO+"/releases"]]);
    const source = el("div", undefined, "quick-network-source");
    git.append(source);
    const release = el("button", local("Lokale Releases", "Local releases")); release.type = "button";
    release.addEventListener("click", () => openRoute("release/releases"));
    git.append(release); panel.append(git);
    updateSource();

    const receipt = el("p", loadState === "loading" ? local("Register wird gelesen …", "Reading registry …")
      : loadState === "ready" ? local("Registerstand", "Registry date") + ": " + (msg(payload.registry.updated) || unknown())
      : local("Register nicht verfügbar; externer Status unbekannt.", "Registry unavailable; external status unknown."), "quick-muted");
    receipt.setAttribute("role", "status"); panel.append(receipt);
    const refresh = el("button", local("Register neu lesen", "Reload registry")); refresh.type = "button";
    refresh.disabled = loadState === "loading"; refresh.addEventListener("click", load); panel.append(refresh);
    if (loadState !== "ready") return;

    const identity = card(local("Forschungsidentität", "Research identity"));
    identity.append(el("p", msg(payload.author?.name) || unknown()));
    links(identity, [["ORCID", payload.author?.orcid], ["GitHub", payload.author_routes?.github],
      ["OSF", payload.author_routes?.osf], ["Hugging Face", payload.author_routes?.huggingface],
      ["Neurostars", payload.author_routes?.neurostars], [local("Projektseite", "Project site"), payload.project_routes?.website]]);
    panel.append(identity);
    const grid = el("div", undefined, "quick-network-grid");
    for (const row of payload.networks) {
      if (!msg(row?.name)) continue;
      const item = card(row.name);
      const state = STATE[row.status];
      item.append(el("p", state ? state[de() ? 0 : 1] : unknown(), "quick-network-state"));
      details(item, local("Rolle", "Role"), msg(row.role));
      details(item, local("Hinweis", "Note"), msg(row.note) || msg(row.access_note));
      details(item, local("Gemeldeter Laufzeitstatus", "Recorded runtime status"), msg(row.runtime_status));
      details(item, local("Letzte gemeldete Spiegelquelle", "Last recorded mirror source"), sha(row.last_sync_source));
      details(item, local("Gemeldeter Archivstatus", "Recorded archive status"), msg(row.archive_status));
      details(item, local("Frühere Autorisierung laut Register", "Prior registry authorization"), msg(row.connection_authorized_on));
      item.append(el("p", local("Aktuelle Sitzung: nicht geprüft", "Current session: not checked"), "quick-muted"));
      links(item, [[local("Registrierte Route", "Recorded route"), row.url],
        ...(row.record_url ? [["Zenodo record", row.record_url]] : []),
        ...(doiURL(row.doi) ? [["DOI " + row.doi, doiURL(row.doi)]] : []),
        ...(doiURL(row.concept_doi) ? [["Concept DOI " + row.concept_doi, doiURL(row.concept_doi)]] : []),
        ...(Number.isSafeInteger(row.last_sync_workflow) && row.last_sync_workflow > 0 ?
          [["Mirror workflow", REPO + "/actions/runs/" + row.last_sync_workflow]] : [])]);
      grid.append(item);
    }
    panel.append(el("h3", local("Register der Netzwerke", "Network registry")), grid);
    const citations = el("div", undefined, "quick-network-grid");
    for (const row of payload.citable_objects) {
      if (!msg(row?.title)) continue;
      const item = card(row.title);
      details(item, local("Version", "Version"), msg(row.version));
      details(item, local("Registerstatus", "Registry status"), msg(row.status) || unknown());
      details(item, "DOI", msg(row.doi) || local("Nicht zugeteilt / nicht belegt", "Not assigned / not verified"));
      links(item, [...(row.canonical_url ? [[local("Quellobjekt", "Source object"), row.canonical_url]] : []),
        ...(row.zenodo_route ? [["Zenodo", row.zenodo_route]] : []),
        ...(doiURL(row.doi) ? [[row.doi, doiURL(row.doi)]] : [])]);
      if (row.id === "recursive-epistemics-1.8") {
        const reader = el("button", local("Publikation lesen", "Read publication"));
        reader.type = "button"; reader.addEventListener("click", () => openRoute("publication/reader")); item.append(reader);
      }
      citations.append(item);
    }
    panel.append(el("h3", local("Zitierbare Objekte", "Citable objects")), citations);
    panel.append(el("p", msg(payload.registry.epistemic_boundary) || local("Keine Evidenzbestätigung.", "No evidence confirmation."), "quick-muted"));
  };
  async function load() {
    if (loadState === "loading") return;
    loadState = "loading"; payload = null; draw();
    try {
      const response = await fetch("/api/publication/research-networks", {cache:"no-store", credentials:"same-origin"});
      if (!response.ok) throw new Error("unavailable");
      const data = await response.json();
      if (data?.source !== "research-network-registry.json" || data.read_only !== true ||
          data.registry?.canonical_repository !== REPO || !Array.isArray(data.networks) || !Array.isArray(data.citable_objects)) throw new Error("invalid");
      payload = data; loadState = "ready";
    } catch (_) { payload = null; loadState = "failed"; }
    draw();
  }
  return {
    show() { open = true; if (loadState === "idle") load(); else draw(); },
    hide() { open = false; if (expiry !== null) clearTimeout(expiry); expiry = null; },
    status(value, at) { if (gate === value && gateAt === at) return; gate = value; gateAt = at; updateSource(); },
  };
}
