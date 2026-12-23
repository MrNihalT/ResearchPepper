# Nuxt matched routes

Nuxt 4.7.1 uses the same API and visible workload fixture as Next.js. Routes are `/{csr|ssr|ssg|isr}/{content|catalogue|interactive}`. The `/isr` label uses Nuxt/Nitro `swr: 5` on a local Node server: it generates on first request and then serves stale content while refreshing after five seconds. This is regeneration-like caching, **not** build-time ISR or a CDN cache. Its first-request state is not equivalent to Next.js's pre-generated ISR cell; compare only explicitly matched warm-cache conditions.

Start the API before `npm run build`. Use `NITRO_HOST=127.0.0.1 NITRO_PORT=4500 npm start` for the local production server. Set `API_BASE_URL` and `NUXT_PUBLIC_API_BASE_URL` to the same API origin, default `http://127.0.0.1:4300`.
