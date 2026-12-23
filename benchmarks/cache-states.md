# Cache and path states for focused trials

These definitions are frozen before a performance comparison. Record the exact state in each trial; `mode` alone is insufficient.

| State | Reset and observation |
| --- | --- |
| Browser cold | New Chrome context, no service worker, no persistent browser cache. The harness currently uses this state. |
| Browser warm | Reuse the same context and URL after first visit; separate from direct-cold trials. Not implemented in the harness yet. |
| API source | `/health` reports `data_version`; `/test/reset` returns it to 1 and `/test/version` increments it on loopback when enabled. |
| Next SSG | Built HTML stays at the build-time API version until rebuild. |
| Nuxt SSG | Same build-time rule under `prerender: true`. |
| Next ISR warm hit | A prebuilt or regenerated page response before five-second expiry. `x-nextjs-cache` can show HIT. |
| Next ISR stale/refresh | After expiry, first request can serve old HTML and trigger regeneration; poll for fresh version. |
| Nuxt SWR first request | A local Node-server cache miss generates the HTML on demand. Non-equivalent to Next's prebuilt ISR first request. |
| Nuxt SWR warm/stale | After first request, a cache hit is served; after five seconds, stale HTML is served while regeneration runs. |
| CDN cache | Not present in this local experiment. Do not infer CDN behavior. |

The frontend-to-backend path can be routed through `benchmarks/backend-proxy.mjs`, which waits a configured number of milliseconds before forwarding to the shared API. This is a delay proxy, not a packet-level network emulator. Browser CDP throttling affects browser requests, not the server's API fetch. A focused SSR request through the proxy is needed to verify that distinction. No result is claimed from the definitions alone.
