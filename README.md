# API Regression Suite — reference implementation

A complete, runnable example of what I deliver when you hire me to set up API
testing for your service. Everything here is real: the suite executes, the
report is generated, and the CI job is the same file I ship to clients.

> Demo target: `https://jsonplaceholder.typicode.com` (public sandbox API).
> Point `baseUrl` at your own environment and the same suite runs against it.

---

## What this proves

| | |
|---|---|
| Requests | 11 |
| Assertions | 52 |
| Result | 52 passed / 0 failed |
| Runtime | ~2.1 s |
| Findings | 1 hygiene issue detected on the demo API itself |

The suite is not a smoke test. It covers response contracts, filtering
integrity, the full write lifecycle, error contracts, and information
disclosure.

---

## Run it

```bash
npm install
npm run build     # regenerate collection from source
npm run lint      # verify the suite is still a suite
npm test          # run it
npm run test:report   # run it and emit reports/report.html
```

Or one command:

```bash
npm run verify
```

---

## Layout

```
postman/
  build_collection.py     collection generated from code, not hand-edited JSON
  validate_collection.py  lints the suite itself (no unasserted requests)
  collection.json         build output, committed so it diffs in review
  local.postman_environment.json
.github/workflows/
  api-tests.yml           lint -> run -> publish HTML report on every push
docs/
  test-plan.md            what is covered and why
  sample-report.md        what a client-facing result looks like
reports/                  generated, not committed in a real engagement
```

---

## Two decisions worth explaining

**The collection is generated, not hand-edited.**

Postman's UI is great for exploring and terrible for maintaining a suite over
time. A JSON blob edited by six people produces merge conflicts nobody can
resolve, and ids drift on every save. `build_collection.py` keeps the suite in
reviewable Python, and CI fails if the committed `collection.json` is stale.

**Hygiene checks report; they do not block.**

A missing `Server` header or a leaked `X-Powered-By` is a real finding, but it
should not turn the build red and train the team to ignore failures. Those
checks accumulate into a findings list that lands in the report, while genuine
contract breaks fail the build. On the demo API this immediately surfaced
`Server: cloudflare` and `X-Powered-By: Express` — both live examples of the
pattern.

---

## Adapting to a client API

1. Set `baseUrl` and `apiToken` in your environment file.
2. Replace the demo requests with the client's endpoints.
3. Keep the folder structure — health, read, write, negative, contract lint.
4. Delete the demo-specific assertions; keep the shape of them.

Auth is wired at collection level as a bearer token, so every request inherits
it. For OAuth2 clients I swap that for a pre-request token fetch that caches
into a collection variable.

---

## What I hand over

- The suite, in git, with a build step
- The CI workflow, working
- A test plan mapped to the endpoints actually covered
- A report template your team can run themselves
- A short walkthrough call so someone else can own it
