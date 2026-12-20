import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { getFamily, setFamily, useAsync } from '../lib'
import { Empty, ErrorBox, Spinner } from '../components/Bits'

const HOW = [
  ['S3', 'Video + frames', 'Uploaded straight from your phone'],
  ['API Gateway + Lambda', 'Front door', 'Creates the job'],
  ['Step Functions', 'Orchestrator', 'Runs the pipeline'],
  ['Amazon Transcribe', 'Listens', 'Telugu, Hindi, Tamil speech to text'],
  ['Amazon Bedrock', 'Understands', 'Turns "thoda sa" into a recipe'],
  ['DynamoDB', 'Remembers', 'Recipes + the Andaaz Dictionary'],
]

export default function Home() {
  const [family, setFam] = useState(getFamily())
  const [draft, setDraft] = useState('')
  const { data, error, reload } = useAsync(() => (family ? api.listRecipes(family) : Promise.resolve(null)), [family])

  return (
    <>
      <section className="hero">
        <p className="eyebrow">Winter festival recipes, saved before they are lost</p>
        <h1>Every family has a recipe nobody wrote down.</h1>
        <p className="lead">Film an elder cooking. Andaaz listens, writes the recipe, and ties every step to the exact moment in the video. Their <em>"thoda sa"</em> becomes a real measurement, once, for every recipe they make.</p>
        <Link to="/new" className="btn big">＋ Add a recipe from video</Link>
      </section>

      <section className="section">
        {!family ? (
          <form className="card family-form" onSubmit={(e) => { e.preventDefault(); if (draft.trim()) { setFamily(draft); setFam(getFamily()) } }}>
            <h2>Open your family book</h2>
            <p className="muted">Pick a family code, like <code>reddy-family</code>. Anyone with the same code sees the same book. No login.</p>
            <label>Family code<input value={draft} onChange={(e) => setDraft(e.target.value)} placeholder="reddy-family" autoComplete="off" required /></label>
            <button className="btn">Open book</button>
            <p className="or-line muted">or <button type="button" className="link" onClick={() => { setFamily('reddy-family'); setFam(getFamily()) }}>Open the Reddy family book</button>, with Ammamma's ariselu already in it.</p>
          </form>
        ) : (
          <>
            <div className="row between">
              <h2>The {family} recipe book</h2>
              <button className="link" onClick={() => { localStorage.removeItem('andaaz.family'); setFam('') }}>Change family</button>
            </div>
            {error ? <ErrorBox msg={error} retry={reload} /> : !data ? <Spinner /> : data.recipes.length === 0 ? (
              <Empty><h3>No recipes yet</h3><p>Film Ammamma or Dadi making a festive dish and add it here.</p><Link to="/new" className="btn">Add the first recipe</Link></Empty>
            ) : (
              <ul className="grid">
                {data.recipes.map((r) => (
                  <li key={r.recipeId}>
                    <Link to={`/recipes/${r.recipeId}`} className="rcard">
                      <div className={'thumb' + (r.thumbnailUrl ? '' : ' nothumb')} style={r.thumbnailUrl ? { backgroundImage: `url(${r.thumbnailUrl})` } : undefined}>{!r.thumbnailUrl && <span className="mono" aria-hidden>{r.title.slice(0, 1)}</span>}{r.season && <span className="pill">{r.season}</span>}</div>
                      <div className="rbody"><h3>{r.title}{r.titleLocal && <span className="local"> {r.titleLocal}</span>}</h3><p className="muted">by {r.cookName}</p></div>
                    </Link>
                  </li>
                ))}
              </ul>
            )}
          </>
        )}
      </section>

      <section className="section how">
        <h2>How it works</h2>
        <ol className="flow">
          {HOW.map(([svc, role, desc], i) => (
            <li key={svc}><span className="num">{i + 1}</span><strong>{svc}</strong><em>{role}</em><span className="muted">{desc}</span></li>
          ))}
        </ol>
      </section>
    </>
  )
}
