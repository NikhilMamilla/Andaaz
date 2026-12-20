import { useEffect, useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api, USE_MOCK } from '../api'
import { isVague, mmss, qtyText, useAsync } from '../lib'
import { ErrorBox, Spinner } from '../components/Bits'
import Calibrate from '../components/Calibrate'
import { Timings } from './JobPage'
import type { Ingredient, JobEvent } from '../types'

const hide = (e: React.SyntheticEvent<HTMLImageElement>) => { e.currentTarget.style.display = 'none' }

export default function RecipePage() {
  const { id = '' } = useParams()
  const { data: r, error, reload } = useAsync(() => api.getRecipe(id), [id])
  const vid = useRef<HTMLVideoElement>(null)
  const [servings, setServings] = useState<number | null>(null)
  const [active, setActive] = useState('')
  const [kitchen, setKitchen] = useState(false)
  const [cal, setCal] = useState<Ingredient | null>(null)
  const [flash, setFlash] = useState('')
  const [was, setWas] = useState('')
  const [toast, setToast] = useState('')
  const [now, setNow] = useState(-1)
  const [events, setEvents] = useState<JobEvent[]>([])

  const jobId = r?.jobId
  useEffect(() => { // pipeline timings footnote; the seeded recipe has no real job, so failures are ignored
    if (!jobId || USE_MOCK || jobId.startsWith('j_sample')) return // seeded sample recipes have no real job (would log a 404)
    api.getJob(jobId).then((j) => setEvents(j.events), () => {})
  }, [jobId])
  useEffect(() => { if (!toast) return; const t = setTimeout(() => setToast(''), 4500); return () => clearTimeout(t) }, [toast])

  if (error) return <ErrorBox msg={error} retry={/not found/i.test(error) ? undefined : reload} home={/not found/i.test(error)} />
  if (!r) return <Spinner />
  const l2 = r.language.slice(0, 2)
  const factor = (servings ?? r.servings) / r.servings
  const seek = (t: number, key: string) => {
    setActive(key)
    if (vid.current) { vid.current.currentTime = t; vid.current.play().catch(() => {}) }
  }
  const onTime = () => {
    const t = vid.current?.currentTime ?? 0
    let k = -1
    r.transcript.forEach((l, i) => { if (l.t <= t) k = i })
    if (k !== now) setNow(k)
  }
  const calibrated = r.ingredients.filter((i) => i.quantity.source === 'calibrated').length
  const toMeasure = r.ingredients.filter(isVague).length
  const share = async () => {
    const url = location.href
    try {
      if (navigator.share) await navigator.share({ title: `${r.title} by ${r.cook.name}`, url })
      else if (navigator.clipboard) { await navigator.clipboard.writeText(url); setToast('Link copied') }
      else setToast('Copy the link from your address bar to share')
    } catch { /* user cancelled the share sheet */ }
  }

  return (
    <article className={'page' + (kitchen ? ' kitchen' : '')}>
      <div className="no-print"><Link to="/" className="link">← Family book</Link></div>
      <header className="rhead">
        <div>
          <p className="eyebrow">{r.season ?? 'Family recipe'} · cooked by <Link to={`/cooks/${r.cook.cookId}`}>{r.cook.name}</Link>{r.totalTimeMin ? ` · about ${r.totalTimeMin} min` : ''}</p>
          <h1>{r.title}{r.titleLocal && <span className="local" lang={l2}> {r.titleLocal}</span>}</h1>
          {calibrated > 0 && <span className="tag solid">{calibrated} calibrated for {r.cook.name}</span>}
        </div>
        <div className="tools no-print">
          <label className="inline">Serves
            <span className="stepper"><button aria-label="Fewer servings" onClick={() => setServings(Math.max(1, (servings ?? r.servings) - 1))}>−</button><b>{servings ?? r.servings}</b><button aria-label="More servings" onClick={() => setServings((servings ?? r.servings) + 1)}>+</button></span>
          </label>
          <button className={'btn ghost small' + (kitchen ? ' on' : '')} aria-pressed={kitchen} onClick={() => setKitchen(!kitchen)}>Kitchen mode</button>
          <button className="btn ghost small" onClick={() => window.print()}>Print card</button>
          <button className="btn ghost small" onClick={share}>Share with family</button>
        </div>
      </header>

      <p className="summary mono">{r.ingredients.length} ingredients · {r.steps.length} steps · all linked to the video{toMeasure ? ` · ${toMeasure} to measure` : ''}</p>
      <p className="legend mono no-print"><span><span className="sqd high" /> clear</span><span><span className="sqd medium" /> estimated</span><span><span className="sqd low" /> a guess</span></p>

      <div className="layout">
        <aside className="player no-print">
          <video ref={vid} src={r.video.url ?? undefined} controls playsInline preload="metadata" onTimeUpdate={onTime} />
          <p className="muted small hint">Tap any ingredient or step to jump to that moment.</p>
        </aside>

        <div>
          <section>
            <h2 className="label">01 — Ingredients</h2>
            <ul className="ings">
              {r.ingredients.map((i) => (
                <li key={i.ingredientKey} className={(active === 'i' + i.ingredientKey ? 'hl ' : '') + (flash === i.ingredientKey ? 'pop' : '')}>
                  <button className="seek" onClick={() => seek(i.evidence.t, 'i' + i.ingredientKey)} aria-label={`${i.name}, ${i.quantity.display}, jump to ${mmss(i.evidence.t)} in the video`}>
                    <span className={'sqd ' + i.confidence} title={`${i.confidence} confidence`} />
                    <span className="iname">{i.name}{i.localName && <small lang={l2}>{i.localName}</small>}<span className="ts">▶ {mmss(i.evidence.t)}</span></span>
                    <span className={'qty ' + i.quantity.source} title={i.quantity.source === 'calibrated' ? `Calibrated for ${r.cook.name}` : undefined}>
                      {flash === i.ingredientKey && <s className="was">{was}</s>}{qtyText(i.quantity, factor)}
                    </span>
                  </button>
                  {i.originalQuote && <q className="cq" lang={l2}>{i.originalQuote}</q>}
                  {active === 'i' + i.ingredientKey && i.evidence.frameUrl && <img className="evf" src={i.evidence.frameUrl} alt={`Video frame at ${mmss(i.evidence.t)}`} onError={hide} />}
                  {isVague(i) && (
                    <div className="vague">
                      <span className="tag vague" lang={l2}>{i.vaguePhrase}</span>
                      <button className="accent-btn no-print" onClick={() => setCal(i)}>Measure it</button>
                    </div>
                  )}
                </li>
              ))}
            </ul>
          </section>

          <section className="sec-h">
            <h2 className="label">02 — Steps</h2>
            <ol className="steps">
              {r.steps.map((s) => (
                <li key={s.n} className={active === 's' + s.n ? 'hl' : ''}>
                  <button className="seek stepbtn" onClick={() => seek(s.tStart, 's' + s.n)} aria-label={`Step ${s.n}, jump to ${mmss(s.tStart)} in the video`}>
                    <span className="num">{String(s.n).padStart(2, '0')}</span>
                    <span className="sbody">
                      <p>{s.text}</p>
                      {s.originalQuote && <q className="cq" lang={l2}>{s.originalQuote}</q>}
                      <span className="meta">{[s.heat && (s.heat === 'off' ? 'Heat off' : `${s.heat} heat`), s.durationMin != null && `${s.durationMin} min`].filter(Boolean).join(' · ')}{(s.heat || s.durationMin != null) ? ' · ' : ''}▶ {mmss(s.tStart)}</span>
                      {s.sensoryCue && <span className="cue" style={{ display: 'block' }}><b>CUE</b>{s.sensoryCue}</span>}
                    </span>
                    {s.frameUrl && <img className="sthumb" src={s.frameUrl} alt="" loading="lazy" onError={hide} />}
                  </button>
                </li>
              ))}
            </ol>
          </section>

          {r.tips.length > 0 && <section className="sec-h"><h2 className="label">Tips from {r.cook.name}</h2><ul className="tips">{r.tips.map((t) => <li key={t}>{t}</li>)}</ul></section>}

          <details className="transcript no-print sec-h" open={typeof window !== 'undefined' && window.innerWidth >= 900}>
            <summary className="label">03 — Transcript ({r.transcript.length} lines)</summary>
            {r.transcript.map((l, i) => <button key={i} className={'seek line' + (i === now ? ' now' : '')} onClick={() => seek(l.t, 't' + i)}><span className="ts">{mmss(l.t)}</span> <span lang={l2}>{l.text}</span></button>)}
          </details>
          {events.length > 1 && <div className="no-print"><Timings events={events} /></div>}
        </div>
      </div>

      {cal && <Calibrate ing={cal} cookId={r.cook.cookId} cookName={r.cook.name} lang={r.language}
        onClose={() => setCal(null)}
        onDone={(text) => {
          const k = cal.ingredientKey
          setWas(qtyText(cal.quantity, factor)); setCal(null); reload(); setFlash(k)
          setToast(`${r.cook.name}'s “${cal.vaguePhrase}” = ${text} · updated in all their recipes`)
          setTimeout(() => setFlash(''), 4000)
        }} />}
      {toast && <div className="toast" role="status">{toast}</div>}
    </article>
  )
}
