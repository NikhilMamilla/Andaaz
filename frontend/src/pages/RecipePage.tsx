import { useRef, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { api } from '../api'
import { isVague, mmss, qtyText, useAsync } from '../lib'
import { ErrorBox, Spinner } from '../components/Bits'
import Calibrate from '../components/Calibrate'
import type { Ingredient } from '../types'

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

  if (error) return <ErrorBox msg={error} retry={reload} />
  if (!r) return <Spinner />
  const factor = (servings ?? r.servings) / r.servings
  const seek = (t: number, key: string) => {
    setActive(key)
    if (vid.current) { vid.current.currentTime = t; vid.current.play().catch(() => {}) }
  }
  const calibrated = r.ingredients.filter((i) => i.quantity.source === 'calibrated').length

  return (
    <article className={'recipe' + (kitchen ? ' kitchen' : '')}>
      <div className="no-print"><Link to="/" className="link">← Family book</Link></div>
      <header className="rhead">
        <div>
          <h1>{r.title}{r.titleLocal && <span className="local" lang={r.language.slice(0, 2)}> {r.titleLocal}</span>}</h1>
          <p className="muted">Cooked by <Link to={`/cooks/${r.cook.cookId}`}>{r.cook.name}</Link>{r.totalTimeMin ? ` · about ${r.totalTimeMin} min` : ''}</p>
          <div className="row wrap">{r.season && <span className="pill">{r.season}</span>}{calibrated > 0 && <span className="pill good">✓ {calibrated} calibrated for {r.cook.name}</span>}</div>
        </div>
        <div className="tools no-print">
          <label className="inline">Serves
            <span className="stepper"><button aria-label="Fewer servings" onClick={() => setServings(Math.max(1, (servings ?? r.servings) - 1))}>−</button><b>{servings ?? r.servings}</b><button aria-label="More servings" onClick={() => setServings((servings ?? r.servings) + 1)}>+</button></span>
          </label>
          <button className={'btn ghost' + (kitchen ? ' on' : '')} aria-pressed={kitchen} onClick={() => setKitchen(!kitchen)}>🍳 Kitchen mode</button>
          <button className="btn ghost" onClick={() => window.print()}>🖨 Print card</button>
        </div>
      </header>

      <div className="layout">
        <aside className="player no-print">
          <video ref={vid} src={r.video.url ?? undefined} controls playsInline preload="metadata" />
          <p className="muted small">Tap any ingredient or step to jump to that moment.</p>
        </aside>

        <div>
          <section>
            <h2>Ingredients</h2>
            <ul className="ings">
              {r.ingredients.map((i) => (
                <li key={i.ingredientKey} className={(active === 'i' + i.ingredientKey ? 'hl ' : '') + (flash === i.ingredientKey ? 'pop' : '')}>
                  <button className="seek" onClick={() => seek(i.evidence.t, 'i' + i.ingredientKey)} aria-label={`${i.name}, jump to ${mmss(i.evidence.t)} in the video`}>
                    <span className={'dot ' + i.confidence} title={`${i.confidence} confidence`} />
                    <span className="iname">{i.name}{i.localName && <small lang={r.language.slice(0, 2)}> {i.localName}</small>}</span>
                    <span className={'qty ' + i.quantity.source}>{flash === i.ingredientKey && <s className="was">{was}</s>}{qtyText(i.quantity, factor)}</span>
                    <span className="ts">▶ {mmss(i.evidence.t)}</span>
                  </button>
                  {i.originalQuote && <q className="iq" lang={r.language.slice(0, 2)}>{i.originalQuote}</q>}
                  {active === 'i' + i.ingredientKey && i.evidence.frameUrl && <img className="evf" src={i.evidence.frameUrl} alt={`Video frame at ${mmss(i.evidence.t)}`} />}
                  {isVague(i) && (
                    <div className="vague">
                      <span className="chip andaaz" lang={r.language.slice(0, 2)}>Andaaz: “{i.vaguePhrase}”</span>
                      <button className="btn small no-print" onClick={() => setCal(i)}>Measure it</button>
                    </div>
                  )}
                  {i.quantity.source === 'calibrated' && <span className="pill good small">calibrated for {r.cook.name}</span>}
                </li>
              ))}
            </ul>
          </section>

          <section>
            <h2>Steps</h2>
            <ol className="steps">
              {r.steps.map((s) => (
                <li key={s.n} className={active === 's' + s.n ? 'hl' : ''}>
                  <button className="seek stepbtn" onClick={() => seek(s.tStart, 's' + s.n)} aria-label={`Step ${s.n}, jump to ${mmss(s.tStart)} in the video`}>
                    {s.frameUrl && <img src={s.frameUrl} alt="" loading="lazy" />}
                    <div>
                      <span className="n">{s.n}</span>
                      <p>{s.text}</p>
                      {s.originalQuote && <q lang={r.language.slice(0, 2)}>{s.originalQuote}</q>}
                      <div className="row wrap">
                        {s.sensoryCue && <span className="pill cue">👀 {s.sensoryCue}</span>}
                        {s.heat && <span className="pill">🔥 {s.heat} heat</span>}
                        {s.durationMin != null && <span className="pill">⏱ {s.durationMin} min</span>}
                        <span className="pill ts">▶ {mmss(s.tStart)}</span>
                      </div>
                    </div>
                  </button>
                </li>
              ))}
            </ol>
          </section>

          {r.tips.length > 0 && <section><h2>Tips from {r.cook.name}</h2><ul className="tips">{r.tips.map((t) => <li key={t}>{t}</li>)}</ul></section>}

          <details className="transcript no-print">
            <summary>Transcript ({r.transcript.length} lines)</summary>
            {r.transcript.map((l, i) => <button key={i} className="seek line" onClick={() => seek(l.t, 't' + i)}><span className="ts">{mmss(l.t)}</span> <span lang={r.language.slice(0, 2)}>{l.text}</span></button>)}
          </details>
        </div>
      </div>

      {cal && <Calibrate ing={cal} cookId={r.cook.cookId} cookName={r.cook.name}
        onClose={() => setCal(null)}
        onDone={() => { const k = cal.ingredientKey; setWas(qtyText(cal.quantity, factor)); setCal(null); reload(); setFlash(k); setTimeout(() => setFlash(''), 2500) }} />}
    </article>
  )
}
