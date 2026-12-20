import { useEffect } from 'react'
import { Link, Route, Routes, useLocation } from 'react-router-dom'
import Home from './pages/Home'
import NewRecipe from './pages/NewRecipe'
import JobPage from './pages/JobPage'
import RecipePage from './pages/RecipePage'
import DictionaryPage from './pages/DictionaryPage'
import { USE_MOCK } from './api'
import { getFamily } from './lib'

export default function App() {
  const fam = getFamily()
  const { pathname } = useLocation()
  useEffect(() => { window.scrollTo(0, 0) }, [pathname])
  return (
    <>
      <a className="skip" href="#main">Skip to content</a>
      <header className="top no-print">
        <Link to="/" className="brand">Andaaz<i>.</i></Link>
        <span className="mono">{USE_MOCK ? 'Demo data' : fam ? `Family · ${fam.replace(/-family$/, '')}` : 'Family recipes'}</span>
      </header>
      <main id="main">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/new" element={<NewRecipe />} />
          <Route path="/jobs/:id" element={<JobPage />} />
          <Route path="/recipes/:id" element={<RecipePage />} />
          <Route path="/cooks/:id" element={<DictionaryPage />} />
          <Route path="*" element={<div className="page narrow"><div className="empty"><h3>Page not found</h3><Link className="btn" to="/">Go home</Link></div></div>} />
        </Routes>
      </main>
      <footer className="foot no-print">
        <span><span className="mono">Built on AWS</span> &nbsp; S3 · API Gateway · Lambda · Step Functions · Transcribe · Bedrock · DynamoDB · CloudFront</span>
        <span>Made for AWS x WeMakeDevs Winter Hacks, December 2026</span>
      </footer>
    </>
  )
}
