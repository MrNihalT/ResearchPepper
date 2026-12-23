# Shared deterministic API

Run with Node.js 24.22.1:

```sh
cd apps/api
npm run seed
npm test
ALLOW_TEST_MUTATION=1 npm start
```

The API binds to `127.0.0.1:4300` by default. `HOST` and `PORT` can override this. The `/health` response and `X-Fixture-SHA256` header expose the canonical fixture hash. `?delay_ms=0..2000` adds controlled response delay to each endpoint. `/api/calibration?bytes=1..524288` returns a deterministic binary payload for network-profile checks. All responses use `Cache-Control: no-store` so frontend cache behavior can be studied separately. `POST /test/version` and `/test/reset` work only when `ALLOW_TEST_MUTATION=1` and the request comes from loopback. The version change modifies the article title only; the canonical fixture remains unchanged. No persistent storage or concurrent mutation protocol exists yet.

This is a synthetic product fixture, not a production commerce service. The JSON file is generated from `src/seed.js`; its canonical hash is computed before pretty printing. Check hash equality before relying on results.
