import { useState, useRef, useCallback, useEffect } from 'react'
import { getImageUrl } from '../utils/api.js'

/**
 * Image Panel — Premium draggable before/after slider comparison.
 * Smooth drag, touch support, pulsing handle, and instructions overlay.
 */
export default function ImagePanel({ result }) {
  if (!result) return null

  const originalUrl = getImageUrl(result.visualizations?.original_url)
  const annotatedUrl = getImageUrl(result.visualizations?.annotated_url)

  const [sliderPos, setSliderPos] = useState(50)
  const [hasInteracted, setHasInteracted] = useState(false)
  const isDragging = useRef(false)
  const containerRef = useRef(null)

  const updatePosition = useCallback((clientX) => {
    if (!containerRef.current) return
    const rect = containerRef.current.getBoundingClientRect()
    const x = clientX - rect.left
    const pct = Math.max(0, Math.min(100, (x / rect.width) * 100))
    setSliderPos(pct)
  }, [])

  // Use document-level listeners for smooth dragging even outside the container
  useEffect(() => {
    const handleMove = (e) => {
      if (!isDragging.current) return
      e.preventDefault()
      const clientX = e.type === 'touchmove' ? e.touches[0].clientX : e.clientX
      updatePosition(clientX)
    }

    const handleUp = () => {
      isDragging.current = false
      document.body.style.cursor = ''
      document.body.style.userSelect = ''
    }

    document.addEventListener('mousemove', handleMove, { passive: false })
    document.addEventListener('mouseup', handleUp)
    document.addEventListener('touchmove', handleMove, { passive: false })
    document.addEventListener('touchend', handleUp)

    return () => {
      document.removeEventListener('mousemove', handleMove)
      document.removeEventListener('mouseup', handleUp)
      document.removeEventListener('touchmove', handleMove)
      document.removeEventListener('touchend', handleUp)
    }
  }, [updatePosition])

  const startDrag = (e) => {
    e.preventDefault()
    isDragging.current = true
    setHasInteracted(true)
    document.body.style.cursor = 'col-resize'
    document.body.style.userSelect = 'none'
    const clientX = e.type === 'touchstart' ? e.touches[0].clientX : e.clientX
    updatePosition(clientX)
  }

  return (
    <div className="card">
      <div className="card-title">
        <span className="icon">🖼️</span>
        Field Image Analysis
        <span className="slider-hint">← Drag to compare →</span>
      </div>

      <div
        ref={containerRef}
        className="image-slider-container"
        onMouseDown={startDrag}
        onTouchStart={startDrag}
      >
        {/* Before layer — Original (full background) */}
        <div className="slider-layer slider-before">
          <img src={originalUrl} alt="Original field image" draggable="false" />
        </div>

        {/* After layer — Detection Overlay (clipped from left) */}
        <div
          className="slider-layer slider-after"
          style={{ clipPath: `inset(0 0 0 ${sliderPos}%)` }}
        >
          <img src={annotatedUrl} alt="AI detection overlay" draggable="false" />
        </div>

        {/* Informational overlays — rendered on top so they are NOT clipped */}
        <div className="slider-overlays">
          {/* Main severity badge */}
          <div className={`overlay-badge ${result.detection?.severity === 'High' ? 'badge-high' : result.detection?.severity === 'Medium' ? 'badge-medium' : result.detection?.severity === 'Low' ? 'badge-low' : 'badge-healthy'}`}>
            <span>{(result.detection?.label || 'Healthy').toUpperCase()}</span>
            <span style={{ opacity: 0.8, fontWeight: 'normal' }}> — {(result.detection?.confidence * 100).toFixed(0)}%</span>
          </div>

          {/* Disease Type */}
          {result.detection?.disease_type && (
             <div className="overlay-info">
               Disease: {result.detection.disease_type}
             </div>
          )}

          {/* Infection ratio */}
          {(result.detection?.infection_ratio > 0) && (
             <div className="overlay-info">
               Infected Area: {(result.detection.infection_ratio * 100).toFixed(1)}%
             </div>
          )}
        </div>

        {/* Labels */}
        <span className="slider-label slider-label-left">Original</span>
        <span className="slider-label slider-label-right" style={{ opacity: sliderPos < 90 ? 1 : 0 }}>
          NDVI Scan
        </span>

        {/* Handle line + grip */}
        <div className="slider-handle" style={{ left: `${sliderPos}%` }}>
          <div className="slider-handle-line" />
          <div className={`slider-handle-grip ${!hasInteracted ? 'grip-pulse' : ''}`}>
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
              <path d="M8 12L4 8.5V15.5L8 12Z" fill="white"/>
              <path d="M16 12L20 8.5V15.5L16 12Z" fill="white"/>
              <rect x="11" y="6" width="2" height="12" rx="1" fill="rgba(255,255,255,0.5)"/>
            </svg>
          </div>
        </div>

        {/* Instruction overlay — fades on first interaction */}
        {!hasInteracted && (
          <div className="slider-instruction">
            <div className="slider-instruction-text">
              ⟷ Drag to compare
            </div>
          </div>
        )}
      </div>

      {/* Legend */}
      <div className="heatmap-legend">
        <span><span className="legend-dot" style={{ background: '#40916C' }}></span> Healthy</span>
        <span><span className="legend-dot" style={{ background: '#F9C74F' }}></span> Low Risk</span>
        <span><span className="legend-dot" style={{ background: '#F8961E' }}></span> Moderate</span>
        <span><span className="legend-dot" style={{ background: '#E63946' }}></span> Severe</span>
      </div>
    </div>
  )
}
