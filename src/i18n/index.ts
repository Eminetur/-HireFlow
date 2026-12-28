import { createI18n } from 'vue-i18n'
import turkish from './locales/tr.json'
import english from './locales/gb.json'

const savedLocale = typeof localStorage !== 'undefined' ? localStorage.getItem('hireflow_locale') : null

export default createI18n({
  legacy: false,
  locale: savedLocale === 'gb' ? 'gb' : 'tr',
  fallbackLocale: 'gb',
  messages: {
    tr: turkish,
    gb: english,
  },
})
