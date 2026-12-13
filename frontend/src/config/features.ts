const raw = import.meta.env.VITE_ENABLE_THEME_ROUTES
const isDev = import.meta.env.DEV
const host = typeof window === 'undefined' ? '' : window.location.hostname
const isVercelPreview =
  host.endsWith('.vercel.app') && host !== 'jabar-tumbuh.vercel.app'

/**
 * Theme routes are enabled explicitly in Preview and by default during local
 * development. Production must set this to "false" until each page is approved.
 * The hostname fallback keeps Vercel Preview usable even before the Preview
 * environment variable is added in the dashboard.
 */
export const THEME_ROUTES_ENABLED =
  raw === 'true' || (raw !== 'false' && (isDev || isVercelPreview))
