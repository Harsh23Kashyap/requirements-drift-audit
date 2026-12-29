import "@fontsource-variable/big-shoulders-display";
import "@fontsource-variable/public-sans";
import "./base.css";
import "./site.css";
import { loadData, loadVerdicts, passRate, unpack, type StudyData, type Task, type VerdictFile } from "./data";
import { changeBar, familyRows, intervalChart, referenceRows, regressionField, taskRows, verdictStrip } from "./charts";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

// Lucide "shuffle" (ISC)
const SHUFFLE = '<svg class="icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m18 14 4 4-4 4"/><path d="m18 2 4 4-4 4"/><path d="M2 18h1.973a4 4 0 0 0 3.3-1.7l5.454-8.6a4 4 0 0 1 3.3-1.7H22"/><path d="M2 6h1.972a4 4 0 0 1 3.6 2.2"/><path d="M22 18h-6.041a4 4 0 0 1-3.3-1.8l-.359-.45"/></svg>';
const PREFS_KEY = "what-prompts-dont-say:prefs";
// The saved example: trip plans, Llama 3.1 to 3.3, an unspecified prompt, one applicable example per version.
const SAVED = { task: "trip", update: "llama-31-33", prompt: 8, req: 7 };

interface Prefs { theme: "light" | "dark" | "system"; task: string; req: number; update: string; prompt: number }
const defaults: Prefs = { theme: "system", task: SAVED.task, req: SAVED.req, update: SAVED.update, prompt: SAVED.prompt };

const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const status = $("#status");
const errorBox = $("#error");
const app = $("#main");
const pct = (v: number, dp = 1) => `${(v * 100).toFixed(dp)}%`;
const signed = (v: number) => (v > 0 ? "+" : "") + (v * 100).toFixed(1) + " pp";

let prefs = sanitize(readPrefs<Prefs>(PREFS_KEY, defaults));
let data: StudyData | undefined;

function sanitize(p: Prefs): Prefs {
  const out = { ...defaults, ...p };
  if (!["light", "dark", "system"].includes(out.theme)) out.theme = "system";
  if (!["product", "commitpack", "trip"].includes(out.task)) out.task = defaults.task;
  if (!Number.isInteger(out.req) || out.req < 0 || out.req > 19) out.req = defaults.req;
  if (!Number.isInteger(out.prompt) || out.prompt < 0 || out.prompt > 19) out.prompt = defaults.prompt;
  if (typeof out.update !== "string") out.update = defaults.update;
  return out;
}

function save(): void { writePrefs(PREFS_KEY, prefs); }

// Theme: the system setting until the reader picks one; the choice is remembered when storage allows.
const themeBtn = $<HTMLButtonElement>("#theme");
function applyTheme(): void {
  const dark = prefs.theme === "dark" || (prefs.theme === "system" && window.matchMedia("(prefers-color-scheme: dark)").matches);
  if (prefs.theme === "system") document.documentElement.removeAttribute("data-theme");
  else document.documentElement.setAttribute("data-theme", prefs.theme);
  themeBtn.setAttribute("aria-pressed", String(dark));
  document.querySelector('meta[name="theme-color"]')?.setAttribute("content", dark ? "#17130f" : "#fcfaf8");
}
themeBtn.addEventListener("click", () => {
  const dark = themeBtn.getAttribute("aria-pressed") === "true";
  prefs.theme = dark ? "light" : "dark";
  save();
  applyTheme();
});
applyTheme();

function cell(task: Task, u: number, p: number, r: number, vf: VerdictFile, d: StudyData) {
  const up = d.updates[u];
  const older = unpack(vf.verdicts[up.older][p][r]);
  const newer = unpack(vf.verdicts[up.newer][p][r]);
  const o = passRate(older), n = passRate(newer);
  return { older, newer, o, n, diff: n.rate - o.rate, projected: task.diff[u][p][r], noise: task.noise[u][p][r], specified: task.specified[p][r] };
}

function promptLabel(task: Task, p: number): string {
  const named = task.prompts[p].replace(/^fixed_/, "").split("+").length;
  return `Prompt ${p + 1} (states ${named} of 20)`;
}

