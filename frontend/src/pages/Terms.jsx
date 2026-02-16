import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'

export default function Terms() {
  const { t } = useTranslation()
  return (
    <div className="max-w-2xl mx-auto">
      <h1 className="text-2xl font-semibold text-slate-800 mb-4">{t('terms.title')}</h1>
      <p className="text-slate-700 whitespace-pre-wrap">{t('terms.intro')}</p>
      <div className="disclaimer-banner rounded-lg p-3 mt-4">{t('disclaimer')}</div>
      <p className="mt-4">
        <Link to="/" className="text-emerald-600 hover:underline">← {t('nav.home')}</Link>
      </p>
    </div>
  )
}
