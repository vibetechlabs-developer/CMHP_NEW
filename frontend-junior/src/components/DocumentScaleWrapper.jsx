import React, { useState, useEffect, useRef, useCallback } from 'react'
import './DocumentScaleWrapper.css'

/**
 * DocumentScaleWrapper
 * 
 * Responsively scales fixed A4 documents (BMR, COA, Attachments 1-6, invoices, slips)
 * on mobile/tablet viewports so they fit perfectly within the screen width without clipping.
 * 
 * Under @media print, all scaling, transforms, and overflow restrictions are neutralized.
 */
export default function DocumentScaleWrapper({
  children,
  pageWidth = 794,
  defaultFit = true,
  showControls = true,
  className = '',
  style = {},
}) {
  const containerRef = useRef(null)
  const contentRef = useRef(null)

  const [containerWidth, setContainerWidth] = useState(pageWidth)
  const [contentHeight, setContentHeight] = useState(1123)
  const [isFit, setIsFit] = useState(() => {
    if (typeof window !== 'undefined') {
      return window.innerWidth < 1024 ? defaultFit : false
    }
    return defaultFit
  })

  // Measure container and content using ResizeObserver
  const updateDimensions = useCallback(() => {
    if (containerRef.current) {
      const cw = containerRef.current.clientWidth
      if (cw > 0 && cw !== containerWidth) {
        setContainerWidth(cw)
      }
    }
    if (contentRef.current) {
      const ch = contentRef.current.scrollHeight || contentRef.current.offsetHeight
      if (ch > 0 && ch !== contentHeight) {
        setContentHeight(ch)
      }
    }
  }, [containerWidth, contentHeight])

  useEffect(() => {
    updateDimensions()

    const ro = typeof ResizeObserver !== 'undefined'
      ? new ResizeObserver(() => {
          updateDimensions()
        })
      : null

    if (containerRef.current && ro) {
      ro.observe(containerRef.current)
    }
    if (contentRef.current && ro) {
      ro.observe(contentRef.current)
    }

    const handleResize = () => {
      updateDimensions()
    }
    window.addEventListener('resize', handleResize)

    return () => {
      if (ro) ro.disconnect()
      window.removeEventListener('resize', handleResize)
    }
  }, [updateDimensions])

  const needsScaling = containerWidth < pageWidth - 10
  const scale = (isFit && needsScaling && containerWidth > 0)
    ? Math.min(1, Math.max(0.2, (containerWidth - 6) / pageWidth))
    : 1

  const scaledHeight = scale < 1 ? Math.ceil(contentHeight * scale) : undefined

  return (
    <div
      ref={containerRef}
      className={`doc-scale-root ${className}`}
      style={{
        width: '100%',
        maxWidth: '100%',
        position: 'relative',
        ...style,
      }}
    >
      {/* Floating Zoom / Fit Controls (Only shown on small screens when scaling is relevant) */}
      {showControls && needsScaling && (
        <div className="doc-scale-controls no-print" aria-label="Document view controls">
          <button
            type="button"
            className={`doc-scale-btn ${isFit ? 'active' : ''}`}
            onClick={() => setIsFit(true)}
            title="Fit document to screen width"
          >
            🔍 Fit to Screen
          </button>
          <button
            type="button"
            className={`doc-scale-btn ${!isFit ? 'active' : ''}`}
            onClick={() => setIsFit(false)}
            title="View document at 100% full size (scroll horizontally)"
          >
            ↔️ 100% Zoom
          </button>
        </div>
      )}

      {/* Outer container */}
      <div
        className={`doc-scale-outer ${scale < 1 ? 'is-scaled' : 'is-full'}`}
        style={{
          width: '100%',
          maxWidth: '100%',
          height: scaledHeight ? `${scaledHeight}px` : 'auto',
          overflowX: scale < 1 ? 'hidden' : 'auto',
          overflowY: 'visible',
          WebkitOverflowScrolling: 'touch',
          touchAction: 'pan-x pan-y pinch-zoom',
          position: 'relative',
        }}
      >
        {/* Inner element that applies the CSS transform */}
        <div
          ref={contentRef}
          className="doc-scale-inner"
          style={{
            width: `${pageWidth}px`,
            minWidth: `${pageWidth}px`,
            transform: scale < 1 ? `scale(${scale})` : 'none',
            transformOrigin: 'top left',
            display: 'block',
            margin: '0',
          }}
        >
          {children}
        </div>
      </div>
    </div>
  )
}
