import { useEffect, useState } from 'react'
import type { Frame, Ingredient, Quantity } from './types'

const KEY = 'andaaz.family'
// demo mode opens a pre-filled book so judges never see an empty screen
export const getFamily = () => localStorage.getItem(KEY) ?? (import.meta.env.VITE_USE_MOCK === 'true' ? 'reddy-family' : '')
export const setFamily = (v: string) => localStorage.setItem(KEY, v.trim().toLowerCase().replace(/\s+/g, '-'))
export function useAsync<T>(fn: () => Promise<T>, deps: unknown[]) {
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState('')
  const [tick, setTick] = useState(0)
  useEffect(() => {
    let live = true
    setError('')
    fn().then((d) => live && setData(d), (e: Error) => live && setError(e.message))
    return () => { live = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [...deps, tick])
  return { data, setData, error, reload: () => setTick((t) => t + 1) }
}

export const mmss = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`
const n2 = (n: number) => (Number.isInteger(n) ? String(n) : String(+n.toFixed(1)))
export function qtyText(q: Quantity, factor: number): string {
  if (q.source === 'calibrated') return `${fracText(q.low * factor)} ${q.unit}`
  if (factor === 1) return cleanDisplay(q.display)
  const lo = q.low * factor, hi = q.high * factor
  const range = lo === hi ? n2(lo) : `${n2(lo)}-${n2(hi)}`
  return `${q.source === 'stated' ? '' : 'about '}${range} ${q.unit}`
}
export const isVague = (i: Ingredient) => !!i.vaguePhrase && i.quantity.source !== 'calibrated'

/** One JPEG every ~5s (max 30), 640px wide, q0.7, extracted in the browser. */
export async function videoMeta(file: File): Promise<number> {
  const v = document.createElement('video')
  v.preload = 'metadata'; v.src = URL.createObjectURL(file)
  await new Promise<void>((res, rej) => { v.onloadedmetadata = () => res(); v.onerror = () => rej(new Error('This video could not be read. Try an MP4 from your phone camera.')) })
  if (!isFinite(v.duration)) { // MediaRecorder WebM files: force the browser to find the real end
    v.currentTime = 1e101
    await new Promise<void>((res) => { v.ontimeupdate = () => res(); setTimeout(res, 3000) })
  }
  const d = v.duration; URL.revokeObjectURL(v.src)
  if (!isFinite(d) || d <= 0) throw new Error('Could not read the length of this video. Try an MP4.')
  return d
}
export async function extractFrames(file: File, duration: number, onFrame: (f: Frame & { url: string }) => void): Promise<Frame[]> {
  const v = document.createElement('video')
  v.muted = true; v.playsInline = true; v.preload = 'auto'; v.src = URL.createObjectURL(file)
  await new Promise<void>((res, rej) => { v.onloadeddata = () => res(); v.onerror = () => rej(new Error('Could not read video frames.')) })
  const step = Math.max(5, duration / 30)
  const c = document.createElement('canvas'), w = 640
  c.width = w; c.height = Math.round((w * (v.videoHeight || 360)) / (v.videoWidth || 640))
  const ctx = c.getContext('2d')!
  const frames: (Frame & { url: string })[] = []
  for (let t = 1; t < duration && frames.length < 30; t += step) {
    await new Promise<void>((res) => { v.onseeked = () => res(); v.currentTime = t; setTimeout(res, 4000) }) // timeout: some codecs never fire seeked
    ctx.drawImage(v, 0, 0, c.width, c.height)
    const url = c.toDataURL('image/jpeg', 0.7)
    const f = { t: +t.toFixed(1), jpegBase64: url.split(',')[1], url }
    frames.push(f); onFrame(f)
  }
  URL.revokeObjectURL(v.src)
  return frames.map(({ t, jpegBase64 }) => ({ t, jpegBase64 }))
}

const FR: [number, string][] = [[1 / 8, '⅛'], [1 / 4, '¼'], [1 / 3, '⅓'], [1 / 2, '½'], [2 / 3, '⅔'], [3 / 4, '¾']]
/** 0.25 -> ¼, 1.5 -> 1½, 30 -> 30 */
export function fracText(n: number): string {
  const whole = Math.floor(n), rest = n - whole
  if (rest < 0.01) return String(whole)
  const f = FR.find(([v]) => Math.abs(v - rest) < 0.02)
  return f ? (whole ? String(whole) : '') + f[1] : String(+n.toFixed(2))
}
export const cleanDisplay = (d: string) => d.replace(/\s*\(calibrated[^)]*\)/i, '')

/** "Amazon Transcribe 41 s" style timings from job events (time until the next event). */
export function timings(events: { ts: string; service: string }[], endMs?: number): { service: string; sec: number }[] {
  const out: { service: string; sec: number }[] = []
  events.forEach((e, i) => {
    const end = i + 1 < events.length ? Date.parse(events[i + 1].ts) : endMs
    if (!end) return
    const sec = Math.max(0, Math.round((end - Date.parse(e.ts)) / 1000))
    const last = out[out.length - 1]
    if (last && last.service === e.service) last.sec += sec
    else out.push({ service: e.service, sec })
  })
  return out
}
export const dur = (s: number) => (s >= 60 ? `${Math.floor(s / 60)} min ${s % 60} s` : `${s} s`)
