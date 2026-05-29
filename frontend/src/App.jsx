import { useState } from 'react'
import UploadScreen from './components/UploadScreen.jsx'
import Dashboard from './components/Dashboard.jsx'
import HistoryPanel from './components/HistoryPanel.jsx'

/**
 * CropGuard AI — Root Application Component
 * Manages view state between Upload, Loading, Dashboard, and History screens.
 */
export default function App() {
  const [view, setView] = useState('upload') // 'upload' | 'loading' | 'dashboard' | 'history'
  const [analysisResult, setAnalysisResult] = useState(null)
  const [error, setError] = useState(null)

  const handleAnalysisComplete = (result) => {
    setAnalysisResult(result)
    setView('dashboard')
    setError(null)
  }

  const handleError = (err) => {
    setError(err.message || 'An error occurred during analysis.')
    setView('upload')
  }

  const handleNewScan = () => {
    setView('upload')
    setAnalysisResult(null)
    setError(null)
  }

  const handleLoading = () => {
    setView('loading')
  }

  const handleShowHistory = () => {
    setView('history')
  }

  const handleLoadScan = (scanData) => {
    setAnalysisResult(scanData)
    setView('dashboard')
    setError(null)
  }

  return (
    <div className="app">
      {/* Navbar */}
      <nav className="navbar">
        <a href="/" className="navbar-brand" onClick={(e) => { e.preventDefault(); handleNewScan(); }}>
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ color: '#5CC092' }}>
            <path d="M12 2a10 10 0 0 1 0 20"/>
            <path d="M12 2C6.5 2 2 6.5 2 12c0 2.8 1.1 5.3 3 7.1"/>
            <path d="M12 8v8"/>
            <path d="M8 12h8"/>
          </svg>
          <span>CropGuard AI</span>
        </a>
        <div className="navbar-actions">
          <button
            className={`btn btn-ghost btn-sm ${view === 'history' ? 'nav-active' : ''}`}
            onClick={handleShowHistory}
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M7 7h10"/><path d="M7 12h10"/><path d="M7 17h6"/></svg>
            History
          </button>
          {view === 'dashboard' && (
            <button className="btn btn-ghost btn-sm" onClick={handleNewScan}>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/></svg>
              New Scan
            </button>
          )}
        </div>
      </nav>

      {/* Main Content */}
      {view === 'upload' && (
        <UploadScreen
          onAnalysisComplete={handleAnalysisComplete}
          onError={handleError}
          onLoading={handleLoading}
          error={error}
        />
      )}

      {view === 'loading' && (
        <div className="loading-overlay">
          <div className="loading-card">
            <div className="spinner" style={{ width: 48, height: 48, borderWidth: 4 }}></div>
            <div className="loading-text">Analyzing Crop Health</div>
            <div className="loading-sub">AI Detection · Weather Data · Risk Calculation</div>
            <div className="loading-progress">
              <div className="loading-progress-bar"></div>
            </div>
          </div>
        </div>
      )}

      {view === 'dashboard' && analysisResult && (
        <Dashboard data={analysisResult} onNewScan={handleNewScan} />
      )}

      {view === 'history' && (
        <HistoryPanel onLoadScan={handleLoadScan} onNewScan={handleNewScan} />
      )}

      {/* Footer */}
      <footer className="footer">
        <span className="footer-brand">CropGuard AI</span> · v1.0.0 · AI-Powered Crop Disease Detection & Forecasting
      </footer>
    </div>
  )
}
