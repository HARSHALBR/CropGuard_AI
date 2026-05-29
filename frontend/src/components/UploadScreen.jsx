import { useState, useRef, useEffect } from 'react'
import { analyzeImages } from '../utils/api.js'

/**
 * Upload Screen — Landing page with drag-drop upload, location input, and sample images.
 */
export default function UploadScreen({ onAnalysisComplete, onError, onLoading, error }) {
  const [files, setFiles] = useState([])
  const [previews, setPreviews] = useState([])
  const [location, setLocation] = useState('')
  const [geoCoords, setGeoCoords] = useState(null) // { lat, lon } for exact coordinates
  const [geoDisplayName, setGeoDisplayName] = useState('') // friendly name for the dashboard
  const [geoLocating, setGeoLocating] = useState(false)
  const [geoStatus, setGeoStatus] = useState('')  // '', 'detecting', 'done', 'error'
  const [dragOver, setDragOver] = useState(false)
  const fileInputRef = useRef(null)

  // Auto-detect location on first mount
  useEffect(() => {
    detectLocation()
  }, [])

  const detectLocation = () => {
    if (!navigator.geolocation) {
      setLocation('New Delhi')
      setGeoCoords(null)
      setGeoDisplayName('')
      setGeoStatus('error')
      return
    }

    setGeoLocating(true)
    setGeoStatus('detecting')

    navigator.geolocation.getCurrentPosition(
      async (position) => {
        const { latitude, longitude } = position.coords
        // Store exact coordinates for weather API
        setGeoCoords({ lat: latitude, lon: longitude })

        try {
          // Reverse geocode for friendly display name
          const resp = await fetch(
            `https://api.openweathermap.org/geo/1.0/reverse?lat=${latitude}&lon=${longitude}&limit=1&appid=1abedae7a89b48295ae333ad873114d9`
          )
          if (resp.ok) {
            const data = await resp.json()
            if (data.length > 0) {
              const city = data[0].name
              const state = data[0].state || ''
              const country = data[0].country || ''
              const displayName = state ? `${city}, ${state}` : `${city}, ${country}`
              setGeoDisplayName(displayName)
              setLocation(`${displayName} (${latitude.toFixed(4)}°, ${longitude.toFixed(4)}°)`)
              setGeoStatus('done')
            } else {
              setLocation(`${latitude.toFixed(4)}, ${longitude.toFixed(4)}`)
              setGeoStatus('done')
            }
          } else {
            setLocation(`${latitude.toFixed(4)}, ${longitude.toFixed(4)}`)
            setGeoStatus('done')
          }
        } catch {
          setLocation(`${latitude.toFixed(4)}, ${longitude.toFixed(4)}`)
          setGeoStatus('done')
        }
        setGeoLocating(false)
      },
      (err) => {
        console.warn('Geolocation denied:', err.message)
        setLocation('New Delhi')
        setGeoCoords(null)
        setGeoDisplayName('')
        setGeoStatus('error')
        setGeoLocating(false)
      },
      { enableHighAccuracy: true, timeout: 10000, maximumAge: 60000 }
    )
  }

  const MAX_FILES = 5
  const MAX_SIZE = 20 * 1024 * 1024 // 20 MB

  const handleFiles = (newFiles) => {
    const validFiles = []
    const newPreviews = []

    for (const file of newFiles) {
      if (files.length + validFiles.length >= MAX_FILES) break

      if (!['image/jpeg', 'image/png', 'image/jpg'].includes(file.type)) {
        onError(new Error(`"${file.name}" is not a supported format. Please upload JPG, JPEG, or PNG images.`))
        return
      }
      if (file.size > MAX_SIZE) {
        onError(new Error(`"${file.name}" exceeds the 20 MB limit.`))
        return
      }

      validFiles.push(file)
      newPreviews.push(URL.createObjectURL(file))
    }

    setFiles((prev) => [...prev, ...validFiles])
    setPreviews((prev) => [...prev, ...newPreviews])
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragOver(false)
    handleFiles(Array.from(e.dataTransfer.files))
  }

  const handleDragOver = (e) => { e.preventDefault(); setDragOver(true) }
  const handleDragLeave = () => setDragOver(false)

  const handleRemove = (index) => {
    URL.revokeObjectURL(previews[index])
    setFiles((prev) => prev.filter((_, i) => i !== index))
    setPreviews((prev) => prev.filter((_, i) => i !== index))
  }

  const handleAnalyze = async () => {
    if (files.length === 0) {
      onError(new Error('Please upload at least one image.'))
      return
    }

    onLoading()

    // Send exact coords if available + display name, otherwise send the text input
    let locationToSend = location
    if (geoCoords) {
      locationToSend = geoDisplayName 
        ? `${geoCoords.lat},${geoCoords.lon}|${geoDisplayName}`
        : `${geoCoords.lat},${geoCoords.lon}`
    }

    try {
      const result = await analyzeImages(files, locationToSend)
      onAnalysisComplete(result)
    } catch (err) {
      onError(err)
    }
  }

  // Handle sample image click (create a File from URL)
  const handleSampleClick = async (sampleName) => {
    onLoading()
    try {
      // Create a simple colored image as sample
      const canvas = document.createElement('canvas')
      canvas.width = 640
      canvas.height = 480
      const ctx = canvas.getContext('2d')

      // Generate different synthetic images for demo
      if (sampleName === 'healthy') {
        // Green field
        const grad = ctx.createLinearGradient(0, 0, 640, 480)
        grad.addColorStop(0, '#2d8a4e')
        grad.addColorStop(0.5, '#3da85e')
        grad.addColorStop(1, '#4CAF50')
        ctx.fillStyle = grad
        ctx.fillRect(0, 0, 640, 480)
        // Add texture
        for (let i = 0; i < 2000; i++) {
          ctx.fillStyle = `rgba(${30 + Math.random() * 40}, ${100 + Math.random() * 80}, ${30 + Math.random() * 40}, 0.5)`
          ctx.fillRect(Math.random() * 640, Math.random() * 480, 3 + Math.random() * 5, 3 + Math.random() * 5)
        }
      } else if (sampleName === 'mild') {
        // Green with brown patches
        const grad = ctx.createLinearGradient(0, 0, 640, 480)
        grad.addColorStop(0, '#3a7a3f')
        grad.addColorStop(1, '#5a9a5f')
        ctx.fillStyle = grad
        ctx.fillRect(0, 0, 640, 480)
        // Add green texture
        for (let i = 0; i < 1500; i++) {
          ctx.fillStyle = `rgba(${40 + Math.random() * 40}, ${90 + Math.random() * 70}, ${30 + Math.random() * 30}, 0.5)`
          ctx.fillRect(Math.random() * 640, Math.random() * 480, 3 + Math.random() * 4, 3 + Math.random() * 4)
        }
        // Add brown/yellow disease patches
        for (let p = 0; p < 5; p++) {
          const cx = 100 + Math.random() * 440
          const cy = 80 + Math.random() * 320
          const radius = 30 + Math.random() * 50
          const grad2 = ctx.createRadialGradient(cx, cy, 0, cx, cy, radius)
          grad2.addColorStop(0, 'rgba(160, 100, 30, 0.8)')
          grad2.addColorStop(0.5, 'rgba(180, 140, 40, 0.5)')
          grad2.addColorStop(1, 'rgba(100, 130, 50, 0)')
          ctx.fillStyle = grad2
          ctx.fillRect(cx - radius, cy - radius, radius * 2, radius * 2)
        }
      } else {
        // Severe disease - lots of brown/yellow
        ctx.fillStyle = '#6a7a3f'
        ctx.fillRect(0, 0, 640, 480)
        for (let i = 0; i < 1000; i++) {
          ctx.fillStyle = `rgba(${60 + Math.random() * 40}, ${80 + Math.random() * 50}, ${20 + Math.random() * 30}, 0.5)`
          ctx.fillRect(Math.random() * 640, Math.random() * 480, 3 + Math.random() * 4, 3 + Math.random() * 4)
        }
        // Heavy disease patches
        for (let p = 0; p < 12; p++) {
          const cx = 50 + Math.random() * 540
          const cy = 50 + Math.random() * 380
          const radius = 40 + Math.random() * 70
          const grad2 = ctx.createRadialGradient(cx, cy, 0, cx, cy, radius)
          grad2.addColorStop(0, 'rgba(140, 80, 20, 0.9)')
          grad2.addColorStop(0.4, 'rgba(170, 120, 30, 0.7)')
          grad2.addColorStop(0.7, 'rgba(180, 150, 50, 0.4)')
          grad2.addColorStop(1, 'rgba(100, 120, 50, 0)')
          ctx.fillStyle = grad2
          ctx.beginPath()
          ctx.arc(cx, cy, radius, 0, Math.PI * 2)
          ctx.fill()
        }
      }

      canvas.toBlob(async (blob) => {
        const file = new File([blob], `sample_${sampleName}.jpg`, { type: 'image/jpeg' })
        let loc = location
        if (geoCoords) {
          loc = geoDisplayName 
            ? `${geoCoords.lat},${geoCoords.lon}|${geoDisplayName}`
            : `${geoCoords.lat},${geoCoords.lon}`
        }
        try {
          const result = await analyzeImages([file], loc)
          onAnalysisComplete(result)
        } catch (err) {
          onError(err)
        }
      }, 'image/jpeg', 0.9)
    } catch (err) {
      onError(err)
    }
  }

  return (
    <>
      {/* Hero Section */}
      <section className="hero">
        <div className="container">
          <h1>
            AI-Powered <span className="highlight">Crop Disease</span> Detection<br />
            & Weather-Based Forecasting
          </h1>
          <p className="subtitle">
            Upload drone imagery to detect disease, estimate severity, and forecast risk — all in seconds.
          </p>
        </div>
      </section>

      {/* Upload Section */}
      <section className="container" style={{ marginTop: '-4rem', position: 'relative', zIndex: 10 }}>
        <div className="card" style={{ maxWidth: 720, margin: '0 auto', padding: '2.5rem', boxShadow: 'var(--shadow-xl)' }}>

          {/* Error display */}
          {error && (
            <div className="alert-box alert-critical" style={{ marginBottom: '1.5rem', display: 'flex', gap: '10px' }}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ flexShrink: 0, marginTop: '2px' }}><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
              <div>{error}</div>
            </div>
          )}

          {/* Upload Zone */}
          <div
            id="upload-zone"
            className={`upload-zone ${dragOver ? 'drag-over' : ''}`}
            onClick={() => fileInputRef.current?.click()}
            onDrop={handleDrop}
            onDragOver={handleDragOver}
            onDragLeave={handleDragLeave}
          >
            <svg className="icon-upload" width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="var(--color-primary-light)" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" style={{ margin: '0 auto 1rem auto' }}><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
            <div className="upload-text">
              <strong>Drag & drop images here</strong> or click to browse
            </div>
            <div className="upload-hint">JPG, JPEG, PNG — Max 20 MB per image — Up to 5 images</div>
            <input
              ref={fileInputRef}
              type="file"
              accept=".jpg,.jpeg,.png"
              multiple
              style={{ display: 'none' }}
              onChange={(e) => handleFiles(Array.from(e.target.files))}
            />
          </div>

          {/* Thumbnail Previews */}
          {previews.length > 0 && (
            <div className="thumbnail-gallery">
              {previews.map((src, i) => (
                <div key={i} className="thumbnail">
                  <img src={src} alt={`Preview ${i + 1}`} />
                  <button className="remove-btn" onClick={(e) => { e.stopPropagation(); handleRemove(i); }}>
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
                  </button>
                </div>
              ))}
            </div>
          )}

          {/* Location Input */}
          <div style={{ marginTop: '2rem' }}>
            <label style={{ fontSize: 'var(--fs-small)', fontWeight: 600, color: 'var(--color-text-secondary)', display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>
              Location for weather data
              {geoStatus === 'done' && <span style={{ color: 'var(--color-healthy)', fontSize: 'var(--fs-xs)', display:'flex', alignItems:'center', gap:'2px' }}><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round"><polyline points="20 6 9 17 4 12"/></svg> Auto-detected</span>}
              {geoStatus === 'error' && <span style={{ color: 'var(--color-medium)', fontSize: 'var(--fs-xs)', display:'flex', alignItems:'center', gap:'2px' }}><svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg> Using default</span>}
            </label>
            <div style={{ display: 'flex', gap: '0.75rem' }}>
              <input
                id="location-input"
                type="text"
                className="input-field"
                placeholder={geoLocating ? 'Detecting your location...' : 'City name or coordinates (e.g., Pune, Maharashtra)'}
                value={location}
                onChange={(e) => { setLocation(e.target.value); setGeoCoords(null); setGeoDisplayName(''); setGeoStatus(''); }}
                style={{ flex: 1 }}
              />
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={detectLocation}
                disabled={geoLocating}
                title="Auto-detect location"
                style={{ whiteSpace: 'nowrap' }}
              >
                {geoLocating ? (
                  <><span className="spinner" style={{ width: 14, height: 14, borderWidth: 2, display: 'inline-block', verticalAlign: 'middle' }}></span> Detecting...</>
                ) : (
                  <><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{marginRight: '4px'}}><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0 1 18 0z"/><circle cx="12" cy="10" r="3"/></svg>Detect</>
                )}
              </button>
            </div>
          </div>

          {/* Analyze Button */}
          <div style={{ marginTop: '2rem', textAlign: 'center' }}>
            <button
              id="analyze-btn"
              className="btn btn-primary btn-lg"
              onClick={handleAnalyze}
              disabled={files.length === 0}
            >
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
              Analyze Crop Health
            </button>
          </div>

          {/* Sample Images */}
          <div className="samples-section">
            <div style={{ textAlign: 'center', color: 'var(--color-text-secondary)', fontSize: 'var(--fs-small)', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '6px' }}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>
              Demo mode — try our sample images:
            </div>
            <div className="sample-cards">
              <div className="sample-card" onClick={() => handleSampleClick('healthy')}>
                <div style={{ width: '100%', height: 90, background: 'linear-gradient(135deg, #2d8a4e, #4CAF50)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: 'rgba(255,255,255,0.9)' }}>
                  <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M12 22v-7l-2-2"/><path d="M12 15l2-2"/><path d="M17 8c-3-3-8-3-11 0s-3 8 0 11c3 3 8 3 11 0c3-3 3-8 0-11z"/></svg>
                </div>
                <div className="sample-label">Healthy Field</div>
              </div>
              <div className="sample-card" onClick={() => handleSampleClick('mild')}>
                <div style={{ width: '100%', height: 90, background: 'linear-gradient(135deg, #d4a373, #faedcd)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#8a5a19' }}>
                  <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>
                </div>
                <div className="sample-label">Mild Disease</div>
              </div>
              <div className="sample-card" onClick={() => handleSampleClick('severe')}>
                <div style={{ width: '100%', height: 90, background: 'linear-gradient(135deg, #bc4749, #f2e8cf)', display: 'flex', alignItems: 'center', justifyContent: 'center', color: '#6a040f' }}>
                  <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M2 22 22 2"/><path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/></svg>
                </div>
                <div className="sample-label">Severe Infection</div>
              </div>
            </div>
          </div>

        </div>
      </section>
    </>
  )
}
