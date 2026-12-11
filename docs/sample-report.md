# API Regression — Run Report (sample)

**Target:** `https://jsonplaceholder.typicode.com`
**Commit:** demo
**Date:** 2026-12-11
**Run by:** CI (`api-tests.yml`) and locally
**Duration:** 2.1 s

---

## Summary

| Metric | Value |
|---|---|
| Requests | 11 |
| Test scripts | 22 |
| Assertions | 52 |
| Passed | **52** |
| Failed | **0** |
| Average response time | 168 ms |
| Slowest response | 304 ms |
| Report | `reports/report.html` |

**Verdict: PASS.** No contract regressions detected.

---

## Coverage by area

| Area | Requests | Assertions | Result |
|---|---|---|---|
| 01 Health & Baseline | 1 | 3 | PASS |
| 02 Read & Filter | 3 | 15 | PASS |
| 03 Write Lifecycle | 4 | 11 | PASS |
| 04 Negative & Security | 2 | 11 | PASS |
| 05 Contract Lint | 1 | 4 | PASS |
| Collection-level | — | 11 | PASS |

---

## Findings

### F-01 — Framework disclosed via `X-Powered-By` (Informational)

```
x-powered-by: Express
```

The response advertises the server framework. Low severity on its own; useful
to an attacker as a fingerprint for version-specific bugs.

**Recommendation:** strip the header at the reverse proxy.

---

### F-02 — Edge provider disclosed via `Server` (Informational)

```
Server: cloudflare
```

Reveals the CDN in front of the origin. Combined with F-01 it tells an attacker
the stack is Express behind Cloudflare, which narrows the search considerably.

**Recommendation:** normalise or remove the `Server` header at the edge.

---

### F-03 — Permissive CORS with credentials (Review suggested)

```
access-control-allow-credentials: true
vary: Origin
```

Present on the demo API. Worth an explicit review on any production API: if
`Access-Control-Allow-Origin` is ever reflected dynamically alongside
`Allow-Credentials: true`, that is a cross-origin data exposure issue, not a
hygiene one.

**Recommendation:** confirm the origin allowlist is static and narrow.

---

## Observations

- Response latency is stable; no outliers above 305 ms across the run.
- Error contract is well behaved: 404 returns an empty JSON object, not an
  HTML page. Many APIs fail this.
- Contract shape on `/posts/:id` is exactly four fields — no field creep.

---

## Not covered in this run

- Authentication / authorisation
- Rate limiting
- Persistence across restarts (target is stateless)
- Load and concurrency

These are phase 2 and are quoted separately.

---

_Report generated from `reports/newman.json`; HTML version in
`reports/report.html`._
