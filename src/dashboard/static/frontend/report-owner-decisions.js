/** A separate read-only report-level timeline. Never creates review actions. */
const labels = {
  "owner-interpretation": "Begrenzte Berichtsauslegung akzeptiert",
  "owner-sighting": "Nur Sichtung · kein wissenschaftliches Urteil",
  "owner-provenance": "Historische Byte-Herkunft bestätigt",
  "owner-confirmation": "Bestehende begrenzte Auslegung bestätigt",
};
const node = (tag, text) => {const el=document.createElement(tag);el.textContent=text;return el;};
export function renderReportOwnerDecisions(panel, receipt) {
  if (!panel) return;
  panel.replaceChildren();
  panel.append(node("h4","Eigentümerentscheidungen zu Berichten (separat)"));
  panel.append(node("p","Nur dokumentierte Berichtsauslegungen, Sichtungen und Provenienz-Bestätigungen. Keine kanonischen Experiment-Reviews, keine unabhängige Begutachtung, keine neue EVID."));
  if (receipt?.status !== "byte_verified" || !Array.isArray(receipt.items)) {
    panel.append(node("p", receipt?.status === "invalid" ? "Registerprüfung fehlgeschlagen; keine Entscheidungen angezeigt." : "Keine geprüften Berichtentscheidungen vorhanden oder Register nicht verfügbar."));
    return;
  }
  panel.append(node("p", `${receipt.packet_count} Berichtspakete · ${receipt.event_count} dokumentierte Entscheidungen/Sichtungen · Dateihashes geprüft, keine digitale Signatur bestätigt.`));
  for (const packet of receipt.items) {
    const details=document.createElement("details");
    details.append(node("summary", `${packet.packet_id} · ${packet.title}`));
    const list=document.createElement("ol");
    for (const event of Array.isArray(packet.events)?packet.events:[]) {
      const row=document.createElement("li");
      row.append(node("strong",labels[event.kind] || "Unbekannte Berichtskategorie"));
      row.append(node("p",`${event.decision} · ${event.recorded_at}`));
      if(event.scope) row.append(node("p",event.scope));
      if(event.prior_sighting_bound) row.append(node("p","Vorherige Sichtung per Hash zugeordnet und in der Historie bewahrt."));
      row.append(node("small",`SHA-256: ${event.record_sha256}`));
      list.append(row);
    }
    details.append(list,node("small",`Paket: ${packet.packet_path} · SHA-256: ${packet.packet_sha256}`));panel.append(details);
  }
}
