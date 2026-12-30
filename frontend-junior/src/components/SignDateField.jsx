import React from 'react'
import AppDateField from './AppDateField'

/**
 * Standardized Side-by-Side Sign & Date Field
 * Designed for all pharmaceutical line clearances, verifications, and sign-off rows.
 * - Renders a Sign text input and a Calendar Date input side by side on the same line.
 * - Supports separate props (signValue/dateValue) OR a single combined string (value/onChange).
 * - Opens interactive calendar picker on clicking the date field or calendar icon.
 * - Prints as clean plain text with "/" separator and preserves dotted underline if empty.
 */
export default function SignDateField({
  signValue,
  dateValue,
  onSignChange,
  onDateChange,
  value,
  onChange,
  signPlaceholder = 'Sign',
  datePlaceholder = 'DD/MM/YYYY',
  readOnly = false,
  disabled = false,
  signWidth = '80px',
  dateWidth = '105px',
  className = '',
  style = {},
}) {
  // Support single combined string value if separate props are not provided
  let effectiveSign = signValue
  let effectiveDate = dateValue

  if (effectiveSign === undefined && effectiveDate === undefined && value !== undefined) {
    if (typeof value === 'string') {
      const parts = value.split('/')
      if (parts.length >= 2) {
        effectiveSign = parts[0].trim()
        effectiveDate = parts.slice(1).join('/').trim()
        // If placeholder text "Sign / Date" was literally saved as value, clear it
        if (effectiveSign.toLowerCase() === 'sign' && (!effectiveDate || effectiveDate.toLowerCase() === 'date')) {
          effectiveSign = ''
          effectiveDate = ''
        }
      } else {
        // If string contains a date-like pattern, treat as date; otherwise treat as sign
        if (/(\d{4}[-/]\d{1,2}[-/]\d{1,2})|(\d{1,2}[-/]\d{1,2}[-/]\d{4})/.test(value)) {
          effectiveSign = ''
          effectiveDate = value.trim()
        } else {
          effectiveSign = value.trim()
          if (effectiveSign.toLowerCase() === 'sign' || effectiveSign.toLowerCase() === 'sign / date') {
            effectiveSign = ''
          }
          effectiveDate = ''
        }
      }
    } else if (value && typeof value === 'object') {
      effectiveSign = value.sign || ''
      effectiveDate = value.date || ''
    }
  }

  const handleSignUpdate = (newSign) => {
    if (onSignChange) {
      onSignChange(newSign)
    } else if (onChange) {
      const combined = newSign ? (effectiveDate ? `${newSign} / ${effectiveDate}` : newSign) : (effectiveDate || '')
      onChange({ target: { value: combined } })
    }
  }

  const handleDateUpdate = (e) => {
    const newDate = e.target.value
    if (onDateChange) {
      onDateChange(newDate)
    } else if (onChange) {
      const combined = effectiveSign ? (newDate ? `${effectiveSign} / ${newDate}` : effectiveSign) : (newDate || '')
      onChange({ target: { value: combined } })
    }
  }

  return (
    <div
      className={`sign-date-field-wrap ${className}`}
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: '4px',
        verticalAlign: 'middle',
        ...style,
      }}
    >
      <input
        type="text"
        className="sign-field-input"
        value={effectiveSign || ''}
        placeholder={readOnly ? '' : signPlaceholder}
        readOnly={readOnly}
        disabled={disabled}
        onChange={(e) => handleSignUpdate(e.target.value)}
        data-print-val={effectiveSign || ''}
        style={{
          width: signWidth,
          border: 'none',
          borderBottom: '1px dotted #000000',
          background: 'transparent',
          fontFamily: 'inherit',
          fontSize: 'inherit',
          color: 'inherit',
          textAlign: 'center',
          padding: '1px 2px',
          boxSizing: 'border-box',
          outline: 'none',
        }}
      />
      <span
        style={{
          fontFamily: 'inherit',
          fontSize: 'inherit',
          color: 'inherit',
          padding: '0 1px',
          userSelect: 'none',
        }}
      >
        /
      </span>
      <AppDateField
        value={effectiveDate || ''}
        onChange={handleDateUpdate}
        placeholder={datePlaceholder}
        readOnly={readOnly}
        disabled={disabled}
        style={{ width: dateWidth }}
        dotted={true}
      />
    </div>
  )
}
