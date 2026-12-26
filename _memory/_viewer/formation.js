/* A concept cue is the mean of the members' role-bound waves. It never
   changes the stored field or adds inferred observations to the evidence. */
function conceptCue(data, proposal) {
  const phase = new Float64Array(2 * data.dimensions);
  for (const member of proposal.members) {
    const vector = data.cues["role:" + proposal.member_role + "=" + member];
    for (let j=0; j<phase.length; j++) phase[j] += vector[j] / proposal.members.length;
  }
  return phase;
}

function formationPanel(data, active, records, toggle, inspect, cue, refresh) {
  const $ = id => document.getElementById(id);
  const label = key => key.replace(/^tk_/, "").replaceAll("_"," ");
  const select = $("proposal"), choices = data.concepts;
  const heading = c => label(c.member_role)+" · "+c.contexts.map(label).join(" + ")+" ("+label(c.context_role)+")";
  const panel = $("formation"), rules = $("abstractions");
  function switchView(show) {
    panel.hidden = !show; rules.hidden = show;
    $("showFormation").setAttribute("aria-pressed",show);
    $("showRules").setAttribute("aria-pressed",!show);
  }
  $("showFormation").onclick=()=>switchView(true);
  $("showRules").onclick=()=>switchView(false);
  switchView(choices.length>0);
  if (!choices.length) {
    $("formationBody").hidden=true;
    $("formationEmpty").hidden=false;
    return {render(){},reset(){},current(){return null;}};
  }
  for(const p of choices) select.append(new Option(heading(p)+" · "+p.pattern,p.id));
  const start = data.demo ? Math.max(0,choices.findIndex(p=>p.member_role==="subject" && p.context_role==="action")) : 0;
  const option = new Option("Proposed concept","concept:current");
  cue.append(option);
  let current, filter;
  function render() {
    const p = choices[select.selectedIndex];
    const candidates = activeConcepts(choices,active);
    current = candidates.find(item=>item.id===p.id);
    renderEvaluation(current,candidates);
    const supported = !!current;
    const included = p.evidence.filter(e=>active.has(e.id));
    const members = new Set(included.filter(e=>e.member && p.contexts.includes(e.context)).map(e=>e.member));
    const matches = member => p.contexts.map(k=>included.filter(e=>e.member===member && e.context===k).length);
    const eligible = [...members].filter(m=>matches(m).every(Boolean));
    $("formationStatus").textContent = supported ? "Proposed concept" : "Proposal withdrawn";
    $("formationStatus").classList.toggle("warn",!supported);
    $("proposalId").textContent=p.id;
    $("definition").textContent = "Each member appears in the "+label(p.member_role)+
      " role with both "+p.contexts.map(label).join(" and ")+" as the "+label(p.context_role)+".";
    $("members").textContent = supported ? current.members.map(label).join(" + ") : "Insufficient evidence";
    $("formationStats").textContent = supported ?
      current.members.length+" members · "+current.support+" supporting records" :
      eligible.length+" of 2 required members still qualify.";
    $("useConcept").disabled = !supported;
    if (supported) {
      data.cues[option.value] = conceptCue(data,current);
      option.textContent="Concept · "+heading(p);
    } else {
      delete data.cues[option.value];
      if (cue.value===option.value) {
        cue.value="role:"+p.context_role+"="+p.contexts[0];
        $("formationStats").textContent+=" Recall switched to "+label(p.contexts[0])+".";
      }
    }
    option.disabled = !supported;
    const matrix = $("pairs");
    matrix.replaceChildren();
    const head = matrix.insertRow();
    for(const key of [p.member_role,...p.contexts]){
      const th=document.createElement("th");th.textContent=label(key);head.append(th);
    }
    const allMembers = [...new Set(p.evidence.filter(e=>e.member && p.contexts.includes(e.context)).map(e=>e.member))].sort();
    for (const member of allMembers) {
      const row = matrix.insertRow();
      row.insertCell().textContent=label(member);
      matches(member).forEach((count,i)=>{
        const button=document.createElement("button");
        button.textContent=count || "—";
        button.setAttribute("aria-label",label(member)+" · "+label(p.contexts[i])+" · "+count+" records");
        button.setAttribute("aria-pressed",filter?.member===member && filter.context===p.contexts[i]);
        button.onclick=()=>{
          filter=button.getAttribute("aria-pressed")==="true" ? null : {member,context:p.contexts[i]};
          render();
        };
        row.insertCell().append(button);
      });
    }
    const list=$("trace"), focused=document.activeElement?.dataset.trace;
    list.replaceChildren();
    $("allEvidence").disabled=!filter;
    $("traceHeading").textContent=filter ? label(filter.member)+" · "+label(filter.context) : "Source memories";
    for(const e of p.evidence) {
      if(filter && (e.member!==filter.member || e.context!==filter.context)) continue;
      const row=document.createElement("div"), r=records.get(e.id), on=active.has(e.id);
      const status=!on ? "off" : !e.member || !e.context ? "missing" : !p.contexts.includes(e.context) ? "other" :
        eligible.includes(e.member) ? (supported ? "support" : "paired") : "partial";
      row.className="citation "+status;
      const check=document.createElement("input");
      check.type="checkbox";check.checked=on;check.disabled=on && active.size===1;
      check.dataset.trace=e.id;check.setAttribute("aria-label","Count "+e.id);
      check.onchange=()=>toggle(e.id,check.checked);
      const btn=document.createElement("button"), id=document.createElement("small");
      btn.textContent=r.text;id.textContent=e.id;btn.append(id);btn.disabled=!on;
      btn.onclick=()=>inspect(e.id,e.member ? "role:"+p.member_role+"="+e.member : Object.keys(r.features)[0]);
      const pair=document.createElement("span"), state=document.createElement("strong");
      pair.textContent=[e.member,e.context].map(t=>t ? label(t) : "—").join(" → ");
      state.textContent=status[0].toUpperCase()+status.slice(1);
      row.append(check,btn,pair,state);list.append(row);
      if(focused===e.id) check.focus({preventScroll:true});
    }
    if(!list.children.length) list.textContent="No records for this pair.";
  }
  $("allEvidence").onclick=()=>{ filter=null;render(); };
  $("useConcept").onclick=()=>inspect(null,option.value);
  select.onchange=()=>{filter=null;refresh();};
  return {render,current:()=>current,reset(){select.selectedIndex=start;filter=null;switchView(true);}};
}
