# Bank App Test Automation

A **UI + API test-automation suite** for a small banking web app, built with
**Playwright and pytest** using the **Page Object Model**. It ships with its own
demo bank as the system under test, so the whole thing runs with one command and
nothing external.

The app has **three bugs seeded on purpose**. The suite finds them, documents
each as a bug report, and pins them with `xfail` tests — so it demonstrates real
bug-finding while keeping CI green.

> Portfolio project. The system under test is a local demo app, not a real bank —
> that keeps it self-contained, reproducible, and free of any licence/privacy
> concern (the same reasoning as testing against a disposable staging build).

![QA workflow](docs/images/workflow.svg)

## How it works (step by step)

1. **Start the app once.** A pytest fixture launches the demo bank (FastAPI) on a
   free port and waits until it answers `GET /api/health`.
2. **Reset before every test.** An autouse fixture re-seeds the app to a known
   state, so tests are independent and can run in any order or in parallel.
3. **Drive it through two layers.** API tests use an `httpx` client; UI tests use
   Playwright page objects. Both hit the same behaviour, so a bug shows up at
   whichever layer the user would meet it.
4. **Assert the right thing — including failures.** Most of QA is the error paths:
   wrong password, insufficient funds, unauthorized access, bad input.
5. **Track known bugs, don't hide them.** Where the app is wrong, the test is
   marked `xfail` and linked to a report in `docs/bug-reports/`. The suite stays
   green, the defect stays visible, and if someone fixes it the test turns
   `xpass` (a signal to remove the marker).

## Results (latest run)

```
21 passed, 6 xfailed
```

| Layer | What it checks |
| --- | --- |
| API (`tests/api`) | login, auth required, list/open accounts, transfer (funds, ownership, amount), bill pay |
| UI (`tests/ui`) | login journey, transfer updates balances, open account, bill pay — via Page Objects |

### Bugs found (documented in `docs/bug-reports/`)

| Bug | Severity | What's wrong |
| --- | --- | --- |
| [BUG-001](docs/bug-reports/BUG-001-negative-transfer-amount.md) | High | A negative/zero transfer amount is accepted and moves money the wrong way. |
| [BUG-002](docs/bug-reports/BUG-002-idor-account-access.md) | Critical | Broken access control (IDOR): any user can read any account by id. |
| [BUG-003](docs/bug-reports/BUG-003-billpay-missing-payee.md) | Medium | A bill payment with an empty payee is accepted. |

## How to run

```bash
pip install -r requirements.txt
python -m playwright install chromium     # one-time browser download
# (make install does both of the above)

make test     # full suite (UI + API)
make smoke    # fast subset
make api      # API only
make ui       # UI only
make serve    # run the demo bank at http://localhost:8000 to click around
make loadtest # Locust load test against the same app (see "Load/performance testing" below)
```

Requirements: Python 3.10+. The suite starts the app itself — no server to run
first.

## Why this approach, not the alternatives

| Decision | Chosen | Alternative | Why the alternative was not used |
| --- | --- | --- | --- |
| System under test | **own local demo app** | a public site (e.g. ParaBank) | A local app is always available, deterministic, and lets bugs be seeded on purpose; a public site is flaky and may change or forbid automation. |
| Test shape | **more API than UI** (thin pyramid) | UI-heavy | API tests are faster and far less flaky; UI tests are reserved for real user journeys. |
| UI structure | **Page Object Model** | selectors inline in tests | POM keeps selectors in one place, so a UI change is a one-file fix and tests read as intent. |
| Waiting | **Playwright auto-wait** | `time.sleep()` | Fixed sleeps are the main cause of flaky suites; auto-wait is both faster and stable. |
| Known bugs | **`xfail` + bug report** | let them fail red, or delete the test | `xfail` keeps CI green while the defect stays tracked and visible; a deleted test hides the problem. |
| Test isolation | **reset before each test** | shared state | Independent tests can run in any order and in parallel, and a failure points at one cause. |
| Load testing tool | **Locust** | k6 | Python-native like the rest of the project (no second toolchain); k6 wins for JS-first teams or Grafana Cloud reporting. |

## Load/performance testing (extension)

Functional tests (above) prove the app behaves correctly for *one* user at a
time. This extension asks a different question — does it stay correct and
responsive under *many* concurrent users? — using **Locust**, driven against
the same demo app and the same seeded accounts as the functional suite.

![Load test workflow](docs/images/loadtest-workflow.svg)

```bash
make loadtest   # starts the app, resets it, runs Locust headless, builds charts
```

`loadtest/locustfile.py` defines one user type that logs in, then repeatedly
checks accounts and transaction history (reads, weighted heaviest — the
realistic mix for a banking app) and occasionally transfers money or pays a
bill (writes). Transfer/bill-pay direction is randomized across the two
seeded accounts so balances random-walk instead of one account draining to
zero over a long run, which would turn "insufficient funds" into a
test-design artifact rather than a real load signal.

### Latest run (30 users, ramping at 5/s, 60s)

![Throughput](docs/images/loadtest-throughput.svg)
![Latency by endpoint](docs/images/loadtest-latency.svg)

0 failures across ~1,500 requests; p99 latency stays under 20ms for every
endpoint at this concurrency, on a single-process `uvicorn` instance with an
in-memory store — i.e. this finds the app's *architectural* ceiling (one
Python process, one event loop, no connection pool to saturate), not a
production capacity number. `/api/login` shows the highest p99 (~17ms) of
any endpoint, consistent with it being the one call every simulated user
makes exactly once (small sample, so one slow cold-start request moves the
tail more than it would with thousands of samples).

**Why Locust, not k6:** the rest of this project is Python end to end
(FastAPI, pytest, the API client) — Locust scripts are Python, so the load
test reuses the same mental model and could reuse fixtures if needed; k6
would add a second language and toolchain for a project this size. k6 remains
the stronger choice for a team that is JS-first or wants its CI to produce
the Grafana-native dashboards k6 Cloud offers.

## Project layout

```
bank-app-test-automation/
├── app/                 # demo bank (system under test): FastAPI + templates + store
├── pages/               # Page Object Model for the UI
├── api_client/          # httpx client for the JSON API
├── tests/
│   ├── api/             # API tests (httpx)
│   └── ui/              # UI tests (Playwright)
├── loadtest/            # Locust load test: locustfile, runner, chart builder
├── docs/
│   ├── test-plan.md     # scope, approach, entry/exit criteria, risks
│   ├── test-cases.md    # test cases + traceability to bugs
│   ├── bug-reports/     # BUG-001..003 with repro steps
│   └── loadtest/        # Locust's raw CSV/HTML output (gitignored, regenerated)
├── conftest.py          # fixtures: app server, reset, api client, base_url
└── .github/workflows/   # CI: install browser, run suite, save traces on failure
```

## Test design techniques used

Equivalence partitioning (valid/invalid login), boundary value analysis (amounts:
0, negative, over-balance), decision tables (transfer ownership × funds), and a
security check for broken access control between two users. See `docs/test-cases.md`
for the full matrix and the bug traceability.

## CI

GitHub Actions installs the Playwright browser, runs the whole suite on every
push, and uploads Playwright **traces and screenshots on failure** as an
artifact, so a red run can be debugged from the Actions tab. The load test
(above) runs in a separate, **manually-triggered** workflow
(`.github/workflows/loadtest.yml`) rather than on every push — timing results
on a shared CI runner are noisy, so it's an on-demand check, not a pass/fail
gate on commits.

## Licence

MIT (see `LICENSE`). The demo app and all data are synthetic.
