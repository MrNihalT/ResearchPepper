export default defineNuxtConfig({
  compatibilityDate: '2026-12-23',
  devtools: { enabled: false },
  css: ['~/assets/styles.css'],
  runtimeConfig: {
    apiBase: process.env.API_BASE_URL || 'http://127.0.0.1:4300',
    public: { apiBase: process.env.NUXT_PUBLIC_API_BASE_URL || 'http://127.0.0.1:4300' }
  },
  routeRules: {
    '/csr/**': { ssr: false },
    '/ssg/content': { prerender: true },
    '/ssg/catalogue': { prerender: true },
    '/ssg/interactive': { prerender: true },
    '/isr/**': { swr: 5 }
  }
})