async function renderSaved(d: StudyData): Promise<void> {
  const body = $("#saved-body");
  const task = d.tasks.find((t) => t.id === SAVED.task)!;
  const u = d.updates.findIndex((x) => x.id === SAVED.update);
  const vf = await loadVerdicts(task);
  const c = cell(task, u, SAVED.prompt, SAVED.req, vf, d);
  body.replaceChildren();
  const req = document.createElement("p");
  req.className = "saved__req";
  req.textContent = `"${task.requirements[SAVED.req]}"`;
  const meta = document.createElement("p");
  meta.className = "saved__meta";
  meta.textContent = `${task.label}, ${d.updates[u].label}, a prompt that leaves this requirement unsaid. Each square is one of the 100 examples.`;
  body.append(req, meta, strip("Older", c.older), strip("Newer", c.newer), stripKey());
  const figs = document.createElement("dl");
  figs.className = "saved__figs";
  figs.append(fig("Pass-rate change", signed(c.diff), true), fig("Examples judged applicable", `${c.o.applicable} and ${c.n.applicable}`), fig("Label-exchange reference rate", pct(c.noise)));
  body.append(figs);
  const note = document.createElement("p");
  note.className = "saved__meta";
  note.textContent = `The paper counts this cell as a full drop. Exchanging the two versions' verdicts example by example gives the same drop in ${pct(c.noise)} of 10,000 exchanges.`;
  body.append(note);
}

function fig(label: string, value: string, drop = false): HTMLElement {
  const wrap = document.createElement("div");
  const dt = document.createElement("dt"); dt.textContent = label;
  const dd = document.createElement("dd"); dd.textContent = value; if (drop) dd.className = "is-drop";
  wrap.append(dt, dd);
  return wrap;
}

function strip(label: string, codes: number[], flipped?: boolean[]): HTMLElement {
  const row = document.createElement("div");
  row.className = "strip";
  const l = document.createElement("span"); l.className = "strip__label"; l.textContent = label;
  row.append(l, verdictStrip(codes, `${label} model`, flipped));
  return row;
}

function stripKey(): HTMLElement {
  const k = document.createElement("p");
  k.className = "strip__key";
  k.innerHTML = '<span><i class="swatch swatch--met"></i>Met</span><span><i class="swatch swatch--fail"></i>Failed</span><span><i class="swatch swatch--na"></i>Not applicable</span>';
  return k;
}

function renderFields(d: StudyData): void {
  const holder = $("#fields");
  holder.replaceChildren();
  for (const [spec, title] of [[false, "Unspecified requirements"], [true, "Specified requirements"]] as const) {
    const f = regressionField(d, spec);
    const block = document.createElement("div");
    block.className = "field-block";
    const h = document.createElement("h4"); h.textContent = title;
    const p = document.createElement("p");
    p.innerHTML = `${f.regressed} <span>of ${f.cells.toLocaleString("en-US")} cells drop more than 20 points</span>`;
    block.append(h, f.svg, p);
    holder.append(block);
  }
  $("#fields-key").textContent = "One row per requirement (product descriptions, then commit messages, then trip plans); 60 columns, the 10 prompts of the type under each of the 6 updates. Rose squares are drops of more than 20 points.";
}

function renderCharts(d: StudyData): void {
  const ink = "#fcfaf8", accent = "#f2afc8", muted = "#aaa39d";
  const axis = "Percentage points; dot is the point estimate, bar the 95% interval";
  $("#reference-chart").replaceChildren(intervalChart(referenceRows(d.primary, d.amendment, d.margin), [-1, 6], [-1, 0, 1, 2, 3, 4, 5, 6], axis, ink, accent, muted));
  $("#family-chart").replaceChildren(intervalChart(familyRows(d.families, d.amendment), [-4, 12], [-4, -2, 0, 2, 4, 6, 8, 10, 12], axis, ink, accent, muted));
  $("#task-chart").replaceChildren(intervalChart(taskRows(d.amendment), [-4, 14], [-4, -2, 0, 2, 4, 6, 8, 10, 12, 14], axis, ink, accent, muted));
}

