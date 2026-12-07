import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Row { n: number; ridge_risk: number; gd_risk: number; ridge_reg: number; gd_tau: number }
interface Setting { ratio_slope: number; rows: Row[] }
interface Seed { seed: number; d: number; settings: Record<string, Setting> }
interface Study extends StudyData {
  instance: { a: number; d: number; ns: number[]; rs: number[] };
  paired_difference: { mean: number; ci95: [number, number]; target: number };
  seeds: Seed[];
  source: { cells: string; cells_sha256: string };
}
interface Prefs { seed: number; setting: string; compare: number }

const PREFS_KEY = "ridge-gd-bench";
const SVG = "http://www.w3.org/2000/svg";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const fix = (x: number, k = 3) => x.toFixed(k);
const sig = (x: number) => (x >= 0.01 ? x.toFixed(4) : x.toPrecision(3));
const settingName = (s: string) => (s === "2.0" ? "r = 2" : "r = 0.5");

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>, text?: string): SVGElementTagNameMap[K] {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

// Slope ticks: two strokes from one origin, each tilted by that seed's ratio slope (rise per unit log n, exaggerated 3x so 0.1 reads).
function ticks(host: HTMLElement, seed: Seed, label: string): void {
  const w = 320, h = 164, ox = 24, oy = 124, len = 220, gain = 3;
  const svg = el("svg", { viewBox: `0 0 ${w} ${h}`, role: "img", "aria-label": label });
  svg.append(el("line", { x1: ox, y1: oy, x2: ox + len, y2: oy, class: "tick-flat", "stroke-width": 1, "stroke-dasharray": "3 4" }));
  const draw = (key: string, cls: string, name: string) => {
    const s = seed.settings[key].ratio_slope;
    const ang = Math.atan(s * gain);
    const x2 = ox + len * Math.cos(ang), y2 = oy - len * Math.sin(ang);
    svg.append(el("line", { x1: ox, y1: oy, x2, y2, class: cls, "stroke-width": 3, "stroke-linecap": "round" }));
    // Labels sit on the stroke's side of the dashed zero line: above for a rise, below for a fall.
    const ty = s < 0 ? Math.max(y2, oy) + 16 : Math.min(y2, oy) - 8;
    const t = el("text", { x: x2 - 4, y: ty, "text-anchor": "end", "font-family": "Menlo, monospace", "font-size": 12 }, `${name}: ${fix(s)}`);
    t.setAttribute("class", "tick-label");
    svg.append(t);
  };
  draw("0.5", "tick-ridge", "r = 0.5");
  draw("2.0", "tick-accent", "r = 2");
  svg.append(el("circle", { cx: ox, cy: oy, r: 3.5, class: "tick-accent", fill: "none", "stroke-width": 2 }));
  host.replaceChildren(svg);
}

function chart(host: HTMLElement, data: Study, selected: number): void {
  const w = 720, h = 210, l = 40, r = 24, top = 24, axisY = 160;
  const lo = 0, hi = 0.18;
  const x = (v: number) => l + ((v - lo) / (hi - lo)) * (w - l - r);
  const pd = data.paired_difference;
  const svg = el("svg", { viewBox: `0 0 ${w} ${h}`, role: "img", "aria-labelledby": "chart-title chart-caption" });
  svg.append(el("rect", { x: x(pd.ci95[0]), y: top, width: x(pd.ci95[1]) - x(pd.ci95[0]), height: axisY - top, class: "band" }));
  svg.append(el("line", { x1: x(pd.mean), y1: top, x2: x(pd.mean), y2: axisY, class: "mean" }));
  svg.append(el("line", { x1: x(pd.target), y1: top, x2: x(pd.target), y2: axisY, class: "target" }));
  svg.append(el("line", { x1: x(0), y1: top, x2: x(0), y2: axisY, class: "axis" }));
  svg.append(el("line", { x1: l, y1: axisY, x2: w - r, y2: axisY, class: "axis" }));
  for (const v of [0, 0.05, 0.1, 0.15]) {
    svg.append(el("line", { x1: x(v), y1: axisY, x2: x(v), y2: axisY + 6, class: "axis" }));
    svg.append(el("text", { x: x(v), y: axisY + 20, "text-anchor": "middle" }, v.toFixed(2)));
  }
  svg.append(el("text", { x: x(pd.target) - 6, y: top + 12, "text-anchor": "end" }, `paper's rates ${pd.target.toFixed(3)}`));
  svg.append(el("text", { x: x(pd.ci95[1]) + 6, y: top + 12 }, `mean ${pd.mean.toFixed(3)}, 95% interval`));
  svg.append(el("text", { x: w - r, y: h - 4, "text-anchor": "end" }, "D (slope of log ratio on log n, r = 2 minus r = 0.5)"));
  // Stack dots that would overlap into rows above the axis.
  const placed: { cx: number; row: number }[] = [];
  for (const s of [...data.seeds].sort((a, b) => a.d - b.d)) {
    const cx = x(s.d);
    let row = 0;
    while (placed.some((p) => p.row === row && Math.abs(p.cx - cx) < 13)) row++;
    placed.push({ cx, row });
    const c = el("circle", { cx, cy: axisY - 14 - row * 14, r: 5.5, class: s.seed === selected ? "dot selected" : "dot" });
    c.append(el("title", {}, `seed ${s.seed}: D ${s.d.toFixed(3)}`));
    svg.append(c);
  }
  host.replaceChildren(svg);
}

function claimText(data: Study, id: string): string {
  return data.claims.find((c) => c.id === id)?.text ?? "";
}

function render(data: Study): void {
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((p) => { p.textContent = claimText(data, p.dataset.claim!); });
  const list = $<HTMLOListElement>("#claim-list");
  list.replaceChildren(...data.claims.map((c) => {
    const li = document.createElement("li");
    const lab = document.createElement("span");
    lab.className = "claim-label";
    lab.textContent = ` (${c.id}, ${(c as { label?: string }).label ?? ""})`;
    li.append(c.text, lab);
    return li;
  }));

  const seeds = data.seeds;
  const ids = seeds.map((s) => s.seed);
  const byId = new Map(seeds.map((s) => [s.seed, s]));
  const saved = seeds[0];
  $("#saved-seed").textContent = `seed ${saved.seed}`;
  ticks($("#saved-ticks"), saved, `Seed ${saved.seed}: ratio slope ${fix(saved.settings["2.0"].ratio_slope)} at r = 2 and ${fix(saved.settings["0.5"].ratio_slope)} at r = 0.5`);
  $("#saved-values").innerHTML = "";
  const pair = (dl: HTMLElement, k: string, v: string) => { const dt = document.createElement("dt"); dt.textContent = k; const dd = document.createElement("dd"); dd.textContent = v; dl.append(dt, dd); };
  pair($("#saved-values"), "Slope at r = 2", fix(saved.settings["2.0"].ratio_slope));
  pair($("#saved-values"), "Slope at r = 0.5", fix(saved.settings["0.5"].ratio_slope));
  pair($("#saved-values"), "Difference D", fix(saved.d));

  const pd = data.paired_difference;
  $("#chart-caption").textContent = `Each dot is one of ${seeds.length} seeds. Shaded: the 95% interval [${pd.ci95[0].toFixed(3)}, ${pd.ci95[1].toFixed(3)}] around the mean ${pd.mean.toFixed(3)}. Dashed: the ${pd.target.toFixed(3)} the paper's rates predict. Every seed lies above 0. The filled dot is the seed open in the bench.`;

  const prefs = readPrefs<Prefs>(PREFS_KEY, { seed: ids[0], setting: "2.0", compare: ids[1] });
  const state: Prefs = {
    seed: ids.includes(Number(prefs.seed)) ? Number(prefs.seed) : ids[0],
    setting: prefs.setting === "0.5" ? "0.5" : "2.0",
    compare: ids.includes(Number(prefs.compare)) ? Number(prefs.compare) : ids[1],
  };

  const opts = $("#seed-options");
  opts.replaceChildren(...ids.map((id) => {
    const lab = document.createElement("label");
    const inp = document.createElement("input");
    inp.type = "radio"; inp.name = "seed"; inp.value = String(id); inp.dataset.seed = String(id);
    inp.checked = id === state.seed;
    inp.addEventListener("change", () => { state.seed = id; update(); });
    lab.append(inp, String(id));
    return lab;
  }));
  const cmp = $<HTMLSelectElement>("#compare");
  cmp.replaceChildren(...ids.map((id) => { const o = document.createElement("option"); o.value = String(id); o.textContent = `Seed ${id}`; return o; }));
  cmp.value = String(state.compare);
  cmp.addEventListener("change", () => { state.compare = Number(cmp.value); update(); });
  for (const id of ["#set-2", "#set-05"]) {
    const inp = $<HTMLInputElement>(id);
    inp.checked = inp.value === state.setting;
    inp.addEventListener("change", () => { if (inp.checked) { state.setting = inp.value; update(); } });
  }

  const body = $("#evidence-body");
  const playstate = $("#playstate");
  const playBtn = $<HTMLButtonElement>("#play");
  const pauseBtn = $<HTMLButtonElement>("#pause");
  const light = (i: number) => body.querySelectorAll("tr").forEach((tr, j) => tr.classList.toggle("lit", j === i));
  const playback = new Playback(data.instance.ns.length, 700, light, (s) => {
    playstate.textContent = s;
    pauseBtn.disabled = s !== "playing";
  });
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; playstate.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  pauseBtn.disabled = true;
  playBtn.addEventListener("click", () => { playback.reset(); playback.play(); });
  pauseBtn.addEventListener("click", () => playback.pause());

  function update(): void {
    const s = byId.get(state.seed)!;
    const st = s.settings[state.setting];
    $("#case-title").textContent = `Seed ${s.seed}`;
    ticks($("#case-ticks"), s, `Seed ${s.seed}: ratio slope ${fix(s.settings["2.0"].ratio_slope)} at r = 2 and ${fix(s.settings["0.5"].ratio_slope)} at r = 0.5`);
    $("#evidence-caption").textContent = `Seed ${s.seed} at ${settingName(state.setting)}: tuned risks for n = ${data.instance.ns.join(", ")}`;
    body.replaceChildren(...st.rows.map((row) => {
      const tr = document.createElement("tr");
      const cells: [string, string][] = [[String(row.n), ""], [sig(row.ridge_risk), "ridge-col"], [sig(row.gd_risk), "gd-col"], [(row.ridge_risk / row.gd_risk).toFixed(3), ""], [row.ridge_reg.toPrecision(3), ""], [row.gd_tau.toPrecision(3), ""]];
      for (const [t, cls] of cells) { const td = document.createElement("td"); td.textContent = t; if (cls) td.className = cls; tr.append(td); }
      return tr;
    }));
    $("#case-slope").textContent = `Slope of log(ridge / GD) on log n at ${settingName(state.setting)}: ${fix(st.ratio_slope)}. D for this seed: ${fix(s.d)}.`;
    const c = byId.get(state.compare)!;
    const out = $("#compare-out");
    out.replaceChildren();
    pair(out, `Seed ${s.seed} D`, fix(s.d));
    pair(out, `Seed ${c.seed} D`, fix(c.d));
    pair(out, "Difference", fix(s.d - c.d));
    pair(out, "Seeds above 0", `${seeds.filter((x) => x.d > 0).length} of ${seeds.length}`);
    chart($("#chart"), data, s.seed);
    playback.reset();
    light(-1);
    playstate.textContent = "paused";
    writePrefs(PREFS_KEY, state);
  }
  update();

  $("#export").addEventListener("click", () => {
    const s = byId.get(state.seed)!;
    const c = byId.get(state.compare)!;
    downloadJson(`seed-${s.seed}-sheet.json`, {
      kind: "seed-sheet",
      source: data.source,
      instance: data.instance,
      seed: s.seed,
      setting: state.setting,
      settings: s.settings,
      d: s.d,
      compare: { seed: c.seed, d: c.d },
    }, data, ["C1", "C2", "C5"]);
    $("#export-status").textContent = `Saved seed-${s.seed}-sheet.json`;
  });
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Study;
    if (!Array.isArray(data.seeds) || !data.paired_difference) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

$("#retry").addEventListener("click", () => void start());
void start();
