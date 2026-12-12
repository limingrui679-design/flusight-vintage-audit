"use strict";
const byId = id => document.getElementById(id);
const share = (n, total) => total ? (100*n/total).toFixed(1)+"%" : "—";
function draw(data) {
  const horizon = byId("h").value, method = byId("method").value, q = Number(byId("q").value);
  const local = data.filter(r => r.horizon === horizon);
  const row = local.find(r => r.method === method && r.percentile === q);
  for (const [id,n] of Object.entries({tp:row.captured,fp:row.flagged-row.captured,fn:row.missed,tn:row.published-row.missed})) byId(id).textContent = n.toLocaleString("en-US");
  const plot = byId("frontier"); plot.replaceChildren();
  for (const r of local) {
    const dot=document.createElement("span");
    dot.className="point"+(r.method==="pooled"?" pool":"")+(r===row?" active":"");
    dot.style.left=100*r.flagged/r.cases+"%"; dot.style.bottom=100*r.captured/r.reversals+"%";
    dot.title=r.method+" · p"+r.percentile+" · "+share(r.flagged,r.cases)+" reviewed · "+share(r.captured,r.reversals)+" of reversals captured";
    plot.append(dot);
  }
  const metrics=byId("metrics"); metrics.replaceChildren();
  for (const [value,label] of [[share(row.flagged,row.cases),"sent for review"],[share(row.captured,row.reversals),"reversals captured"],[share(row.missed,row.published),"reversed after publication"]]) {
    const box=document.createElement("div"), number=document.createElement("b"),caption=document.createElement("small");
    number.textContent=value;caption.textContent=label;box.append(number,caption);metrics.append(box);
  }
}
fetch("publication.json").then(r=>{if(!r.ok)throw Error();return r.json()}).then(data=>{
  draw(data);document.querySelectorAll(".controls select").forEach(s=>s.addEventListener("change",()=>draw(data)));
}).catch(()=>{byId("metrics").textContent="Forecast results are unavailable. Open the comparison data below.";});
