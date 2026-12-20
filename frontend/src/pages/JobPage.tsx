import { useEffect, useState } from 'react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api } from '../api'
import type { Job } from '../types'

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
const SVC_CLASS = (s: string) => (s.includes('Transcribe') ? 'tr' : s.includes('Bedrock') ? 'br' : s.includes('Dynamo') ? 'db' : s.includes('Step') ? 'sf' : s.includes('S3') ? 's3' : 'ag')
const STRIP = ['Amazon S3', 'API Gateway', 'Step Functions', 'Amazon Transcribe', 'Amazon Bedrock', 'Amazon DynamoDB']

export default function JobPage() {
  const { id = '' } = useParams()
  const nav = useNavigate()
  const [job, setJob] = useState<Job | null>(null)
  const [err, setErr] = useState('')

  useEffect(() => {
    let live = true, fails = 0, timer: number
    const poll = async () => {
      try {
        const j = await api.getJob(id)
        if (!live) return
        setJob(j); fails = 0
        if (j.status === 'DONE' && j.recipeId) { timer = window.setTimeout(() => nav(`/recipes/${j.recipeId}`, { replace: true }), 1500); return }
        if (j.status === 'FAILED') return
      } catch (e) {
        if (++fails >= 5) return setErr((e as Error).message)
      }
      timer = window.setTimeout(poll, 2000)
    }
    poll()
    return () => { live = false; clearTimeout(timer) }
  }, [id, nav])

  if (err) return <div className="narrow empty err" role="alert"><p>{err}</p><Link className="btn" to="/">Back home</Link></div>
  const failed = job?.status === 'FAILED'
  const active = job?.service ?? ''

  return (
    <div className="narrow wide">
      <p className="eyebrow">Behind the scenes</p>
      <h1>{failed ? 'Something went wrong' : job?.status === 'DONE' ? 'Your recipe is ready' : 'Turning the video into a recipe'}</h1>
      <p className="lead" aria-live="polite">{failed ? job?.error ?? 'The pipeline failed.' : job?.stageLabel ?? 'Starting…'}</p>

      <div className="bar big-bar" role="progressbar" aria-valuenow={job?.progressPct ?? 0} aria-valuemin={0} aria-valuemax={100}><i style={{ width: (job?.progressPct ?? 0) + '%' }} /></div>

      <ol className="svc-strip" aria-label="AWS services in the pipeline">
        {STRIP.map((s) => <li key={s} className={active.includes(s.replace('Amazon ', '')) ? 'on' : ''}>{s}</li>)}
      </ol>

      <ol className="timeline">
        {(job?.events ?? []).map((e, i, a) => (
          <li key={i} className={`ev ${SVC_CLASS(e.service)} ${i === a.length - 1 && job?.status !== 'DONE' && !failed ? 'live' : ''}`}>
            <span className="dot" />
            <div><strong>{e.service}</strong><span>{friendly(e.state)}</span><code>{e.state} · {new Date(e.ts).toLocaleTimeString()}</code></div>
          </li>
        ))}
      </ol>
      {failed && <Link className="btn" to="/new">Try again</Link>}
      {job?.status === 'DONE' && job.recipeId && <Link className="btn big" to={`/recipes/${job.recipeId}`}>Open the recipe</Link>}
    </div>
  )
}
