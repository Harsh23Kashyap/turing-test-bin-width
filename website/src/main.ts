import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";
import { downloadJson } from "./export";

type Role = "proposer" | "responder";
interface RoleData {
  n_human: number;
  gpt4: { n_candidate: number; wml: Record<string, number>; d: number; ci: [number, number]; verdict: string };
  human: { wml: Record<string, number> };
}
interface Bench { role: Role; bins: string; compare: string }

const PREFS_KEY = "study-108-bench";
const SVG = "http://www.w3.org/2000/svg";
const ROLE_LABEL: Record<Role, string> = { proposer: "Ultimatum proposer", responder: "Ultimatum responder" };
const ROLE_CLAIM: Record<Role, string> = { proposer: "C2", responder: "C4" };

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const signed = (v: number) => (v > 0 ? "+" : v < 0 ? "-" : "") + Math.abs(v).toFixed(2);
const plain = (v: number) => Math.abs(v).toFixed(2);

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>, parent?: Element): SVGElementTagNameMap[K] {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  parent?.appendChild(node);
  return node;
}

// The offer scale cut into equal bins; the bin holding the proposer answer is inked when there is one.
function comb(bins: number, inkAt: number | null, label: string): SVGSVGElement {
  const w = 400, h = 56, x0 = 8, x1 = 392, step = (x1 - x0) / bins;
  const svg = el("svg", { viewBox: `0 0 ${w} ${h}`, class: "comb", role: "img", "aria-label": label });
  if (inkAt !== null) {
    const i = Math.min(bins - 1, Math.floor(inkAt / (100 / bins)));
    el("rect", { x: x0 + i * step, y: 10, width: step, height: 28, class: "comb-ink" }, svg);
  }
  el("line", { x1: x0, y1: 38, x2: x1, y2: 38, class: "comb-spine" }, svg);
  for (let i = 0; i <= bins; i++) {
    const x = x0 + i * step;
    el("line", { x1: x, y1: i === 0 || i === bins ? 6 : 18, x2: x, y2: 38, class: i === 0 || i === bins ? "comb-end" : "comb-tooth" }, svg);
  }
  return svg;
}

function chart(data: StudyData, bins: string[], selected: string): SVGSVGElement {
  const roles = data.roles as Record<Role, RoleData>;
  const w = 560, h = 300, left = 24, right = 536, top = 28, bottom = 252;
  const all = (["proposer", "responder"] as Role[]).flatMap((r) => bins.map((b) => roles[r].gpt4.wml[b]));
  const lo = Math.min(0, ...all) - 8, hi = Math.max(...all) + 8;
  const y = (v: number) => bottom - ((v - lo) / (hi - lo)) * (bottom - top);
  const x = (i: number) => left + 24 + (i * (right - left - 48)) / (bins.length - 1);
  const desc = (["proposer", "responder"] as Role[]).map((r) => `${ROLE_LABEL[r]}: ` + bins.map((b) => `${signed(roles[r].gpt4.wml[b])} at ${b} bins`).join(", ")).join(". ");
  const svg = el("svg", { viewBox: `0 0 ${w} ${h}`, class: "ladder", role: "img", "aria-label": `ChatGPT-4 win-minus-loss. ${desc}. Human control 0.00 at every count.` });
  const paperIdx = bins.indexOf(data.paper_bins as string);
  el("line", { x1: x(paperIdx), y1: top - 12, x2: x(paperIdx), y2: bottom, class: "rule-paper" }, svg);
  el("text", { x: x(paperIdx) + 6, y: top - 14, class: "chart-note" }, svg).textContent = "paper setting";
  el("line", { x1: left, y1: y(0), x2: right, y2: y(0), class: "rule-zero" }, svg);
  el("text", { x: right, y: y(0) - 6, class: "chart-note", "text-anchor": "end" }, svg).textContent = "human control 0.00";
  for (const role of ["proposer", "responder"] as Role[]) {
    const pts = bins.map((b, i) => `${x(i)},${y(roles[role].gpt4.wml[b])}`).join(" ");
    el("polyline", { points: pts, class: `series series-${role}` }, svg);
    bins.forEach((b, i) => {
      const v = roles[role].gpt4.wml[b];
      el("circle", { cx: x(i), cy: y(v), r: 4, class: "dot" }, svg);
      if (b === selected) el("circle", { cx: x(i), cy: y(v), r: 9, class: "dot-selected" }, svg);
      const above = role === "proposer" ? -14 : 24;
      const last = i === bins.length - 1;
      const dx = role === "responder" ? (last ? -14 : 14) : 0;
      const anchor = role === "responder" ? (last ? "end" : "start") : "middle";
      el("text", { x: x(i) + dx, y: y(v) + above, class: "chart-value", "text-anchor": anchor }, svg).textContent = signed(v);
    });
  }
  bins.forEach((b, i) => { el("text", { x: x(i), y: h - 20, class: "chart-axis", "text-anchor": "middle" }, svg).textContent = `${b} bins`; });
  return svg;
}

