import { useState } from 'react'

/**
 * Report Actions — Copy, download, and new scan buttons.
 */
export default function ReportActions({ report, onNewScan }) {
  const [copied, setCopied] = useState(false)
  const [showReport, setShowReport] = useState(false)

  const handleCopy = async () => {
    if (!report?.summary_text) return
    try {
      await navigator.clipboard.writeText(report.summary_text)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (e) {
      // Fallback
      const textarea = document.createElement('textarea')
      textarea.value = report.summary_text
      document.body.appendChild(textarea)
      textarea.select()
      document.execCommand('copy')
      document.body.removeChild(textarea)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    }
  }

  const handleDownload = () => {
    if (!report?.summary_text) return
    const blob = new Blob([report.summary_text], { type: 'text/plain' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `CropGuard_Report_${report.scan_id?.slice(0, 8) || 'scan'}.txt`
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <>
      {/* Toggle Report */}
      {showReport && report?.summary_text && (
        <div className="card" style={{ marginBottom: 'var(--space-lg)' }}>
          <div className="card-title">
            <span className="icon">📄</span>
            Field Health Report
          </div>
          <div className="report-text">{report.summary_text}</div>
        </div>
      )}

      {/* Action Buttons */}
      <div className="report-actions">
        <button className="btn btn-secondary" onClick={() => setShowReport(!showReport)}>
          📄 {showReport ? 'Hide' : 'View'} Report
        </button>
        <button className="btn btn-secondary" onClick={handleCopy}>
          {copied ? '✅ Copied!' : '📋 Copy Report'}
        </button>
        <button className="btn btn-secondary" onClick={handleDownload}>
          💾 Download Report
        </button>
        <button className="btn btn-primary" onClick={onNewScan}>
          🔄 New Scan
        </button>
      </div>

      {/* Toast notification */}
      {copied && (
        <div className="toast toast-success">
          ✅ Report copied to clipboard!
        </div>
      )}
    </>
  )
}
