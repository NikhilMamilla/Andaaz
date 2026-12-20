import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api'
import type { Job } from '../types'
import { dur, mmss, timings } from '../lib'

// Event state names come from the backend and may be renamed, so match on keywords, not exact names.
const FRIENDLY: [RegExp, string][] = [
  [/create/i, 'Job created and upload link issued'],
  [/start.*transcri/i, 'Transcribe job started on your video'],
  [/(get|poll|check).*transcri|wait/i, 'Checking if the transcript is ready'],
  [/transcri/i, 'Transcribing the cook\'s speech'],
  [/build|bedrock|understand|recipe.*(model|write)/i, 'Reading the transcript and video frames to write the recipe'],
  [/sav(e|ing)|stor|persist/i, 'Recipe saved to the family book'],
  [/succe|done|complete|finish/i, 'Pipeline finished'],
  [/fail|error/i, 'Something went wrong in this step'],
  [/mark|start|begin/i, 'Pipeline step started'],
]
const friendly = (state: string) => FRIENDLY.find(([re]) => re.test(state))?.[1] ?? state.replace(/([a-z])([A-Z])/g, '$1 $2')
const STRIP = ['Amazon S3', 'API Gateway', 'Step Functions', 'Amazon Transcribe', 'Amazon Bedrock', 'Amazon DynamoDB']

export function Timings({ events }: { events: { ts: string; service: string }[] }) {
  if (events.length < 2) return null
  const t = timings(events).filter((x) => x.sec > 0)
  const total = Math.round((Date.parse(events[events.length - 1].ts) - Date.parse(events[0].ts)) / 1000)
  if (!t.length || !(total > 0)) return null
  return <p className="timings">{t.map((x) => `${x.service} ${dur(x.sec)}`).join(' · ')} · total {dur(total)}</p>
}

export default function JobPage() {
  const { id = '' } = useParams()
  const nav = useNavigate()
  const [job, setJob] = useState<Job | null>(null)
  const [err, setErr] = useState('')
  const [now, setNow] = useState(Date.now())

  useEffect(() => { const t = setInterval(() => setNow(Date.now()), 1000); return () => clearInterval(t) }, [])
  useEffect(() => {
    let live = true, fails = 0, timer: number
    const poll = async () => {
      try {
        const j = await api.getJob(id)
        if (!live) return
        setJob(j); fails = 0
        if (j.status === 'DONE' && j.recipeId) { timer = window.setTimeout(() => nav(`/recipes/${j.recipeId}`, { replace: true }), 2500); return }
        if (j.status === 'FAILED') return
      } catch (e) {
        if (++fails >= 5) return setErr((e as Error).message)
      }
      timer = window.setTimeout(poll, 2000)
    }
    poll()
    return () => { live = false; clearTimeout(timer) }
  }, [id, nav])

  if (err) return <div className="page narrow"><div className="empty err" role="alert"><h3>Could not load this job</h3><p>{err}</p><Link className="btn" to="/">Back to family book</Link></div></div>
  const failed = job?.status === 'FAILED'
  const done = job?.status === 'DONE'
  const active = job?.service ?? ''
  const events = job?.events ?? []

  return (
    <div className="page narrow wide">
      <p className="eyebrow">Behind the scenes</p>
      <h1 style={{ fontSize: 'clamp(2rem,5vw,3.2rem)' }}>{failed ? 'The pipeline stopped' : done ? 'Your recipe is ready' : 'Turning the video into a recipe'}</h1>
      {!failed && <p className="lead" aria-live="polite">{job?.stageLabel ?? 'Starting…'}</p>}
      {failed && <div className="failed" role="alert"><p style={{ margin: 0 }}>{job?.error ?? 'The pipeline failed.'}</p><Link className="btn" to="/new">Try another video</Link></div>}

      <div className="bar big-bar" role="progressbar" aria-label="Pipeline progress" aria-valuenow={job?.progressPct ?? 0} aria-valuemin={0} aria-valuemax={100}><i style={{ width: (job?.progressPct ?? 0) + '%' }} /></div>

      <ol className="svc-strip" aria-label="AWS services in the pipeline">
        {STRIP.map((s) => <li key={s} className={!done && !failed && active.includes(s.replace('Amazon ', '')) ? 'on' : ''}>{s}</li>)}
      </ol>

      {!job && <div className="spinner" role="status" aria-label="Loading" />}
      <ol className="timeline">
        {events.map((e, i, a) => {
          const live = i === a.length - 1 && !done && !failed
          return (
            <li key={i} className={'ev' + (live ? ' live' : '')}>
              <span className="sq" />
              <div><strong>{e.service}</strong><span className="d">{friendly(e.state)}</span></div>
              <span className="t">{live ? `${mmss(Math.max(0, (now - Date.parse(e.ts)) / 1000))} elapsed` : new Date(e.ts).toLocaleTimeString()}</span>
            </li>
          )
        })}
      </ol>
      {done && <Timings events={events} />}
      {done && job?.recipeId && <Link className="btn accent" to={`/recipes/${job.recipeId}`}>Open the recipe</Link>}
    </div>
  )
}
