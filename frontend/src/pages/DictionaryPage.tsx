import { Link, useParams } from 'react-router-dom'
import { api } from '../api'
import { useAsync } from '../lib'
import { Empty, ErrorBox, Spinner } from '../components/Bits'

export default function DictionaryPage() {
  const { id = '' } = useParams()
  const { data, error, reload } = useAsync(() => api.getCalibrations(id), [id])
  if (error) return <ErrorBox msg={error} retry={reload} />
  if (!data) return <Spinner />
  const name = data.cook.name
  return (
    <div className="narrow">
      <Link to="/" className="link">← Family book</Link>
      <p className="eyebrow">Andaaz Dictionary</p>
      <h1>{name}'s measuring words</h1>
      <p className="lead">Measured once, used in every recipe {name} makes.</p>
      {data.calibrations.length === 0 ? (
        <Empty><h3>Nothing calibrated yet</h3><p>Open a recipe and tap “Measure it” next to a vague amount like “thoda sa”.</p></Empty>
      ) : (
        <ul className="dict">
          {data.calibrations.map((c) => (
            <li key={c.phrase + c.ingredientKey} className="card">
              <span className="chip andaaz">“{c.phrase}”</span> of <strong>{c.ingredientKey.replace(/_/g, ' ')}</strong> = <b className="big-num">{c.measured.value} {c.measured.unit}</b>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
