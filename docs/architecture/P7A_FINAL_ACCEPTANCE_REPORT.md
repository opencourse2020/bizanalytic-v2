# P7A final acceptance evidence

## Owner-authorized finalization

The owner approved F11–F13 and P7A-F1–F3 and authorized F4–F6 subject to combined regression, actual-route browser verification and hosted CI. Codex implemented the bounded public template and browser checks under the owner's explicit assignment. The historical F7 pair is retained in `docs/samples/p6b-v1/B/`. New public delivery uses `docs/samples/p6b-v2/B/`. Both feature freezes remain active. Production activation, indexing enablement and subsequent phases remain separate decisions.

The template renders the canonical title, subtitle, scope, sections and entries in order. Each citation resolves to its supplied page-local target. An unavailable pair suppresses all report content and the download link. The approved JSON SHA-256 is `74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7`. The verified browser download is 121,811 bytes with SHA-256 `29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54`.

Actual-route checks used Edge, Django’s project URLconf and an ephemeral PostgreSQL database with a synthetic authenticated session. All 44 page visits across 375, 768, 1280 and 1440 px returned 200, with no horizontal overflow, console errors or uncaught page exceptions. Every canonical entry title and line was present, and all 106 citation links resolved to unique DOM targets. Keyboard activation followed an evidence link. With JavaScript disabled the pricing navigation, report and internal link worked. The authenticated homepage exposed workspace/logout controls and the public report text matched the anonymous response. All checked public pages retained noindex protections.

[Current sample screenshot](evidence/p7a-revision-3/sample-report-1440.png) · [Current mobile homepage](evidence/p7a-revision-3/homepage-375.png) · [Numeric branch CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49118623352)

The full combined PostgreSQL suite passed **307 tests in 109.84 seconds**. Ruff lint and formatting passed (145 files), Django system checks passed and migration checks found no drift or pending migrations.

P7A-F6 integrates verified branch revision `1f4f8da7a2ee0a2e272b8f6a194103e142b9fc64` into develop. The owner-approved corrected public sample passed the combined suite and actual-route browser verification. The separate numerical, frontend and F7 history is retained. [Combined hosted CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49170007215)

## Historical pre-approval findings


**Blocked pending frontend completion evidence and owner sample disposition.** The owner reports P7A-CL-FINAL complete. The latest available published code still renders the pending template. No later final implementation, attributable final author, final commit, publication or exact-final CI run could be established from the registered worktrees, available refs, sample-template history or retained evidence package.

## Revisions and ownership

| Checkout / remote | Verified state |
|---|---|
| Integration review worktree | `C:/Users/akaab/.codex/worktrees/p7a-public-integration/bizanalytic-v2`, detached HEAD `dc89638198546d025847474ebba3dd3f236ec5bb`, identical to local and remote `integration/p7a-public-website`. Clean before this reconciliation. This report, screenshots and status/handoff edits are local. |
| Frontend | `D:/django/bizanalytic-v2-frontend`, local and remote `frontend/p7a-public-website` at `d8db3a0eec5d8d8a721f958166a04a0b8bc68616`. Untracked local design/preview/deck and Claude configuration files. The available sample template history ends at `f2a332b`. Claude completed the earlier frontend checkpoint. |
| Backend | `D:/django/bizanalytic-v2-backend`, `codex/p6b-numeric` at `0196dc70eaa116e2affd8b7a4e9947a154e17397`. Tracked edits and untracked numeric code, tests, documents and candidate artifacts. No published numeric branch found. Codex implemented the numeric change and earlier P7A adapter. |
| Develop | `D:/django/bizanalytic-v2`, local and remote `develop` at `0196dc70eaa116e2affd8b7a4e9947a154e17397`. Retains the earlier untracked consolidated owner review. |

The published combined backend checkpoint passed **282 tests in 121.25 seconds locally and 282 in 58.73 seconds in hosted CI**, including PostgreSQL regression coverage. Its hosted worker check passed. These results apply to the exact integration SHA above. There is no verified combined final-frontend or numeric-plus-P7A regression result. [Integration CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49111211289) · [Earlier frontend CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49023182564) · [Develop CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49059832484)

## Numerical presentation and artifact identity

