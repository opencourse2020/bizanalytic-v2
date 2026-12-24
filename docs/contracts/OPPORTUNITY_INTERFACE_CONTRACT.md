# Private opportunity review · v1

Owner-approved under P5D-C-FINAL. Temporary app-local Django pages under `/workspace/<workspace_id>/opportunities/` use namespace `opportunities`. All contexts include workspace. [Routes](../../apps/opportunities/urls.py) and [views](../../apps/opportunities/views.py).

| Name and suffix | Methods and context |
|---|---|
| history · empty suffix | GET. jobs and analyses are independent pages of 20 using page and analyses parameters. |
| start · analysis/<analysis>/ | GET or POST. analysis and form. Select zero to four completed executions for the same analysis, optional terms confirmation and optional integer service minimum and dependency maximum in basis points. Blank targets remain unknown. Success redirects to detail. |
| detail · runs/<pk>/ | GET. job and items, a page of 20 with current review status. Display execution state, failure, outcomes, signed scenario assessments, adjustments, full count, unavailable aggregate and prioritized links. |
| finding · runs/<pk>/<finding>/ | GET. job, item, status, latest 20 events and form. Show financial basis, scope, evidence, assumptions, limitations, validation and overlap links. |
| review · runs/<pk>/<finding>/review/ | POST status new, reviewed or dismissed. Append an event and redirect to finding. Latest primary key wins. Preserve all earlier events. |

GET views also support HEAD. Anonymous access redirects to login. Require an active, verified, non-staff customer without closure request owning the active workspace. Enforce ownership through analysis, READY dataset version, optional scenarios, generation and finding. Missing or unauthorized resources and non-local/non-test environments return 404 for authenticated users. Invalid forms return 400, missing CSRF returns 403, unsupported methods return 405. Use private no-store responses, automatic escaping and CSRF on all writes.

Queued requests become running then complete or failed. Refresh to check progress. Identical completed or active requests are reused. Resubmit a failed request or a request stalled for five minutes to rotate the attempt token. Safe failure codes are queue_unavailable, authorization_changed, unsupported_size and processing_failure. Reduce scope on unsupported size. Empty completed results are valid.

P7D must retain the [evidence semantics](OPPORTUNITY_EVIDENCE_CONTRACT.md), provide clear scenario selection and target units, preserve unknown values and show all pages, limitations and overlap warnings. Display customer labels as text only. Review is neither approval nor realized benefit. Production remains disabled pending approved reporting and entitlements. Shared templates and frontend assets remain unchanged.

## P7D future requirement · Open supporting optimization evidence

The owner approved exact-case and return navigation for P7D. The existing optimization:detail accepts workspace_id and execution pk. Case focus and return navigation are future interface work.

1. Resolve opportunities:finding with the authorized workspace, generation pk and finding ID. Offer “View supporting optimization” only for a modeled finding with a validated [private case reference](OPPORTUNITY_EVIDENCE_CONTRACT.md).
2. Resolve the pinned completed execution through the same owner's authorized analysis. Require matching workspace, dataset version, analysis, execution ID, scenario signature, input reference, versions and case index. For OPP-08 verify the cohort belongs to that case. Derive the destination from the stored reference, never a browser-supplied replacement execution.
3. Reverse optimization:detail for that workspace and execution. Proposed query `?case=0` selects the base, with 1 through N selecting variations in original order. Reauthorize on the destination and check bounds. Focus the selected case with readiness, solver outcome, baseline status, assumptions and signed comparison visible. Keep the opportunity classification visible on return. Build the return link from the authorized generation and finding IDs using opportunities:finding. Do not accept arbitrary return URLs.
4. Hide links for non-modeled findings. If the source is missing, incompatible or inaccessible, withhold navigation and show a generic unavailable state to an authorized finding reader. Unauthorized direct requests return 404. Never open the latest execution, silently default an invalid case to base, rerun a model or mutate evidence. Keep private labels, signatures and assumptions out of URLs.

## P7D presentation and execution navigation

The authorized finding view supplies presentation.amount_display, net_display, classification_label, coverage_display, value_rows and overlap_rows. Labels use the central numerical formatter and preserve amount basis and overlap qualifications.

case_navigation is null for findings without a scenario. Otherwise the backend verifies the exact execution/signature against the immutable generation pins and finding references, resolves that authorized execution and checks the case index. It supplies execution, case_index, url, return_url and classification_label. The optimization detail accepts generation and finding identifiers, rechecks those relationships and supplies the same navigation. It never accepts an arbitrary return URL. Standalone navigation remains unavailable in commercial sandbox mode. Financial classifications retain their existing meaning.
