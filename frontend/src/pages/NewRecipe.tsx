import { useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../api'
import { extractFrames, getFamily, setFamily, videoMeta } from '../lib'
import type { Frame, Lang } from '../types'

const LANGS: [Lang, string][] = [['te-IN', 'Telugu (తెలుగు)'], ['hi-IN', 'Hindi (हिन्दी)'], ['ta-IN', 'Tamil (தமிழ்)'], ['en-IN', 'English']]
const MAX_MB = 150, MAX_SEC = 240

export default function NewRecipe() {
  const nav = useNavigate()
  const [family, setFam] = useState(getFamily())
  const [file, setFile] = useState<File | null>(null)
  const [cook, setCook] = useState('')
  const [lang, setLang] = useState<Lang>('te-IN')
  const [hint, setHint] = useState('')
  const [thumbs, setThumbs] = useState<string[]>([])
  const [busy, setBusy] = useState('')
  const [pct, setPct] = useState(0)
  const [err, setErr] = useState('')
  const pick = useRef<HTMLInputElement>(null)

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    if (!file) return setErr('Choose or record a cooking video first.')
    const ok = /^video\/(mp4|webm)$/.test(file.type) || /\.(mp4|webm)$/i.test(file.name)
    if (!ok) return setErr('Please use an MP4 or WebM video. iPhone .mov files are not supported: on iPhone set Settings > Camera > Formats > Most Compatible, or export as MP4.')
    if (file.size > MAX_MB * 1048576) return setErr(`That video is over ${MAX_MB} MB. Trim it or record a shorter one.`)
    setErr(''); setThumbs([]); setPct(0)
    try {
      setFamily(family)
      setBusy('Reading your video')
      const dur = await videoMeta(file)
      if (dur > MAX_SEC) throw new Error(`That video is ${Math.round(dur)}s. Please keep it under ${MAX_SEC / 60} minutes.`)
      const job = await api.createJob({
        familyCode: getFamily(), cookName: cook.trim(), language: lang, dishHint: hint.trim() || undefined,
        videoDurationSec: Math.round(dur), contentType: file.type.startsWith('video/webm') ? 'video/webm' : 'video/mp4',
      })
      setBusy('Picking frames from the video')
      const frames: Frame[] = await extractFrames(file, dur, (f) => setThumbs((t) => [...t, f.url]))
      setBusy('Uploading video to Amazon S3'); setPct(0)
      await api.upload(job.upload, file, setPct)
      setBusy('Sending frames')
      await api.frames(job.jobId, frames)
      await api.start(job.jobId)
      nav(`/jobs/${job.jobId}`)
    } catch (ex) {
      setErr((ex as Error).message); setBusy('')
    }
  }

  return (
    <form className="page narrow" onSubmit={submit}>
      <h1>Add a recipe from video</h1>
      <p className="muted">2 to 3 minutes of an elder cooking, speaking naturally. Max {MAX_SEC / 60} minutes, {MAX_MB} MB.</p>

      <label>Family code<input value={family} onChange={(e) => setFam(e.target.value)} placeholder="reddy-family" required disabled={!!busy} /></label>

      <div className="drop" onClick={() => !busy && pick.current?.click()} role="button" tabIndex={0} onKeyDown={(e) => e.key === 'Enter' && pick.current?.click()}>
        <input ref={pick} type="file" accept="video/mp4,video/webm" hidden onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
        {file ? <><strong>{file.name}</strong><span className="muted">{(file.size / 1048576).toFixed(1)} MB. Tap to change</span></> : <><strong>Record or choose a video</strong><span className="muted">MP4 or WebM, from your gallery or camera roll</span></>}
      </div>

      <label>Who is cooking?<input value={cook} onChange={(e) => setCook(e.target.value)} placeholder="Ammamma" required disabled={!!busy} /></label>
      <label>Language spoken in the video
        <select value={lang} onChange={(e) => setLang(e.target.value as Lang)} disabled={!!busy}>{LANGS.map(([v, l]) => <option key={v} value={v}>{l}</option>)}</select>
      </label>
      <label>Dish (optional hint)<input value={hint} onChange={(e) => setHint(e.target.value)} placeholder="Sankranti ariselu" disabled={!!busy} /></label>

      {thumbs.length > 0 && <div className="strip" aria-label="Frames picked from your video">{thumbs.map((u, i) => <img key={i} src={u} alt={`Frame ${i + 1}`} />)}</div>}
      {busy && <div className="card" role="status"><strong>{busy}…</strong>{busy.startsWith('Uploading') && <div className="bar"><i style={{ width: pct + '%' }} /></div>}</div>}
      {err && <p className="errtxt" role="alert">{err}</p>}
      <button className="btn accent" style={{ marginTop: 20 }} disabled={!!busy}>{busy ? 'Working…' : 'Start turning it into a recipe'}</button>
    </form>
  )
}
