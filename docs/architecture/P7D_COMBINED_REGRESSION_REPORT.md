# P7D combined regression evidence

The independent local run used the combined worktree, locked dependencies, local PostgreSQL and private test resources. Hosted Foundation runs the full default suite on Linux with PostgreSQL 17 and Redis. The browser modules require a separate local invocation.

| Check | Actual result and scope |
|---|---|
| Full local PostgreSQL suite | `uv run --locked --env-file .env pytest -q --tb=short` ran all 551 tests. Initially 550 passed and one failed in 278.90 s. A synthetic carrier label produced a 3,273-point comparison row. The renderer now splits the label across continuation rows and prints the measures once. |
| PDF correction | Four focused PDF/reference tests passed in 10.10 s after correcting the long row. The A/B candidates were regenerated after the final heading adjustment. Both matched the archived analytical documents except for the export identifier. |
| Local Playwright | Ran `tests/browser_p7b.py`, `tests/browser_p8b.py`, `tests/browser_p7d.py` and `tests/browser_p7d_frontend.py` together under the locked environment using Playwright. Initially 13 passed, five failed in 157.55 s. The old assertion required the global citation sequence of the previous reading order. |
| Browser follow-up | The assertion now compares every citation in order **within its original section**, plus overall executive and analytical section ordering. All five affected cases and two guided scenario cases passed in 61.67 s. Together the two runs verify all 18 distinct browser cases. |
| Real workflows | Actual routes cover same-origin CSRF POST over TLS, private workspace isolation, partial/complete commercial journeys, reversal and denial, diagnostic/advanced boundaries, PDF failure, signed scenario review and pinned opportunity navigation. JavaScript-disabled journeys, 375/768/1440 px report views and worker-driven status are exercised. |
| Database, lock and worker | Locked environment, Django system check, migration drift and applied migration checks passed. A real Redis-backed Celery worker returned SUCCESS/ok. Ruff lint and format checks passed. |
| Historical and synthetic exports | Existing historical report byte checks and public sample digest checks are exercised in the full suite. Each revision-4 JSON round-trips to deterministic PDF bytes. The renderer failure tests preserve the HTML report and applicable response status. |
| Visual and link inspection | A/B retain all sealed facts, projections and reference targets. Inspected all 61 rendered pages at contact-sheet scale. Both outlines group the entries correctly. The 337 internal PDF links resolve in bounds. [Before/after images](../samples/p7d-review-2/visual-review/) |

The full hosted implementation run passed 551 tests in 180.12 seconds and logged `Redis worker postrun SUCCESS ok`. After the final “All lanes” label correction, both actual-route guided scenarios passed in 26.48 seconds. A direct Django template check covered both an off-page directional label and the network-wide capacity label.

To reproduce the browser check, use the dedicated test database and installed Playwright browsers in the development environment, then run:

```powershell
uv run --locked --with playwright==1.66.0 --env-file .env python -m pytest -q tests/browser_p7b.py tests/browser_p8b.py tests/browser_p7d.py tests/browser_p7d_frontend.py --tb=short
```

[Foundation run for the combined implementation](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/51620320411) · [Branch verification history](https://github.com/opencourse2020/bizanalytic-v2/actions?query=branch%3Aintegration%2Fp7d-commercial-report)
