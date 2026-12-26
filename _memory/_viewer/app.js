(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const data = JSON.parse($("hsm-data").textContent);
  const records = new Map(data.records.map(r => [r.id, r]));
  const active = new Set(), d = data.dimensions;
  const cue = $("cue"), bins = $("bins"), cursor = $("cursor");
  const modes = document.querySelectorAll("[data-mode]");
  let mode, selected, full, result, frame;
  const label = s => s.replace(/^tk_/, "").replaceAll("_", " ");
  $("dataset").textContent = data.demo ? "DEMO DATA" : "LOCAL SNAPSHOT";
  bins.max = cursor.max = d;
  for (const group of ["token", "role"]) {
    const g = document.createElement("optgroup");
    g.label = group === "role" ? "By role" : "Any role";
    for (const key of Object.keys(data.cues).filter(k => k.startsWith(group + ":"))) {
      const title = key.split(":")[1].split("=").map(label).join(" · ");
      g.append(new Option(title[0].toUpperCase() + title.slice(1), key));
    }
    cue.append(g);
  }
  const rows = new Map();
  for (const r of data.records) {
    const row = document.createElement("div");
    row.className = "row";
    row.innerHTML = '<input type="checkbox"><button><span class="line"><span class="name"></span><span class="score"></span></span><div class="track"><div class="bar"></div></div></button>';
    const check = row.firstChild, btn = row.lastChild;
    check.setAttribute("aria-label", "Include " + r.id);
    row.querySelector(".name").textContent = r.text;
    check.onchange = () => {
      if (check.checked) active.add(r.id);
      else active.delete(r.id);
      update(true);
    };
    btn.onclick = () => { selected = r.id; mode = "interference"; display(); };
    rows.set(r.id, row);
  }
  function plot() {
    const canvas = $("spectrum"), ratio = window.devicePixelRatio || 1;
    const w = canvas.width = Math.round(canvas.clientWidth * ratio);
    const h = canvas.height = Math.round(canvas.clientHeight * ratio);
    const ctx = canvas.getContext("2d");
    const mag = k => Math.hypot(full.wave[2*k], full.wave[2*k+1]);
    let peak = 1e-10;
    for (let k=0;k<d;k++) peak = Math.max(peak,mag(k));
    for (let x=0;x<w;x++) {
      let height = 0;
      for (let k=Math.floor(x*d/w);k<Math.min(d,Math.ceil((x+1)*d/w));k++) height=Math.max(height,mag(k));
      ctx.fillStyle = x*d/w < result.bins ? "#47bfb8" : "#364660";
      ctx.fillRect(x,h,1,-height*h/peak);
    }
    const k = +cursor.value-1;
    ctx.fillStyle = "#fff";
    ctx.fillRect((k+.5)*w/d,0,Math.ceil(ratio),h);
    $("probe").textContent = "#" + (k+1) + "  ·  |F| " + mag(k).toFixed(2) + "  ·  " +
      Math.atan2(full.wave[2*k+1],full.wave[2*k]).toFixed(2) + " rad" + (k>=result.bins ? "  ·  excluded" : "");
  }
  function paint() {
    const [lo,hi,colors,title] = {
      intensity:["Low","High","#050a1b,#23184c,#10798b,#47dfd3,#fffbe0","Field intensity"],
      phase:["−π","+π","#6448ac,#63f1dc,#6448ac","Phase angle"],
      interference:["−","+","#8433d7,#202449,#e6ffff","Signed contrast"]
    }[mode];
    $("low").textContent=lo; $("high").textContent=hi;
    $("gradient").style.background="linear-gradient(90deg,"+colors+")";
    $("viewLabel").textContent=title;
    $("map").setAttribute("aria-label", title + " projection, " + result.bins + " retained bins");
    renderField($("map"), result, mode, records.get(selected).vector);
    plot();
  }
  function display() {
    modes.forEach(b => b.setAttribute("aria-pressed", b.dataset.mode === mode));
    for (const [id,row] of rows) row.lastChild.setAttribute("aria-pressed", id === selected);
    const r = records.get(selected), key = cue.value;
    const literal = Object.entries(r.slots).some(([role,token]) =>
      key === "token:"+token || key === "role:"+role+"="+token);
    const kind = literal ? "Recorded cue" : r.features[key] ? "Related cue" : "No indexed match";
    const title = document.createElement("strong"), p = document.createElement("p");
    title.textContent = kind + " · " + r.id;
    p.className = "small";
    p.textContent = Object.entries(r.slots).map(([k,v]) => label(k)+" = "+label(v)).join("   ·   ");
    $("detail").replaceChildren(title,p);
    paint();
  }
  function update(recompute) {
    const n = +bins.value;
    if (recompute) full = computeField(data, active, cue.value, d);
    result = n === d ? full : computeField(data, active, cue.value, n);
    if (!active.has(selected)) selected = result.scores[0].id;
    $("count").textContent = n.toLocaleString("en-US")+" / "+d.toLocaleString("en-US")+"  ·  "+(100*n/d).toFixed(n<d/100 ? 2 : 0)+"%";
    $("active").textContent = active.size+" of "+records.size+" active";
    const scores = new Map(result.scores.map(s=>[s.id,s.score]));
    const peak = result.scores.reduce((v,s)=>Math.max(v,Math.abs(s.score)),1e-10);
    const focus = document.activeElement;
    for (const id of [...scores.keys(), ...[...records.keys()].filter(k=>!active.has(k))]) {
      const row = rows.get(id), score = scores.get(id);
      row.firstChild.checked = active.has(id);
      row.firstChild.disabled = active.size === 1 && active.has(id);
      row.lastChild.disabled = !active.has(id);
      row.querySelector(".score").textContent = score == null ? "Off" : score.toFixed(3);
      const bar = row.querySelector(".bar");
      bar.style.width = 100*Math.abs(score || 0)/peak+"%";
      bar.style.background = score<0 ? "#b491f7" : "var(--mint)";
      $("list").append(row);
    }
    if (focus && $("list").contains(focus)) focus.focus({preventScroll:true});
    display();
  }
  function reset() {
    records.forEach(r=>active.add(r.id));
    cue.value = data.cues["token:tk_water"] ? "token:tk_water" : cue.options[0].value;
    bins.value=d; cursor.value=1; selected=null; mode="intensity"; update(true);
  }
  modes.forEach(b=>b.onclick=()=>{mode=b.dataset.mode;display();});
  $("reset").onclick=reset;
  cue.onchange=()=>{selected=null;mode="interference";update(true);};
  bins.oninput=()=>{cancelAnimationFrame(frame);frame=requestAnimationFrame(()=>update(false));};
  cursor.oninput=plot;
  $("spectrum").onpointerdown=e=>{
    cursor.value=1+Math.floor(e.offsetX*d/e.currentTarget.clientWidth);
    plot();
  };
  reset();
  new ResizeObserver(paint).observe($("map"));
})();
