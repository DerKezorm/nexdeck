import i18next from 'i18next'
import { initReactI18next } from 'react-i18next'

import { oidcVariables, oidcWording, type OidcWording } from '../vendor/nexoidc/oidc'
import oidcEn from '../vendor/nexoidc/oidc.en.json'
import en from './en.json'
import { registerTexts, type Pattern, type TextBundle } from './texts'

/**
 * English ships in the bundle; every other language is fetched when chosen.
 *
 * Adding a language means:
 * - a line in LANGUAGES, and the code in SUPPORTED in backend/app/languages.py
 *   (a guard keeps the two equal);
 * - <code>.json with every key of en.json, and a loader for it below;
 * - texts.<code>.json with every server text texts.de.json knows, translated
 *   from the English key, and a loader for it below;
 * - patterns.<code>.ts, the German patterns in texts.ts in the same order,
 *   and a loader for it below;
 * - the new tables in the lists of complete.test.ts and texts.test.ts.
 * "What's new" stays English and German; every other language shows English.
 *
 * The sign-in words (namespace `oidc`) come from the shared sign-in module, word for word in English and German
 * (`vendor/nexoidc/oidc.<code>.json`, never edited here), and from `oidc.<code>.json` beside this file for the
 * other languages. They are merged into each language as it loads, `{{app}}` filled in with nexdeck.
 */
export const LANGUAGES: Record<string, string> = {
  en: 'English',
  de: 'Deutsch',
  es: 'Español',
  fr: 'Français',
  it: 'Italiano',
  nl: 'Nederlands',
  pl: 'Polski',
  pt: 'Português (Brasil)',
  ru: 'Русский',
  zh: '简体中文',
  'zh-TW': '繁體中文（台灣）',
  ja: '日本語',
  uk: 'Українська',
}

const loaders: Record<string, () => Promise<{ default: Record<string, unknown> }>> = {
  de: () => import('./de.json'),
  es: () => import('./es.json'),
  fr: () => import('./fr.json'),
  it: () => import('./it.json'),
  nl: () => import('./nl.json'),
  pl: () => import('./pl.json'),
  pt: () => import('./pt.json'),
  ru: () => import('./ru.json'),
  zh: () => import('./zh.json'),
  'zh-TW': () => import('./zh-TW.json'),
  ja: () => import('./ja.json'),
  uk: () => import('./uk.json'),
}

/** The sign-in words of each language besides English (see above). */
const oidcLoaders: Record<string, () => Promise<{ default: unknown }>> = {
  de: () => import('../vendor/nexoidc/oidc.de.json'),
  es: () => import('./oidc.es.json'),
  fr: () => import('./oidc.fr.json'),
  it: () => import('./oidc.it.json'),
  nl: () => import('./oidc.nl.json'),
  pl: () => import('./oidc.pl.json'),
  pt: () => import('./oidc.pt.json'),
  ru: () => import('./oidc.ru.json'),
  zh: () => import('./oidc.zh.json'),
  'zh-TW': () => import('./oidc.zh-TW.json'),
  ja: () => import('./oidc.ja.json'),
  uk: () => import('./oidc.uk.json'),
}

/** A language's own words with the sign-in words merged in (nexdeck has many accounts, not one). */
export function withOidc(words: Record<string, unknown>, oidc: unknown): Record<string, unknown> {
  return { ...words, ...oidcWording(oidc as OidcWording, { singleAccount: false, invitations: false }) }
}

const textLoaders: Record<string, () => Promise<{ default: unknown }>> = {
  de: () => import('./texts.de.json'),
  es: () => import('./texts.es.json'),
  fr: () => import('./texts.fr.json'),
  it: () => import('./texts.it.json'),
  nl: () => import('./texts.nl.json'),
  pl: () => import('./texts.pl.json'),
  pt: () => import('./texts.pt.json'),
  ru: () => import('./texts.ru.json'),
  zh: () => import('./texts.zh.json'),
  'zh-TW': () => import('./texts.zh-TW.json'),
  ja: () => import('./texts.ja.json'),
  uk: () => import('./texts.uk.json'),
}