Revision 3 uses `D:/django/bizanalytic-v2-backend/apps/reports/numbers.py` at report assembly. Earlier pinned revision-2 and unversioned snapshots retain their saved labels. Historical recorded results were 37 focused tests passed in 29.35 seconds and 255 PostgreSQL regressions passed in 136.46 seconds. The correction tests compared persisted analytical, optimization, opportunity and interpretation evidence before and after assembly. Both datasets reproduced their historical PDFs from the sealed documents. No report or sample was regenerated for this reconciliation.

| Dataset B asset | SHA-256 |
|---|---|
| F7 JSON | `ead36e875a8c69e3f7e4de71cbdf4ce14f29e905c06272cf35a63eb75fd995a1` |
| F7 PDF | `ae26815b93d4f949771f02f08f54d15f50d7a10687d552e77992a82a7d06a147` |
| Revision 3 candidate JSON | `74d716d7b3d7403b664d6c0c02c9ae577c463f5c5bde9fee54deb0343e66b1b7` |
| Revision 3 candidate PDF | `29bc532a2c6546eeb1cc9fb548d7e55597cc8d5657e86d3005cd0b8670daeb54` |

The original files are `docs/samples/p6b-v1/B/report.json` and `report.pdf` on the integration checkout. The corrected files are `D:/django/bizanalytic-v2-backend/docs/samples/p6b-numeric-candidate/B/report.json` and `D:/django/bizanalytic-v2-backend/docs/samples/p6b-numeric-candidate/B/report.pdf`. Both candidate hashes were read directly. The corrected PDF is **35 pages, 121,811 bytes** and matches the owner's supplied digest. Prior correction verification matched all 1,498 JSON text items against PDF text, 133 unique anchors and 106 resolved internal links. All 22 sections, 234 entries, evidence relationships, financial classifications and coverage populations were retained. The 16 excess-precision occurrences fell to zero. Recorded F11–F13 supplementary decisions were not found. Owner review of the PDF alone does not establish those approvals.

## Actual routes and browser evidence

Codex ran headless Edge against a loopback Django WSGI server on the published integration tree using the project URLconf and checked-in static files. Direct GET of `/sample-report/download.pdf` returned HTTP 200, `application/pdf`, **121,714 bytes**, with the original F7 PDF digest above. The adapter supplies the F7 JSON plus the download URL. The actual HTML showed **“The sample report is being prepared”**, with zero PDF links and no F11 anchor. Neither set of numbers is visible on that page.

| Check | Evidence and limits |
|---|---|
| Desktop/mobile navigation and layout | Direct navigation to all 11 public HTML pages available without a published article returned 200 at 375×812, 768×1024, 1280×900 and 1440×900. All 44 visits had zero horizontal overflow and no captured console errors or page exceptions. |
| No JavaScript and keyboard | With JavaScript disabled, the homepage Pricing link navigated to `/pricing/`. First Tab focused “Skip to main content”. A full keyboard journey and no-JavaScript walkthrough of every page remain unverified on real routes. |
| Indexing and privacy | All 44 visits returned the noindex header and noindex,nofollow meta directive. Existing actual-route regression tests cover draft restrictions, sitemap exclusions, anonymous and authenticated CTAs, private route compatibility, approved-pair identity and failure handling. This browser run used anonymous visitors only. |
| Sample, references and download | Direct download verified. The page provides no rendered evidence links or download CTA to exercise. Authenticated browser CTAs, complete accessibility/navigation checks and a browser privacy review of a rendered sample have no located final sign-off. |
| Historical evidence | Claude’s earlier completion report explicitly used a preview URLconf for viewport, navigation and presentation checks. The screenshots below are fresh real-route evidence from Codex. They do not establish that Claude ran P7A-CL-FINAL. |

[Actual sample page at 1440 px](evidence/p7a-final/sample-report-1440.png) · [Actual homepage at 375 px](evidence/p7a-final/homepage-375.png)

## Decisions and proposed integration

1. Obtain the missing frontend checkout, commit or review evidence from Claude or the owner. Compare it against the published integration branch before considering any further implementation.
2. Record the owner's explicit disposition of F11–F13, including the exact pair authorized for public delivery and any publication authority. Retain F7 until an explicit replacement decision. Keep historical artifacts and revision pins available.
3. Reconcile the authorized changes on a review branch. Confirm the visible sample, all local evidence targets, visible PDF link and downloaded bytes agree with the approved pair. Complete authenticated, keyboard, mobile, no-JavaScript and privacy checks on real routes.
4. Run the full combined PostgreSQL suite and hosted CI for that exact revision. Present the SHA, CI and browser evidence for owner acceptance before promotion to develop. No merge or deployment was performed.
