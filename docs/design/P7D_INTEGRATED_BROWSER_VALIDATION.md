# P7D integrated browser validation

**Assignment:** P7D-CL-FINAL Stage B · Claude Code · 2026-12-24
**Tested code:** `46d8e28d657f8b4aeb1522ea5a48cadc0f4f4736` on `frontend/p7d-reports-opportunities`, which contains backend `1488ab6b97641e7a52e5158a99ea7765b63d4c53`
**Result:** 18 of 18 Playwright tests passed. No item on the owner's list of 24 is blocked.

## Suites

| Suite | Tests | Covers |
|---|---|---|
| `tests/browser_p7b.py` | 2 passed | Sign-up, sign-in, upload, mapping and retry forms in Chrome; a same-origin POST over TLS in Firefox |
| `tests/browser_p8b.py` | 1 passed | The public advisory form |
| `tests/browser_p7d.py` (Codex) | 1 passed | Paid report navigation |
| `tests/browser_p7d_frontend.py` (new) | 14 passed | Everything below |

## Environment

- The real Django application, started by the test server, with PostgreSQL 17 and Redis in containers used only for this work. All middleware is on: CSRF, authentication, workspace checks, entitlements and security headers. No header was rewritten and no check was exempted.
- Playwright 1.66.0 with installed Chrome, and Firefox for the TLS test. Any script error on a page fails the test.
- Synthetic accounts and data. Commercial access uses the existing offline sandbox: a signed synthetic webhook, no payment provider. An attempted AI provider call fails the test.

**Limits of this evidence**

- Test sessions are created on the server and given to the browser as a cookie. The sign-in form itself is tested in the P7B suite.
- Background jobs run inside the request, except in the worker test, which uses Redis and a separate Celery worker.
- Three situations are produced on purpose: a renderer error, a stalled or failed run set in the database, and a report sealed with the previous presentation revision. That report was created during the test; it is not an old production record.
- P8C owns the visible offer, so no button exists yet for a free diagnostic or a delivery. For these, and for the missing-token and altered-revision checks, a script in the open page sends the request. Chrome adds the cookies, `Origin` and `Referer` itself. All other POSTs are ordinary form submissions.
- Chrome's mobile sizes were tested, not physical phones. Safari and screen readers were not tested.

## The 24 required checks

Test names are shortened: `journey` is `test_partial_coverage_commercial_journey`, `reading` is `test_advanced_report_reading`, `guided` is `test_guided_scenario`.

| # | Check | Result | Test |
|---|---|---|---|
| 1 | Anonymous access | Sent to sign-in from preparation, status, report and PDF | journey |
| 2 | Authorized workspace | Owner completes the whole journey | journey |
| 3 | Foreign workspace rejected | 404 for pages, PDF, commercial actions, planner, and a report number placed under the other workspace | journey, infeasible and restriction |
| 4 | Free diagnostic created and viewed | Created once by POST; repeating it creates no second report; allowance then shown as used | journey |
| 5 | Authorized advanced report | Opens after payment and delivery, with every stored line present | journey |
| 6 | Unauthorized advanced report | Existing sealed report returns 404 and isn't listed before payment | journey |
| 7 | Entitlement by the offline commercial flow | Delivery refused before the signed event, granted after it | journey |
| 8 | Reversed or invalid entitlement | Bad signature 400; a refunded payment delivers nothing | reversed payment |
| 9 | PDF download | Real browser download; repeated download is byte-identical | journey |
| 10 | PDF failure and recovery | Styled 503 with no internal text; web report still opens; next attempt works | journey |
| 11 | Queued, running, failed, complete | Each state seen in the page; an open page follows the change by itself | lifecycle |
| 12 | Retry eligibility | Offered only when the server allows it; reuses the same run | lifecycle |
| 13 | Private report with partial coverage | Dataset A: 269 of 359 eligible; unavailable measures in words, no bar drawn | journey |
| 14 | Citations resolve | Every citation has its target on the page; ids are unique | journey, reading |
| 15 | Scenario validation and submission | Percent slip caught; rate outside the period refused; submitted once | guided |
| 16 | Selection kept across pages | Two lanes from two pages in one plan | guided |
| 17 | Stale review | Old tab refused with 409, altered revision with 400; saved plan unchanged | guided |
| 18 | Pinned opportunity links | Opens the original execution although a later one exists; a swapped execution returns 404 | pinned case |
| 19 | Advisory consent and isolation | Box starts empty; without consent no report is linked; a stranger's report number is refused | advisory consent |
| 20 | JavaScript turned off | Journey, diagnostic, report, planner and advisory in a browser with scripts off | journey, historical, guided |
| 21 | Real browser POSTs | Origin and referer checked on each native form POST; missing CSRF token gives 403 | all form tests |
| 22 | 375 px, tablet, desktop | No sideways page scrolling at 375, 768 and 1440 px | reading, guided |
| 23 | Keyboard and focus | Citation opened by keyboard lands below the fixed bar, takes focus, and returns to its source | reading |
| 24 | Historical reports | A report sealed with the previous presentation shows its own sections in stored order and no new blocks; its PDF still downloads | historical |

Also tested: the page follows a real Celery worker to completion; an infeasible plan shows no allocation; optimization and planner pages return 404 in commercial mode; chart bars run left and right from the zero line. The last one uses a hand-written component fixture, because the reference data has no negative month.

## Defects found and corrected

| Defect | Correction |
|---|---|
| The confirmation step named only lanes on the current page, so a customer could confirm an unnamed lane | Says "Lane on another page" and links to a longer page that names it. Variations now name their lane |
| Months that could not be compared were announced only when a bar existed on both sides | Every gap is listed under its chart |
| Raw values with 30 decimals and a 64-character id were visible on tool pages | Rounded or described, with the exact stored amount one click away |
| On a phone the offer dates split into two unlabelled rows | One labelled row |

Open items for Codex are in the [backend handoff](P7D_BACKEND_HANDOFF.md#stage-b-result). [Screenshots](P7D_FINAL_SCREENSHOT_INDEX.md)

## How to repeat

Use your own PostgreSQL and Redis. Set the connection variables named in `.env.example` and a separate `PRIVATE_ROOT`, then:

```sh
uv run --locked --with playwright==1.66.0 pytest tests/browser_p7b.py tests/browser_p8b.py tests/browser_p7d.py tests/browser_p7d_frontend.py
```

Set `P7D_SHOTS` to a folder to save the screenshots. The Firefox test needs `playwright install firefox`. Playwright is not in the lock file, and hosted CI does not run these suites.
