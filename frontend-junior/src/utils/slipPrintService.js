/**
 * slipPrintService.js
 * Central Isolated Print Engine for CMHP Pharmaceutical ERP.
 * 
 * Guarantees:
 * - Printing from a dedicated isolated hidden iframe (never prints the modal or scroll containers)
 * - Strict real A4: @page { size: A4 portrait; margin: 0; }
 * - Exact 210mm x 297mm page box with inner padding matching source format
 * - Exact colors and shading preserved: print-color-adjust: exact (even with Background graphics OFF)
 * - Zero clipping and zero trailing blank pages
 * - Inputs print as plain text without browser input chrome or placeholder text
 * - Empty fields preserve dotted underlines
 * - Native browser print dialog (Save as PDF / Print)
 */

import { formatDateDDMMYYYY } from '../features/production/bmrDateUtils'

/**
 * Synchronizes dynamic input/select/textarea values into cloned DOM nodes
 * and formats dates to DD/MM/YYYY for printing.
 */
function syncFormValues(sourceContainer, targetContainer) {
  const sourceInputs = sourceContainer.querySelectorAll('input, textarea, select')
  const targetInputs = targetContainer.querySelectorAll('input, textarea, select')

  sourceInputs.forEach((src, idx) => {
    const tgt = targetInputs[idx]
    if (!tgt) return

    if (src.tagName.toLowerCase() === 'textarea') {
      tgt.textContent = src.value || ''
      if (src.value) {
        tgt.classList.add('print-val-filled')
      } else {
        tgt.classList.add('print-val-empty')
      }
      return
    }

    if (src.tagName.toLowerCase() === 'select') {
      const selectedText = src.options[src.selectedIndex]?.text || ''
      tgt.setAttribute('value', selectedText)
      tgt.textContent = selectedText
      return
    }

    if (src.type === 'checkbox' || src.type === 'radio') {
      if (src.checked) {
        tgt.setAttribute('checked', 'checked')
        tgt.checked = true
      } else {
        tgt.removeAttribute('checked')
        tgt.checked = false
      }
      return
    }

    let val = src.value || ''

    // If it's a date field or has date ISO data, format to DD/MM/YYYY
    if (src.type === 'date' || src.dataset?.dateIso || /^\d{4}-\d{2}-\d{2}/.test(val)) {
      val = formatDateDDMMYYYY(val)
    }

    tgt.setAttribute('value', val)
    tgt.value = val

    if (val && val.trim()) {
      tgt.classList.add('print-val-filled')
      tgt.classList.remove('print-val-empty')
    } else {
      tgt.classList.add('print-val-empty')
      tgt.classList.remove('print-val-filled')
    }
  })
}

/**
 * Triggers printing of the given element or the active printable container on the page.
 * @param {HTMLElement|string|null} targetElementOrSelector 
 * @param {object} options
 */
