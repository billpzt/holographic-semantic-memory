function evidencePanel(data, active, records, toggle, inspect) {
  const byId = id => document.getElementById(id);
  const plain = s => s.replace(/^tk_/, "").replaceAll("_", " ");
  const description = a => plain(a.context_role)+" = "+plain(a.context_token)+" → "+plain(a.target_role)+" = "+plain(a.category);
  const choices = byId("hypothesis"), minimum = byId("minimum");
  const rules = data.abstractions;
  for (const a of rules) choices.append(new Option(description(a)+" · "+a.pattern, a.id));
  choices.hidden = rules.length < 2;
  const box = byId("evidenceRows");
  if (!rules.length) {
    byId("ruleContent").hidden=true;
    byId("ruleEmpty").hidden=false;
    return {render(){},reset(){}};
  }
  function render() {
    const a = rules[choices.selectedIndex];
    const accepted = activeAbstractions([a],active,+minimum.value)[0];
    const included = a.evidence.filter(e=>active.has(e.id));
    const support = included.filter(e=>e.status==="support");
    const other = included.filter(e=>e.status==="other");
    const observed = support.length+other.length;
    const missing = included.length-observed;
    const examples = new Set(support.map(e=>e.token).filter(t=>t!==a.category));
    byId("ruleState").textContent=accepted ? "Supported hypothesis" : "Insufficient evidence";
    byId("ruleState").classList.toggle("warn",!accepted);
    byId("ruleTitle").textContent = a.context_role==="subject" && a.target_role==="location" ?
      "Where was the "+plain(a.context_token)+" observed?" : description(a);
    const category = plain(a.category);
    byId("claim").textContent = accepted ?
      support.length+" of "+observed+" recorded "+plain(a.target_role)+" values fall under “"+category+"”." :
      "This hypothesis needs "+minimum.value+" supporting records and two distinct examples of “"+category+"”.";
    byId("fraction").textContent=observed ? Math.round(100*support.length/observed)+"%" : "—";
    byId("ratio").style.setProperty("--portion",observed ? 100*support.length/observed+"%" : "0%");
    byId("summaryCounts").textContent=support.length+" support · "+other.length+" other · "+missing+" missing";
    byId("ruleId").textContent=a.pattern+" · "+a.id;
    byId("examples").textContent=examples.size ? [...examples].sort().map(plain).join(" + ")+" → "+category : "No active examples";
    const oldFocus=document.activeElement?.dataset.evidence;
    const list=[];
    for (const e of a.evidence) {
      const r=records.get(e.id), on=active.has(e.id);
      const row=document.createElement("div");
      row.className="citation "+(on ? e.status : "off");
      const check=document.createElement("input");
      check.type="checkbox";check.checked=on;check.disabled=on && active.size===1;
      check.setAttribute("aria-label","Use evidence "+e.id);
      check.dataset.evidence=e.id;check.onchange=()=>toggle(e.id,check.checked);
      const record=document.createElement("button");
      record.disabled=!on;
      record.title="Inspect this memory in the wave field";
      record.textContent=r.text;
      const id=document.createElement("small");id.textContent=e.id;record.append(id);
      record.onclick=()=>inspect(e.id,"role:"+a.target_role+"="+a.category);
      const path=document.createElement("span");
      path.textContent=e.path.length ? e.path.map(plain).join(" → ") : e.token ? plain(e.token) : "Unrecorded";
      const status=document.createElement("strong");
      status.textContent=on ? {support:"Supports",other:"Other",missing:"Missing"}[e.status] : "Off";
      row.append(check,record,path,status);list.push(row);
    }
    box.replaceChildren(...list);
    if(oldFocus) list.find(row=>row.firstChild.dataset.evidence===oldFocus)?.firstChild.focus({preventScroll:true});
  }
  choices.onchange=render;minimum.onchange=render;
  return {render,reset(){choices.selectedIndex=data.demo ? Math.max(0,rules.findIndex(r=>r.context_token==="tk_frog")) : 0;minimum.value="2";}};
}