function render(data: StudyData): void {
  const roles = data.roles as Record<Role, RoleData>;
  const bins = data.bins as string[];
  const answer = data.proposer_answer as number;
  const paper = data.paper_bins as string;
  const claimIds = new Set(data.claims.map((c) => c.id));

  const saved = document.querySelector("#saved-combs")!;
  saved.replaceChildren();
  for (const b of [paper, "100"]) {
    const row = document.createElement("div");
    row.className = "saved-row";
    const head = document.createElement("p");
    head.className = "saved-head";
    head.innerHTML = `<span>${b} bins</span><span class="fig">${signed(roles.proposer.gpt4.wml[b])}</span>`;
    row.append(head, comb(Number(b), answer, `Offer scale cut into ${b} bins, the bin holding ${answer} inked`));
    saved.append(row);
  }
  const note = document.createElement("p");
  note.className = "muted small";
  note.textContent = `Win-minus-loss in points. The inked bin holds ${answer}; the other teeth are bin edges on the 0 to 100 offer scale.`;
  saved.append(note);

  let state: Bench = readPrefs<Bench>(PREFS_KEY, { role: "proposer", bins: paper, compare: "100" });
  if (!(state.role in roles)) state.role = "proposer";
  if (!bins.includes(state.bins)) state.bins = paper;
  if (!bins.includes(state.compare)) state.compare = "100";

  const roleGroup = document.querySelector("#role-group")!;
  const binsGroup = document.querySelector("#bins-group")!;
  const compare = document.querySelector<HTMLSelectElement>("#compare")!;
  roleGroup.replaceChildren();
  binsGroup.replaceChildren();
  compare.replaceChildren();
  const radio = (group: Element, name: string, value: string, text: string) => {
    const label = document.createElement("label");
    label.className = "seg";
    label.innerHTML = `<input type="radio" name="${name}" value="${value}" data-${name}="${value}"><span>${text}</span>`;
    group.append(label);
  };
  (["proposer", "responder"] as Role[]).forEach((r) => radio(roleGroup, "role", r, r === "proposer" ? "Proposer" : "Responder"));
  bins.forEach((b) => radio(binsGroup, "bins", b, b));
  bins.forEach((b) => { const o = document.createElement("option"); o.value = b; o.textContent = `${b} bins${b === paper ? ", the paper's setting" : ""}`; compare.append(o); });

  const result = document.querySelector<HTMLElement>("#result")!;
  const evidence = document.querySelector<HTMLElement>("#evidence")!;
  const benchComb = document.querySelector<HTMLElement>("#bench-comb")!;
  const chartBox = document.querySelector<HTMLElement>("#chart")!;
  chartBox.setAttribute("role", "region");
  chartBox.setAttribute("aria-label", "Win-minus-loss chart");
  chartBox.tabIndex = 0;
  chartBox.className = "scroll-region";

  const pointer = (role: Role, b: string) => `${data.source}#/roles/ultimatum_${role}/models/gpt4/by_bins/${b}/win_minus_loss`;
  const caseClaims = (s: Bench) => {
    const ids = ["C7", "C8"];
    const pair = [s.bins, s.compare].sort().join(",");
    if (pair === ["10", "100"].sort().join(",")) ids.push(ROLE_CLAIM[s.role]);
    if (s.role === "responder" && pair.includes("10")) ids.push("C5");
    return ids.filter((i) => claimIds.has(i));
  };

  function update(): void {
    const r = roles[state.role];
    const v = r.gpt4.wml[state.bins];
    const c = r.gpt4.wml[state.compare];
    document.querySelectorAll<HTMLInputElement>("input[name=role]").forEach((i) => { i.checked = i.value === state.role; });
    document.querySelectorAll<HTMLInputElement>("input[name=bins]").forEach((i) => { i.checked = i.value === state.bins; });
    compare.value = state.compare;
    result.textContent = `ChatGPT-4, ${ROLE_LABEL[state.role]}, ${state.bins} bins: win-minus-loss ${signed(v)}`;
    benchComb.replaceChildren(comb(Number(state.bins), state.role === "proposer" ? answer : null,
      `Offer scale cut into ${state.bins} bins${state.role === "proposer" ? `, the bin holding ${answer} inked` : ""}`));
    const rows: [string, string][] = [
      ["Answers scored", `${r.gpt4.n_candidate} ChatGPT-4 answers against ${r.n_human.toLocaleString("en-US")} human rows`],
      [`At ${state.bins} bins`, signed(v)],
      [`At ${state.compare} bins`, signed(c)],
      ["Human control", `${plain(r.human.wml[state.bins])} at ${state.bins} bins`],
    ];
    const pair = new Set([state.bins, state.compare]);
    if (pair.has("10") && pair.has("100")) {
      rows.push(["D, 100 bins minus 10", `${signed(r.gpt4.d)}, 95% interval [${plain(r.gpt4.ci[0])}, ${plain(r.gpt4.ci[1])}]`]);
      rows.push(["Verdict", state.role === "proposer" ? "bin-dependent, lower bound 0.26 past the +5 margin" : "sign flips; size inconclusive, half-width about 20 against the 5-point floor"]);
    } else {
      rows.push(["Interval", "computed only for 100 bins against 10; pick those two to see it"]);
    }
    if (state.role === "proposer") rows.push(["Inked bin", `holds ${answer}, the answer in 30 of 30 ChatGPT-4 proposer replies`]);
    rows.push(["Evidence", pointer(state.role, state.bins)]);
    rows.push(["Claims", caseClaims(state).join(", ")]);
    evidence.replaceChildren();
    for (const [k, val] of rows) {
      const dt = document.createElement("dt"); dt.textContent = k;
      const dd = document.createElement("dd"); dd.textContent = val;
      if (k === "Evidence") dd.className = "path";
      evidence.append(dt, dd);
    }
    chartBox.replaceChildren(chart(data, bins, state.bins));
    writePrefs(PREFS_KEY, state);
  }

  roleGroup.addEventListener("change", (e) => { state = { ...state, role: (e.target as HTMLInputElement).value as Role }; update(); });
  binsGroup.addEventListener("change", (e) => { state = { ...state, bins: (e.target as HTMLInputElement).value }; update(); });
  compare.addEventListener("change", () => { state = { ...state, compare: compare.value }; update(); });

  const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const playback = new Playback(bins.length, 900, (i) => { state = { ...state, bins: bins[i] }; update(); },
    (s) => { playState.textContent = s; playBtn.textContent = s === "playing" ? "Pause" : "Step through bin counts"; });
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.onclick = () => {
    if (playState.textContent === "playing") { playback.pause(); return; }
    if (playState.textContent === "done") playback.reset();
    playback.play();
  };

  document.querySelector<HTMLButtonElement>("#export")!.onclick = () => {
    const r = roles[state.role];
    const card: Record<string, unknown> = {
      kind: "bin-bench case card",
      source: data.source,
      source_sha256: data.source_sha256,
      model: "gpt4",
      role: state.role,
      bins: state.bins,
      compare_bins: state.compare,
      win_minus_loss: r.gpt4.wml[state.bins],
      compare_win_minus_loss: r.gpt4.wml[state.compare],
      human_control: r.human.wml[state.bins],
      evidence: [pointer(state.role, state.bins), pointer(state.role, state.compare)],
    };
    downloadJson(`case-gpt4-${state.role}-${state.bins}-vs-${state.compare}.json`, card, data, caseClaims(state));
  };

  update();
}

const retry = document.querySelector<HTMLButtonElement>("#retry")!;

async function start(retrying = false): Promise<void> {
  if (retrying) retry.setAttribute("aria-disabled", "true");
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  status.hidden = false;
  if (!retrying) errorBox.hidden = true;
  try {
    const data = await loadData();
    if (typeof data.roles !== "object" || data.roles === null) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
    status.hidden = true;
    // A keyboard retry should resume at the study, unless the reader moved focus.
    const focusResults = document.activeElement === retry;
    errorBox.hidden = true;
    if (focusResults) {
      const heading = document.querySelector<HTMLElement>("h1")!;
      heading.tabIndex = -1;
      heading.focus();
    }
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    status.hidden = true;
    app.hidden = true;
    errorBox.hidden = false;
  } finally {
    retry.removeAttribute("aria-disabled");
  }
}

retry.addEventListener("click", () => {
  if (retry.getAttribute("aria-disabled") !== "true") void start(true);
});
void start();
