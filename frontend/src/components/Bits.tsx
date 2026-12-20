import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
export const Spinner = ({ label = 'Loading' }: { label?: string }) => <div className="spinner" role="status" aria-label={label} />
export const ErrorBox = ({ msg, retry, home }: { msg: string; retry?: () => void; home?: boolean }) => (
  <div className="page narrow"><div className="empty err" role="alert"><h3>Something went wrong</h3><p>{msg}</p>
    {home ? <Link className="btn" to="/">Back to family book</Link> : retry && <button className="btn" onClick={retry}>Try again</button>}</div></div>
)
export const Empty = ({ children }: { children: ReactNode }) => <div className="empty">{children}</div>
