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
    d.children[0].textContent = k.replace(/\s*\(.*$/, ""); d.children[0].title = k; d.children[2].textContent = fmt(n);
    return d; }));
}

function volumes(v) {
  $("vol").hidden = !v; if (!v) return;
  const has = v.available;
  ["vol-chart", "vol-crops", "vol-qt"].forEach(id => $(id).replaceChildren());
  $("vol-table").innerHTML = "";
  if (!has) { $("vol-total").textContent = "No call counts"; $("vol-note").textContent = v.note; return; }
  $("vol-total").textContent = `${fmt(v.total_calls)} calls`;
  const max = Math.max(1, ...v.monthly.map(m => m[1]));
  const ch = $("vol-chart"); ch.replaceChildren(...v.monthly.map(([ym, n]) => {
    const b = document.createElement("div"); b.className = "b"; b.style.height = `${Math.max(1, 100 * n / max)}%`;
    const [y, m] = ym.split("-"); b.dataset.tip = `${MON[+m]} ${y}: ${fmt(n)} calls`; b.setAttribute("aria-label", b.dataset.tip); return b; }));
  ch.setAttribute("aria-label", `Calls per month, ${v.monthly.length} months, peak ${fmt(max)}`);
  $("vol-table").innerHTML = "<tr><th>Month</th><th>Calls</th></tr>" + v.monthly.map(([ym, n]) => `<tr><td>${ym}</td><td>${fmt(n)}</td></tr>`).join("");
  hbars($("vol-crops"), v.top_crops); hbars($("vol-qt"), v.top_query_types);
  $("vol-note").textContent = `${v.note} ${v.note_counts} Source: ${v.source}, built ${v.created}.` + (v.crop_calls != null ? ` Calls for the chosen crop: ${fmt(v.crop_calls)}.` : "");
}

function themesView(r) {
  const t = r.themes, list = $("th-list");
  if (!t) { $("th-note").textContent = r.themes_note; list.replaceChildren(); return; }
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

async function load() {
  const st = $("f-state").value; if (!st) return;
  const p = new URLSearchParams({state_name: st});
  for (const k of ["district", "year", "crop"]) if ($("f-" + k).value) p.set(k, $("f-" + k).value);
  const r = await (await fetch("/api/board?" + p)).json();
  $("banner").hidden = !r.standin;
  $("banner").textContent = "DEVELOPMENT STAND-IN: themes use word hashing, NOT Param 2. Themes are not real. (Call counts are real.)";
  volumes(r.volumes); themesView(r);
}

async function stateChanged() {
  const o = await (await fetch("/api/board/options?state_name=" + encodeURIComponent($("f-state").value))).json();
  fill($("f-district"), o.districts || [], "All districts"); fill($("f-year"), o.years || [], "All years"); fill($("f-crop"), o.crops || [], "All crops");
  load();
}

(async () => {
  const o = await (await fetch("/api/board/options")).json();
  fill($("f-state"), o.states, "Choose a state"); $("f-state").value = o.states[0].value;
  $("f-state").onchange = stateChanged; for (const k of ["district", "year", "crop"]) $("f-" + k).onchange = load;
  stateChanged();
})();