// Threshold playback: user-started, four steps, pausable, stops on a hidden tab, skipped under reduced motion.
function setupSweep(): void {
  const rows = [...document.querySelectorAll<HTMLTableRowElement>("#sweep-table tbody tr")];
  const play = $<HTMLButtonElement>("#sweep-play"), pause = $<HTMLButtonElement>("#sweep-pause"), state = $("#sweep-state");
  const names = ["-0.20", "-0.15", "-0.10", "-0.05"];
  const show = (i: number | null) => rows.forEach((r, j) => { r.classList.toggle("is-current", i === j); r.classList.toggle("is-dim", i !== null && j > i); });
  const pb = new Playback(rows.length, 1200, (i) => { show(i); state.textContent = `Threshold ${names[i]}: the reference gap is ${rows[i].cells[1].textContent} points`; }, (s) => {
    pause.hidden = s !== "playing";
    play.textContent = s === "paused" ? "Resume" : "Step through thresholds";
    if (s === "done") { state.textContent = "Stopped at -0.05, the last threshold"; show(null); }
    if (s === "paused") state.textContent = "Paused";
  });
  const syncMotion = () => { play.hidden = reducedMotion.matches; if (reducedMotion.matches) { pb.pause(); show(null); state.textContent = "Showing all four thresholds"; } };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  play.addEventListener("click", () => { if (play.textContent === "Step through thresholds") pb.reset(); pb.play(); });
  pause.addEventListener("click", () => pb.pause());
}

// Inspector
const pickTask = $<HTMLSelectElement>("#pick-task"), pickReq = $<HTMLSelectElement>("#pick-req"), pickUpdate = $<HTMLSelectElement>("#pick-update");
const inspectStatus = $("#inspect-status");
let current: { task: Task; vf: VerdictFile; u: number } | undefined;
let inspectorRequest = 0;

function option(sel: HTMLSelectElement, value: string, text: string): void {
  const o = document.createElement("option"); o.value = value; o.textContent = text; sel.append(o);
}

function fillControls(d: StudyData): void {
  pickTask.replaceChildren(); d.tasks.forEach((t) => option(pickTask, t.id, t.label));
  pickUpdate.replaceChildren(); d.updates.forEach((u) => option(pickUpdate, u.id, u.label));
  pickTask.value = prefs.task;
  pickUpdate.value = d.updates.some((u) => u.id === prefs.update) ? prefs.update : defaults.update;
  fillReqs(d);
}

function fillReqs(d: StudyData): void {
  const task = d.tasks.find((t) => t.id === pickTask.value)!;
  pickReq.replaceChildren();
  task.requirements.forEach((r, i) => option(pickReq, String(i), `${i + 1}. ${r}`));
  pickReq.value = String(prefs.req);
}

async function renderInspector(d: StudyData): Promise<void> {
  const request = ++inspectorRequest;
  current = undefined;
  $("#export").setAttribute("disabled", "");
  $("#export-note").textContent = "";
  $("#detail").textContent = "Loading the saved verdicts for this requirement.";
  $("#compare").replaceChildren();
  $("#rows").replaceChildren();
  const task = d.tasks.find((t) => t.id === pickTask.value)!;
  const u = d.updates.findIndex((x) => x.id === pickUpdate.value);
  const r = Number(pickReq.value);
  prefs = { ...prefs, task: task.id, update: d.updates[u].id, req: r };
  save();
  inspectStatus.textContent = `Loading verdicts for ${task.label.toLowerCase()}`;
  $("#inspector").setAttribute("aria-busy", "true");
  let vf: VerdictFile;
  try {
    vf = await loadVerdicts(task);
    if (request !== inspectorRequest) return;
  } catch {
    if (request !== inspectorRequest) return;
    $("#detail").textContent = "Load the verdicts to inspect this requirement.";
    inspectStatus.textContent = "";
    $("#inspector").setAttribute("aria-busy", "false");
    const rows = $("#rows");
    rows.replaceChildren();
    const p = document.createElement("p"); p.textContent = `The verdicts for ${task.label.toLowerCase()} could not be loaded.`;
    const b = document.createElement("button"); b.type = "button"; b.className = "btn btn--secondary"; b.textContent = "Retry this task";
    b.addEventListener("click", () => void renderInspector(d));
    rows.append(p, b);
    return;
  }
  current = { task, vf, u };
  $("#inspector").setAttribute("aria-busy", "false");
  inspectStatus.textContent = "";
  const rows = $("#rows");
  rows.replaceChildren();
  for (const spec of [false, true]) {
    const h = document.createElement("h3"); h.textContent = spec ? "Prompts that state it" : "Prompts that leave it unsaid";
    const sub = document.createElement("p");
    const list = document.createElement("ol");
    let dropped = 0, noiseSum = 0, count = 0;
    for (let p = 0; p < 20; p++) {
      if (task.specified[p][r] !== spec) continue;
      const c = cell(task, u, p, r, vf, d);
      count++; noiseSum += c.noise; if (c.diff < d.threshold) dropped++;
      const li = document.createElement("li");
      const btn = document.createElement("button");
      btn.type = "button"; btn.className = "row"; btn.dataset.prompt = String(p);
      btn.setAttribute("aria-pressed", String(p === prefs.prompt));
      const name = document.createElement("span"); name.className = "row__name"; name.textContent = `Prompt ${p + 1}`;
      const bar = document.createElement("span"); bar.className = "row__bar"; bar.append(changeBar(c.diff, d.threshold));
      const vals = document.createElement("span"); vals.className = "row__vals";
      vals.textContent = `${signed(c.diff)}, reference ${pct(c.noise)}`;
      btn.append(name, bar, vals);
      btn.addEventListener("click", () => { prefs.prompt = p; save(); markRows(); renderDetail(d); });
      li.append(btn); list.append(li);
    }
    sub.textContent = `${dropped} of ${count} drop past the line over this update; their label-exchange reference rates sum to ${noiseSum.toFixed(2)}.`;
    rows.append(h, sub, list);
  }
  if (!task.prompts[prefs.prompt]) prefs.prompt = 0;
  markRows();
  renderDetail(d);
  renderCompare(d);
  $("#export").removeAttribute("disabled");
}

