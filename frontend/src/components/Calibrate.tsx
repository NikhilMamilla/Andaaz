import { useEffect, useRef, useState } from 'react'
import { api } from '../api'
import { fracText } from '../lib'
import type { Ingredient, Unit } from '../types'

const PRESETS: [number, Unit][] = [[0.125, 'tsp'], [0.25, 'tsp'], [0.5, 'tsp'], [1, 'tsp'], [1, 'tbsp'], [0.25, 'cup'], [0.5, 'cup'], [1, 'cup']]
const UNITS: Unit[] = ['g', 'ml', 'tsp', 'tbsp', 'cup', 'pinch', 'piece']

export default function Calibrate({ ing, cookId, cookName, lang, onDone, onClose }: { ing: Ingredient; cookId: string; cookName: string; lang: string; onDone: (text: string) => void; onClose: () => void }) {
  const [sel, setSel] = useState<number | null>(1)
  const [custom, setCustom] = useState('')
  const [unit, setUnit] = useState<Unit>('g')
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState('')
  const box = useRef<HTMLDivElement>(null)
  const value = custom ? { value: parseFloat(custom), unit } : sel !== null ? { value: PRESETS[sel][0], unit: PRESETS[sel][1] } : null
  const l2 = lang.slice(0, 2)
  const close = useRef(onClose)
  close.current = onClose

  useEffect(() => {
    const prev = document.activeElement as HTMLElement | null
    box.current?.querySelector<HTMLElement>('button')?.focus()
    const key = (e: KeyboardEvent) => {
      if (e.key === 'Escape') close.current()
      if (e.key === 'Tab' && box.current) { // keep focus inside the sheet
        const f = [...box.current.querySelectorAll<HTMLElement>('button,input,select')].filter((x) => !x.hasAttribute('disabled'))
        if (!f.length) return
        const first = f[0], last = f[f.length - 1]
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus() }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus() }
      }
    }
    document.addEventListener('keydown', key)
    return () => { document.removeEventListener('keydown', key); prev?.focus() }
  }, [])

  async function save() {
    if (!value || !(value.value > 0)) return setErr('Pick an amount or type a number above zero.')
    setBusy(true); setErr('')
    try {
      await api.putCalibration(cookId, { phrase: ing.vaguePhrase!, ingredientKey: ing.ingredientKey, measured: value })
      onDone(`${fracText(value.value)} ${value.unit}`)
    } catch (e) { setErr((e as Error).message); setBusy(false) }
  }

  return (
    <div className="scrim" onClick={onClose}>
      <div className="sheet" ref={box} role="dialog" aria-modal="true" aria-labelledby="cal-h" onClick={(e) => e.stopPropagation()}>
        <p className="mono muted" style={{ margin: 0 }}>Andaaz Dictionary</p>
        <h2 id="cal-h">Measure {cookName}'s “<span lang={l2}>{ing.vaguePhrase}</span>”</h2>
        <p className="quote" lang={l2}>{ing.originalQuote ?? ing.vaguePhrase}</p>
        <p>Pour {cookName}'s <strong>{ing.vaguePhrase}</strong> of <strong>{ing.name.split(',')[0].toLowerCase()}</strong> into a measuring spoon or cup, then pick the amount you see.</p>
        <div className="chips" role="radiogroup" aria-label="Measured amount">
          {PRESETS.map(([v, u], i) => <button type="button" key={i} role="radio" aria-checked={sel === i && !custom} className={'chip' + (sel === i && !custom ? ' on' : '')} onClick={() => { setSel(i); setCustom('') }}>{fracText(v)} {u}</button>)}
        </div>
        <div className="row"><label className="grow" style={{ margin: 0 }}>Or type an amount<input inputMode="decimal" value={custom} onChange={(e) => setCustom(e.target.value)} placeholder="e.g. 30" /></label>
          <label style={{ margin: 0 }}>Unit<select value={unit} onChange={(e) => setUnit(e.target.value as Unit)}>{UNITS.map((u) => <option key={u}>{u}</option>)}</select></label></div>
        <p className="muted small">Saved in {cookName}'s dictionary. Every recipe by {cookName} that uses this word for this ingredient updates.</p>
        {err && <p className="errtxt" role="alert">{err}</p>}
        <div className="actions"><button className="btn accent grow" onClick={save} disabled={busy}>{busy ? 'Saving…' : 'Save to dictionary'}</button><button className="btn ghost" onClick={onClose}>Cancel</button></div>
      </div>
    </div>
  )
}
