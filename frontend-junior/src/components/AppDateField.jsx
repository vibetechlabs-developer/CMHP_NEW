import React, { useRef } from 'react'
import { formatDateDDMMYYYY, toIsoDate } from '../features/production/bmrDateUtils'

/**
 * Standardized Pharmaceutical Date Field
 * - Always displays and prints DD/MM/YYYY
 * - Stores ISO YYYY-MM-DD
 * - Opens native calendar picker on click/focus via showPicker() and native click overlay
 * - Prints as plain text without input chrome or placeholder
 * - Shows dotted line when empty
 */
export default function AppDateField({
  value = '',
  onChange = () => {},
  placeholder = 'DD/MM/YYYY',
  className = '',
  style = {},
  readOnly = false,
  disabled = false,
  name,
  id,
  showIcon = true,
  dotted = true,
  ...props
}) {
  const hiddenInputRef = useRef(null)
  const displayVal = formatDateDDMMYYYY(value)
  const isoVal = toIsoDate(value)

  const handleDisplayChange = (e) => {
    const raw = e.target.value
    if (!raw.trim()) {
      onChange({ target: { value: '', name } })
      return
    }
    // Allow typing DD/MM/YYYY
    const parts = raw.split('/')
    if (parts.length === 3 && parts[2].length === 4) {
      const d = parts[0].padStart(2, '0')
      const m = parts[1].padStart(2, '0')
      const y = parts[2]
      onChange({ target: { value: `${y}-${m}-${d}`, name } })
    } else {
      onChange({ target: { value: raw, name } })
    }
  }

  const handleNativeChange = (e) => {
    onChange({ target: { value: e.target.value, name } })
  }

  const openCalendar = (e) => {
    if (readOnly || disabled) return
    if (hiddenInputRef.current) {
      try {
        if (typeof hiddenInputRef.current.showPicker === 'function') {
          hiddenInputRef.current.showPicker()
        } else {
          hiddenInputRef.current.focus()
        }
      } catch (err) {
        hiddenInputRef.current.focus()
      }
    }
  }

  return (
    <div
      className={`app-date-field-wrap ${className}`}
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        position: 'relative',
        verticalAlign: 'middle',
        ...style,
      }}
      onClick={openCalendar}
    >
      <input
        type="text"
        className={`app-date-field-input ${dotted && !displayVal ? 'app-date-empty-dotted' : ''}`}
        value={displayVal}
        onChange={handleDisplayChange}
        placeholder={readOnly ? '' : placeholder}
        readOnly={readOnly}
        disabled={disabled}
        name={name}
        id={id}
        data-date-iso={isoVal}
        data-print-val={displayVal}
        style={{
          width: '100%',
          border: 'none',
          borderBottom: dotted ? '1px dotted #000000' : 'none',
          background: 'transparent',
          fontFamily: 'inherit',
          fontSize: 'inherit',
          color: 'inherit',
          textAlign: 'inherit',
          padding: '1px 2px',
          boxSizing: 'border-box',
          outline: 'none',
          cursor: readOnly || disabled ? 'default' : 'pointer',
        }}
        {...props}
      />
      {showIcon && !readOnly && !disabled && (
        <span
          className="app-date-icon no-print"
          title="Choose date"
          onClick={openCalendar}
          style={{
            cursor: 'pointer',
            marginLeft: 2,
            fontSize: '12px',
            opacity: 0.8,
            userSelect: 'none',
            display: 'inline-flex',
            alignItems: 'center',
          }}
        >
          📅
        </span>
      )}
      <input
        ref={hiddenInputRef}
        type="date"
        value={isoVal}
        onChange={handleNativeChange}
        disabled={disabled}
        readOnly={readOnly}
        tabIndex={-1}
        aria-hidden="true"
        style={{
          position: 'absolute',
          opacity: 0,
          width: '20px',
          height: '20px',
          right: 0,
          bottom: 0,
          padding: 0,
          margin: 0,
          border: 'none',
          cursor: readOnly || disabled ? 'default' : 'pointer',
        }}
      />
    </div>
  )
}
