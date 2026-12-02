// Colony Picker Mission Control: polls /api/state and draws it. No libraries.
"use strict";

const $ = (s, el = document) => el.querySelector(s);
const C = { sheet: "#3e483e", grid: "rgba(205,210,195,0.35)", ink: "#efe8d0", muted: "#9aa597", done: "#78dcd2",
  active: "#ff9a1f", crash: "#ff4b4b", old: "rgba(200,170,110,0.45)",
  ev: { pick: "#e66e50", dip: "#6aa0ff", wash: "#78dcd2", agar: "#f5e196" } };
const KEEP = 0.7;
let S = null, version = -1, lastSpoken = null, browserVoice = false, muted = false;
const images = new Map();

function img(url) {
  if (!images.has(url)) {
    const im = new Image();
    im.onload = () => S && drawDeck(S);
    im.src = url;
    images.set(url, im);
  }
  return images.get(url);
}

async function post(path, body) {
  const r = await fetch(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) });
  const j = await r.json();
  if (!r.ok) throw new Error(j.error || r.statusText);
  return j;
}

// ---------------------------------------------------------------- live view
function render(s) {
  S = s;
  const cur = s.experiments[s.experiments.length - 1];
  // Headline: the newest thing that happened.
  const last = [...s.notes].reverse().find(n => n.kind !== "test");
  const h = $("#headline");
  h.className = "headline";
  if (s.complete_in) h.classList.add("done");
  if (last && last.kind === "crash" && cur && cur.crashed_in_move) h.classList.add("crash");
  h.textContent = !cur ? (s.found ? "Starting the replay." : "Waiting for the first experiment.")
    : last && last.kind !== "experiment" ? last.text : `Experiment ${cur.n}`;
  $("#intent").textContent = cur && cur.rationale ? `Experiment ${cur.n}: ${cur.rationale}` : "";

  // The rail.
  const rail = $("#rail");
  rail.innerHTML = "";
  s.steps.forEach((st, i) => {
    const li = document.createElement("li");
    li.className = st.state;
    li.innerHTML = `<span class="dot">${i + 1}</span>${st.label}<span class="what">${st.what && st.id.startsWith("pick") ? st.what : ""}</span>`;
    li.setAttribute("aria-label", `${st.label}: ${st.state}`);
    rail.appendChild(li);
  });

  // Photo.
  const p = s.latest_photo, im = $("#photo");
  if (p) {
    if (im.getAttribute("src") !== p.url) im.src = p.url;
    im.classList.add("on");
    $("#nophoto").hidden = true;
    const nz = p.nozzle || [0, 0, 0];
    $("#photo-caption").textContent = `Experiment ${p.experiment}, after move ${p.move}. Nozzle at x ${nz[0].toFixed(0)}, y ${nz[1].toFixed(0)}, height ${nz[2].toFixed(0)} mm.`;
  } else {
    im.classList.remove("on");
    $("#nophoto").hidden = false;
  }

  // Numbers.
  const t = s.totals;
  $("#distance").textContent = `${Math.round(t.distance_mm).toLocaleString()} mm`;
  $("#photos").textContent = t.photos;
  $("#crashes").textContent = t.crashes;
  $("#best").textContent = s.best ? `${s.best.steps} of 7, exp. ${s.best.experiment}` : "none";
  $("#used").textContent = cur ? cur.n : 0;
  $("#budget").textContent = t.budget;

  // Budget strip.
  const strip = $("#budget-strip");
  strip.innerHTML = "";
  const byN = new Map(s.experiments.map(e => [e.n, e]));
  const slots = Math.max(t.budget, cur ? cur.n : 0);
  for (let n = 1; n <= slots; n++) {
    const li = document.createElement("li");
    li.textContent = n;
    const e = byN.get(n);
    if (e) {
      li.classList.add("used");
      if (e.crashed_in_move) li.classList.add("crashed");
      if (e.steps.some(x => x.id === "park")) li.classList.add("complete");
      if (!e.finished) li.classList.add("current");
    }
    if (n > t.budget) li.classList.add("late");
    strip.appendChild(li);
  }
  strip.style.gridTemplateColumns = `repeat(${slots}, 1fr)`;

  // Moves of the current experiment.
  const mv = $("#moves");
  mv.innerHTML = "";
  if (cur) {
    const photoMoves = new Set(cur.photos.map(x => x.move));
    const evMoves = new Set(cur.events.filter(e => e.kind !== "agar").map(e => e.move));
    for (let k = 1; k <= cur.moves_requested; k++) {
      const li = document.createElement("li");
      li.textContent = k;
      if (k <= cur.revealed) li.classList.add("done");
      if (photoMoves.has(k)) li.classList.add("photo");
      if (evMoves.has(k)) li.classList.add("event");
      if (cur.crashed_in_move === k) li.classList.add("crash");
      mv.appendChild(li);
    }
  }

  // Feed.
  const feed = $("#feed");
  feed.innerHTML = "";
  [...s.notes].reverse().slice(0, 30).forEach(n => {
    const li = document.createElement("li");
    li.className = n.kind;
    li.innerHTML = `<time>${n.t}</time>`;
    li.appendChild(document.createTextNode(n.text));
    feed.appendChild(li);
  });

  // Controls and sources.
  const nf = s.notify;
  $("#source").textContent = `${s.mode === "demo" ? "Demo replay of a scripted run (not an AI agent)" : `Live from ${s.lab}`}. ` +
    `Slack ${nf.slack ? "on" : "off"}.`;
  $("#source").title = s.lab;
  muted = nf.muted;
  const mb = $("#mute");
  mb.setAttribute("aria-pressed", String(muted));
  mb.textContent = muted ? "Muted" : "Mute";
  $("#laptop-voice").checked = nf.laptop_voice && nf.laptop_voice_on;
  $("#laptop-voice").disabled = !nf.laptop_voice;
  $("#pause").setAttribute("aria-pressed", String(s.paused));
  $("#pause").textContent = s.paused ? "Paused" : "Pause";
  $("#level").value = nf.voice_level;
  speakNew(s.notes);
  drawDeck(s);
}

