// Probability of at least k shared members under independent fixed-size sets.
function overlapTail(n,a,b,k) {
  function logChoose(total,count) {
    let sum=0;
    for(let i=1;i<=Math.min(count,total-count);i++) sum+=Math.log((total-i+1)/i);
    return sum;
  }
  if(k<=Math.max(0,a+b-n)) return 1;
  let term=logChoose(a,k)+logChoose(n-a,b-k)-logChoose(n,b), sum=Math.exp(term);
  for(let i=k;i<Math.min(a,b);i++){
    term+=Math.log((a-i)*(b-i)/((i+1)*(n-a-b+i+1)));
    sum+=Math.exp(term);
  }
  return Math.min(1,sum);
}

function evaluateConcept(c, candidates) {
  const populationSet=new Set(), contexts=new Set(), left=new Set(), right=new Set();
  const counts=new Map();
  for(const {member,context,status} of c.evidence) {
    if(!member || !context) continue;
    populationSet.add(member); contexts.add(context);
    if(context===c.contexts[0]) left.add(member);
    if(context===c.contexts[1]) right.add(member);
    if(status==="support") {
      const key=JSON.stringify([member,context]);
      counts.set(key,(counts.get(key)||0)+1);
    }
  }
  const population=populationSet.size, novelty=1-c.members.length/population;
  const members=new Set(c.members);
  let nearest=null,redundancy=0;
  for(const x of candidates) {
    if(x.id===c.id || x.pattern!==c.pattern || x.member_role!==c.member_role || x.context_role!==c.context_role) continue;
    const shared=x.members.filter(m=>members.has(m)).length;
    const similarity=shared/(members.size+x.members.length-shared);
    if(similarity>redundancy || (similarity>0 && similarity===redundancy && x.id<nearest)) {
      nearest=x.id; redundancy=similarity;
    }
  }
  const p=overlapTail(population,left.size,right.size,members.size);
  const tests=contexts.size*(contexts.size-1)/2, adjusted=Math.min(1,p*tests);
  const recovered=[...counts.values()].reduce((s,n)=>s+(n>1?n:0),0);
  const predictive=recovered/c.support;
  const reasons=[];
  if(redundancy>=.8) reasons.push("redundancy");
  if(adjusted>.05+1e-12) reasons.push("adjusted");
  if(predictive<.5) reasons.push("predictive");
  if(novelty<.2-1e-12) reasons.push("novelty");
  const decision=redundancy>=.8?"review":reasons.length?"monitor":"retain";
  return {novelty,redundancy,nearest,p,adjusted,tests,population,predictive,recovered,decision,reasons};
}

function renderEvaluation(c, candidates) {
  const $=id=>document.getElementById(id);
  $("evaluation").hidden=!c;
  if(!c) return;
  const e=evaluateConcept(c,candidates);
  const pct=v=>(100*v).toFixed(1).replace(/\.0$/,"")+"%";
  $("decision").textContent={retain:"Retain",review:"Review overlap",monitor:"Monitor"}[e.decision];
  $("decision").dataset.level=e.decision;
  const metrics=[
    ["Novelty",pct(e.novelty),c.members.length+" of "+e.population+" eligible tokens belong"],
    ["Adjusted p",e.adjusted<.001?"<0.001":e.adjusted.toFixed(3),e.tests+" context pair"+(e.tests===1?"":"s")+" tested"],
    ["Held-out recovery",pct(e.predictive),e.recovered+" of "+c.support+" links recovered"],
    ["Redundancy",pct(e.redundancy),e.nearest?"Closest member overlap":"No overlapping peer"]
  ];
  $("metrics").replaceChildren(...metrics.map(([title,value,caption])=>{
    const div=document.createElement("div");
    for(const [tag,text] of [["span",title],["strong",value],["small",caption]]) {
      const el=document.createElement(tag);el.textContent=text;div.append(el);
    }
    return div;
  }));
  const warnings={adjusted:"Overlap is consistent with chance",novelty:"The group covers most eligible tokens",predictive:"Fewer than half the links survive a holdout",redundancy:"Another proposal has similar members"};
  $("why").textContent=e.reasons.length?e.reasons.map(k=>warnings[k]+".").join(" "):"This proposal meets all four retention criteria.";
  $("peer").hidden=!e.nearest;
  $("peer").onclick=()=>{ $("proposal").value=e.nearest; $("proposal").onchange(); };
}
