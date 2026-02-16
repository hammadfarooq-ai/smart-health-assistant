import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { analyzeSymptoms, voiceAnalyze } from '../api/client'

export default function Home() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const [text, setText] = useState('')
  const [age, setAge] = useState('')
  const [sex, setSex] = useState('')
  const [duration, setDuration] = useState('')
  const [severity, setSeverity] = useState('')
  const [riskFlags, setRiskFlags] = useState('')
  const [loading, setLoading] = useState(false)
  const [recording, setRecording] = useState(false)
  const [error, setError] = useState('')
  const [mediaRecorder, setMediaRecorder] = useState(null)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (text.trim().length < 5) {
      setError(t('errors.minLength'))
      return
    }
    setLoading(true)
    try {
      const payload = {
        symptom_text: text.trim(),
        age: age ? parseInt(age, 10) : undefined,
        sex: sex || undefined,
        duration_days: duration ? parseInt(duration, 10) : undefined,
        severity: severity ? parseInt(severity, 10) : undefined,
        risk_flags: riskFlags ? riskFlags.split(',').map(s => s.trim()).filter(Boolean) : undefined,
      }
      const result = await analyzeSymptoms(payload)
      sessionStorage.setItem('lastResult', JSON.stringify(result))
      navigate('/result')
    } catch (err) {
      setError(err.message || 'Request failed')
    } finally {
      setLoading(false)
    }
  }

  const startRecording = () => {
    setError('')
    navigator.mediaDevices.getUserMedia({ audio: true })
      .then((stream) => {
        const mr = new MediaRecorder(stream)
        const chunks = []
        mr.ondataavailable = (e) => e.data.size && chunks.push(e.data)
        mr.onstop = async () => {
          stream.getTracks().forEach(track => track.stop())
          const blob = new Blob(chunks, { type: 'audio/webm' })
          const form = new FormData()
          form.append('file', blob, 'audio.webm')
          setLoading(true)
          try {
            const { result } = await voiceAnalyze(form)
            sessionStorage.setItem('lastResult', JSON.stringify(result))
            navigate('/result')
          } catch (err) {
            setError(err.message || 'Voice analysis failed')
          } finally {
            setLoading(false)
          }
        }
        mr.start()
        setMediaRecorder(mr)
        setRecording(true)
      })
      .catch(() => setError('Microphone access denied'))
  }

  const stopRecording = () => {
    if (mediaRecorder && mediaRecorder.state !== 'inactive') {
      mediaRecorder.stop()
      setMediaRecorder(null)
      setRecording(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-2xl font-semibold text-slate-800 mb-4">{t('home.title')}</h1>
      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <textarea
            value={text}
            onChange={(e) => setText(e.target.value)}
            placeholder={t('home.placeholder')}
            className="w-full rounded-lg border border-slate-300 p-3 min-h-[120px] focus:ring-2 focus:ring-emerald-500 focus:border-emerald-500"
            maxLength={500}
          />
          <p className="text-xs text-slate-500 mt-1">{text.length}/500</p>
        </div>
        <div className="grid grid-cols-2 gap-3 text-sm">
          <input type="number" placeholder={t('home.age')} value={age} onChange={(e) => setAge(e.target.value)} className="rounded border border-slate-300 px-3 py-2" min={0} max={120} />
          <input type="text" placeholder={t('home.sex')} value={sex} onChange={(e) => setSex(e.target.value)} className="rounded border border-slate-300 px-3 py-2" />
          <input type="number" placeholder={t('home.duration')} value={duration} onChange={(e) => setDuration(e.target.value)} className="rounded border border-slate-300 px-3 py-2" min={0} />
          <input type="number" placeholder={t('home.severity')} value={severity} onChange={(e) => setSeverity(e.target.value)} className="rounded border border-slate-300 px-3 py-2" min={1} max={5} />
        </div>
        <input type="text" placeholder={t('home.riskFlags')} value={riskFlags} onChange={(e) => setRiskFlags(e.target.value)} className="w-full rounded border border-slate-300 px-3 py-2 text-sm" />
        {error && <p className="text-red-600 text-sm">{error}</p>}
        <div className="flex flex-wrap gap-3">
          <button type="submit" disabled={loading} className="px-6 py-2 rounded-lg bg-emerald-600 text-white font-medium hover:bg-emerald-700 disabled:opacity-50">
            {loading ? '...' : t('home.submit')}
          </button>
          {!recording ? (
            <button type="button" onClick={startRecording} disabled={loading} className="px-6 py-2 rounded-lg bg-slate-600 text-white font-medium hover:bg-slate-700 disabled:opacity-50">
              {t('home.voiceRecord')}
            </button>
          ) : (
            <button type="button" onClick={stopRecording} className="px-6 py-2 rounded-lg bg-red-600 text-white font-medium hover:bg-red-700">
              {t('home.voiceStop')}
            </button>
          )}
        </div>
      </form>
    </div>
  )
}
