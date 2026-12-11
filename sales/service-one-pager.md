# API Test Suite Setup — service description

**One line:** I turn your API into a tested contract, wired into CI, in two weeks.

---

## The problem you already know

Your API works. Nobody can prove it still works after the next deploy. So:

- Someone clicks through the app before releasing
- A field gets renamed, a mobile client breaks in production
- A response starts returning an HTML error page and the app shows a white screen
- Nobody notices the API now leaks an internal hostname in error messages

The fix is not a testing framework. It is a suite that runs on every pull
request and fails loudly, owned by someone who has to look at it.

---

## What you get

| Deliverable | Detail |
|---|---|
| **Regression suite** | Postman collection covering contracts, filtering, write lifecycle, error contracts |
| **CI integration** | GitHub Actions (or your CI) running on every push and nightly |
| **Contract lint** | Fails the build if a request ships with no assertions |
| **HTML report** | Self-serve artifact your team can read without me |
| **Test plan** | Scope, coverage map, exit criteria, explicit out-of-scope list |
| **Handover call** | 45 minutes, so someone else can own it |

The suite is generated from source, committed to your repository, and reviewed
in pull requests. You are not renting a black box.

---

## Packages

### Starter — 3,000,000 VND (~$120)

- Up to 15 endpoints
- Contracts + error contracts
- CI workflow
- Test plan
- 1 revision round

**Best for:** a single service, small team, needs the safety net now.

### Standard — 6,000,000 VND (~$240)

- Up to 40 endpoints
- Everything in Starter
- Write lifecycle with state chaining
- Hygiene and information-disclosure findings
- CI on push + nightly
- 2 revision rounds

**Best for:** the common case. Most APIs land here.

### Retainer — 4,000,000 VND/month (~$160)

- Suite stays green, I fix it when the API moves
- New endpoints covered within 3 working days
- Monthly report
- Priority Slack/email

**Best for:** teams shipping weekly who do not want to think about this.

---

## Why me

- I test APIs for a living, including authentication flows (OAuth2, OIDC,
  WebAuthn/Passkey) that most QA suites get wrong.
- The suite is code, not clicks — reviewable, diffable, reproducible.
- I write up what I find. You get a report, not just a green checkmark.

---

## Timeline

| Day | Milestone |
|---|---|
| 1 | Access + endpoint inventory |
| 2–3 | Health, read, contract coverage landed |
| 4–6 | Write lifecycle, negative tests |
| 7 | CI wired, first report delivered |
| 8–10 | Findings triage, revisions |
| 11–14 | Handover, buffer |

Two weeks, one engineer, no meetings beyond two calls.

---

## What I need from you

- Read access to one environment (staging preferred)
- A test account if auth is involved
- 30 minutes with whoever knows the endpoints best
- Repository write access, or a place to hand over the files

---

## Not included

- Penetration testing (I do that separately, under a different agreement)
- Load and performance testing
- Mobile client testing
- Fixing the bugs the suite finds — those go to your team, though I will
  prioritise and explain them