function markRows(): void {
  document.querySelectorAll<HTMLButtonElement>("#rows .row").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.prompt) === prefs.prompt)));
}

function renderDetail(d: StudyData, exchanged?: { older: number[]; newer: number[]; flipped: boolean[] }): void {
  if (!current) return;
  const { task, vf, u } = current;
  const r = Number(pickReq.value), p = prefs.prompt;
  const c = cell(task, u, p, r, vf, d);
  const box = $("#detail");
  box.replaceChildren();
  const h = document.createElement("h3"); h.textContent = `${promptLabel(task, p)}, ${c.specified ? "states this requirement" : "leaves this requirement unsaid"}`;
  box.append(h);
  const older = exchanged?.older ?? c.older, newer = exchanged?.newer ?? c.newer;
  box.append(strip("Older", older, exchanged?.flipped), strip("Newer", newer, exchanged?.flipped), stripKey());
  const o = passRate(older), n = passRate(newer);
  const nums = document.createElement("dl"); nums.className = "detail__nums";
  nums.append(fig("Older pass rate", pct(o.rate, 0)), fig("Newer pass rate", pct(n.rate, 0)), fig(exchanged ? "Change after this exchange" : "Change", signed(n.rate - o.rate), n.rate - o.rate < d.threshold), fig("Reference rate, 10,000 exchanges", pct(c.noise)));
  box.append(nums);
  if (o.applicable === 0 && n.applicable === 0) {
    const e = document.createElement("p"); e.className = "detail__empty";
    e.textContent = "No example of this prompt was judged applicable, so the paper scores this cell as a pass rate of 1.";
    box.append(e);
  }
  const note = document.createElement("p"); note.className = "saved__meta";
  note.textContent = exchanged
    ? `Dots mark the ${exchanged.flipped.filter(Boolean).length} examples whose two verdicts were swapped in this draw.`
    : `Applicable examples: ${o.applicable} older, ${n.applicable} newer.`;
  box.append(note);
  const btn = document.createElement("button"); btn.type = "button"; btn.className = "btn btn--primary"; btn.id = "exchange";
  btn.innerHTML = SHUFFLE + (exchanged ? "Exchange again" : "Exchange the verdicts once");
  btn.addEventListener("click", () => {
    const flipped = c.older.map(() => Math.random() < 0.5);
    renderDetail(d, { older: c.older.map((v, i) => (flipped[i] ? c.newer[i] : v)), newer: c.newer.map((v, i) => (flipped[i] ? c.older[i] : v)), flipped });
    document.querySelector<HTMLButtonElement>("#exchange")?.focus();
  });
  box.append(btn);
  if (exchanged) {
    const back = document.createElement("button"); back.type = "button"; back.className = "btn btn--secondary"; back.textContent = "Show the released verdicts";
    back.addEventListener("click", () => renderDetail(d));
    box.append(back);
  }
}

