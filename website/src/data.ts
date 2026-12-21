// Loads public/data.json, which build/project_data.py writes from validated results only.
export interface Block {
  point: Record<string, number>;
  ci95: Record<string, [number, number]>;
  p_excess_difference_le_0: number;
}
export interface Update { id: string; family: string; older: number; newer: number; label: string }
export interface Task {
  id: string;
  label: string;
  requirements: string[];
  prompts: string[];
  specified: boolean[][];
  verdict_file: string;
  verdict_sha256: string;
  diff: number[][][];
  noise: number[][][];
}
export interface Interval { point: number; ci95: [number, number]; share_of_draws_le_0?: number }
export interface Amendment {
  n_boot: number;
  post_hoc: boolean;
  interactions: Record<string, Record<"I_excess" | "D_raw" | "I_bern", Interval>>;
  strata: Record<string, Record<string, Record<"raw_gap" | "raw_ratio" | "excess_difference" | "bern_gap", Interval>>>;
  regressed_cells: Record<string, Record<string, { unspecified: number; specified: number; cells_per_type: number }>>;
  minimum_detectable_effect_80pct: Record<string, number>;
}
export interface StudyData {
  schema: number;
  package_version: string;
  data_sha256: string;
  claims: { id: string; text: string; display_values: string[] }[];
  updates: Update[];
  models: string[];
  threshold: number;
  examples: number;
  permutations_per_cell: number;
  bootstrap_draws: number;
  margin: number;
  reproduction: { cells: Record<string, number>; regressed: Record<string, number>; share: Record<string, number>; ratio: number };
  primary: Block;
  families: Record<string, Block>;
  thresholds: Record<string, Block>;
  amendment: Amendment;
  tasks: Task[];
}

export async function loadData(): Promise<StudyData> {
  const res = await fetch(new URL("data.json", document.baseURI), { cache: "no-store" });
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  const data = (await res.json()) as StudyData;
  if (data.schema !== 1 || !Array.isArray(data.claims) || !Array.isArray(data.tasks) || data.tasks.length !== 3 || !data.primary?.point || !data.amendment?.interactions?.all) {
    throw new Error("unexpected data shape");
  }
  return data;
}

export interface VerdictFile { task: string; models: string[]; prompts: string[]; requirements: string[]; verdicts: string[][][] }

const cache = new Map<string, Promise<VerdictFile>>();

export function loadVerdicts(task: Task): Promise<VerdictFile> {
  let hit = cache.get(task.id);
  if (!hit) {
    hit = fetch(new URL(task.verdict_file, document.baseURI), { cache: "no-store" }).then(async (res) => {
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const file = (await res.json()) as VerdictFile;
      if (file.task !== task.id || !Array.isArray(file.verdicts) || file.verdicts.length !== 6) throw new Error("unexpected verdict file");
      return file;
    });
    hit.catch(() => cache.delete(task.id));
    cache.set(task.id, hit);
  }
  return hit;
}

// 0 not applicable, 1 applicable and failed, 2 met; four examples to a byte, first in the high bits.
export function unpack(b64: string, n = 100): number[] {
  const raw = atob(b64);
  const out: number[] = [];
  for (let i = 0; i < n; i++) out.push((raw.charCodeAt(i >> 2) >> (6 - 2 * (i & 3))) & 3);
  return out;
}

export function passRate(codes: number[]): { rate: number; applicable: number; met: number } {
  let applicable = 0, met = 0;
  for (const c of codes) { if (c) applicable++; if (c === 2) met++; }
  return { rate: applicable === 0 ? 1 : met / applicable, applicable, met };
}
