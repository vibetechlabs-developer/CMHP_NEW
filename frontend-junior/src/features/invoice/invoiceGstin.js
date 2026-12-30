// Official GST state mapping: Telangana is 36, Gujarat is 24, Maharashtra is 27, etc.
export const GST_STATE_MAP = {
  'JAMMU AND KASHMIR': '01',
  'HIMACHAL PRADESH': '02',
  'PUNJAB': '03',
  'CHANDIGARH': '04',
  'UTTARAKHAND': '05',
  'HARYANA': '06',
  'DELHI': '07',
  'RAJASTHAN': '08',
  'UTTAR PRADESH': '09',
  'BIHAR': '10',
  'SIKKIM': '11',
  'ARUNACHAL PRADESH': '12',
  'NAGALAND': '13',
  'MANIPUR': '14',
  'MIZORAM': '15',
  'TRIPURA': '16',
  'MEGHALAYA': '17',
  'ASSAM': '18',
  'WEST BENGAL': '19',
  'JHARKHAND': '20',
  'ODISHA': '21',
  'CHHATTISGARH': '22',
  'MADHYA PRADESH': '23',
  'GUJARAT': '24',
  'DAMAN AND DIU': '25',
  'DADRA AND NAGAR HAVELI': '26',
  'MAHARASHTRA': '27',
  'ANDHRA PRADESH': '37',
  'KARNATAKA': '29',
  'GOA': '30',
  'LAKSHADWEEP': '31',
  'KERALA': '32',
  'TAMIL NADU': '33',
  'PUDUCHERRY': '34',
  'ANDAMAN AND NICOBAR ISLANDS': '35',
  'TELANGANA': '36',
  'LADAKH': '38',
}

export function deriveStateCode(gstin, state) {
  if (gstin && typeof gstin === 'string') {
    const cleaned = gstin.trim()
    const prefix = cleaned.substring(0, 2)
    if (/^\d{2}$/.test(prefix)) {
      return prefix
    }
  }
  if (state && typeof state === 'string') {
    const cleaned = state.trim().toUpperCase()
    if (GST_STATE_MAP[cleaned]) {
      return GST_STATE_MAP[cleaned]
    }
    for (const [name, code] of Object.entries(GST_STATE_MAP)) {
      if (cleaned.includes(name) || name.includes(cleaned)) {
        return code
      }
    }
  }
  return ''
}

export function cleanGstin(value) {
  const text = typeof value === 'string' ? value.trim() : ''
  return ['', '-', '–', '—', 'unregistered'].includes(text.toLowerCase()) ? '' : text
}

export function customerGstin(order, customer) {
  if (typeof order?.customer_gst_number === 'string') return cleanGstin(order.customer_gst_number)
  return cleanGstin(customer?.gst_number) || cleanGstin(customer?.gst_no) || cleanGstin(customer?.gstin)
}

export function fillInvoiceCustomerGstin(sheet, gstin, customerName) {
  if (!gstin) return sheet
  const consignee = String(sheet.consignee_name || '').trim().toLowerCase()
  const buyer = String(sheet.buyer_name || '').trim().toLowerCase()
  const linkedName = String(customerName || '').trim().toLowerCase()
  const filled = {}
  if ((!linkedName || !consignee || consignee === linkedName) && !cleanGstin(sheet.consignee_gstin)) {
    filled.consignee_gstin = gstin
    filled.consignee_code = deriveStateCode(gstin, sheet.consignee_state) || sheet.consignee_code
  }
  if ((!buyer || buyer === (linkedName || consignee)) && !cleanGstin(sheet.buyer_gstin)) {
    filled.buyer_gstin = gstin
    filled.buyer_code = deriveStateCode(gstin, sheet.buyer_state) || sheet.buyer_code
  }
  return Object.keys(filled).length ? { ...sheet, ...filled } : sheet
}
