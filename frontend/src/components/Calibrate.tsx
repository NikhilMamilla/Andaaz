import { useState } from 'react'
import { api } from '../api'
import type { Ingredient, Unit } from '../types'

const PRESETS: [string, number, Unit][] = [
  ['⅛ tsp', 0.125, 'tsp'], ['¼ tsp', 0.25, 'tsp'], ['½ tsp', 0.5, 'tsp'], ['1 tsp', 1, 'tsp'],
  ['1 tbsp', 1, 'tbsp'], ['¼ cup', 0.25, 'cup'], ['½ cup', 0.5, 'cup'], ['1 cup', 1, 'cup'],
]
const UNITS: Unit[] = ['g', 'ml', 'tsp', 'tbsp', 'cup', 'pinch', 'piece']

export default function Calibrate({ ing, cookId, cookName, onDone, onClose }: { ing: Ingredient; cookId: string; cookName: string; onDone: () => void; onClose: () => void }) {
  const [sel, setSel] = useState<number | null>(1)
  const [custom, setCustom] = useState('')
  const [unit, setUnit] = useState<Unit>('g')
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState('')
  const value = custom ? { value: parseFloat(custom), unit } : sel !== null ? { value: PRESETS[sel][1], unit: PRESETS[sel][2] } : null

  async function save() {
    if (!value || !(value.value > 0)) return setErr('Pick an amount or type a number above zero.')
    setBusy(true); setErr('')
    try {
      await api.putCalibration(cookId, { phrase: ing.vaguePhrase!, ingredientKey: ing.ingredientKey, measured: value })
      onDone()
    } catch (e) { setErr((e as Error).message); setBusy(false) }
  }

  return (
    <div className="scrim" onClick={onClose}>
      <div className="sheet" role="dialog" aria-modal="true" aria-labelledby="cal-h" onClick={(e) => e.stopPropagation()}>
        <h2 id="cal-h">Measure {cookName}'s "{ing.vaguePhrase}"</h2>
        <p className="quote" lang="te">“{ing.originalQuote ?? ing.vaguePhrase}”</p>
        <p>Pour {cookName}'s <strong>{ing.vaguePhrase}</strong> of <strong>{ing.name.toLowerCase()}</strong> into a measuring spoon or cup. Then pick the amount you see.</p>
        <div className="chips" role="radiogroup" aria-label="Measured amount">
          {PRESETS.map(([l], i) => <button type="button" key={l} role="radio" aria-checked={sel === i && !custom} className={'chip' + (sel === i && !custom ? ' on' : '')} onClick={() => { setSel(i); setCustom('') }}>{l}</button>)}
        </div>
        <div className="row"><label className="grow">Or type an amount<input inputMode="decimal" value={custom} onChange={(e) => setCustom(e.target.value)} placeholder="e.g. 30" /></label>
          <label>Unit<select value={unit} onChange={(e) => setUnit(e.target.value as Unit)}>{UNITS.map((u) => <option key={u}>{u}</option>)}</select></label></div>
        <p className="muted small">Saved in {cookName}'s Andaaz Dictionary. Every recipe by {cookName} that uses "{ing.vaguePhrase}" for {ing.name.split(',')[0].toLowerCase()} updates automatically.</p>
        {err && <p className="errtxt" role="alert">{err}</p>}
        <div className="row"><button className="btn" onClick={save} disabled={busy}>{busy ? 'Saving…' : `Save to ${cookName}'s dictionary`}</button><button className="btn ghost" onClick={onClose}>Cancel</button></div>
      </div>
    </div>
  )
}