function speakNew(notes) {
  const maxId = notes.length ? notes[notes.length - 1].id : 0;
  if (lastSpoken === null || maxId < lastSpoken) { lastSpoken = maxId; return; }   // first load or restart
  for (const n of notes) {
    if (n.id <= lastSpoken) continue;
    if (n.speak && browserVoice && !muted && "speechSynthesis" in window) {
      speechSynthesis.speak(new SpeechSynthesisUtterance(n.text));
    }
  }
  lastSpoken = maxId;
}

function drawDeck(s) {
  const cv = $("#deck"), ctx = cv.getContext("2d");
  const k = cv.width / 250, H = 210;
  const X = x => x * k, Y = y => (H - y) * k;
  ctx.fillStyle = C.sheet;
  ctx.fillRect(0, 0, cv.width, cv.height);
  const cam = s.camera;
  // Photos, highest first so closer ones lie on top. The photo where each experiment ended is left out.
  const photos = s.experiments.flatMap(e => e.photos).filter(p => p.nozzle && p.footprint)
    .sort((a, b) => b.nozzle[2] - a.nozzle[2]);
  for (const p of photos) {
    const im = img(p.url);
    if (!im.complete || !im.naturalWidth) continue;
    const [fw, fh] = p.footprint;
    ctx.save();
    ctx.translate(X(p.nozzle[0] + cam.dx), Y(p.nozzle[1] + cam.dy));
    ctx.rotate(cam.turn_deg * Math.PI / 180);
    // Only the middle of each photo: the edges are where an unknown mount angle misplaces things most.
    const c = KEEP, sw = im.naturalWidth * c, sh = im.naturalHeight * c;
    ctx.drawImage(im, (im.naturalWidth - sw) / 2, (im.naturalHeight - sh) / 2, sw, sh,
      -fw * c * k / 2, -fh * c * k / 2, fw * c * k, fh * c * k);
    ctx.restore();
  }
  // The bed outline and its printed grid (public positions).
  ctx.strokeStyle = C.grid;
  ctx.lineWidth = 1.5;
  for (let gx = 0; gx <= 250; gx += 50) { ctx.beginPath(); ctx.moveTo(X(gx), Y(5)); ctx.lineTo(X(gx), Y(205)); ctx.stroke(); }
  for (let gy = 5; gy <= 205; gy += 50) { ctx.beginPath(); ctx.moveTo(X(0), Y(gy)); ctx.lineTo(X(250), Y(gy)); ctx.stroke(); }
  // Start.
  const [sx, sy] = s.start;
  ctx.strokeStyle = C.ink; ctx.lineWidth = 3;
  ctx.strokeRect(X(sx) - 11, Y(sy) - 11, 22, 22);
  // Paths.
  s.experiments.forEach((e, i) => {
    const last = i === s.experiments.length - 1;
    if (e.path.length < 2) return;
    ctx.beginPath();
    e.path.forEach((p, j) => j ? ctx.lineTo(X(p[0]), Y(p[1])) : ctx.moveTo(X(p[0]), Y(p[1])));
    ctx.strokeStyle = last ? C.active : C.old;
    ctx.lineWidth = last ? 5 : 2;
    ctx.lineJoin = "round";
    ctx.stroke();
  });
  const cur = s.experiments[s.experiments.length - 1];
  if (!cur) return;
  for (const ev of cur.events) {
    const p = cur.path[ev.move];
    if (!p || !C.ev[ev.kind]) continue;
    ctx.beginPath(); ctx.arc(X(p[0]), Y(p[1]), 10, 0, 2 * Math.PI);
    ctx.fillStyle = C.ev[ev.kind]; ctx.fill();
    ctx.lineWidth = 3; ctx.strokeStyle = "#18201a"; ctx.stroke();
  }
  const end = cur.path[cur.path.length - 1];
  const ex = X(end[0]), ey = Y(end[1]);
  if (cur.crashed_in_move) {
    ctx.strokeStyle = C.crash; ctx.lineWidth = 7;
    ctx.beginPath(); ctx.moveTo(ex - 16, ey - 16); ctx.lineTo(ex + 16, ey + 16);
    ctx.moveTo(ex - 16, ey + 16); ctx.lineTo(ex + 16, ey - 16); ctx.stroke();
  } else {
    ctx.beginPath(); ctx.arc(ex, ey, 14, 0, 2 * Math.PI);
    ctx.strokeStyle = C.active; ctx.lineWidth = 5; ctx.stroke();
  }
  ctx.fillStyle = C.ink;
  ctx.font = "600 26px 'Avenir Next Condensed', sans-serif";
  ctx.fillText(`height ${end[2].toFixed(1)} mm`, Math.min(ex + 20, cv.width - 170), Math.max(ey - 18, 30));
}

