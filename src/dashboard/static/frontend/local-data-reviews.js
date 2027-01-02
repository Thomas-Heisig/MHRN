"use strict";

const make=(tag,text,className)=>{const node=document.createElement(tag);node.textContent=String(text);if(className)node.className=className;return node;};
export function renderLocalDataReviews(container,data) {
  if(!container)return;
  container.replaceChildren(make("h3","Lokale DATA-Interpretationen"));
  container.append(make("p","Getrennt von kanonischen Experiment-Reviews: Eigentümerentscheidungen zum begrenzten Befund, keine EVID-Freigabe und kein externes Peer-Review."));
  if(data?.status!=="verified" || !Array.isArray(data.items)){
    container.append(make("p",data?.status==="invalid"?"Prüfbeleg ungültig – keine Entscheidungen als bestätigt dargestellt.":"Kein geprüfter lokaler Review-Snapshot verfügbar.","research-review-empty"));
    return;
  }
  container.append(make("strong",`${data.owner_decisions}/${data.candidate_count} entschieden · ${data.pending_owner_count} offen`));
  for (const [label,items] of [["Noch offen",data.items.filter(item=>!item.owner_decision)],["Entschieden (begrenzte Interpretation)",data.items.filter(item=>item.owner_decision)]]) {
    const group=document.createElement("details");group.open=label==="Noch offen";
    group.append(make("summary",`${label}: ${items.length}`));
    for(const item of items){
      const card=make("article","","research-review-card");const decision=item.owner_decision;
      card.append(make("strong",item.experiment_id),make("p",item.scope),make("p",decision?`${decision.decision} · ${decision.reviewer} · ${decision.reviewed_at}`:"Eigentümerentscheidung noch offen"));
      card.append(make("small",`Kandidat: ${item.candidate_path} · SHA-256 ${item.candidate_sha256}`,"research-review-meta"));
      if(decision)card.append(make("small",`Reviewbeleg: ${decision.decision_path} · SHA-256 ${decision.decision_sha256}`,"research-review-meta"));
      group.append(card);
    }
    container.append(group);
  }
}
