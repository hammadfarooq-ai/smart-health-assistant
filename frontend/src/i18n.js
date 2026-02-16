import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import en from './locales/en.json'
import ur from './locales/ur.json'

const resources = { en: { translation: en }, ur: { translation: ur } }

i18n.use(initReactI18next).init({
  resources,
  lng: localStorage.getItem('lang') || 'en',
  fallbackLng: 'en',
  interpolation: { escapeValue: false },
})
i18n.on('languageChanged', (lng) => localStorage.setItem('lang', lng))

export default i18n
