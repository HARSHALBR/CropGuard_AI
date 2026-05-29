import { useState, useEffect } from 'react'

/**
 * HistoryPanel — Paginated scan history with search + reload + delete.
 */
export default function HistoryPanel({ onLoadScan, onNewScan }) {
  const [scans, setScans] = useState([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [pages, setPages] = useState(1)
  const [search, setSearch] = useState('')
  const [loading, setLoading] = useState(true)
  const [deleting, setDeleting] = useState(null)

  const limit = 8

  const fetchHistory = async (p = page, q = search) => {
    setLoading(true)
    try {
      const params = new URLSearchParams({ page: p, limit, search: q })
      const resp = await fetch(`/api/history?${params}`)
      if (!resp.ok) throw new Error('Failed to fetch history')
      const data = await resp.json()
      setScans(data.items || [])
      setTotal(data.total || 0)
      setPages(data.pages || 1)
      setPage(data.page || 1)
    } catch (e) {
      console.error('History fetch error:', e)
      setScans([])
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchHistory(1, '')
  }, [])

  const handleSearch = (e) => {
    e.preventDefault()
    fetchHistory(1, search)
  }

  const handlePageChange = (newPage) => {
    if (newPage >= 1 && newPage <= pages) {
      fetchHistory(newPage, search)
    }
  }

  const handleDelete = async (scanId) => {
    if (!confirm('Delete this scan? This cannot be undone.')) return
    setDeleting(scanId)
    try {
      const resp = await fetch(`/api/history/${scanId}`, { method: 'DELETE' })
      if (resp.ok) {
        fetchHistory(page, search)
      }
    } catch (e) {
      console.error('Delete error:', e)
    } finally {
      setDeleting(null)
    }
  }

  const handleLoadScan = async (scanId) => {
    try {
      const resp = await fetch(`/api/history/${scanId}`)
      if (!resp.ok) throw new Error('Failed to load scan')
      const data = await resp.json()
      onLoadScan(data)
    } catch (e) {
      console.error('Load scan error:', e)
      alert('Failed to load scan details.')
    }
  }

  const severityBadge = (severity) => {
    const cls = {
      Healthy: 'badge-healthy',
      Low: 'badge-low',
      Medium: 'badge-medium',
      High: 'badge-high',
    }
    return cls[severity] || 'badge-low'
  }

  const formatDate = (iso) => {
    if (!iso) return '—'
    const d = new Date(iso)
    return d.toLocaleDateString('en-IN', {
      day: 'numeric', month: 'short', year: 'numeric',
      hour: '2-digit', minute: '2-digit',
    })
  }

  return (
    <div className="history-panel">
      <div className="container">
        {/* Header */}
        <div className="history-header">
          <h2>📋 Scan History</h2>
          <div style={{ display: 'flex', gap: 'var(--space-sm)', alignItems: 'center' }}>
            <span className="history-count">{total} scan{total !== 1 ? 's' : ''}</span>
            <button className="btn btn-primary btn-sm" onClick={onNewScan}>
              ➕ New Scan
            </button>
          </div>
        </div>

        {/* Search */}
        <form className="history-search" onSubmit={handleSearch}>
          <input
            type="text"
            className="input"
            placeholder="Search by location, disease..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <button type="submit" className="btn btn-secondary btn-sm">
            🔍 Search
          </button>
          {search && (
            <button
              type="button"
              className="btn btn-ghost btn-sm"
              onClick={() => { setSearch(''); fetchHistory(1, ''); }}
            >
              Clear
            </button>
          )}
        </form>

        {/* Scan List */}
        {loading ? (
          <div className="history-loading">
            <div className="spinner" style={{ width: 40, height: 40 }}></div>
            <p>Loading scan history...</p>
          </div>
        ) : scans.length === 0 ? (
          <div className="history-empty">
            <div className="empty-icon">📭</div>
            <h3>No scans yet</h3>
            <p>Upload an image to start analyzing crop health.</p>
            <button className="btn btn-primary" onClick={onNewScan}>
              🌾 Start First Scan
            </button>
          </div>
        ) : (
          <>
            <div className="history-list">
              {scans.map((scan) => (
                <div key={scan.scan_id} className="history-item">
                  <div className="history-item-main" onClick={() => handleLoadScan(scan.scan_id)}>
                    <div className="history-item-top">
                      <span className={`badge ${severityBadge(scan.worst_severity)}`}>
                        {scan.worst_severity}
                      </span>
                      <span className="history-label">
                        {scan.worst_label}
                        {scan.worst_disease_type && ` — ${scan.worst_disease_type}`}
                      </span>
                      <span className="history-confidence">
                        {(scan.worst_confidence * 100).toFixed(1)}%
                      </span>
                    </div>
                    <div className="history-item-bottom">
                      <span className="history-location">📍 {scan.location}</span>
                      <span className="history-date">{formatDate(scan.created_at)}</span>
                      <span className="history-time">{scan.processing_time_ms}ms</span>
                    </div>
                  </div>
                  <button
                    className="btn btn-ghost btn-sm history-delete"
                    onClick={(e) => { e.stopPropagation(); handleDelete(scan.scan_id); }}
                    disabled={deleting === scan.scan_id}
                    title="Delete scan"
                  >
                    {deleting === scan.scan_id ? '...' : '🗑️'}
                  </button>
                </div>
              ))}
            </div>

            {/* Pagination */}
            {pages > 1 && (
              <div className="history-pagination">
                <button
                  className="btn btn-ghost btn-sm"
                  disabled={page <= 1}
                  onClick={() => handlePageChange(page - 1)}
                >
                  ← Prev
                </button>
                <span className="pagination-info">
                  Page {page} of {pages}
                </span>
                <button
                  className="btn btn-ghost btn-sm"
                  disabled={page >= pages}
                  onClick={() => handlePageChange(page + 1)}
                >
                  Next →
                </button>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