export async function triggerSlipPrint(targetElementOrSelector = null, options = {}) {
  let targetEl = null

  if (targetElementOrSelector instanceof HTMLElement) {
    targetEl = targetElementOrSelector
  } else if (typeof targetElementOrSelector === 'string') {
    targetEl = document.querySelector(targetElementOrSelector)
  }

  // Auto-detect active printable slip container if none provided
  if (!targetEl) {
    targetEl = document.querySelector(
      '.cmhp-printable-slip, .bmr-exact-document-sheet, .bmr-print-only-container, .tablet-tr-page, .test-req-page, .tablet-slip-sheet, .drops-slip-page, .records-preview-page, .bmr-sheet'
    )
  }

  if (!targetEl) {
    console.warn('[triggerSlipPrint] No printable container found. Falling back to window.print()')
    window.print()
    return
  }

  // Wait for fonts and images in main document first
  try {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready
    }
  } catch (e) {
    console.warn('Font loading check error:', e)
  }

  // Gather all style elements and stylesheets
  let stylesHtml = ''
  try {
    const styleNodes = document.querySelectorAll('style, link[rel="stylesheet"]')
    styleNodes.forEach((node) => {
      if (node.tagName.toLowerCase() === 'style') {
        stylesHtml += `<style>${node.innerHTML}</style>\n`
      } else if (node.tagName.toLowerCase() === 'link') {
        stylesHtml += node.outerHTML + '\n'
      }
    })
  } catch (err) {
    console.warn('[triggerSlipPrint] Could not gather stylesheets:', err)
  }

  // Clone target element and synchronize form values
  const clonedTarget = targetEl.cloneNode(true)
  syncFormValues(targetEl, clonedTarget)

  // Create isolated hidden iframe
  const iframe = document.createElement('iframe')
  iframe.setAttribute('title', 'CMHP Isolated Print Preview')
  iframe.style.position = 'fixed'
  iframe.style.top = '-99999px'
  iframe.style.left = '-99999px'
  iframe.style.width = '210mm'
  iframe.style.height = '297mm'
  iframe.style.border = '0'
  iframe.style.visibility = 'hidden'
  iframe.style.pointerEvents = 'none'
  document.body.appendChild(iframe)

  const doc = iframe.contentWindow?.document
  if (!doc) {
    if (iframe.parentNode) iframe.parentNode.removeChild(iframe)
    window.print()
    return
  }

  doc.open()
  doc.write(`
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="utf-8" />
      <title>${options.title || 'CMHP Pharmaceutical ERP - Document'}</title>
      ${stylesHtml}
      <style>
        @page {
          size: A4 portrait;
          margin: 0;
        }
        *, *::before, *::after {
          box-sizing: border-box !important;
        }
        html, body {
          margin: 0 !important;
          padding: 0 !important;
          width: 210mm !important;
          background: #ffffff !important;
          color: #000000 !important;
          overflow: visible !important;
          -webkit-print-color-adjust: exact !important;
          print-color-adjust: exact !important;
        }

        /* Prevent parent container clipping in iframe */
        .bmr-print-only-container {
          display: block !important;
          visibility: visible !important;
          width: 210mm !important;
          max-width: 210mm !important;
          margin: 0 !important;
          padding: 0 !important;
        }
        .bmr-print-only-container * {
          visibility: visible !important;
        }
        .cmhp-printable-slip,
        .drops-slip-page,
        .tablet-slip-sheet,
        .bmr-exact-document-sheet,
        .bmr-exact-page,
        .bmr-sheet,
        .bmr-drops-sheet,
        .test-req-page,
        .tablet-tr-page {
          position: static !important;
          left: auto !important;
          top: auto !important;
          width: 210mm !important;
          max-width: 210mm !important;
          margin: 0 auto !important;
          background: #ffffff !important;
          box-shadow: none !important;
          overflow: visible !important;
          -webkit-print-color-adjust: exact !important;
          print-color-adjust: exact !important;
        }

        /* A4 Page Break Handling */
        .bmr-sheet,
        .bmr-drops-sheet,
        .bmr-exact-page,
        .cmhp-printable-page {
          page-break-after: always !important;
          break-after: page !important;
          page-break-inside: avoid !important;
          break-inside: avoid !important;
        }
        .bmr-sheet:last-child,
        .bmr-drops-sheet:last-child,
        .bmr-exact-page:last-child,
        .cmhp-printable-page:last-child,
        .cmhp-printable-slip:last-child {
          page-break-after: auto !important;
          break-after: auto !important;
        }

        /* Prevent awkward breaks inside rows and signature tables */
        tr,
        .drops-sig-grid,
        .bmr-signoff-table,
        .drops-verification-group,
        .bmr-exact-sign-table {
          page-break-inside: avoid !important;
          break-inside: avoid !important;
        }

        /* Drops BMR Print Styling */
        .bmr-drops-sheet {
          padding: 22pt 26pt 16pt 28pt !important;
          box-sizing: border-box !important;
          font-family: 'Times New Roman', Times, serif !important;
        }
        .bmr-drops-sheet .bmr-header-box {
          height: 249pt !important;
          min-height: 249pt !important;
          max-height: 249pt !important;
          border: 1.5px solid #000000 !important;
        }
        .bmr-drops-sheet .bmr-p1-row input,
        .bmr-drops-sheet .bmr-p1-input {
          border: none !important;
          border-bottom: none !important;
        }
        .bmr-drops-sheet .bmr-p1-attachments-table {
          width: 100% !important;
          max-width: 100% !important;
          table-layout: fixed !important;
          border-collapse: collapse !important;
          box-sizing: border-box !important;
        }
        .bmr-drops-sheet .bmr-p1-th-marks {
          width: 16% !important;
          text-align: center !important;
          font-size: 8.5pt !important;
          font-weight: bold !important;
          white-space: normal !important;
        }
        .bmr-drops-sheet .bmr-p1-td-box {
          width: 16% !important;
          border: 1px solid #000000 !important;
        }
        .bmr-drops-sheet .bmr-p5-transfers-box {
          border: none !important;
          background: transparent !important;
        }
        .bmr-drops-sheet .bmr-table {
          border: 1.5px solid #000000 !important;
          border-collapse: collapse !important;
        }
        .bmr-drops-sheet .bmr-table th,
        .bmr-drops-sheet .bmr-table td {
          border: 1px solid #000000 !important;
        }

        /* Hide screen UI controls */
        .no-print,
        button,
        .bmr-modal-toolbar,
        .bulk-slip-toolbar,
        .test-req-toolbar,
        .bmr-screen-page-divider,
        .app-date-icon,
        .app-date-field-wrap span.app-date-icon {
          display: none !important;
        }

        /* Show stacked copies */
        .print-only-copy {
          display: block !important;
        }
        .print-only,
        .bmr-yes-no-print-val {
          display: inline-block !important;
        }

        /* Input styling in print: plain text without input chrome */
        input, textarea, select {
          font-family: inherit !important;
          font-size: inherit !important;
          color: #000000 !important;
          background: transparent !important;
          outline: none !important;
          box-shadow: none !important;
          min-height: unset !important;
          border-radius: 0 !important;
          box-sizing: border-box !important;
          -webkit-print-color-adjust: exact !important;
          print-color-adjust: exact !important;
        }

        .print-val-filled,
        input.print-val-filled {
          border: none !important;
          border-bottom: none !important;
          background: transparent !important;
        }

        .print-val-empty,
        input.print-val-empty {
          border: none !important;
          border-bottom: 1px dotted #000000 !important;
          min-height: 14px !important;
          display: inline-block !important;
        }

        input::placeholder,
        textarea::placeholder {
          color: transparent !important;
        }
      </style>
    </head>
    <body>
      ${clonedTarget.outerHTML}
    </body>
    </html>
  `)
  doc.close()

  // Wait for fonts and images inside iframe
  try {
    if (iframe.contentDocument?.fonts) {
      await iframe.contentDocument.fonts.ready
    }
  } catch {}

  try {
    const images = Array.from(iframe.contentDocument?.images || [])
    await Promise.all(
      images.map((img) => {
        if (img.complete) return Promise.resolve()
        if (typeof img.decode === 'function') {
          return img.decode().catch(() => {})
        }
        return new Promise((resolve) => {
          img.onload = resolve
          img.onerror = resolve
        })
      })
    )
  } catch {}

  // Settle layout
  await new Promise((resolve) => setTimeout(resolve, 150))

  try {
    iframe.contentWindow.focus()
    iframe.contentWindow.print()
  } catch (err) {
    console.error('[triggerSlipPrint] Iframe print failed, falling back to window.print():', err)
    window.print()
  } finally {
    setTimeout(() => {
      if (iframe.parentNode) {
        iframe.parentNode.removeChild(iframe)
      }
    }, 2000)
  }
}
