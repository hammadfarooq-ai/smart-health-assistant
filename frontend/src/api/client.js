const API = '/api'

function getToken() {
  return localStorage.getItem('health_token')
}

export async function api(method, path, body = null, formData = false) {
  const opts = {
    method,
    headers: {},
  }
  const token = getToken()
  if (token) opts.headers.Authorization = `Bearer ${token}`
  if (body && !formData) {
    opts.headers['Content-Type'] = 'application/json'
    opts.body = JSON.stringify(body)
  }
  if (formData && body instanceof FormData) {
    opts.body = body
  }
  const res = await fetch(API + path, opts)
  const text = await res.text()
  let data
  try {
    data = text ? JSON.parse(text) : null
  } catch {
    throw new Error(text || res.statusText)
  }
  if (!res.ok) throw new Error(data?.detail || data?.message || res.statusText)
  return data
}

export const analyzeSymptoms = (data) => api('POST', '/symptoms/analyze', data)
export const voiceAnalyze = (formData) => api('POST', '/voice/analyze', formData, true)
export const getHistory = () => api('GET', '/history')
export const deleteHistory = (id) => api('DELETE', `/history/${id}`)
export const exportPdf = (historyIds) => api('POST', '/history/export', { history_ids: historyIds })
export const submitFeedback = (rating, comment, historyId) =>
  api('POST', '/feedback', { rating, comment, history_id: historyId })
export const login = (email, password) => api('POST', '/auth/login', { email, password })
export const register = (email, password) => api('POST', '/auth/register', { email, password })
export const adminAnalytics = () => api('GET', '/admin/analytics/summary')
export const adminSynonyms = () => api('GET', '/admin/kb/synonyms')
export const adminAddSynonym = (data) => api('POST', '/admin/kb/synonyms', data)
