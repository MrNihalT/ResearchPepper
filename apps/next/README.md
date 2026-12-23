# Next.js matched routes

This app uses Next.js 16.4.6 and React 19.3.1. Start the shared API before building; static and ISR routes fetch it during `next build`.

```sh
cd apps/api && ALLOW_TEST_MUTATION=1 npm start
# In another terminal:
cd apps/next && npm ci && npm run build && npm start
```

Routes are `/{csr|ssr|ssg|isr}/{content|catalogue|interactive}`. CSR returns a loading shell and fetches in the browser. SSR fetches per request. SSG fetches at build time. ISR is configured for five-second revalidation. These are implementation intentions until production HTML and freshness tests pass. The interactive workload pre-renders shared product content in SSR/SSG/ISR but keeps per-user cart state in the browser.

Set `API_BASE_URL` for server/build fetching and `NEXT_PUBLIC_API_BASE_URL` at build time for browser fetching; both default to `http://127.0.0.1:4300`. Keep the two values pointed at the same API and record them in run metadata.
