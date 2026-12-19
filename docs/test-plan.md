# Test Plan — Demo Bank

## 1. Objective
Verify the core banking flows of the demo app — authentication, viewing
accounts, opening an account, transferring funds and paying bills — at both the
UI and the API level, and surface any data-quality or access-control defects.

## 2. Scope
**In scope**
- Login / logout and session handling
- Account overview and balances
- Open account (type and initial deposit validation)
- Transfer funds (ownership, sufficient funds, amount validation)
- Bill pay (payee and amount validation)
- Authorization between users (one customer must not see another's data)

**Out of scope**
- Load / performance and security penetration testing
- Browser matrix beyond Chromium (the framework supports more; CI runs Chromium)
- Real payment rails, interest, statements

## 3. Approach
- **Two layers.** A thin pyramid: more API tests (fast, stable) than UI tests,
  with UI tests reserved for the real user journeys.
- **Page Object Model** for the UI, so tests read as intent and selectors live in
  one place.
- **Isolation.** The app is re-seeded to a known state before every test, so
  tests are order-independent and parallel-safe.
- **Test design techniques:** equivalence partitioning (valid/invalid login),
  boundary analysis (amounts: 0, negative, over-balance), decision tables
  (transfer ownership × funds), and a security check (IDOR between users).
- **Known bugs** are captured as `xfail` tests linked to a bug report, so the
  suite stays green while the defects remain visible and tracked.

## 4. Entry criteria
- The demo app starts and answers `GET /api/health`.
- Dependencies and the Playwright browser are installed.

## 5. Exit criteria
- All non-`xfail` tests pass in CI.
- Every open bug has a report in `docs/bug-reports/` and a linked `xfail` test.
- No `xpass` (a fixed bug must have its `xfail` removed).

## 6. Risks
- Flaky UI tests from fixed waits — mitigated by relying on Playwright auto-wait
  (no `sleep` in the suite).
- Shared state between tests — mitigated by the per-test reset.

## 7. Environment & tools
- Python, FastAPI demo app (system under test), DuckDB-free in-memory store.
- Playwright (Chromium), pytest, httpx.
- CI: GitHub Actions, running the full suite on every push with trace/screenshot
  artifacts captured on failure.
