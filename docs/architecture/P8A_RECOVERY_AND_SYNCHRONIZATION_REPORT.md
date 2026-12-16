# P8A recovery and synchronization

The preserved worktree was on backend/p8a-commercial-infrastructure at bfeee7b7dd47e6fad097cd6b819777b184b7aa7b. Its index was empty. Eleven tracked files had modifications and eighteen files were new. The documented path/NUL/file-hash/LF procedure matched the expected 21-file digest before any edit: c0942e9da71f7df4de4637bdb85bc93b4ba439f2a81ae8fae61f6c2f9c09d1aa. Eight documentation files were outside the digest.

Local recovery commit `accb937be8720ba8f83e94991a6418a15175713d` preserves all 29 files. Local merge `cf9ca92d3d108e9798acc4ac9e3cdf0d9372278b` preserves both that parent and verified develop `1232c3033cdd60095daf9bd7dc1a78de80f099b7`. The latter contains PR #8 and the P7B closure. [Exact Foundation CI](https://github.com/opencourse2020/bizanalytic-v2/actions/runs/49765986257)

## Recovered implementation inventory

- `.env.example`
- `apps/analytics/views.py`
- `apps/commerce/__init__.py`
- `apps/commerce/admin.py`
- `apps/commerce/middleware.py`
- `apps/commerce/migrations/0001_initial.py`
- `apps/commerce/migrations/0002_commercial_integrity.py`
- `apps/commerce/migrations/0003_pin_interpretation.py`
- `apps/commerce/migrations/__init__.py`
- `apps/commerce/models.py`
- `apps/commerce/provider.py`
- `apps/commerce/services.py`
- `apps/commerce/urls.py`
- `apps/commerce/views.py`
- `apps/reports/policy.py`
- `apps/reports/services.py`
- `config/settings/base.py`
- `config/urls.py`
- `pyproject.toml`
- `tests/test_p8a_commerce.py`
- `uv.lock`

## Compatibility and reuse

| Component | Recovery assessment | Disposition |
|---|---|---|
| Offers, purchases, attempts, receipts, diagnostic uses and migrations 0001–0003 | Reusable | Retained pricing snapshots, scope triggers and immutable historical purchase pins. |
| Checkout, SDK lock, event handling, view authorization and admin | Reusable with additions | Kept test-mode session retrieval and signed settlement. Added bounded input, provider-response validation and exception reconciliation. |
| Report delivery and dashboard | Partial | Synchronous generation and history filters were reusable. Added durable Celery requests and status, preparation of a compatible local interpretation and entitlement-aware navigation. |
| Commercial tests | Reusable | Eight prior commercial tests, including PostgreSQL races. Historical full result was 315 on the earlier 307-test baseline. |
| Live policy and external provider verification | Awaiting owner decisions and isolated provider verification | Keep production disabled. See the commercial decision register. |

The report policy import/guard required a manual merge. The combined guard uses P7B private-tool availability and P8A sandbox eligibility, preserving the advanced verification gate. Shared decision, handoff and status conflicts retained both histories. Git combined settings and analytics route changes automatically. No migration number or URL namespace conflict occurred. The existing workspace owner model and P7B browser security middleware remain authoritative. Claude’s unpublished P7C work is outside this merge.

## Finalization fingerprint verification

The 21 historical files were reconstructed from accb937. Git stored normalized text. Reproducing the original bytes required CRLF in config/settings/base.py, config/urls.py and apps/commerce/migrations/0001_initial.py. All other original bytes match the Git blobs. The reconstructed digest equals the historical fingerprint. [Final acceptance](P8A_FINAL_ACCEPTANCE_REPORT.md)