async function poll() {
  try {
    const r = await fetch("/api/state", { cache: "no-store" });
    const s = await r.json();
    if (s.version !== version) { version = s.version; render(s); }
  } catch (e) { $("#headline").textContent = "Mission control is not answering. Is app.py still running?"; }
  setTimeout(poll, 400);
}

// ---------------------------------------------------------------- controls
function wire() {
  document.querySelectorAll(".tabs button").forEach(b => b.addEventListener("click", () => {
    document.querySelectorAll(".tabs button").forEach(x => x.setAttribute("aria-selected", String(x === b)));
    document.querySelectorAll(".view").forEach(v => v.hidden = v.id !== `view-${b.dataset.view}`);
  }));
  $("#mute").addEventListener("click", () => { if (!muted) speechSynthesis && speechSynthesis.cancel(); post("/api/control", { action: "mute", value: !muted }); });
  $("#laptop-voice").addEventListener("change", e => post("/api/control", { action: "laptop_voice", value: e.target.checked }));
  $("#browser-voice").addEventListener("change", e => {
    browserVoice = e.target.checked;
    if (browserVoice && "speechSynthesis" in window) speechSynthesis.speak(new SpeechSynthesisUtterance("Browser voice on."));
  });
  $("#restart").addEventListener("click", () => { lastSpoken = null; post("/api/control", { action: "restart" }); });
  $("#pause").addEventListener("click", () => post("/api/control", { action: "pause", value: !(S && S.paused) }));
  $("#pace").addEventListener("change", e => post("/api/control", { action: "pace", value: parseFloat(e.target.value) }));
  $("#level").addEventListener("change", e => post("/api/control", { action: "voice_level", value: e.target.value }));
  $("#voice-test").addEventListener("click", () => post("/api/control", { action: "say" }));
  $("#export").addEventListener("click", async () => {
    const st = $("#export-status");
    st.textContent = "Rendering the GIF, about half a minute...";
    try {
      const j = await post("/api/export", {});
      st.innerHTML = `Saved <a href="${j.url}" target="_blank" rel="noopener">${j.name}</a> (${j.mb} MB) in mission-control/exports. `;
      if (S && S.notify.slack_upload) {
        const b = document.createElement("button");
        b.className = "pill"; b.textContent = "Send GIF to Slack";
        b.onclick = async () => { const r = await post("/api/slack_gif", { name: j.name }); b.textContent = r.queued ? "Sent to Slack" : r.reason; };
        st.appendChild(b);
      }
    } catch (e) { st.textContent = `The GIF failed: ${e.message}`; }
  });
}

