# Private interpretation interface · v1

Owner-approved under P6A-C-FINAL. Temporary app-local [views](../../apps/interpretation/views.py) and [templates](../../apps/interpretation/templates/p6a/) live under /workspace/<workspace_id>/interpretations/ with the interpretation namespace.

| Route | Methods and context |
|---|---|
| history · root | GET/HEAD. workspace, jobs and analyses, independent page and analyses parameters, 20 per page |
| start · analysis/<analysis>/ | GET/POST. workspace, run and form. Choose optional executions, optional generation and mandatory confirm. A selected generation requires exactly its pinned executions. Success redirects to detail. |
| detail · runs/<pk>/ | GET/HEAD. workspace, job and local fact/source pairs. Display origin, fallback reason, section references, limitations, selection counts, omitted facts, local evidence and review link for retry. |

Require the existing active verified nonstaff owner policy, active workspace, authenticated session, escaped labels, CSRF POST and private no-store responses. Anonymous requests redirect to login. Authenticated production and foreign references return 404. Invalid selections or missing confirmation return 400. Invalid CSRF returns 403. The interface is limited to local and test environments.

States are queued, running, complete and failed. Refresh for updates. Reconfirm identical sources to retry failed or stale work. A completed fallback is reusable. Broker failure, authorization changes, busy workspace, unsupported size or processing failure yield safe codes. The private admin displays only read-only operational metadata.

P7D should show the exact source selections and coverage, preserve visible citations and qualification text, distinguish unavailable optional evidence from zero, disclose provider origin, present the functional role and validation steps, and support keyboard-accessible evidence navigation. P6B controls report assembly and future access checks. Release requires entitlement integration and approved privacy controls.
