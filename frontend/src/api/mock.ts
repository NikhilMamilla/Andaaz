// Local fixtures so the whole UI works with no backend (VITE_USE_MOCK=true).
import sample from './sample-recipe.json'
import type { Calibrations, CreateJobRes, Job, JobEvent, Recipe, RecipeSummary, Unit } from '../types'

const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms))
const base = sample as unknown as Recipe
const cals: Calibrations = { cook: { cookId: base.cook.cookId, name: base.cook.name }, calibrations: [] }

const fmt = (n: number) => (Number.isInteger(n) ? String(n) : String(+n.toFixed(2)))
export function applyCalibrations(r: Recipe): Recipe {
  return {
    ...r,
    ingredients: r.ingredients.map((i) => {
      const c = cals.calibrations.find((c) => c.ingredientKey === i.ingredientKey && c.phrase === i.vaguePhrase)
      if (!c) return i
      const { value, unit } = c.measured
      return { ...i, needsCalibration: false, confidence: 'high', quantity: { low: value, high: value, unit, source: 'calibrated', display: `${fmt(value)} ${unit}` } }
    }),
  }
}

const summaries: RecipeSummary[] = [
  { recipeId: base.recipeId, title: 'Ariselu', titleLocal: 'అరిసెలు', cookName: 'Ammamma', cookId: base.cook.cookId, thumbnailUrl: base.steps[6].frameUrl, createdAt: base.createdAt, season: 'Sankranti' },
  { recipeId: 'r_sample02', title: 'Gajar halwa', titleLocal: null, cookName: 'Dadi', cookId: 'c_dadi', thumbnailUrl: 'https://placehold.co/640x360/8f1d1d/fff3e0/png?text=Gajar+halwa', createdAt: '2026-12-19T08:00:00Z', season: 'Winter' },
  { recipeId: 'r_sample03', title: 'Sarson ka saag', titleLocal: null, cookName: 'Nani', cookId: 'c_nani', thumbnailUrl: 'https://placehold.co/640x360/c2410c/fff3e0/png?text=Sarson+ka+saag', createdAt: '2026-12-18T08:00:00Z', season: 'Lohri' },
]

const jobs = new Map<string, { t0: number }>()
const STAGES: [number, JobEvent['state'], string][] = [
  [0, 'CreateJob', 'Amazon API Gateway + AWS Lambda'],
  [1, 'MarkTranscribing', 'Amazon DynamoDB'],
  [2, 'StartTranscriptionJob', 'Amazon Transcribe'],
  [5, 'GetTranscriptionJob', 'Amazon Transcribe'],
  [9, 'BuildRecipe', 'Amazon Bedrock'],
  [15, 'SaveRecipe', 'Amazon DynamoDB'],
  [17, 'Succeed', 'AWS Step Functions'],
]
const LABELS = ['Waiting for the video', 'Amazon Transcribe is listening to the video', 'Amazon Bedrock is reading the transcript and frames', 'Saving your recipe to DynamoDB', 'Done']

export const mock = {
  async createJob(): Promise<CreateJobRes> {
    await sleep(300)
    const jobId = 'j_' + Math.random().toString(36).slice(2, 8)
    jobs.set(jobId, { t0: Date.now() })
    return { jobId, cookId: base.cook.cookId, upload: { url: 'mock://upload', method: 'PUT', headers: {} } }
  },
  async upload(_url: string, _file: Blob, onProgress: (p: number) => void) {
    for (let p = 0; p <= 100; p += 10) { onProgress(p); await sleep(120) }
  },
  async frames(_id: string, n: number) { await sleep(300); return { stored: n } },
  async start() { await sleep(200); return { status: 'TRANSCRIBING' } },
  async getJob(id: string): Promise<Job> {
    await sleep(100)
    if (!jobs.has(id)) jobs.set(id, { t0: Date.now() })
    const j = jobs.get(id)!
    const s = (Date.now() - j.t0) / 1000
    const events = STAGES.filter(([t]) => s >= t).map(([t, state, service]) => ({ ts: new Date(j.t0 + t * 1000).toISOString(), state, service }))
    const done = s >= 17
    const status = done ? 'DONE' : s < 2 ? 'QUEUED' : s < 9 ? 'TRANSCRIBING' : s < 15 ? 'UNDERSTANDING' : 'SAVING'
    const idx = done ? 4 : s < 2 ? 0 : s < 9 ? 1 : s < 15 ? 2 : 3
    return { jobId: id, status, stageLabel: LABELS[idx], service: events[events.length - 1].service, progressPct: Math.min(100, Math.round((s / 17) * 100)), events, recipeId: done ? base.recipeId : undefined }
  },
  async getRecipe(): Promise<Recipe> { await sleep(250); return applyCalibrations(base) },
  async listRecipes(): Promise<{ recipes: RecipeSummary[] }> { await sleep(250); return { recipes: summaries } },
  async getCalibrations(): Promise<Calibrations> { await sleep(150); return structuredClone(cals) },
  async putCalibration(_c: string, body: { phrase: string; ingredientKey: string; measured: { value: number; unit: Unit } }): Promise<Calibrations> {
    await sleep(350)
    cals.calibrations = cals.calibrations.filter((c) => !(c.phrase === body.phrase && c.ingredientKey === body.ingredientKey))
    cals.calibrations.push({ ...body, updatedAt: new Date().toISOString() })
    return structuredClone(cals)
  },
}
