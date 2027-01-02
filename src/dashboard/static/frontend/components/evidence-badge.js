/** Present one explicit source/status; never infer scientific evidence or release authorization. */
const LABELS = Object.freeze({live:"LIVE", stale:"VERALTET", unknown:"UNBEKANNT", "not-evid":"NOT DATA/EVID", negative:"NEGATIV", "gate-pass":"GATE BESTANDEN"});
export const evidenceStatus = value => Object.prototype.hasOwnProperty.call(LABELS, value) ? value : "unknown";
export function registerEvidenceBadge() {
  if (customElements.get("x-evidence-badge")) return;
  class EvidenceBadge extends HTMLElement {
    static get observedAttributes() { return ["status", "source"]; }
    connectedCallback() { this.render(); }
    attributeChangedCallback() { this.render(); }
    render() {
      const status = evidenceStatus(this.getAttribute("status"));
      const source = this.getAttribute("source");
      this.dataset.status = status;
      this.textContent = LABELS[status];
      this.title = source ? `Quelle: ${source}` : "Quelle unbekannt";
      this.setAttribute("aria-label", `${LABELS[status]}; ${this.title}`);
    }
  }
  customElements.define("x-evidence-badge", EvidenceBadge);
}
