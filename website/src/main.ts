import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Arm { cum_regret: number; regrets: number[]; acq_gap: number[] }
interface SeedRun { seed: number; grid: Arm; grid_polish: Arm }

const PREFS_KEY = "inexact-acquisition-prefs";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const NS = "http://www.w3.org/2000/svg";

const cumulative = (xs: number[]): number[] => { let s = 0; return xs.map((x) => (s += x)); };
const mean = (xs: number[]): number => xs.reduce((a, b) => a + b, 0) / xs.length;
const fmt = (x: number, d = 2): string => x.toFixed(d);

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>, parent: Element): SVGElementTagNameMap[K] {
  const node = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  parent.appendChild(node);
  return node;
}

function drawChart(slot: HTMLElement, run: SeedRun, yMax: number, cursor: number | null): void {
  const W = 640, H = 320, L = 44, R = 12, T = 12, plotH = 220, stripY = 262, stripH = 14;
  const n = run.grid.regrets.length;
  const x = (i: number) => L + (i / (n - 1)) * (W - L - R);
  const y = (v: number) => T + plotH - (v / yMax) * plotH;
  slot.replaceChildren();
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img",
    "aria-label": `Seed ${run.seed}: cumulative regret after ${n} iterations is ${fmt(run.grid.cum_regret)} for the grid and ${fmt(run.grid_polish.cum_regret)} for the grid plus polish` }, slot);
  for (const frac of [0, 0.5, 1]) {
    const v = yMax * frac;
    el("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: "axis" }, svg);
    el("text", { x: L - 6, y: y(v) + 4, "text-anchor": "end" }, svg).textContent = fmt(v, 0);
  }
  const path = (vals: number[]) => vals.map((v, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(v).toFixed(1)}`).join("");
  el("path", { d: path(cumulative(run.grid.regrets)), class: "s-grid" }, svg);
  el("path", { d: path(cumulative(run.grid_polish.regrets)), class: "s-polish" }, svg);
  const endG = cumulative(run.grid.regrets)[n - 1], endP = cumulative(run.grid_polish.regrets)[n - 1];
  el("text", { x: W - R - 4, y: y(endG) - 6, class: "chart-inline-label", "text-anchor": "end" }, svg).textContent = "grid";
  el("text", { x: W - R - 4, y: y(endP) - 6, class: "chart-inline-label", "text-anchor": "end" }, svg).textContent = "polish";
  const gapMax = Math.max(...run.grid.acq_gap, ...run.grid_polish.acq_gap, 1e-9);
  el("text", { x: L - 6, y: stripY + 11, class: "chart-inline-label", "text-anchor": "end" }, svg).textContent = "gap";
  const bw = (W - L - R) / n;
  run.grid.acq_gap.forEach((g, i) => el("rect", { x: L + i * bw, y: stripY + stripH - (g / gapMax) * stripH, width: Math.max(bw - 1, 1), height: (g / gapMax) * stripH, class: "g-grid" }, svg));
  run.grid_polish.acq_gap.forEach((g, i) => el("rect", { x: L + i * bw, y: stripY + 2 * stripH + 6 - (g / gapMax) * stripH, width: Math.max(bw - 1, 1), height: Math.max((g / gapMax) * stripH, 0.5), class: "g-polish" }, svg));
  if (cursor !== null) el("line", { x1: x(cursor - 1), x2: x(cursor - 1), y1: T, y2: stripY + 2 * stripH + 6, class: "cursor" }, svg);
  const key = document.createElement("p");
  key.className = "phone-regret-key";
  key.textContent = "Grey: grid. Blue: grid plus polish. Bars below show the acquisition gap.";
  slot.append(key);
}

function render(data: StudyData): void {
  const runs = data.runs as SeedRun[];
  const yMax = Math.ceil(Math.max(...runs.map((r) => r.grid.cum_regret)) / 10) * 10;
  const n = runs[0].grid.regrets.length;
  const prefs = readPrefs(PREFS_KEY, { seed: runs[0].seed });
  let current = runs.find((r) => r.seed === prefs.seed) ?? runs[0];
  let iteration = n;

  drawChart(document.querySelector<HTMLElement>("#sig-chart")!, runs[0], yMax, null);

  const seedsBox = document.querySelector<HTMLElement>("#seeds")!;
  const slider = document.querySelector<HTMLInputElement>("#iter")!;
  const iterOut = document.querySelector<HTMLOutputElement>("#iter-out")!;
  const result = document.querySelector<HTMLElement>("#result")!;
  const chart = document.querySelector<HTMLElement>("#app-chart")!;
  slider.min = "1"; slider.max = String(n);

  const update = () => {
    slider.value = String(iteration);
    iterOut.textContent = `${iteration} of ${n}`;
    for (const b of seedsBox.querySelectorAll("button")) b.setAttribute("aria-pressed", String(Number(b.dataset.seed) === current.seed));
    drawChart(chart, current, yMax, iteration);
    const cg = cumulative(current.grid.regrets)[iteration - 1], cp = cumulative(current.grid_polish.regrets)[iteration - 1];
    const rows: [string, string][] = [
      ["Seed", `${current.seed} (one of ${runs.length})`],
      [`Grid, cumulative regret at iteration ${iteration}`, fmt(cg)],
      [`Grid plus polish, at iteration ${iteration}`, fmt(cp)],
      [`Regret at iteration ${iteration}, grid and polish`, `${fmt(current.grid.regrets[iteration - 1], 3)} and ${fmt(current.grid_polish.regrets[iteration - 1], 3)}`],
      [`Acquisition gap at iteration ${iteration}, grid and polish`, `${fmt(current.grid.acq_gap[iteration - 1], 3)} and ${fmt(current.grid_polish.acq_gap[iteration - 1], 3)}`],
      [`Final difference over ${n} iterations, grid minus polish`, fmt(current.grid.cum_regret - current.grid_polish.cum_regret)],
    ];
    result.replaceChildren(...rows.flatMap(([k, v]) => { const dt = document.createElement("dt"); dt.textContent = k; const dd = document.createElement("dd"); dd.textContent = v; return [dt, dd]; }));
  };

  seedsBox.replaceChildren(...runs.map((r) => {
    const b = document.createElement("button");
    b.type = "button"; b.dataset.seed = String(r.seed); b.textContent = `seed ${r.seed}`;
    b.addEventListener("click", () => { current = r; writePrefs(PREFS_KEY, { seed: r.seed }); update(); });
    return b;
  }));
  slider.addEventListener("input", () => { iteration = Number(slider.value); update(); });

  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const playback = new Playback(n, 60, (i) => { iteration = i + 1; update(); }, (s) => { playState.textContent = s; });
  const syncMotion = () => { const r = reducedMotion.matches; playBtn.hidden = r; pauseBtn.hidden = r; playState.hidden = r; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.addEventListener("click", () => { playback.jump(iteration >= n ? 0 : iteration - 1); playback.play(); });
  pauseBtn.addEventListener("click", () => playback.pause());

  document.querySelector("#export")!.addEventListener("click", () => {
    const arm = (a: Arm) => ({ cum_regret: a.cum_regret, mean_acq_gap: mean(a.acq_gap), cum_regret_at_iteration: cumulative(a.regrets)[iteration - 1] });
    downloadJson(`inexact-acquisition-seed-${current.seed}.json`, {
      problem: "hartmann6", seed: current.seed, iteration, grid: arm(current.grid), grid_polish: arm(current.grid_polish),
      difference: current.grid.cum_regret - current.grid_polish.cum_regret,
    }, data, ["C1", "C2", "C4"]);
  });
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  errorBox.hidden = true;
  try {
    const data = await loadData();
    if (!Array.isArray(data.runs) || data.runs.length === 0) throw new Error("no runs");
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

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
