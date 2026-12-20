export type Lang = 'te-IN' | 'hi-IN' | 'ta-IN' | 'en-IN'
export type Unit = 'g' | 'ml' | 'tsp' | 'tbsp' | 'cup' | 'pinch' | 'piece' | 'count'
export interface Quantity { low: number; high: number; unit: Unit; source: 'estimated' | 'calibrated' | 'stated'; display: string }
export interface Ingredient {
  ingredientKey: string; name: string; localName: string | null; vaguePhrase: string | null; originalQuote: string | null
  quantity: Quantity; confidence: 'high' | 'medium' | 'low'; needsCalibration: boolean
  evidence: { t: number; frameUrl: string | null }
}
export interface Step {
  n: number; text: string; originalQuote: string | null; tStart: number; tEnd: number; frameUrl: string | null
  sensoryCue: string | null; durationMin: number | null; heat: string | null
}
export interface Recipe {
  recipeId: string; jobId: string; title: string; titleLocal: string | null; language: Lang; season: string | null
  cook: { cookId: string; name: string }; servings: number; totalTimeMin: number | null
  video: { url: string; durationSec: number }; ingredients: Ingredient[]; steps: Step[]; tips: string[]
  transcript: { t: number; text: string }[]; createdAt: string
}
export interface RecipeSummary {
  recipeId: string; title: string; titleLocal?: string | null; cookName: string; cookId: string
  thumbnailUrl: string | null; createdAt: string; season: string | null
}
export type JobStatus = 'QUEUED' | 'TRANSCRIBING' | 'UNDERSTANDING' | 'SAVING' | 'DONE' | 'FAILED'
export interface JobEvent { ts: string; state: string; service: string }
export interface Job {
  jobId: string; status: JobStatus; stageLabel: string; service: string; progressPct: number
  events: JobEvent[]; recipeId?: string; error?: string
}
export interface Calibration { phrase: string; ingredientKey: string; measured: { value: number; unit: Unit }; updatedAt: string }
export interface Calibrations { cook: { cookId: string; name: string }; calibrations: Calibration[] }
export interface CreateJobReq {
  familyCode: string; cookName: string; cookId?: string; language: Lang; dishHint?: string
  videoDurationSec: number; contentType: string
}
export interface CreateJobRes { jobId: string; cookId: string; upload: { url: string; method: 'PUT'; headers: Record<string, string> } }
export interface Frame { t: number; jpegBase64: string }
