import { Link, Route, Routes } from 'react-router-dom'
import Home from './pages/Home'
import NewRecipe from './pages/NewRecipe'
import JobPage from './pages/JobPage'
import RecipePage from './pages/RecipePage'
import DictionaryPage from './pages/DictionaryPage'
import { USE_MOCK } from './api'

export default function App() {
  return (
    <>
      <a className="skip" href="#main">Skip to content</a>
      <header className="top no-print">
        <Link to="/" className="brand">Andaaz<span lang="hi"> अंदाज़</span></Link>
        {USE_MOCK && <span className="pill demo-pill" title="No backend connected: showing sample data">demo data</span>}
      </header>
      <main id="main">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/new" element={<NewRecipe />} />
          <Route path="/jobs/:id" element={<JobPage />} />
          <Route path="/recipes/:id" element={<RecipePage />} />
          <Route path="/cooks/:id" element={<DictionaryPage />} />
          <Route path="*" element={<div className="empty"><h2>Page not found</h2><Link className="btn" to="/">Go home</Link></div>} />
        </Routes>
      </main>
      <footer className="foot no-print">
        <strong>Built on AWS:</strong> S3 · API Gateway · Lambda · Step Functions · Transcribe · Bedrock · DynamoDB · CloudFront
      </footer>
    </>
  )
}
