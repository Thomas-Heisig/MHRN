/** Central, read-only view over the existing registered Research contracts. */
const endpoints = {
  questions: '/api/experiment/workflow/catalog',
  active: '/api/research/experiments',
  archive: '/api/research/experiments/archive',
  series: '/api/research/experiment-series',
  reviews: '/api/research/reviews',
  airr: '/api/research/ai-reports',
  external: '/api/research/external-review',
};
const categories = {
  questions: 'Forschungsfragen', active: 'Aktive Experimente', archive: 'Archiv',
  series: 'Experimentreihen', reviews: 'Kanonische Reviews (offen)', completed: 'Kanonische Reviews (abgeschlossen)', archived_reviews: 'Archivierte kanonische Reviews',
  local: 'Lokale DATA-Reviews', owner: 'Frühere Autorentscheidungen',
  airr: 'KI-Berichte (AIRR)', external: 'Externe Begutachtung',
};
const arr = value => Array.isArray(value) ? value : [];
const shown = value => value === undefined || value === null || value === '' ? 'Unbekannt' : String(value);
const count = value => Number.isInteger(value) && value >= 0 ? String(value) : 'Unbekannt';
const strings = value => arr(value).filter(v => typeof v === 'string');
const join = value => strings(value).join(', ');
const unique = value => [...new Set(value.filter(Boolean))];
// Never turn arbitrary metadata, URLs or host filenames into File Explorer links.
function path(value) {
  if (typeof value !== 'string') return null;
  const relative = value.startsWith('research/') ? value.slice(9) : value;
  return /^(experiments|reports|registry|workflows|generated|preregistrations|external_review)\/[a-zA-Z0-9_.\-/]+$/.test(relative) && !relative.split('/').some(s => s === '..' || s === '.' || !s) ? relative : null;
}
function artifact(base, value) {
  if (typeof value !== 'string') return null;
  return path(value) || (path(base) ? path(`${base}/${value}`) : null);
}
function file(label, value) { const relative = path(value); return relative ? { label, path: relative } : null; }
function questionIds(manifest) { return unique([...strings(manifest?.research_questions), manifest?.execution_contract?.question_id].filter(v => typeof v === 'string')); }
function row(id, title, status, fields = [], links = [], question = [], experiment = []) {
  return { id: shown(id), title: shown(title), status: shown(status), fields, links: links.filter(Boolean), question, experiment };
}
function expRow(item, archived) {
  const m = item.manifest || {};
  const id = item.experiment_id || item.id;
  const base = archived ? item.canonical_path : item.path;
  const a = m.artifacts || {};
  const qs = questionIds(m);
  const status = m.experiment_status || item.status;
  const links = [[ 'Bericht', a.report ], ['Manifest', a.manifest || (item.manifest ? 'manifest.json' : null)], ['Statistik', a.statistics], ['Laufindex / Rohdaten', a.raw_run_index || a.data_index || a.data], ['Review-Quelle', a.review]].map(([label, p]) => file(label, artifact(base,p)));
  if (item.archive_type === 'series') links.push(file('Archivierte Reihe', base));
  return row(id, item.archive_type === 'series' ? 'Archivierte Reihe' : m.results?.protocol || m.execution_contract?.protocol || m.simulation?.protocol || 'Experiment', status,
    [['Forschungsfragen', join(qs)], ['Hypothesen', join(m.hypotheses)], ['Läufe laut Manifest', count(m.results?.run_count)], ['Modus', m.research_run_mode], ['Gültigkeit laut Manifest', typeof m.validity?.valid === 'boolean' ? String(m.validity.valid) : 'Unbekannt'], ['Archiv', archived ? shown(item.archive_mode) : 'aktiv'], ['Quellcommit', m.git?.commit]], links, qs, unique([id, ...strings(item.child_experiment_ids)]));
}
export function centralResearchRows(data) {
  const q = arr(data.questions?.questions), hs = arr(data.questions?.hypotheses);
  const active = arr(data.active?.experiments).map(x => expRow(x,false));
  const archive = arr(data.archive?.experiments).map(x => expRow(x,true));
  const series = arr(data.series?.series).map(x => row(x.series_id, 'Experimentreihe', x.status,
    [['Kinder', count(x.child_count)], ['Abgeschlossen / fehlgeschlagen', `${count(x.completed)} / ${count(x.failed)}`], ['Review-Status', x.assessment_status], ['Grenze', x.assessment_boundary], ['Archiv', x.archive_state]], [file('Reihenbericht',x.report), ...arr(x.results).map(r=>file(`Bericht ${shown(r.experiment_id)}`,r.report))], unique(arr(x.results).map(r=>r.research_question)), unique(arr(x.results).map(r=>r.experiment_id))));
  const reviews = arr(data.reviews?.items).map(x => row(x.experiment_id, x.title, x.result_status || 'Human Review offen', [['Art', x.kind], ['Forschungsfrage', x.research_question_id], ['Hypothese', x.hypothesis_id], ['Grenze', x.summary]], [file('Review-Artefakt',x.artifact_path)], strings([x.research_question_id]),strings([x.experiment_id])));
    const archivedIds = new Set(arr(data.archive?.experiments).filter(x=>x.archive_type!=='series'&&x.archived===true).map(x=>x.experiment_id).filter(v=>typeof v==='string'));
  const completed = arr(data.reviews?.completed_items).map(x=>row(x.experiment_id,x.report_id || 'Kanonisches Review', x.review_status, [['Zeitpunkt',x.reviewed_at],['Forschungsfrage',x.research_question_id],['Archiv',archivedIds.has(x.experiment_id)?'archiviert':'nicht im gelieferten Archivindex'],['Gespeicherter Ziel-Digest (nicht erneut geprüft)',x.recorded_target_digest],['Grenze','Aufgezeichneter Reviewstatus, keine automatische EVID']], [file('Review-Entscheidung',x.review_path),file('Geprüftes Artefakt',x.artifact_path)],strings([x.research_question_id]),strings([x.experiment_id])));
  const local = data.reviews?.local_data_reviews;
  const localRows = local?.status === 'verified' ? arr(local.items).map(x=>row(x.experiment_id, 'Lokale DATA-Interpretation (kein kanonischer Review)', x.owner_decision?.status || 'Autorentscheidung offen', [['Entscheidung',x.owner_decision?.decision],['Zeitpunkt',x.owner_decision?.reviewed_at],['Empfehlung',x.recommended_disposition],['Grenze',x.scope || 'Keine automatische EVID-Promotion'],['Quellzeitpunkt',x.registered_at],['Kandidaten-SHA256',x.candidate_sha256],['Entscheidungs-SHA256',x.owner_decision?.decision_sha256]], [file('Review-Kandidat',x.candidate_path),file('Entscheidungsnachweis',x.owner_decision?.decision_path),file('Gemessene Auswertung',x.replay_path)], strings([x.research_question_id]),strings([x.experiment_id]))) : [];
  const old = data.reviews?.report_owner_decisions;
  const owner = old?.status === 'byte_verified' ? arr(old.items).map(x=>row(x.packet_id,x.title,'Berichtsentscheidung (nicht kanonisch)', [['Entscheidungen',arr(x.events).map(e=>`${shown(e.decision)} · ${shown(e.scope)}`).join(' | ')],['Paket-SHA256',x.packet_sha256]], [file('Berichtspaket',x.packet_path)])) : [];
  const airr = arr(data.airr?.reports).map(x=>row(x.report_id,'AIRR – KI-Bericht','Interpretation, keine EVID', [['Experiment',x.experiment_id]], [file('Bericht',x.markdown_path),file('JSON',x.json_path)],[],strings([x.experiment_id])));
  const external = data.external?.available === true ? [row(data.external.instrument_id,'Externes Review-Instrument',data.external.status,[['Menschliche Begutachtung',data.external.human_review_status],['Antworten',count(data.external.response_count)],['Grenze','Private Antwortdaten nicht abgerufen; keine automatische EVID-Promotion']])] : [];
  // Link a review to a question only from its own ID or the exact experiment manifest.
  const questionsFor = new Map();
  for(const x of [...active,...archive]) if(x.id!=='Unbekannt') questionsFor.set(x.id,unique([...(questionsFor.get(x.id)||[]),...x.question]));
  for(const r of [...reviews,...completed,...localRows,...airr]) r.question=unique([...r.question,...r.experiment.flatMap(id=>questionsFor.get(id)||[])]);
  return {
    questions:q.map(x=>row(x.id,x.label,x.status,[['Domäne',x.domain],['Arbeitsantwort',x.answer_summary || 'Keine belastbare Antwort im Katalog'],['Antwortstatus',x.answer_state],['Messstatus',x.answer_measurement_status],['Reviewbasis',x.answer_review_basis],['Manifestanzahl abgeschlossen',count(x.completed_manifest_count)],['Manifestscan',x.manifest_scan_complete === true ? 'vollständig' : 'teilweise / unbekannt'],['EVID-Verweise (nicht neue EVID)',join(x.evidence_ids)],['Hypothesen',hs.filter(h=>h.question_id===x.id).map(h=>`${h.id}: ${h.label}`).join(' | ')],['Ausführungsgrenze',x.protocol_binding_status]], arr(x.answer_verified_source_files).map(s=>file(`Antwortquelle · SHA-256 ${shown(s.sha256)}`,s.path)),strings([x.id]))),
    active,archive,series,reviews,completed,archived_reviews:completed.filter(r=>r.experiment.some(id=>archivedIds.has(id))),local:localRows,owner,airr,external,
  };
}
const el = (tag,text) => {const e=document.createElement(tag);if(text!==undefined)e.textContent=text;return e;};
function button(text, cb) {const b=el('button',text);b.type='button';b.addEventListener('click',cb);return b;}
export function initCentralResearch(selectRoute) {
  const host=document.querySelector('[data-area-overview="science"]');
  if (!host || document.getElementById('central-research')) return;
  const panel=el('section');panel.id='central-research';panel.className='cockpit-activity';
  const head=el('header');const heading=el('div');heading.append(el('span','ZENTRALE FORSCHUNGSARBEITSFLÄCHE'),el('h2','Research: Fragen · Experimente · Läufe · Reviews'));
  head.append(heading);panel.append(head,el('p','Ein gemeinsamer Einstieg in die vorhandenen Register. Laufmetadaten und Reviewentscheidungen bleiben getrennt von wissenschaftlicher EVID. Ausschließlich lesend.'));
  const toolbar=el('div');toolbar.className='cockpit-matrix-controls';
  const category=el('select');category.id='central-research-category';for(const [id,label] of Object.entries(categories))category.append(new Option(label,id));
  const search=el('input');search.type='search';search.placeholder='ID, Frage, Experiment, Status, Protokoll';search.id='central-research-search';
  const status=el('select');status.id='central-research-status';status.append(new Option('Alle Status',''));
  const label=(title,input)=>{const l=el('label',title+' ');l.append(input);return l;};
  const sourceStatus=el('p','Quellen werden geladen …');sourceStatus.setAttribute('role','status');
  const summary=el('p');summary.setAttribute('role','status');
  const list=el('div');list.id='central-research-results';list.style.display='grid';list.style.gap='.7rem';
  const pageIndicator=el('span');let page=0, loading=false,last=0,data={}, rows={}, failures=[];
  const prev=button('Zurück',()=>{page=Math.max(0,page-1);render();});const next=button('Weiter',()=>{page++;render();});
  const actions=el('div');actions.className='cockpit-pagination';actions.append(prev,pageIndicator,next);
  const nav=el('div');nav.className='cockpit-pagination';nav.append(button('Experiment-Labor (Ausführung und Detail)',()=>selectRoute('science','experiments')),button('Review Inbox (Prüfung)',()=>selectRoute('review','inbox')),button('Original-Registry',()=>selectRoute('old','science-registry')),button('Externes Review',()=>selectRoute('review','external')));
  const philosophy=el('button','Philosophische Fragen: separates Register öffnen');philosophy.type='button';philosophy.dataset.reviewFile='registry/philosophical_questions_claims.yaml';nav.append(philosophy);
  toolbar.append(label('Bereich',category),label('Suche',search),label('Status',status),button('Aktualisieren',()=>load(true)));
  panel.append(nav,toolbar,sourceStatus,summary,list,actions);host.prepend(panel);
  function jump(id,query){category.value=id;search.value=query;status.value='';page=0;updateStatuses();render();search.focus();}
  function updateStatuses(){const prior=status.value;status.replaceChildren(new Option('Alle Status',''),...unique(arr(rows[category.value]).map(r=>r.status)).sort().map(v=>new Option(v,v)));if([...status.options].some(o=>o.value===prior))status.value=prior;}
  function render(){
    const kind=category.value;const terms=search.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    const records=arr(rows[kind]);const filtered=records.filter(r=>(!status.value||r.status===status.value)&&terms.every(t=>[r.id,r.title,r.status,...r.fields.flat(),...r.question,...r.experiment].join(' ').toLocaleLowerCase().includes(t)));
    const chunk=20;page=Math.min(page,Math.max(0,Math.ceil(filtered.length/chunk)-1));
    summary.textContent=`${categories[kind]}: ${filtered.length} / ${records.length} gelieferte Einträge${kind==='reviews'?` · ${count(data.reviews?.completed)} bereits abgeschlossen (siehe separaten Bereich)` : ''}${kind==='local'&&data.reviews?.local_data_reviews?.status!=='verified'?' · separates DATA-Register nicht byte-verifiziert oder nicht verfügbar':''}`;
    list.replaceChildren();if(!filtered.length)list.append(el('p','Keine Einträge aus der gewählten Quelle / Filterung verfügbar.'));
    for(const r of filtered.slice(page*chunk,(page+1)*chunk)){
      const card=el('article');card.style.cssText='padding:.8rem;border:1px solid var(--border-color,#52616b);border-radius:.5rem;overflow-wrap:anywhere;min-width:0';
      card.append(el('strong',r.id),el('h3',`${r.title} · ${r.status}`));
      const dl=el('dl');for(const [k,v] of r.fields){dl.append(el('dt',k),el('dd',shown(v)));}card.append(dl);
      const links=el('div');links.className='cockpit-pagination';for(const l of r.links){const b=el('button',l.label);b.type='button';b.dataset.reviewFile=l.path;links.append(b);}
      if(kind!=='questions')for(const q of r.question)links.append(button(`Frage ${q}`,()=>jump('questions',q)));
      if(kind==='questions')links.append(button('Verknüpfte aktive Experimente',()=>jump('active',r.id)),button('Verknüpfte Archive',()=>jump('archive',r.id)),button('Verknüpfte offene Reviews',()=>jump('reviews',r.id)),button('Verknüpfte abgeschlossene Reviews',()=>jump('completed',r.id)));
      if(!['active','archive'].includes(kind))for(const id of r.experiment)links.append(button(`Experiment ${id}`,()=>jump('active',id)),button(`Archiv ${id}`,()=>jump('archive',id)));
      card.append(links);list.append(card);
    }
    pageIndicator.textContent=`Seite ${page+1} / ${Math.max(1,Math.ceil(filtered.length/chunk))}`;prev.disabled=page===0;next.disabled=(page+1)*chunk>=filtered.length;
  }
  async function load(force=false){if(loading||(!force&&Date.now()-last<60000))return;loading=true;sourceStatus.textContent='Quellen werden geladen …';const entries=Object.entries(endpoints);const settled=await Promise.allSettled(entries.map(async ([,url])=>{const response=await fetch(url,{headers:{Accept:'application/json'},cache:'no-store',signal:AbortSignal.timeout(15000)});if(!response.ok)throw Error(String(response.status));return response.json();}));data={};failures=[];settled.forEach((v,i)=>{if(v.status==='fulfilled')data[entries[i][0]]=v.value;else failures.push(entries[i][1]);});rows=centralResearchRows(data);last=Date.now();loading=false;sourceStatus.textContent=`Abruf ${new Date(last).toLocaleTimeString('de-DE')} · ${failures.length?`Nicht verfügbar: ${failures.join(', ')} (keine Vollständigkeitsbehauptung)`:'Alle angefragten API-Quellen antworteten'}. Laufzahlen sind gemeldete Manifestwerte; einzelne Läufe über den jeweiligen Laufindex. Keine EVID aus Reviewanzahlen.`;for(const opt of category.options){opt.textContent=`${categories[opt.value]} (${rows[opt.value].length})`;}updateStatuses();render();}
  category.addEventListener('change',()=>{page=0;updateStatuses();render();});search.addEventListener('input',()=>{page=0;render();});status.addEventListener('change',()=>{page=0;render();});
  window.addEventListener('mhrn:route',e=>{if(e.detail.area==='science'&&e.detail.route==='overview')load();});
  const visible=()=>!document.hidden && document.body.dataset.currentArea==='science' && !panel.closest('[hidden]');
  const refreshTimer=setInterval(()=>{if(visible())load();},60000);
  document.addEventListener('visibilitychange',()=>{if(visible())load();});
  window.addEventListener('beforeunload',()=>clearInterval(refreshTimer),{once:true});
  if(document.body.dataset.currentArea==='science' || location.hash.includes('/science/overview')) load();
}