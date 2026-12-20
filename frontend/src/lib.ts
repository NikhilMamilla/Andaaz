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
  if (factor === 1) return q.display
  const lo = q.low * factor, hi = q.high * factor
  const range = lo === hi ? n2(lo) : `${n2(lo)}-${n2(hi)}`
  return `${q.source === 'stated' || q.source === 'calibrated' ? '' : 'about '}${range} ${q.unit}`
}
export const isVague = (i: Ingredient) => !!i.vaguePhrase && i.quantity.source !== 'calibrated'

/** One JPEG every ~5s (max 30), 640px wide, q0.7, extracted in the browser. */
export async function videoMeta(file: File): Promise<number> {
  const v = document.createElement('video')
  v.preload = 'metadata'; v.src = URL.createObjectURL(file)
  await new Promise<void>((res, rej) => { v.onloadedmetadata = () => res(); v.onerror = () => rej(new Error('This video could not be read. Try an MP4 from your phone camera.')) })
  const d = v.duration; URL.revokeObjectURL(v.src)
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
    await new Promise<void>((res) => { v.onseeked = () => res(); v.currentTime = t })
    ctx.drawImage(v, 0, 0, c.width, c.height)
    const url = c.toDataURL('image/jpeg', 0.7)
    const f = { t: +t.toFixed(1), jpegBase64: url.split(',')[1], url }
    frames.push(f); onFrame(f)
  }
  URL.revokeObjectURL(v.src)
  return frames.map(({ t, jpegBase64 }) => ({ t, jpegBase64 }))
}
