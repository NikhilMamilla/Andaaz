import { Link, useParams } from 'react-router-dom'
import { api } from '../api'
import { fracText, useAsync } from '../lib'
import { Empty, ErrorBox, Spinner } from '../components/Bits'

export default function DictionaryPage() {
  const { id = '' } = useParams()
  const { data, error, reload } = useAsync(() => api.getCalibrations(id), [id])
  if (error) return <ErrorBox msg={error} retry={reload} />
  if (!data) return <Spinner />
  const name = data.cook.name
  return (
    <div className="page narrow">
      <Link to="/" className="link">← Family book</Link>
      <p className="eyebrow" style={{ marginTop: 16 }}>Andaaz Dictionary</p>
      <h1 style={{ fontSize: 'clamp(2rem,5vw,3.2rem)' }}>{name}'s measuring words</h1>
      <p className="lead">Measured once, used in every recipe {name} makes.</p>
      {data.calibrations.length === 0 ? (
        <Empty><h3>Nothing calibrated yet</h3><p>Open a recipe and tap “Measure it” next to a vague amount like “thoda sa”.</p></Empty>
      ) : (
        <ul className="dict">
          {data.calibrations.map((c) => (
            <li key={c.phrase + c.ingredientKey} className="d">
              <span className="tag vague">{c.phrase}</span> of <strong>{c.ingredientKey.replace(/_/g, ' ')}</strong> = <b className="big-num">{fracText(c.measured.value)} {c.measured.unit}</b>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
