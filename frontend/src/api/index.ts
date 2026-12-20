import type { Calibrations, CreateJobReq, CreateJobRes, Frame, Job, Recipe, RecipeSummary, Unit } from '../types'
import { mock } from './mock'

const BASE = ((import.meta.env.VITE_API_BASE as string | undefined) ?? '').replace(/\/$/, '')
export const USE_MOCK = import.meta.env.VITE_USE_MOCK === 'true' || !BASE

async function req<T>(method: string, path: string, body?: unknown): Promise<T> {
  let res: Response
  try {
    res = await fetch(BASE + path, { method, headers: body ? { 'Content-Type': 'application/json' } : undefined, body: body ? JSON.stringify(body) : undefined })
  } catch {
    throw new Error('Could not reach the server. Check your connection and try again.')
  }
  const data = await res.json().catch(() => ({}))
  if (!res.ok) throw new Error((data as { error?: string }).error ?? `Request failed (${res.status})`)
  return data as T
}

function putWithProgress(url: string, headers: Record<string, string>, file: Blob, onProgress: (p: number) => void) {
  return new Promise<void>((resolve, reject) => {
    const x = new XMLHttpRequest()
    x.open('PUT', url)
    Object.entries(headers).forEach(([k, v]) => x.setRequestHeader(k, v))
    x.upload.onprogress = (e) => e.lengthComputable && onProgress(Math.round((e.loaded / e.total) * 100))
    x.onload = () => (x.status < 300 ? resolve() : reject(new Error(`Video upload failed (${x.status})`)))
    x.onerror = () => reject(new Error('Video upload failed. Check your connection.'))
    x.send(file)
  })
}

export const api = {
  createJob: (r: CreateJobReq): Promise<CreateJobRes> => (USE_MOCK ? mock.createJob() : req('POST', '/jobs', r)),
  upload: (up: CreateJobRes['upload'], file: Blob, onProgress: (p: number) => void) =>
    USE_MOCK ? mock.upload(up.url, file, onProgress) : putWithProgress(up.url, up.headers, file, onProgress),
  frames: (id: string, frames: Frame[]) => (USE_MOCK ? mock.frames(id, frames.length) : req<{ stored: number }>('POST', `/jobs/${id}/frames`, { frames })),
  start: (id: string) => (USE_MOCK ? mock.start() : req<{ status: string }>('POST', `/jobs/${id}/start`)),
  getJob: (id: string): Promise<Job> => (USE_MOCK ? mock.getJob(id) : req('GET', `/jobs/${id}`)),
  getRecipe: (id: string): Promise<Recipe> => (USE_MOCK ? mock.getRecipe() : req('GET', `/recipes/${id}`)),
  listRecipes: (family: string): Promise<{ recipes: RecipeSummary[] }> => (USE_MOCK ? mock.listRecipes() : req('GET', `/families/${encodeURIComponent(family)}/recipes`)),
  getCalibrations: (cookId: string): Promise<Calibrations> => (USE_MOCK ? mock.getCalibrations() : req('GET', `/cooks/${cookId}/calibrations`)),
  putCalibration: (cookId: string, b: { phrase: string; ingredientKey: string; measured: { value: number; unit: Unit } }): Promise<Calibrations> =>
    USE_MOCK ? mock.putCalibration(cookId, b) : req('PUT', `/cooks/${cookId}/calibrations`, b),
}