// ---------------------------------------------------------------- morning check
async function morning() {
  const { samples } = await (await fetch("/api/samples")).json();
  const tpl = $("#tube-template");
  document.querySelectorAll(".tube").forEach(card => {
    const tube = card.dataset.tube, num = tube.slice(1);
    card.appendChild(tpl.content.cloneNode(true));
    $(".tube-name", card).textContent = `Tube ${num}`;
    const spec = {};
    card.querySelectorAll(".slot").forEach(slot => {
      const which = slot.dataset.slot, sel = $(".sample", slot), shot = $(".shot", slot), im = $("img", shot), box = $(".box", shot);
      samples.forEach(n => sel.add(new Option(n, n)));
      // Start with the two real before photos of this tube: they should come out as "no growth".
      const mine = samples.filter(n => n.startsWith(`tube${num}_`));
      if (mine.length) { sel.value = which === "before" ? mine[0] : mine[mine.length - 1]; }
      const setSample = () => { if (sel.value) { spec[which] = { sample: sel.value }; im.src = `/sample/${sel.value}`; box.hidden = true; delete spec[`box_${which}`]; } };
      sel.addEventListener("change", setSample);
      setSample();
      $("input[type=file]", slot).addEventListener("change", e => {
        const f = e.target.files[0]; if (!f) return;
        const rd = new FileReader();
        rd.onload = () => { spec[which] = { data: rd.result }; im.src = rd.result; sel.value = ""; box.hidden = true; delete spec[`box_${which}`]; };
        rd.readAsDataURL(f);
      });
      // Drag to draw the tube by hand. The box is kept as fractions of the photo.
      let a = null;
      const rect = () => {                    // where the photo really sits inside the box (object-fit: contain)
        const r = shot.getBoundingClientRect(), iw = im.naturalWidth || 3, ih = im.naturalHeight || 4;
        const sc = Math.min(r.width / iw, r.height / ih), w = iw * sc, h = ih * sc;
        return { x: r.left + (r.width - w) / 2, y: r.top + (r.height - h) / 2, w, h, r };
      };
      const frac = (e, q) => [Math.min(1, Math.max(0, (e.clientX - q.x) / q.w)), Math.min(1, Math.max(0, (e.clientY - q.y) / q.h))];
      const show = (f0, f1, q) => {
        const [x0, x1] = [Math.min(f0[0], f1[0]), Math.max(f0[0], f1[0])], [y0, y1] = [Math.min(f0[1], f1[1]), Math.max(f0[1], f1[1])];
        Object.assign(box.style, { left: `${q.x - q.r.left + x0 * q.w}px`, top: `${q.y - q.r.top + y0 * q.h}px`, width: `${(x1 - x0) * q.w}px`, height: `${(y1 - y0) * q.h}px` });
        box.hidden = false;
        return [x0, y0, x1, y1];
      };
      shot.addEventListener("pointerdown", e => { a = frac(e, rect()); shot.setPointerCapture(e.pointerId); });
      shot.addEventListener("pointermove", e => { if (a) show(a, frac(e, rect()), rect()); });
      shot.addEventListener("pointerup", e => {
        if (!a) return;
        const b = show(a, frac(e, rect()), rect());
        a = null;
        if (b[2] - b[0] > 0.02 && b[3] - b[1] > 0.04) spec[`box_${which}`] = b; else { box.hidden = true; delete spec[`box_${which}`]; }
      });
    });
    const out = $(".verdict", card);
    const go = async simulate => {
      if (!spec.before || (!simulate && !spec.after)) { out.textContent = "Choose a before and an after photo first."; return; }
      out.textContent = "Checking...";
      try {
        const j = await post("/api/morning", { tube, before: spec.before, after: simulate ? { simulate: true } : spec.after,
          box_before: spec.box_before || null, box_after: simulate ? null : (spec.box_after || null) });
        const words = { yes: "Growth: yes", no: "Growth: no, still clear", unclear: "Unclear, look by eye", unknown: "Could not check" }[j.call];
        out.innerHTML = `${j.simulated ? '<span class="sim">Test with a simulated cloudy photo, not a real result.</span>' : ""}<span class="call ${j.call}">${words}</span>`;
        out.appendChild(document.createTextNode(j.sentence));
        const imgs = card.querySelectorAll(".shot img");
        imgs[0].src = j.before_image; imgs[1].src = j.after_image;
        card.querySelectorAll(".box").forEach(b => b.hidden = true);
      } catch (e) { out.textContent = `The check failed: ${e.message}`; }
    };
    $(".run", card).addEventListener("click", () => go(false));
    $(".simulate", card).addEventListener("click", () => go(true));
  });
}

wire();
morning().then(() => {
  if (location.hash.startsWith("#morning")) $("#tab-morning").click();
  // #morning-check runs both checks on the photos already chosen (handy on stage and for testing).
  if (location.hash === "#morning-check") document.querySelectorAll(".tube .run").forEach(b => b.click());
});
poll();
