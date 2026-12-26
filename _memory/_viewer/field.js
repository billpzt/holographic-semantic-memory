/* Offline Fourier field helpers for the holographic memory viewer. */
(function (root) {
  "use strict";

  function interleavedLength(value, expected, name) {
    if (!value || value.length !== expected * 2) {
      throw new Error(name + " must contain " + (expected * 2) + " interleaved values");
    }
  }

  // Mirrors _engine/fourier.py: field += event_phase * weighted cue phases;
  // decoded = field * conj(query phase), and score is the real correlation
  // divided by retained bins and total absolute query weight.
  function computeField(data, activeIds, cue, bins, weights = {}) {
    if (!data || !Number.isInteger(data.dimensions) || data.dimensions < 1) {
      throw new Error("data.dimensions must be a positive integer");
    }
    if (!(activeIds instanceof Set)) throw new Error("activeIds must be a Set");
    if (typeof cue !== "string" || !cue) throw new Error("cue must be a non-empty feature label");
    const d = data.dimensions;
    const retained = bins == null ? d : bins;
    if (!Number.isInteger(retained) || retained < 1 || retained > d) {
      throw new Error("bins must be an integer from 1 through dimensions");
    }
    if (!data.cues || !data.cues[cue]) throw new Error("missing cue phase: " + cue);
    const query = data.cues[cue];
    interleavedLength(query, d, "cue phase");
    const wave = new Float64Array(d * 2);
    const records = data.records || [];
    for (const record of records) {
      if (!activeIds.has(record.id)) continue;
      interleavedLength(record.vector, d, "record vector");
      for (const label of Object.keys(record.features || {})) {
        const weight = Number(record.features[label]) * (weights[record.id] ?? 1);
        if (!Number.isFinite(weight)) throw new Error("feature weights must be finite");
        const phase = data.cues[label];
        if (!phase) throw new Error("missing cue phase: " + label);
        interleavedLength(phase, d, "cue phase");
        for (let k = 0; k < retained; k++) {
          const j = 2 * k, ar = record.vector[j], ai = record.vector[j + 1];
          const br = phase[j] * weight, bi = phase[j + 1] * weight;
          wave[j] += ar * br - ai * bi;
          wave[j + 1] += ar * bi + ai * br;
        }
      }
    }
    const decoded = new Float64Array(d * 2);
    for (let k = 0; k < retained; k++) {
      const j = 2 * k, ar = wave[j], ai = wave[j + 1], br = query[j], bi = query[j + 1];
      // Multiplication by conj(query).
      decoded[j] = ar * br + ai * bi;
      decoded[j + 1] = ai * br - ar * bi;
    }
    // Both full-width buffers have a zero suffix, matching a truncated Python field.
    const scores = [];
    const byId = new Map(records.map(r => [r.id, r]));
    for (const id of activeIds) {
      const record = byId.get(id);
      if (!record) continue;
      let dot = 0;
      for (let k = 0; k < retained; k++) {
        const j = 2 * k, ar = record.vector[j], ai = record.vector[j + 1];
        dot += ar * decoded[j] + ai * decoded[j + 1];
      }
      scores.push({ id, score: dot / retained });
    }
    scores.sort((a, b) => b.score - a.score || String(a.id).localeCompare(String(b.id)));
    return { wave, decoded, scores, bins: retained };
  }

  // Render all retained coefficients, reduced into at most 32 contiguous
  // complex sums. Each sum propagates as a plane wave; x stepping uses complex
  // recurrence, avoiding trigonometry inside the pixel loop.
  function renderField(canvas, result, mode, reference) {
    if (!canvas || !canvas.getContext || !result || !result.decoded) {
      throw new Error("canvas and a computed field result are required");
    }
    if (!["intensity", "phase", "interference"].includes(mode)) throw new Error("unknown render mode");
    const d = result.decoded.length >> 1;
    if (mode === "interference") interleavedLength(reference, d, "reference");
    const cssW = Math.max(1, canvas.clientWidth || canvas.width || 1);
    const cssH = Math.max(1, canvas.clientHeight || canvas.height || 1);
    const scale = Math.max(1, Math.min(2, root.devicePixelRatio || 1));
    const w = Math.max(1, Math.round(cssW * scale)), h = Math.max(1, Math.round(cssH * scale));
    if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
    const ctx = canvas.getContext("2d", { alpha: false });
    const gw = Math.min(320, w), gh = Math.min(180, Math.max(1, Math.round(gw * h / w)));
    const image = ctx.createImageData(gw, gh), pix = image.data;
    const coeff = mode === "interference" ? result.decoded : result.wave;
    if (!coeff) throw new Error("result.wave is required for this render mode");
    let maxAmp = 1e-12;
    for (let k = 0; k < d; k++) maxAmp = Math.max(maxAmp, Math.hypot(coeff[2*k], coeff[2*k+1]));
    const retained = Math.max(1, Math.min(d, result.bins || d));
    const count = Math.min(32, retained), waves = [];
    for (let n = 0; n < count; n++) {
      const start = Math.floor(n * retained / count), end = Math.max(start + 1, Math.floor((n + 1) * retained / count));
      let re = 0, im = 0, rr = 0, ri = 0;
      for (let k = start; k < end; k++) {
        re += coeff[2*k]; im += coeff[2*k+1];
        if (mode === "interference") { rr += reference[2*k]; ri += reference[2*k+1]; }
      }
      const mag = Math.hypot(re, im) / maxAmp;
      const angle = Math.atan2(im, re);
      const direction = n * 2.399963229728653;
      const spatial = 1.2 + ((n * 37) % 23) / 4;
      waves.push([Math.cos(direction) * spatial, Math.sin(direction) * spatial, angle,
        mag, Math.atan2(ri, rr), Math.hypot(rr, ri) / maxAmp]);
    }
    let peak = 1e-8;
    const values = new Float32Array(gw * gh);
    for (let y = 0; y < gh; y++) {
      const px = -6.5;
      const py = (y / Math.max(1, gh - 1) - 0.5) * 7;
      const initA = new Float64Array(count*2), initB = new Float64Array(count*2);
      const stepA = new Float64Array(count*2);
      for (let n = 0; n < count; n++) {
        const q = waves[n], a = q[0]*px + q[1]*py + q[2], da = q[0] * 13 / Math.max(1, gw-1);
        initA[2*n] = q[3]*Math.cos(a); initA[2*n+1] = q[3]*Math.sin(a);
        stepA[2*n] = Math.cos(da); stepA[2*n+1] = Math.sin(da);
        const b = q[0]*px + q[1]*py + q[4];
        initB[2*n] = q[5]*Math.cos(b); initB[2*n+1] = q[5]*Math.sin(b);
      }
      let sr = 0, si = 0, tr = 0, ti = 0;
      for (let n = 0; n < count; n++) { sr += initA[2*n]; si += initA[2*n+1]; tr += initB[2*n]; ti += initB[2*n+1]; }
      for (let x = 0; x < gw; x++) {
        const v = mode === "phase" ? Math.atan2(si, sr) :
          (mode === "interference" ? sr*tr + si*ti : sr*sr + si*si);
        values[y*gw+x] = v; peak = Math.max(peak, mode === "phase" ? 1 : Math.abs(v));
        for (let n = 0; n < count; n++) {
          const j = 2*n, ar = initA[j], ai = initA[j+1], cr = stepA[j], ci = stepA[j+1];
          const nr = ar*cr-ai*ci, ni = ar*ci+ai*cr;
          initA[j] = nr; initA[j+1] = ni; sr += nr-ar; si += ni-ai;
          const br = initB[j], bi = initB[j+1];
          const mr = br*cr-bi*ci, mi = br*ci+bi*cr;
          initB[j] = mr; initB[j+1] = mi; tr += mr-br; ti += mi-bi;
        }
      }
    }
    for (let i = 0; i < values.length; i++) {
      const v = values[i] / peak, p = i * 4;
      if (mode === "phase") {
        pix[p] = 90 - 12*Math.cos(v) + 58*Math.sin(v);
        pix[p+1] = 144 + 96*Math.cos(v);
        pix[p+2] = 198 + 22*Math.cos(v) - 32*Math.sin(v);
        pix[p+3] = 255;
      } else if (mode === "interference") {
        const q = Math.max(-1, Math.min(1, v));
        const t = Math.sqrt(Math.abs(q));
        pix[p] = q >= 0 ? 40 + 215*t : 30 + 102*t;
        pix[p+1] = q >= 0 ? 93 + 158*t : 28 + 23*t;
        pix[p+2] = q >= 0 ? 108 + 147*t : 70 + 145*t;
        pix[p+3] = 255;
      } else {
        const t = Math.pow(Math.max(0, Math.min(1, v)), 0.48);
        // Deep navy → violet shadow → teal/cyan → ivory crest.
        const stops = [[5,10,27],[35,24,76],[16,121,139],[71,223,211],[255,251,224]];
        const z = t * 4, a = Math.min(3, Math.floor(z)), f = z-a;
        pix[p] = stops[a][0]*(1-f)+stops[a+1][0]*f;
        pix[p+1] = stops[a][1]*(1-f)+stops[a+1][1]*f;
        pix[p+2] = stops[a][2]*(1-f)+stops[a+1][2]*f; pix[p+3] = 255;
      }
    }
    const off = document.createElement("canvas"); off.width = gw; off.height = gh;
    off.getContext("2d").putImageData(image, 0, 0);
    ctx.fillStyle = "#050a1b"; ctx.fillRect(0, 0, w, h);
    ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = "high";
    ctx.drawImage(off, 0, 0, w, h);
  }

  root.computeField = computeField;
  root.renderField = renderField;
})(typeof window !== "undefined" ? window : globalThis);