/** The phrases with numbers of each language; German's stand in texts.ts. */
const patternLoaders: Record<string, () => Promise<{ patterns: Pattern[] }>> = {
  es: () => import('./patterns.es'),
  fr: () => import('./patterns.fr'),
  it: () => import('./patterns.it'),
  nl: () => import('./patterns.nl'),
  pl: () => import('./patterns.pl'),
  pt: () => import('./patterns.pt'),
  ru: () => import('./patterns.ru'),
  zh: () => import('./patterns.zh'),
  'zh-TW': () => import('./patterns.zh-TW'),
  ja: () => import('./patterns.ja'),
  uk: () => import('./patterns.uk'),
}

void i18next.use(initReactI18next).init({
  lng: 'en',
  fallbackLng: 'en',
  resources: { en: { translation: withOidc(en, oidcEn) } },
  interpolation: { escapeValue: false, defaultVariables: oidcVariables('nexdeck') },
  returnNull: false,
})

export async function setLanguage(code: string): Promise<void> {
  const language = code in LANGUAGES ? code : 'en'
  if (!i18next.hasResourceBundle(language, 'translation') && loaders[language]) {
    const [bundle, oidc] = await Promise.all([loaders[language](), oidcLoaders[language]()])
    i18next.addResourceBundle(language, 'translation', withOidc(bundle.default, oidc.default), true, true)
    if (textLoaders[language]) {
      const [texts, patterns] = await Promise.all([textLoaders[language](), patternLoaders[language]?.()])
      registerTexts(language, texts.default as TextBundle, patterns?.patterns)
    }
  }
  await i18next.changeLanguage(language)
  document.documentElement.lang = language
  try {
    localStorage.setItem('nexdeck.language', language)
  } catch {
    // storage may be unavailable
  }
}

/** The two buttons in the top bar of an account that has not chosen others. */
export const DEFAULT_PAIR: [string, string] = ['en', 'de']

/**
 * A browser's language tag as one of nexdeck's codes: Traditional Chinese (zh-TW, zh-HK, zh-MO, any zh-Hant…)
 * is zh-TW, every other Chinese zh, every other tag its language without the region.
 */
export function languageOfTag(tag: string): string {
  const lower = (tag || '').toLowerCase()
  if (/^zh-(tw|hk|mo|hant)(-|$)/.test(lower)) return 'zh-TW'
  return lower.split('-')[0]
}

/** The first language the browser asks for that nexdeck speaks, if any. */
export function browserLanguage(): string | null {
  try {
    const asked = navigator.languages?.length ? navigator.languages : [navigator.language]
    for (const tag of asked) {
      const code = languageOfTag(tag)
      if (code in LANGUAGES) return code
    }
  } catch {
    // no navigator to ask
  }
  return null
}

export function storedLanguage(): string {
  try {
    const kept = localStorage.getItem('nexdeck.language')
    if (kept && kept in LANGUAGES) return kept
  } catch {
    // storage may be unavailable
  }
  return browserLanguage() ?? 'en'
}

/**
 * The two buttons where nobody is signed in: English, and next to it the
 * language on screen, else the browser's, else German. The language on
 * screen is always one of the two, so the way back is never hidden.
 */
export function guestPair(active: string): [string, string] {
  if (active !== 'en' && active in LANGUAGES) return ['en', active]
  const browser = browserLanguage()
  return ['en', browser && browser !== 'en' ? browser : 'de']
}

/** The account's two buttons, as long as they are two languages nexdeck speaks. */
export function accountPair(pair: readonly string[] | undefined): [string, string] {
  if (pair?.length === 2 && pair[0] !== pair[1] && pair.every((code) => code in LANGUAGES)) return [pair[0], pair[1]]
  return DEFAULT_PAIR
}

export default i18next
