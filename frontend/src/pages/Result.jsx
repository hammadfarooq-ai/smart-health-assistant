import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend } from 'chart.js'
import { Bar } from 'react-chartjs-2'
import { submitFeedback } from '../api/client'

ChartJS.register(CategoryScale, LinearScale, BarElement, Title, Tooltip, Legend)

const TRIAGE_LABELS = { self_care: 'result.self_care', see_gp: 'result.see_gp', urgent_care: 'result.urgent_care' }

export default function Result() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const [feedbackSent, setFeedbackSent] = useState(false)
  const [rating, setRating] = useState(0)

  const raw = useMemo(() => {
    try {
      return JSON.parse(sessionStorage.getItem('lastResult') || 'null')
    } catch {
      return null
    }
  }, [])

  const sendFeedback = async () => {
    if (rating < 1 || rating > 5) return
    try {
      await submitFeedback(rating, null, null)
      setFeedbackSent(true)
    } catch {}
  }

  if (!raw) {
    return (
      <div className="text-center py-8">
        <p className="text-slate-600">No result to show. Submit symptoms from the home page.</p>
        <button onClick={() => navigate('/')} className="mt-4 text-emerald-600 underline">Go home</button>
      </div>
    )
  }

  const explanation = raw.explanation || {}
  const fi = explanation.feature_importance || []
  const chartData = useMemo(() => ({
    labels: fi.slice(0, 8).map((x) => x.name),
    datasets: [{ label: 'Importance', data: fi.slice(0, 8).map((x) => x.value), backgroundColor: 'rgba(5, 150, 105, 0.6)' }],
  }), [fi])

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      <div className="disclaimer-banner rounded-lg p-3">{raw.disclaimer || t('disclaimer')}</div>

      <section>
        <h2 className="text-lg font-semibold text-slate-800 mb-2">{t('result.likelyConditions')}</h2>
        <ul className="space-y-2">
          {(raw.top_conditions || []).map((c, i) => (
            <li key={i} className="flex justify-between items-center rounded-lg bg-slate-100 px-4 py-2">
              <span>{c.condition}</span>
              <span className="text-emerald-700 font-medium">{Math.round(c.confidence * 100)}%</span>
            </li>
          ))}
        </ul>
      </section>

      <section className="flex flex-wrap gap-4">
        <div>
          <span className="text-slate-500 text-sm">{t('result.triage')}: </span>
          <span className="font-medium">{t(TRIAGE_LABELS[raw.triage_level] || raw.triage_level)}</span>
        </div>
        {raw.specialist && (
          <div>
            <span className="text-slate-500 text-sm">{t('result.specialist')}: </span>
            <span className="font-medium">{raw.specialist}</span>
          </div>
        )}
      </section>

      {(raw.guidance_bullets?.length > 0) && (
        <section>
          <h2 className="text-lg font-semibold text-slate-800 mb-2">{t('result.guidance')}</h2>
          <ul className="list-disc list-inside space-y-1 text-slate-700">
            {raw.guidance_bullets.map((g, i) => <li key={i}>{g}</li>)}
          </ul>
        </section>
      )}

      {(raw.red_flags?.length > 0) && (
        <section>
          <h2 className="text-lg font-semibold text-amber-800 mb-2">{t('result.redFlags')}</h2>
          <ul className="list-disc list-inside space-y-1 text-amber-800">
            {raw.red_flags.map((f, i) => <li key={i}>{f}</li>)}
          </ul>
        </section>
      )}

      <section>
        <h2 className="text-lg font-semibold text-slate-800 mb-2">{t('result.explainability')}</h2>
        {explanation.rationale && <p className="text-slate-700 mb-2">{explanation.rationale}</p>}
        {(explanation.top_contributing_symptoms?.length > 0) && (
          <p className="text-sm text-slate-600 mb-2">
            {t('result.contributingSymptoms')}: {explanation.top_contributing_symptoms.join(', ')}
          </p>
        )}
        {chartData.labels.length > 0 && (
          <div className="h-64 mt-2">
            <Bar data={chartData} options={{ responsive: true, maintainAspectRatio: false }} />
          </div>
        )}
      </section>

      {!feedbackSent && (
        <section className="border-t pt-4">
          <p className="text-sm text-slate-600 mb-2">{t('feedback.title')}</p>
          <div className="flex gap-2 items-center">
            {[1, 2, 3, 4, 5].map((n) => (
              <button key={n} type="button" onClick={() => setRating(n)} className={`w-10 h-10 rounded-full border-2 ${rating === n ? 'border-emerald-600 bg-emerald-50' : 'border-slate-300'}`}>{n}</button>
            ))}
            <button type="button" onClick={sendFeedback} disabled={rating < 1} className="ml-2 px-4 py-2 rounded bg-slate-700 text-white text-sm disabled:opacity-50">{t('feedback.submit')}</button>
          </div>
        </section>
      )}

      <button onClick={() => navigate('/')} className="text-emerald-600 underline">Back to home</button>
    </div>
  )
}