function renderCompare(d: StudyData): void {
  if (!current) return;
  const { task, vf } = current;
  const r = Number(pickReq.value);
  const wrap = $("#compare");
  wrap.replaceChildren();
  const h = document.createElement("h3"); h.textContent = "This requirement over all 6 updates";
  const region = document.createElement("div"); region.className = "scroll-region"; region.setAttribute("role", "region"); region.setAttribute("aria-label", "Drops by update for this requirement"); region.tabIndex = 0;
  const table = document.createElement("table");
  table.innerHTML = "<thead><tr><th scope=\"col\">Model update</th><th scope=\"col\">Unsaid: drops past the line</th><th scope=\"col\">Unsaid: reference sum</th><th scope=\"col\">Stated: drops past the line</th><th scope=\"col\">Stated: reference sum</th></tr></thead>";
  const tb = document.createElement("tbody");
  d.updates.forEach((up, u) => {
    const agg = { false: [0, 0], true: [0, 0] } as Record<string, [number, number]>;
    for (let p = 0; p < 20; p++) {
      const c = cell(task, u, p, r, vf, d);
      const a = agg[String(c.specified)];
      if (c.diff < d.threshold) a[0]++;
      a[1] += c.noise;
    }
    const tr = document.createElement("tr");
    const th = document.createElement("th"); th.scope = "row"; th.textContent = up.label; tr.append(th);
    for (const v of [`${agg.false[0]} of 10`, agg.false[1].toFixed(2), `${agg.true[0]} of 10`, agg.true[1].toFixed(2)]) { const td = document.createElement("td"); td.textContent = v; tr.append(td); }
    tb.append(tr);
  });
  table.append(tb); region.append(table);
  wrap.append(h, region);
}

function caseSheet(d: StudyData) {
  if (!current) throw new Error("no cell selected");
  const { task, vf, u } = current;
  const r = Number(pickReq.value);
  const prompts = [];
  for (let p = 0; p < 20; p++) {
    const c = cell(task, u, p, r, vf, d);
    prompts.push({ prompt: task.prompts[p], specified: c.specified, older_applicable: c.o.applicable, older_met: c.o.met, newer_applicable: c.n.applicable, newer_met: c.n.met,
      change: Number(c.diff.toFixed(6)), regressed: c.diff < d.threshold, label_exchange_rate: c.noise });
  }
  return { kind: "case sheet", task: task.id, requirement_index: r, requirement: task.requirements[r], update: d.updates[u].id, update_label: d.updates[u].label,
    threshold: d.threshold, verdict_file: task.verdict_file, verdict_sha256: task.verdict_sha256, prompts };
}

function setupExport(d: StudyData): void {
  const btn = $<HTMLButtonElement>("#export"), note = $("#export-note");
  btn.addEventListener("click", () => {
    try {
      const sheet = caseSheet(d);
      const name = `case-sheet-${sheet.task}-req${sheet.requirement_index + 1}-${sheet.update}.json`;
      downloadJson(name, sheet, d, ["C1", "C2"]);
      note.textContent = `Saved ${name}. Check it with python3 website/tools/check_export.py ${name}`;
    } catch {
      note.textContent = "The case sheet could not be saved. Choose a row and try again.";
    }
  });
}

async function render(d: StudyData): Promise<void> {
  renderFields(d);
  renderCharts(d);
  fillControls(d);
  await Promise.all([renderSaved(d), renderInspector(d)]);
}

let wired = false;
function wire(d: StudyData): void {
  if (wired) return;
  wired = true;
  pickTask.addEventListener("change", () => { prefs.req = 0; fillReqs(d); void renderInspector(d); });
  pickReq.addEventListener("change", () => void renderInspector(d));
  pickUpdate.addEventListener("change", () => void renderInspector(d));
  setupSweep();
  setupExport(d);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading the released verdicts";
  errorBox.hidden = true;
  app.removeAttribute("data-ready");
  try {
    data = await loadData();
    await render(data);
    wire(data);
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();

// The dealt moment (word-highlight, tasteskill kit, MIT), served unchanged from public/assets/moments.
void import(/* @vite-ignore */ new URL("assets/moments/moments.js", document.baseURI).href).catch(() => document.documentElement.classList.add("mo-safe"));
