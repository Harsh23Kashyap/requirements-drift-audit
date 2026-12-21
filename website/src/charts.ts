import type { Amendment, Block, StudyData } from "./data";

const NS = "http://www.w3.org/2000/svg";

function el<K extends keyof SVGElementTagNameMap>(tag: K, attrs: Record<string, string | number>, text?: string): SVGElementTagNameMap[K] {
  const node = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

const pts = (x: number) => (x * 100).toFixed(2);

// One square per cell; rows are the 60 requirements (task by task), columns the 10 prompts of the type by 6 updates.
export function regressionField(data: StudyData, specifiedType: boolean): { svg: SVGSVGElement; regressed: number; cells: number } {
  const size = 6, gap = 1, step = size + gap, n = 60;
  const svg = el("svg", { viewBox: `0 0 ${n * step - gap} ${n * step - gap}`, role: "img" });
  let quiet = "", hit = "", regressed = 0, cells = 0;
  data.tasks.forEach((task, t) => {
    for (let r = 0; r < 20; r++) {
      const y = (t * 20 + r) * step;
      let col = 0;
      data.updates.forEach((_, u) => {
        for (let p = 0; p < 20; p++) {
          if (task.specified[p][r] !== specifiedType) continue;
          const x = col * step;
          const d = `M${x} ${y}h${size}v${size}h-${size}z`;
          if (task.diff[u][p][r] < data.threshold) { hit += d; regressed++; } else quiet += d;
          col++; cells++;
        }
      });
    }
  });
  svg.append(el("path", { d: quiet, fill: "#736c65" }), el("path", { d: hit, fill: "#f2afc8" }));
  const name = specifiedType ? "specified" : "unspecified";
  svg.setAttribute("aria-label", `${regressed} of ${cells} ${name} cells drop by more than 20 points, drawn as filled squares in a grid of one row per requirement.`);
  return { svg, regressed, cells };
}

interface Row { label: string; lo: number; hi: number; point: number; ref?: { at: number; label: string } }

// Horizontal interval chart in percentage points with labelled axis and reference lines.
export function intervalChart(rows: Row[], domain: [number, number], ticks: number[], axisLabel: string, ink: string, accent: string, muted: string): SVGSVGElement {
  const W = 560, left = 16, right = 16, rowH = 64, top = 8, axisH = 56;
  const H = top + rows.length * rowH + axisH;
  const x = (v: number) => left + ((v - domain[0]) / (domain[1] - domain[0])) * (W - left - right);
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img" });
  const base = top + rows.length * rowH;
  for (const t of ticks) {
    svg.append(el("line", { x1: x(t), x2: x(t), y1: top, y2: base, stroke: muted, "stroke-opacity": 0.45, "stroke-width": 1 }));
    svg.append(el("text", { x: x(t), y: base + 20, "text-anchor": "middle", "font-size": 13, fill: muted }, String(t)));
  }
  svg.append(el("line", { x1: left, x2: W - right, y1: base, y2: base, stroke: muted, "stroke-width": 1 }));
  svg.append(el("text", { x: left, y: base + 44, "font-size": 13, fill: muted }, axisLabel));
  rows.forEach((row, i) => {
    const y = top + i * rowH + 40;
    svg.append(el("text", { x: left, y: y - 20, "font-size": 14, fill: ink }, row.label));
    if (row.ref) {
      svg.append(el("line", { x1: x(row.ref.at), x2: x(row.ref.at), y1: y - 12, y2: y + 12, stroke: accent, "stroke-width": 2, "stroke-dasharray": "3 3" }));
    }
    svg.append(el("line", { x1: x(row.lo), x2: x(row.hi), y1: y, y2: y, stroke: ink, "stroke-width": 2 }));
    svg.append(el("line", { x1: x(row.lo), x2: x(row.lo), y1: y - 6, y2: y + 6, stroke: ink, "stroke-width": 2 }));
    svg.append(el("line", { x1: x(row.hi), x2: x(row.hi), y1: y - 6, y2: y + 6, stroke: ink, "stroke-width": 2 }));
    svg.append(el("circle", { cx: x(row.point), cy: y, r: 6, fill: accent, stroke: ink, "stroke-width": 1.5 }));
  });
  svg.setAttribute("aria-label", rows.map((r) => `${r.label}: ${pts(r.point / 100)} points, 95% interval ${pts(r.lo / 100)} to ${pts(r.hi / 100)}${r.ref ? `; ${r.ref.label}` : ""}`).join(". "));
  return svg;
}

const iv = (label: string, b: { point: number; ci95: [number, number] }, ref: { at: number; label: string }): Row =>
  ({ label, point: b.point * 100, lo: b.ci95[0] * 100, hi: b.ci95[1] * 100, ref: { at: ref.at * 100, label: ref.label } });
const zero = { at: 0, label: "dashed line at 0" };

export function referenceRows(b: Block, a: Amendment, margin: number): Row[] {
  const m = { at: margin, label: "dashed line at the margin" };
  return [
    iv("Label-exchange reference gap (primary), against the margin", { point: b.point.noise_gap, ci95: b.ci95.noise_gap }, m),
    iv("Independent-Bernoulli reference gap, against the margin", a.strata.all.all.bern_gap, m),
    iv("Excess difference above the label-exchange reference, against 0", { point: b.point.excess_difference, ci95: b.ci95.excess_difference }, zero),
  ];
}

export function familyRows(f: Record<string, Block>, a: Amendment): Row[] {
  return [
    iv("Llama updates (three), excess difference", { point: f.llama.point.excess_difference, ci95: f.llama.ci95.excess_difference }, zero),
    iv("gpt-4o updates (three), excess difference", { point: f["gpt-4o"].point.excess_difference, ci95: f["gpt-4o"].ci95.excess_difference }, zero),
    iv("Llama minus gpt-4o, paired draws", a.interactions.all.I_excess, zero),
  ];
}

export function taskRows(a: Amendment): Row[] {
  return [
    iv("Commit messages and trip plans: raw gap", a.strata.held_out.all.raw_gap, zero),
    iv("Product descriptions: raw gap", a.strata.product.all.raw_gap, zero),
    iv("Commit messages and trip plans: Llama minus gpt-4o", a.interactions.held_out.I_excess, zero),
    iv("Product descriptions: Llama minus gpt-4o", a.interactions.product.I_excess, zero),
  ];
}

// 100 squares, one per example: filled when met, outlined in rose when failed, grey when not applicable.
export function verdictStrip(codes: number[], label: string, flipped?: boolean[]): SVGSVGElement {
  const cols = 50, size = 8, gap = 2, step = size + gap;
  const svg = el("svg", { viewBox: `0 0 ${cols * step} ${2 * step + 2}`, role: "img" });
  codes.forEach((c, i) => {
    const x = (i % cols) * step + 1, y = Math.floor(i / cols) * step + 1;
    if (c === 2) svg.append(el("rect", { x, y, width: size, height: size, rx: 1, fill: "#fcfaf8" }));
    else if (c === 1) svg.append(el("rect", { x: x + 1, y: y + 1, width: size - 2, height: size - 2, rx: 1, fill: "none", stroke: "#f2afc8", "stroke-width": 2 }));
    else svg.append(el("rect", { x, y, width: size, height: size, rx: 1, fill: "#736c65" }));
    if (flipped?.[i]) svg.append(el("circle", { cx: x + size / 2, cy: y + size / 2, r: 1.5, fill: "#24201b" }));
  });
  const met = codes.filter((c) => c === 2).length, fail = codes.filter((c) => c === 1).length;
  svg.setAttribute("aria-label", `${label}: ${met} met, ${fail} failed, ${codes.length - met - fail} not applicable`);
  return svg;
}

// A pass-rate change on an axis from -1 to +1 with the -0.2 line; colours come from the page theme through classes.
export function changeBar(diff: number, threshold: number): SVGSVGElement {
  const W = 200, H = 24, x = (v: number) => ((v + 1) / 2) * W;
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, "aria-hidden": "true", preserveAspectRatio: "none", class: "cbar" });
  svg.append(el("line", { x1: 0, x2: W, y1: H / 2, y2: H / 2, class: "cbar__axis" }));
  svg.append(el("line", { x1: x(0), x2: x(0), y1: 4, y2: H - 4, class: "cbar__axis" }));
  svg.append(el("line", { x1: x(threshold), x2: x(threshold), y1: 2, y2: H - 2, class: "cbar__line" }));
  const a = Math.min(x(0), x(diff)), w = Math.max(1, Math.abs(x(diff) - x(0)));
  svg.append(el("rect", { x: a, y: 7, width: w, height: H - 14, class: diff < threshold ? "cbar__drop" : "cbar__val" }));
  return svg;
}
