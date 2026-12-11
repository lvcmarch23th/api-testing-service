# API Test Plan

**Service:** demo API (`https://jsonplaceholder.typicode.com`)
**Suite:** `postman/collection.json`
**Owner:** Lê Ca
**Version:** 1.0

---

## 1. Scope

**In scope**

- Response contract of the public read endpoints
- Filter/query integrity
- The write lifecycle: create, replace, partial update, delete
- Error contract and information disclosure on 4xx
- Response hygiene: content type, cache policy, server banners

**Out of scope (phase 2)**

- Authentication and authorisation boundaries
- Rate limiting and throttling behaviour
- Load and concurrency
- Data persistence (the demo API does not persist writes)

Documenting out-of-scope items is deliberate. It stops "you did not test X"
turning into a scope argument at invoice time.

---

## 2. Approach

Five folders, run in order. Each folder has a single job.

### 01 Health & Baseline

One request. Asserts 200, JSON content type, and a latency SLA of 2000 ms
configurable per environment. Everything else depends on this passing, so it
fails fast.

### 02 Read & Filter

| Check | Why it exists |
|---|---|
| Exact key set on a single resource | Extra fields are how a contract silently changes |
| `id` matches the requested resource | Catches sloppy routing and cache mix-ups |
| Filter is actually applied server-side | An API that returns everything and lets the client filter is a data-leak waiting to happen |
| No duplicate ids in a page | Catches broken pagination and cursor logic |
| Nested `address.geo` survives | Deep nesting is where serialisers quietly drop data |
| `email` format | A format assertion that also serves as a weak PII sanity check |

### 03 Write Lifecycle

Create (201 + assigned id), full replace (PUT), partial update (PATCH), delete.
The created id is stored in a collection variable so later requests can chain
on it — the pattern you need the moment writes become stateful.

PATCH asserts untouched fields survive. Full-replace semantics leaking into
patch endpoints is a common and destructive bug.

### 04 Negative & Security

| Check | Why it exists |
|---|---|
| Unknown resource returns exactly 404 | Wrong status codes break client retry logic |
| Error body is machine-readable | An HTML error page crashes typed clients |
| No stack trace in the body | Information disclosure |
| No credential-shaped keys in payloads | Cheap, high-yield over-exposure check |
| No internal hostnames in payloads | Same |
| Server banners recorded as findings | Hygiene, reported not enforced |

### 05 Contract Lint

Invariants that apply to every endpoint. These catch more real issues per line
than the functional tests do.

---

## 3. Exit criteria

| Gate | Threshold |
|---|---|
| All hard assertions pass | 100% |
| Latency SLAs | 95th percentile under `slaMs` |
| Hygiene findings | recorded and triaged, never blocking |
| New endpoints added | must ship with at least one contract assertion |

A request with zero assertions fails `validate_collection.py`. This is the rule
that keeps a suite from rotting into a list of saved requests.

---

## 4. Environment matrix

| Environment | baseUrl | Auth | SLA |
|---|---|---|---|
| local | demo API | none | 2000 ms |
| staging | client staging | bearer | 1500 ms |
| production | client prod | bearer | 1000 ms |

Production runs are read-only. The write lifecycle folder is disabled there by
environment flag.

---

## 5. Risks and assumptions

- Demo API is stateless; persistence assertions require a stateful target.
- Rate limits on the public API are generous but real; CI uses low concurrency.
- Auth boundaries are phase 2 and are not covered by this suite.
