import { useState, useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { useNavigate } from 'react-router-dom'
import { getHistory, deleteHistory, exportPdf } from '../api/client'

export default function History() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [exporting, setExporting] = useState(false)
  const [selectedIds, setSelectedIds] = useState([])

  const load = async () => {
    setLoading(true)
    setError('')
    try {
      const data = await getHistory()
      setItems(data || [])
    } catch (e) {
      setError(e.message || 'Failed to load history')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const handleDelete = async (id) => {
    if (!window.confirm(t('history.delete') + '?')) return
    try {
      await deleteHistory(id)
      setItems((prev) => prev.filter((x) => x.id !== id))
    } catch (e) {
      setError(e.message)
    }
  }

  const toggleSelect = (id) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id]
    )
  }

  const handleExport = async () => {
    const ids = selectedIds.length > 0 ? selectedIds : items.slice(0, 10).map((x) => x.id)
    if (ids.length === 0) {
      setError('No history to export')
      return
    }
    setExporting(true)
    setError('')
    try {
      const res = await fetch('/api/history/export', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${localStorage.getItem('health_token')}`,
        },
        body: JSON.stringify({ history_ids: ids }),
      })
      if (!res.ok) {
        const data = await res.json().catch(() => ({}))
        throw new Error(data.detail || res.statusText)
      }
      const blob = await res.blob()
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `health_export_${Date.now()}.pdf`
      a.click()
      URL.revokeObjectURL(url)
    } catch (e) {
      setError(e.message || 'Export failed')
    } finally {
      setExporting(false)
    }
  }

  const viewResult = (item) => {
    const result = {
      top_conditions: item.top_conditions || [],
      triage_level: item.triage_level,
      specialist: item.specialist,
      guidance_bullets: [],
      red_flags: [],
      explanation: null,
      disclaimer: t('disclaimer'),
    }
    sessionStorage.setItem('lastResult', JSON.stringify(result))
    navigate('/result')
  }

  if (loading) {
    return (
      <div className="max-w-3xl mx-auto py-8 text-center text-slate-600">
        {t('history.title')}... loading
      </div>
    )
  }

  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-2xl font-semibold text-slate-800 mb-4">{t('history.title')}</h1>
      {error && <p className="text-red-600 text-sm mb-4">{error}</p>}
      <div className="flex gap-2 mb-4">
        <button
          type="button"
          onClick={handleExport}
          disabled={exporting || items.length === 0}
          className="px-4 py-2 rounded-lg bg-emerald-600 text-white text-sm font-medium hover:bg-emerald-700 disabled:opacity-50"
        >
          {exporting ? '...' : t('history.exportPdf')}
        </button>
      </div>
      {items.length === 0 ? (
        <p className="text-slate-600">{t('history.empty')}</p>
      ) : (
        <ul className="space-y-3">
          {items.map((item) => (
            <li
              key={item.id}
              className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm"
            >
              <div className="flex items-start justify-between gap-2">
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-slate-800 truncate">{item.symptom_text}</p>
                  <p className="text-sm text-slate-500 mt-1">
                    {item.triage_level} · {item.specialist || '—'} · {item.created_at?.slice(0, 10)}
                  </p>
                  <ul className="text-sm text-slate-600 mt-1">
                    {(item.top_conditions || []).slice(0, 3).map((c, i) => (
                      <li key={i}>{c.condition} ({(c.confidence * 100).toFixed(0)}%)</li>
                    ))}
                  </ul>
                </div>
                <div className="flex gap-2 shrink-0">
                  <label className="flex items-center gap-1 text-sm">
                    <input
                      type="checkbox"
                      checked={selectedIds.includes(item.id)}
                      onChange={() => toggleSelect(item.id)}
                    />
                    Export
                  </label>
                  <button
                    type="button"
                    onClick={() => viewResult(item)}
                    className="text-emerald-600 text-sm hover:underline"
                  >
                    View
                  </button>
                  <button
                    type="button"
                    onClick={() => handleDelete(item.id)}
                    className="text-red-600 text-sm hover:underline"
                  >
                    {t('history.delete')}
                  </button>
                </div>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}
