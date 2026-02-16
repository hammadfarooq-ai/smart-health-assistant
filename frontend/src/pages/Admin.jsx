import { useState, useEffect } from 'react'
import { useTranslation } from 'react-i18next'
import { adminAnalytics, adminSynonyms, adminAddSynonym } from '../api/client'

export default function Admin() {
  const { t } = useTranslation()
  const [analytics, setAnalytics] = useState(null)
  const [synonyms, setSynonyms] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [newCanonical, setNewCanonical] = useState('')
  const [newSynonym, setNewSynonym] = useState('')

  const load = async () => {
    setLoading(true)
    setError('')
    try {
      const [a, s] = await Promise.all([adminAnalytics(), adminSynonyms()])
      setAnalytics(a)
      setSynonyms(s || [])
    } catch (e) {
      setError(e.message || 'Failed to load')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const addSynonym = async (e) => {
    e.preventDefault()
    if (!newCanonical.trim() || !newSynonym.trim()) return
    setError('')
    try {
      await adminAddSynonym({
        canonical_symptom: newCanonical.trim(),
        synonym: newSynonym.trim(),
        locale: 'en',
      })
      setNewCanonical('')
      setNewSynonym('')
      load()
    } catch (e) {
      setError(e.message)
    }
  }

  if (loading && !analytics) {
    return (
      <div className="max-w-4xl mx-auto py-8 text-center text-slate-600">
        Loading admin...
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto space-y-8">
      <h1 className="text-2xl font-semibold text-slate-800">{t('nav.admin')}</h1>
      {error && <p className="text-red-600 text-sm">{error}</p>}

      <section className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
        <h2 className="text-lg font-medium text-slate-800 mb-3">Anonymized analytics</h2>
        {analytics && (
          <ul className="space-y-1 text-slate-700">
            <li>Total symptom queries: {analytics.total_symptom_queries}</li>
            <li>Total feedback: {analytics.total_feedback}</li>
            <li>Average rating: {analytics.average_rating}</li>
          </ul>
        )}
      </section>

      <section className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
        <h2 className="text-lg font-medium text-slate-800 mb-3">Symptom synonyms (knowledge base)</h2>
        <form onSubmit={addSynonym} className="flex flex-wrap gap-2 mb-4">
          <input
            type="text"
            placeholder="Canonical symptom"
            value={newCanonical}
            onChange={(e) => setNewCanonical(e.target.value)}
            className="rounded border border-slate-300 px-3 py-2"
          />
          <input
            type="text"
            placeholder="Synonym"
            value={newSynonym}
            onChange={(e) => setNewSynonym(e.target.value)}
            className="rounded border border-slate-300 px-3 py-2"
          />
          <button type="submit" className="px-4 py-2 rounded bg-emerald-600 text-white text-sm">
            Add
          </button>
        </form>
        <ul className="text-sm text-slate-600 max-h-60 overflow-y-auto">
          {synonyms.map((s) => (
            <li key={s.id}>{s.canonical_symptom} → {s.synonym}</li>
          ))}
        </ul>
      </section>
    </div>
  )
}
