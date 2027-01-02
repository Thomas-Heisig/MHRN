/** Read-only presentation of explicit release records, not external verification. */
function parts(version) {
  const match=String(version||'').match(/^v?(\d+(?:\.\d+)*)(?:[-.]?(alpha|beta|rc|a|b)[.]?(\d+))?$/i);
  if(!match) return null;
  const stage={alpha:0,a:0,beta:1,b:1,rc:2};
  return {numbers:match[1].split('.').map(Number),stage:match[2]?stage[match[2].toLowerCase()]:3,sequence:Number(match[3]||0)};
}
export function compareReleaseVersions(a,b) {
  const x=parts(a.version||a.pep440), y=parts(b.version||b.pep440);
  if(!x||!y) return String(a.version||'').localeCompare(String(b.version||''),undefined,{numeric:true});
  for(let i=0;i<Math.max(x.numbers.length,y.numbers.length);i++){
    const n=(x.numbers[i]||0)-(y.numbers[i]||0); if(n) return n;
  }
  return x.stage-y.stage||x.sequence-y.sequence;
}
export function releaseLinks(record) {
  if(record?.status!=='released'||record?.historical_tag_only===true)return {};
  const state=record.publication_state||{};
  const tag=state.github_tag;
  const doi=state.doi;
  return {
    github:state.github_release==='published'&&typeof tag==='string'&&/^v?\d+(?:\.\d+)*(?:[-.]?(?:alpha|beta|rc|a|b)\.?\d+)?$/i.test(tag)&&tag.replace(/^v/,'')===record.version ? `https://github.com/Thomas-Heisig/MHRN/releases/tag/${encodeURIComponent(tag)}` : null,
    doi:state.zenodo==='published_verified'&&typeof doi==='string'&&/^10\.5281\/zenodo\.\d+$/.test(doi) ? `https://doi.org/${doi}` : null,
  };
}
export function publishedSoftware(records) {
  return (Array.isArray(records)?records:[]).filter(r=>{const links=releaseLinks(r);return links.github&&links.doi;}).sort(compareReleaseVersions).at(-1)||null;
}
export function percentScore(value) {
  return typeof value==='number'&&Number.isFinite(value)?`${Math.round(Math.max(0,Math.min(1,value))*1000)/10}%`:'nicht bewertet';
}