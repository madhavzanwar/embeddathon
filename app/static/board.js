// Officer board. English UI (officers); crop names from labels.js not needed here (KCC labels are English).
const $ = id => document.getElementById(id);
const fmt = n => n.toLocaleString("en-IN");
const MON = ["", "Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"];

function fill(sel, items, allText) {
  const cur = sel.value;
  sel.replaceChildren(new Option(allText, ""), ...items.map(x => new Option(typeof x === "string" ? x : `${x.value.replace(/\s*\(.*$/, "")} (${x.n})`, typeof x === "string" ? x : x.value)));
  if ([...sel.options].some(o => o.value === cur)) sel.value = cur;
}

function hbars(el, pairs) {
  const max = Math.max(1, ...pairs.map(p => p[1]));
  el.replaceChildren(...pairs.map(([k, n]) => {
    const d = document.createElement("div"); d.className = "hbar";
    d.innerHTML = `<span></span><span class="t"><i style="width:${(100 * n / max).toFixed(1)}%"></i></span><span class="n"></span>`;
    d.children[0].textContent = /[A-Za-z]{2}/.test(k) ? k.replace(/\s*\(.*$/, "") : `Unlabelled (code ${k})`; d.children[0].title = k; d.children[2].textContent = fmt(n);
    return d; }));
}

function volumes(v) {
  $("vol").hidden = !v; if (!v) return;
  const has = v.available;
  ["vol-chart", "vol-axis", "vol-crops", "vol-qt"].forEach(id => $(id).replaceChildren());
  $("vol-table").innerHTML = ""; $("vol-read").textContent = "";
  // no counts: show the note only, never empty chart, table or bar lists
  for (const id of ["vol-chart", "vol-axis", "vol-read", "vol-tablebox", "vol-two"]) $(id).hidden = !has;
  if (!has) { $("vol-total").textContent = "No call counts"; $("vol-note").textContent = v.note; return; }
  $("vol-total").textContent = `${fmt(v.total_calls)} calls`;
  const max = Math.max(1, ...v.monthly.map(m => m[1]));
  // every month from first to last, so bar spacing is true time; a month absent from the archive is a gap, not zero
  const have = new Map(v.monthly), months = [];
  let [y, m] = v.monthly[0][0].split("-").map(Number); const [y2, m2] = v.monthly.at(-1)[0].split("-").map(Number);
  while (y < y2 || (y === y2 && m <= m2)) { months.push(`${y}-${String(m).padStart(2, "0")}`); if (++m > 12) { m = 1; y++; } }
  const ch = $("vol-chart"); ch.replaceChildren(...months.map(ym => {
    const b = document.createElement("div"), n = have.get(ym), [yy, mm] = ym.split("-");
    b.className = n === undefined ? "b gap" : "b"; b.style.height = n === undefined ? "100%" : `${Math.max(1, 100 * n / max)}%`;
    b.dataset.tip = n === undefined ? `${MON[+mm]} ${yy}: no data in archive` : `${MON[+mm]} ${yy}: ${fmt(n)} calls`;
    b.setAttribute("aria-label", b.dataset.tip); return b; }));
  v = {...v, _months: months};
  // x-axis: one label per year, placed at that year's first bar
  const n = v._months.length, ax = $("vol-axis"); ax.style.position = "relative"; ax.style.height = "1.2em";
  v._months.forEach((ym, i) => { if (i === 0 || ym.endsWith("-01")) { const s = document.createElement("span");
    s.textContent = ym.slice(0, 4); s.style.position = "absolute"; s.style.left = `${100 * i / n}%`; ax.append(s); } });
  ch.setAttribute("aria-label", `Calls per month, ${v.monthly.length} months, peak ${fmt(max)}`);
  pick(ch, ch.children.length - 1);
  $("vol-table").innerHTML = "<tr><th>Month</th><th>Calls</th></tr>" + v.monthly.map(([ym, n]) => `<tr><td>${ym}</td><td>${fmt(n)}</td></tr>`).join("");
  hbars($("vol-crops"), v.top_crops); hbars($("vol-qt"), v.top_query_types);
  $("vol-note").textContent = `${v.note} ${v.note_counts} Source: ${v.source}, built ${v.created}.` + (v.crop_calls != null ? ` Calls for the chosen crop: ${fmt(v.crop_calls)}.` : "");
}

function themesView(r) {
  const t = r.themes, list = $("th-list");
  if (!t) { $("th-note").textContent = r.themes_note; list.replaceChildren(); return; }
  if (!t.n_groups_total) { $("th-note").textContent = `${fmt(t.n_selected)} past answers in the cleaned sample here, but no group of ≥ ${r.min_size} similar ones. Choose a wider area or all years.`; list.replaceChildren(); return; }
  $("th-note").textContent = `${fmt(t.n_selected)} past answers in the cleaned sample for this choice; ${fmt(t.n_grouped)} fall into ${t.n_groups_total} themes of ≥ ${r.min_size}. `
    + `Sizes are sample counts (the sample is de-duplicated), so compare them with each other, not with the call numbers above.`;
  list.replaceChildren(...t.themes.map((x, k) => {
    const d = document.createElement("div"); d.className = "theme";
    const h = document.createElement("h3"); h.textContent = `${k + 1}. ${x.crop.replace(/\s*\(.*$/, "")}: ${x.words.join(", ") || "—"}`;
    const m = document.createElement("p"); m.className = "fine";
    m.textContent = `${x.size} sample answers (${Math.round(100 * x.share)}% of this choice) · ${Math.round(100 * x.crop_share)}% this crop · `
      + `${x.years.length ? (x.years[0] === x.years[1] ? x.years[0] : x.years.join("–")) : ""} · busiest months: ${x.top_months.map(m => MON[+m]).join(", ")}`;
    const q = document.createElement("p"); q.className = "q"; q.textContent = `Typical question: “${x.example_question}”`;
    const a = document.createElement("p"); a.className = "a"; a.textContent = `Answer given: ${x.example_answer}`;
    d.append(h, m, q, a); return d; }));
}

// Month readout under the chart: works by mouse, touch (tap or drag along the bars) and keyboard (arrow keys,
// Home/End). Uses each bar's own text, so a gap still reads "no data in archive", never 0.
function pick(ch, i) {
  const bars = ch.children; if (!bars.length) return;
  i = Math.max(0, Math.min(bars.length - 1, i)); ch.dataset.i = i;
  [...bars].forEach((b, k) => b.classList.toggle("sel", k === i));
  $("vol-read").textContent = bars[i].dataset.tip;
}
function barAt(ch, x) { const r = ch.getBoundingClientRect(), n = ch.children.length; return Math.floor((x - r.left + ch.scrollLeft) / (ch.scrollWidth / n)); }
(() => {
  const ch = $("vol-chart");
  ch.addEventListener("pointerdown", e => pick(ch, barAt(ch, e.clientX)));
  ch.addEventListener("pointermove", e => { if (e.pointerType === "mouse" || e.buttons) pick(ch, barAt(ch, e.clientX)); });
  ch.addEventListener("keydown", e => {
    const i = +ch.dataset.i || 0, step = {ArrowLeft: -1, ArrowRight: 1, PageUp: -12, PageDown: 12}[e.key];
    if (step) pick(ch, i + step); else if (e.key === "Home") pick(ch, 0); else if (e.key === "End") pick(ch, ch.children.length - 1); else return;
    e.preventDefault(); ch.children[+ch.dataset.i].scrollIntoView({block: "nearest", inline: "nearest"});
  });
})();

let seq = 0;   // only the newest request may paint (an older, slower answer must not overwrite it)
async function load() {
  const st = $("f-state").value; if (!st) return;
  const my = ++seq;
  const p = new URLSearchParams({state_name: st});
  for (const k of ["district", "year", "crop"]) if ($("f-" + k).value) p.set(k, $("f-" + k).value);
  const r = await (await fetch("/api/board?" + p)).json();
  if (my !== seq) return;
  $("banner").hidden = !r.standin;
  $("banner").textContent = "DEVELOPMENT STAND-IN: themes use word hashing, NOT Param 2. Themes are not real. (Call counts are real.)";
  volumes(r.volumes); themesView(r);
}

async function stateChanged() {
  const my = ++seq;
  const o = await (await fetch("/api/board/options?state_name=" + encodeURIComponent($("f-state").value))).json();
  if (my !== seq) return;
  fill($("f-district"), o.districts || [], "All districts"); fill($("f-year"), o.years || [], "All years"); fill($("f-crop"), o.crops || [], "All crops");
  load();
}

(async () => {
  const o = await (await fetch("/api/board/options")).json();
  fill($("f-state"), o.states, "Choose a state"); $("f-state").value = o.states[0].value;
  $("f-state").onchange = stateChanged; for (const k of ["district", "year", "crop"]) $("f-" + k).onchange = load;
  stateChanged();
})();
