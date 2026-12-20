import { useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api'
import { fracText, getFamily, setFamily, useAsync } from '../lib'
import { Empty, ErrorBox, Spinner } from '../components/Bits'

const ARCH: [string, string, string, string?][] = [
  ['Client', 'React app', 'Amazon S3 + CloudFront. Frames are extracted in the browser.'],
  ['Ingest', 'Amazon S3 · API Gateway · Lambda', 'Presigned upload straight from the phone.'],
  ['Orchestrate', 'AWS Step Functions', 'Runs the pipeline, with a Transcribe wait and poll loop.', 'sf'],
  ['Understand', 'Amazon Transcribe + Amazon Bedrock', 'te-IN, hi-IN, ta-IN, en-IN with word timestamps; Amazon Nova 2 Lite via the Converse API with forced tool use.', 'key'],
  ['Store', 'Amazon DynamoDB', 'Jobs, recipes, family books and the Andaaz Dictionary. Calibrations are applied at read time.'],
]

export default function Home() {
  const [family, setFam] = useState(getFamily())
  const [draft, setDraft] = useState('')
  const [pick, setPick] = useState(0.25)
  const { data, error, reload } = useAsync(() => (family ? api.listRecipes(family) : Promise.resolve(null)), [family])
  const openReddy = () => { setFamily('reddy-family'); setFam(getFamily()); setTimeout(() => document.getElementById('try')?.scrollIntoView({ behavior: 'smooth' }), 50) }

  return (
    <>
      <section className="sec dark hero" aria-labelledby="hero-h">
        <div className="inner">
          <div className="hero-grid">
            <div>
              <h1 className="wordmark">Andaaz<i>.</i></h1>
              <div className="entry"><p className="mono">an · daaz &nbsp;/ən'daːz/&nbsp; noun</p><p>the measure of a cook's hand; an estimate made by feel.</p></div>
            </div>
            <div>
              <h2 id="hero-h">Every family has a recipe nobody wrote down.</h2>
              <p className="body">Film an elder cooking. Andaaz writes the recipe, ties every step to the moment in the video, and turns her "thoda sa" into a real measurement, once, for every recipe she makes.</p>
              <div className="btns">
                <button className="btn accent" onClick={openReddy}>See a real family's recipe book</button>
                <Link className="btn ghost" to="/new">Add a recipe from video</Link>
              </div>
            </div>
          </div>
          <div className="stats mono"><span>4 languages</span><span>Every step timestamped</span><span>1 calibration per word</span><span>9 AWS services</span></div>
        </div>
      </section>

      <section className="sec"><div className="inner">
        <h2 className="label">01 — Problem</h2>
        <div className="quotes">
          <div>
            <div className="q"><span className="mono muted">Telugu</span><p className="big" lang="te">ఒక గిన్నె బెల్లం</p><span className="muted">"one bowl of jaggery"</span></div>
            <div className="q"><span className="mono muted">Hindi</span><p className="big" lang="hi">थोड़ा सा नमक</p><span className="muted">"a little salt"</span></div>
            <div className="q"><span className="mono muted">Tamil</span><p className="big" lang="ta">கொஞ்சம் தண்ணீர்</p><span className="muted">"a little water"</span></div>
          </div>
          <div className="dark zero"><b><i>0</i> g</b><p className="muted" style={{ color: 'var(--on-dark)' }}>grams written down in Ammamma's recipe. Which bowl? How little? She never measured, and the dish was right every time.</p></div>
        </div>
        <p className="muted" style={{ marginTop: 24 }}>Winter is when families gather and festival dishes get made, so it is the one time of year you can watch these recipes happen.</p>
      </div></section>

      <section className="sec" style={{ paddingTop: 0 }}><div className="inner">
        <h2 className="label">02 — How it works</h2>
        <ol className="cols3">
          <li><span className="num">1</span><h3>Film</h3><p className="muted">Record 2 to 3 minutes of her cooking and talking, in Telugu, Hindi, Tamil or English. Upload from your phone.</p></li>
          <li><span className="num">2</span><h3>Read</h3><p className="muted">Andaaz listens, looks at the frames, and writes the recipe. Every ingredient and step links to the second it happened.</p></li>
          <li><span className="num">3</span><h3>Measure once</h3><p className="muted">Pour her "thoda sa" into a spoon and enter what it measured. Every recipe she has recorded updates to her real amount.</p></li>
        </ol>
        <div className="fig">
          <div className="seek" style={{ cursor: 'default', padding: 0 }}>
            <span className="sqd medium" /><span className="iname">Jaggery, grated <small lang="te">బెల్లం</small><span className="ts">▶ 0:34</span></span><span className="qty">about 200-250 g</span>
          </div>
          <div className="vague" style={{ paddingLeft: 20 }}><span className="tag vague" lang="te">ఒక గిన్నె</span><span className="accent-btn" aria-hidden>Measure it</span></div>
          <p className="mono cap">Fig. A — one ingredient, grounded to 0:34</p>
        </div>
      </div></section>

      <section className="sec" style={{ paddingTop: 0 }}><div className="inner">
        <h2 className="label">03 — Architecture</h2>
        <div className="arch">
          {ARCH.map(([k, t, d, c]) => <div key={k} className={c}><span className="mono">{k}</span><b>{t}</b><p>{d}</p></div>)}
        </div>
        <table className="enforce"><tbody>
          <tr><td className="mono muted">01</td><td>Every cited time is snapped to a real transcript moment</td></tr>
          <tr><td className="mono muted">02</td><td>Amounts stay ranges unless the cook stated them</td></tr>
          <tr><td className="mono muted">03</td><td>Bad model output gets one corrected retry, or the job fails honestly</td></tr>
        </tbody></table>
        <p className="mono muted">Fig. B — one AWS SAM template, one deploy command</p>
      </div></section>

      <section className="sec" style={{ paddingTop: 0 }}><div className="inner">
        <h2 className="label">04 — Andaaz Dictionary</h2>
        <div className="dict-sec">
          <div><p className="mono muted">thoda sa · <span lang="hi">थोड़ा सा</span> &nbsp;/phrase, Hindi/</p><h2>a little; Dadi's is exactly ¼ tsp of salt.</h2></div>
          <div>
            <div className="ba">
              <div><span className="mono muted">Before</span><p><s>about ⅛ to ½ tsp</s></p></div>
              <div><span className="mono muted">After</span><p className="after">{fracText(pick)} tsp</p><span className="tag solid">Calibrated for Dadi</span></div>
            </div>
            <div className="pick" role="radiogroup" aria-label="Try an amount">
              {[0.125, 0.25, 0.5].map((v) => <button key={v} role="radio" aria-checked={pick === v} className={'chip' + (pick === v ? ' on' : '')} style={{ padding: '0 18px' }} onClick={() => setPick(v)}>{fracText(v)} tsp</button>)}
            </div>
            <p className="muted" style={{ marginTop: 20 }}>Calibrated once, per cook. Every recipe by the same cook that uses the same words updates automatically, because calibrations are applied when a recipe is read.</p>
          </div>
        </div>
      </div></section>

      <section className="sec" id="try" style={{ paddingTop: 0 }}><div className="inner">
        <h2 className="label">05 — Try it</h2>
        {!family ? (
          <div className="choice">
            <div><h3>See a real family's book</h3><p className="muted">Ammamma's ariselu is already in the Reddy family book.</p><button className="btn accent" onClick={openReddy}>Open the Reddy family book</button></div>
            <form onSubmit={(e) => { e.preventDefault(); if (draft.trim()) { setFamily(draft); setFam(getFamily()) } }}>
              <h3>Or start your own</h3>
              <label htmlFor="fc" style={{ marginTop: 0 }}>Family code</label>
              <input id="fc" value={draft} onChange={(e) => setDraft(e.target.value)} placeholder="your-family" autoComplete="off" required />
              <button className="btn">Open book</button>
            </form>
          </div>
        ) : (
          <>
            <div className="row between"><h3>The {family} recipe book</h3><button className="link muted" onClick={() => { localStorage.removeItem('andaaz.family'); setFam('') }}>Change family</button></div>
            {error ? <ErrorBox msg={error} retry={reload} /> : !data ? <Spinner /> : data.recipes.length === 0 ? (
              <Empty><h3>No recipes yet</h3><p>Film Ammamma or Dadi making a festive dish and add it here.</p><Link to="/new" className="btn accent">Add the first recipe</Link></Empty>
            ) : (
              <ul className="grid">
                {data.recipes.map((r) => (
                  <li key={r.recipeId}><Link to={`/recipes/${r.recipeId}`} className="rcard">
                    <div className={'thumb' + (r.thumbnailUrl ? '' : ' nothumb')} style={r.thumbnailUrl ? { backgroundImage: `url(${r.thumbnailUrl})` } : undefined}>
                      {!r.thumbnailUrl && <span className="mono-letter" aria-hidden>{r.title.slice(0, 1)}</span>}{r.season && <span className="tag">{r.season}</span>}</div>
                    <div className="rbody"><h3>{r.title}{r.titleLocal && <span className="local" lang="te"> {r.titleLocal}</span>}</h3><p className="muted">by {r.cookName}</p></div>
                  </Link></li>
                ))}
              </ul>
            )}
            <div className="btns" style={{ marginTop: 28 }}><Link to="/new" className="btn accent">Add a recipe from video</Link></div>
            <p className="muted small">Max 4 minutes, MP4 or WebM. Processing takes 1 to 3 minutes. Every run has a live <b>Behind the scenes</b> screen showing each AWS service working.</p>
          </>
        )}
      </div></section>

      <section className="sec" style={{ paddingTop: 0 }}><div className="inner">
        <h2 className="label">06 — Team</h2>
        <div className="two">
          <div className="team"><b>Nikhil Mamilla</b><span className="muted">contracts, infrastructure, backend</span><br /><span className="mono">@NikhilMamilla</span></div>
          <div className="team"><b>Mukundh Dubasi</b><span className="muted">frontend, design, demo</span><br /><span className="mono">@Mukundh15</span></div>
        </div>
        <p style={{ marginTop: 24 }}><a href="https://github.com/NikhilMamilla/Andaaz">GitHub repository</a></p>
      </div></section>
    </>
  )
}
