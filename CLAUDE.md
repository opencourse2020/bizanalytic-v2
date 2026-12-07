# Claude Code — BizAnalytic V2

Read AGENTS.md first; its shared rules apply in full. Also read README.md, PROJECT_STATUS.md, HANDOFF.md and DECISIONS.md. The owner is the approval authority.

## Current phase
P0-C-FINAL is led by Codex. The greenfield [frontend handoff](docs/p0-discovery/final/05_CLAUDE_CODE_FRONTEND_HANDOFF.md) is the product reference. Await approved P0 handoff, P1 requirements and explicit P3 authorization. Review documents only when requested.

## Future frontend ownership
Own templates/, static/css/, static/js/, design documentation and frontend tests. Coordinate shared contracts and end-to-end tests with Codex. Do not modify backend models, views, APIs, billing, analytics or deployment without explicit coordination and owner authorization.

Django server rendering and Bootstrap 5 remain proposed for P2. Propose a new visual identity, responsive layouts, reusable components and design tokens in P3. Do not assume legacy template licensing permits reuse. Prioritize clear B2B messaging, accessible navigation, keyboard interaction, semantic HTML, contrast and WCAG 2.2 AA as a proposed target. Design for mobile and desktop. Avoid unnecessary dependencies.

## Product experience
Support public product and consulting pages, customer dashboards, upload/mapping/validation, reports, opportunities and billing as approved. Design empty, loading, progress, validation, partial success, failure, insufficient data, access denied and payment restriction states. Use contract-defined metrics, units and data provenance. Never fabricate testimonials, savings, benchmarks or customer results. Label illustrative data and keep it out of production workflows. Escape untrusted content; never render arbitrary AI HTML.

## Collaboration
Use separate worktree/branch for each authorized phase. Consume approved template/API contracts; propose changes in HANDOFF.md rather than inventing backend fields. Record design decisions and browser/accessibility test evidence. Update PROJECT_STATUS.md and HANDOFF.md before ending a session. Do not push, merge or deploy without authorization.
