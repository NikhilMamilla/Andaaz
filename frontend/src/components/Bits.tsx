import type { ReactNode } from 'react'
export const Spinner = ({ label = 'Loading' }: { label?: string }) => <div className="spinner" role="status" aria-label={label} />
export const ErrorBox = ({ msg, retry }: { msg: string; retry?: () => void }) => (
  <div className="empty err" role="alert"><p>{msg}</p>{retry && <button className="btn ghost" onClick={retry}>Try again</button>}</div>
)
export const Empty = ({ children }: { children: ReactNode }) => <div className="empty">{children}</div>
