import { useTranslation } from 'react-i18next'
import { Link } from 'react-router-dom'
import { useAuth } from '../hooks/useAuth'
import { useEffect } from 'react'

export default function Layout({ children }) {
  const { t, i18n } = useTranslation()
  const { token, user, logout } = useAuth()

  const isRtl = i18n.language === 'ur'
  useEffect(() => {
    document.documentElement.dir = isRtl ? 'rtl' : 'ltr'
    document.documentElement.lang = i18n.language
  }, [i18n.language, isRtl])

  return (
    <div className="min-h-screen flex flex-col">
      <header className="bg-emerald-700 text-white shadow">
        <div className="container mx-auto px-4 py-3 flex flex-wrap items-center justify-between gap-2">
          <Link to="/" className="font-bold text-lg">
            {t('appName')}
          </Link>
          <nav className="flex items-center gap-4">
            <Link to="/" className="hover:underline">{t('nav.home')}</Link>
            {token && (
              <Link to="/history" className="hover:underline">{t('nav.history')}</Link>
            )}
            {user?.role === 'admin' && (
              <Link to="/admin" className="hover:underline">{t('nav.admin')}</Link>
            )}
            <button
              type="button"
              onClick={() => i18n.changeLanguage(i18n.language === 'en' ? 'ur' : 'en')}
              className="px-2 py-1 rounded bg-white/20 text-sm"
            >
              {i18n.language === 'en' ? 'اردو' : 'EN'}
            </button>
            {token ? (
              <button onClick={logout} className="hover:underline">{t('nav.logout')}</button>
            ) : (
              <>
                <Link to="/login" className="hover:underline">{t('nav.login')}</Link>
                <Link to="/register" className="hover:underline">{t('nav.register')}</Link>
              </>
            )}
          </nav>
        </div>
      </header>

      <div className="disclaimer-banner">
        {t('disclaimer')}
      </div>

      <main className="flex-1 container mx-auto px-4 py-6">
        {children}
      </main>
      <footer className="border-t border-slate-200 py-4 mt-auto">
        <div className="container mx-auto px-4 flex justify-center gap-6 text-sm text-slate-500">
          <Link to="/terms" className="hover:text-slate-700">{t('footer.terms')}</Link>
          <Link to="/privacy" className="hover:text-slate-700">{t('footer.privacy')}</Link>
        </div>
      </footer>
    </div>
  )
}
