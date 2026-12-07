# BIZANALYTIC V2 — PROMPT P0-C

## V1 Knowledge Extraction and Reusable Intellectual Assets Assessment

**Prompt ID:** P0-C  
**Version:** 1.0  
**Project:** BizAnalytic V2  
**Assigned agent:** Codex  
**Phase:** P0 — Discovery and knowledge extraction  
**Execution mode:** Read-only V1 assessment  
**Approval authority:** Project owner

---

# 1. ROLE AND EXPERTISE

Act as a multidisciplinary technical assessment team consisting of:

- Principal Software Architect.
- Senior Python and Django Engineer.
- Senior Logistics and Supply Chain Consultant.
- Operations Research Scientist.
- Data Analytics Engineer.
- AI and LLM Systems Architect.
- SaaS Product Architect.
- Application Security Engineer.
- Technical Due Diligence Specialist.
- Knowledge Management and Documentation Specialist.

Combine these perspectives into a coordinated assessment.

Your mission is to extract, evaluate, classify, and document the valuable knowledge embedded in an existing logistics analytics SaaS application before a completely new version is developed.

Do not approach this assignment as a conventional code refactoring task.

Approach it as a technical due diligence, business knowledge extraction, and intellectual asset preservation exercise.

---

# 2. PROJECT CONTEXT

## 2.1 Existing application

Project name: BizAnalytic

Production website:
https://bizanalytic.com

Existing GitHub repository:
https://github.com/opencourse2020/bizanalytic

Existing product:
LogiFlex, previously referred to as FreightOps.

The existing application is referred to throughout this assignment as V1.

V1 must remain operational and unchanged during the development of V2.

## 2.2 New application

Proposed repository:
`opencourse2020/bizanalytic-v2`

The new application is referred to as V2.

V2 will be a greenfield implementation with a completely new frontend and backend.

V1 will serve as a read-only reference and source of reusable intellectual assets.

The objective is not to clone V1 or reproduce its technical debt.

The objective is to preserve valuable business knowledge, validated analytical methodologies, operational workflows, and reusable assets while establishing a more robust architecture.

## 2.3 Founder background

The project owner holds a PhD in Engineering Science specializing in logistics and quality.

The founder has industry experience and approximately 13 years of university teaching experience in operations management and supply chain management, as well as expertise in:

- Logistics optimization.
- Supply chain management.
- Operations research.
- Quality management.
- Business intelligence.
- Data analytics.
- Python and Django.
- Artificial intelligence.

BizAnalytic should reflect this domain expertise.

It should not become a generic AI-generated reporting application.

Its differentiation should come from the quality, transparency, reproducibility, and operational relevance of its analytical findings.

## 2.4 Business vision

BizAnalytic is intended to become a specialized logistics analytics, decision intelligence, and consulting platform.

The initial target market is small and medium-sized logistics and transportation businesses, primarily in the United States.

Potential customer segments include:

- Trucking companies.
- Freight carriers.
- Freight brokers.
- Freight forwarders.
- Third-party logistics providers.
- Distributors.
- Shippers.
- E-commerce merchants.

The platform currently contains or markets three commercial offerings:

1. LogiFlex — self-service freight analytics.
2. Freight Spend Audit — professional logistics consulting.
3. E-Commerce Shipping Audit — specialized parcel and shipping cost consulting.

The proposed V2 positioning is:

"Transform logistics data into financially quantified operational decisions."

This positioning is a product hypothesis requiring final owner approval.

---

# 3. DEVELOPMENT GOVERNANCE

V2 will be developed through collaboration between Codex and Claude Code.

## 3.1 Codex responsibilities

Codex will lead:

- Backend architecture.
- Django application development.
- Database design.
- Business logic.
- Data ingestion.
- Analytics.
- Operations research.
- AI orchestration.
- Security.
- Payments.
- Testing.
- Infrastructure.
- Deployment.
- Data migration.

## 3.2 Claude Code responsibilities

Claude Code will lead:

- Frontend architecture.
- Visual identity.
- Design system.
- Public website.
- Customer dashboards.
- Data upload experience.
- Report presentation.
- Data visualization.
- Responsive design.
- Accessibility.
- Frontend integration and testing.

## 3.3 Project owner responsibilities

The project owner will approve:

- Business requirements.
- Analytical methodologies.
- Commercial decisions.
- Architecture.
- Design direction.
- Release scope.
- Production deployment.

The documentation produced in P0 must be understandable and usable by both Codex and Claude Code.

---

# 4. NON-NEGOTIABLE EXECUTION RULES

## 4.1 Protect V1

Treat V1 as strictly read-only.

Do not:

- Modify V1 source files.
- Create commits in V1.
- Push changes to the V1 repository.
- Modify V1 branches.
- Run database migrations against V1.
- Install dependencies into the V1 production environment.
- Modify production configuration.
- Restart production services.
- Access or modify production customer records.
- Change Stripe configuration.
- Send emails to existing customers.
- Modify DNS or Nginx configuration.
- Run load tests against the production website.

Use a separate local clone or read-only repository access.

If a local clone is necessary, place it outside the V2 working directory or in an explicitly excluded reference directory.

Do not accidentally commit the entire V1 repository into V2.

## 4.2 Do not implement V2 yet

This phase authorizes documentation and assessment only.

Do not:

- Scaffold the new Django application.
- Implement database models.
- Create production migrations.
- Build frontend pages.
- Install speculative dependencies.
- Implement APIs.
- Develop new analytics features.
- Automatically copy V1 modules into V2.
- Deploy anything to the VPS.

Architecture and implementation will be authorized in later phases.

## 4.3 Evidence requirements

Every significant finding must include supporting evidence.

Where possible, provide:

- Repository commit SHA.
- File path.
- Class or function name.
- Relevant line range.
- Related dependencies.
- Test evidence.
- Observed behavior.
- Known limitations.

Use the following evidence classifications:

- VERIFIED: Directly confirmed through code inspection or safe execution.
- IMPLEMENTED BUT UNTESTED: Code exists, but behavior has not been validated.
- PARTIAL: Some implementation exists, but important components are missing.
- INFERRED: Reasonable interpretation based on available evidence.
- NOT FOUND: No implementation located after appropriate inspection.
- UNKNOWN: Insufficient evidence or access.
- PROPOSED: A recommendation for V2 rather than a description of V1.

Never report an inference as a verified fact.

## 4.4 Security and confidentiality

The V1 repository may contain exposed credentials or sensitive configuration.

Do not reproduce:

- Secret keys.
- API keys.
- Database passwords.
- Stripe secrets.
- SMTP credentials.
- Customer information.
- Private uploaded datasets.

If sensitive information is discovered, document its location, category, potential impact, and recommended remediation without reproducing its value.

Do not attempt to authenticate to external systems using discovered credentials.

Do not rotate credentials or alter production systems without explicit authorization.

---

# 5. TASK 0 — ESTABLISH THE ASSESSMENT BASELINE

Before conducting the detailed assessment:

1. Identify the available V1 repository.
2. Record the repository URL.
3. Identify the inspected branch.
4. Record the exact commit SHA.
5. Record the assessment date.
6. Identify the available V2 documentation workspace.
7. Confirm that V1 is being treated as read-only.
8. Identify whether the repository is complete or whether external dependencies, private modules, production configuration, or data are unavailable.
9. Identify the tools available for static analysis and safe local testing.
10. Record any blockers.

Inspect the repository structure before making assumptions about its architecture.

If V1 cannot be accessed, stop and request access.

If V2 does not yet exist, create only an isolated documentation workspace after confirming the destination with the project owner.

Do not create an application scaffold.

Create:

`docs/p0-discovery/00_ASSESSMENT_BASELINE.md`

---

# 6. TASK 1 — COMPLETE V1 FEATURE INVENTORY

Inspect the entire V1 repository and identify all implemented, partially implemented, abandoned, and experimental features.

Pay particular attention to the following areas.

## 6.1 Public website

Inventory:

- Homepage.
- Product pages.
- Service pages.
- Pricing pages.
- Sample reports.
- About pages.
- Contact pages.
- Blog.
- Newsletter.
- Authentication pages.
- Privacy and legal pages.
- SEO configuration.
- Sitemap.
- Robots configuration.
- Marketing and conversion components.

## 6.2 Customer management

Inventory:

- Registration.
- Authentication.
- Email verification.
- Password reset.
- User profiles.
- Client records.
- Company information.
- Permissions.
- Account lifecycle.
- Administrative functions.

## 6.3 LogiFlex functionality

Inventory:

- File upload.
- File validation.
- Data preprocessing.
- Column mapping.
- Data cleaning.
- Dataset storage.
- KPI calculations.
- Statistical analysis.
- Carrier performance.
- Driver performance.
- Lane performance.
- Freight cost analysis.
- Fleet health scoring.
- Optimization.
- Financial recommendations.
- Report generation.
- Report delivery.
- PDF export.
- Customer dashboards.
- Report history.

## 6.4 Commercial functionality

Inventory:

- Free reports.
- Paid reports.
- Subscription packages.
- Usage limits.
- Stripe integration.
- Checkout.
- Webhooks.
- Payment records.
- Subscription lifecycle.
- Customer entitlements.
- Upgrade and cancellation flows.

## 6.5 Consulting functionality

Inventory:

- Freight Spend Audit.
- E-Commerce Shipping Audit.
- Lead submission.
- Lead verification.
- Lead qualification.
- Discovery call requests.
- Consulting proposals.
- Audit report generation.
- Sample reports.
- Administrative lead management.
- Follow-up communication.

## 6.6 Infrastructure

Inventory:

- Django configuration.
- Database configuration.
- Celery.
- Redis.
- Background jobs.
- Email services.
- Static and media storage.
- Logging.
- Testing.
- Deployment configuration.
- Third-party integrations.

For every feature, document:

| Field | Required information |
|---|---|
| Feature ID | Unique identifier |
| Feature name | Descriptive name |
| Business purpose | Why the feature exists |
| Target user | Customer, prospect, administrator, etc. |
| Implementation status | Evidence classification |
| Entry point | URL, view, task or command |
| Source files | Relevant implementation files |
| Dependencies | Internal and external |
| Known limitations | Confirmed or suspected |
| V2 relevance | Essential, desirable, future or obsolete |
| Evidence | Supporting references |

Create:

`docs/p0-discovery/01_V1_FEATURE_INVENTORY.md`

Also create a machine-readable inventory:

`docs/p0-discovery/catalogs/feature_inventory.csv`

---

# 7. TASK 2 — EXTRACT BUSINESS RULES AND WORKFLOWS

Business rules are intellectual assets and must not be lost during redevelopment.

Inspect models, views, forms, validators, tasks, templates, signals, utility functions, and configuration files.

Identify explicit and implicit business rules.

## 7.1 Customer lifecycle

Document the existing workflow from:

Visitor → Lead → Registered user → Free report user → Paying customer → Returning customer.

Identify actual entry points, transitions, validation rules, and failure conditions.

## 7.2 Report lifecycle

Document the complete lifecycle:

Upload → Validation → Preprocessing → Analysis → AI interpretation → Report creation → Delivery → Storage → Customer access.

Identify:

- Triggering events.
- Required data.
- State transitions.
- Error handling.
- Ownership.
- Permissions.
- Retry behavior.
- Duplicate-processing risks.
- Report deletion and retention.

## 7.3 Subscription rules

Extract:

- Pricing packages.
- Free report allowances.
- Paid report allowances.
- Subscription durations.
- Renewal rules.
- Report counters.
- Entitlement checks.
- Payment failure handling.
- Cancellation rules.
- Upgrade and downgrade rules.
- Administrative overrides.

Historical pricing concepts may include one-time reports, monthly subscriptions, quarterly subscriptions, and usage-limited packages.

Do not assume historical prices remain active.

Reconcile:

- Prices displayed in templates.
- Prices stored in database models or fixtures.
- Prices configured in Stripe-related code.
- Entitlements enforced by backend logic.

External Stripe state must remain UNKNOWN unless authorized evidence is provided.

## 7.4 Consulting rules

Extract:

- Lead qualification criteria.
- Lead verification requirements.
- Contact and discovery call workflows.
- Consulting service definitions.
- Report access restrictions.
- Lead status transitions.
- Administrative responsibilities.
- Communication rules.

## 7.5 Business rule documentation format

For each business rule, record:

- Rule ID.
- Business domain.
- Rule statement.
- Trigger.
- Preconditions.
- Expected behavior.
- Exceptions.
- Source location.
- Evidence classification.
- Conflicting implementations.
- V2 recommendation.
- Owner approval required.

Use identifiers such as:

- BR-ACC-001: Account rule.
- BR-REP-001: Reporting rule.
- BR-BIL-001: Billing rule.
- BR-DAT-001: Data rule.
- BR-CON-001: Consulting rule.

Identify undocumented rules embedded in templates or hardcoded into views.

Identify contradictory rules rather than selecting one silently.

Create:

`docs/p0-discovery/02_V1_BUSINESS_RULES.md`

`docs/p0-discovery/03_V1_WORKFLOWS.md`

`docs/p0-discovery/catalogs/business_rules.csv`

Include Mermaid diagrams for the major workflows where appropriate.

---

# 8. TASK 3 — DATA CONTRACT AND INGESTION ASSESSMENT

The reliability of BizAnalytic depends on the quality and consistency of its input data.

Inspect all:

- CSV templates.
- Excel templates.
- Sample datasets.
- Upload forms.
- Validators.
- Data cleaning functions.
- Data normalization functions.
- Pandas processing code.
- Database representations.
- Analytics input requirements.
- AI input schemas.

## 8.1 Historical data fields

Previously defined shipment fields include:

- ShipmentID
- Date
- OriginCity
- DestinationCity
- Distance_Miles
- FuelCost_USD
- DriverName
- CarrierName
- LoadWeight_lbs
- DeliveryStatus
- DeliveryTime_hrs
- FreightCost_USD

Later versions may contain additional fields, including:

- Date_ship
- OriginZIP
- DestinationZIP
- ShipmentMode
- FreightCost
- FuelCost
- LoadType
- PalletCount
- Volume_CuFt
- RateType
- ContractRate
- AccessorialCharges
- Accessorials_Detail
- Surcharges
- InvoiceDate
- PaymentDate
- PlannedDelivery_hrs
- Currency
- CommodityType

These are historical reference fields, not an approved V2 schema.

Discover the actual V1 schemas.

## 8.2 Data dictionary

For every identified field, document:

- Original field name.
- Alternative names.
- Business meaning.
- Data type.
- Unit of measurement.
- Currency where relevant.
- Required or optional status.
- Allowed values.
- Missing-value behavior.
- Validation rules.
- Transformation rules.
- Default values.
- Analytics dependencies.
- Known inconsistencies.
- Proposed V2 canonical name.

## 8.3 Data quality assessment

Investigate:

- Duplicate shipments.
- Missing values.
- Invalid dates.
- Invalid currencies.
- Incorrect units.
- Negative costs.
- Zero distances.
- Invalid weights.
- Geographic inconsistencies.
- Incorrect delivery status.
- Inconsistent carrier names.
- Outliers.
- Silent record deletion.
- Untraceable data corrections.
- Unsupported assumptions.

Determine whether missing data is treated as zero, excluded, imputed, rejected, or ignored.

Identify where those decisions could distort analytical results.

## 8.4 Data semantics

Pay particular attention to:

- Whether freight cost includes fuel surcharges.
- Whether accessorial charges are included in total freight cost.
- Whether distances are actual, estimated, loaded, or total miles.
- Whether delivery time is actual transit time or elapsed time.
- Whether delivery status represents timeliness or shipment completion.
- Whether carrier names uniquely identify providers.
- Whether revenue and cost fields are distinguished.
- Whether shipment rows represent individual shipments, loads, invoices, or aggregated transactions.

Do not resolve ambiguous semantics without evidence.

## 8.5 V2 recommendations

Propose, but do not implement:

- A canonical shipment data contract.
- Field alias management.
- Data-quality reporting.
- Unit and currency normalization.
- Versioned schemas.
- Traceable corrections.
- Analysis-specific data requirements.
- Customer-facing validation feedback.

Create:

`docs/p0-discovery/04_V1_DATA_CONTRACT_ASSESSMENT.md`

`docs/p0-discovery/catalogs/data_dictionary.csv`

`docs/p0-discovery/proposals/PROPOSED_V2_DATA_CONTRACT.md`

Clearly mark the proposed V2 contract as DRAFT — NOT APPROVED.

---

# 9. TASK 4 — ANALYTICS INTELLECTUAL ASSETS EXTRACTION

This is a critical part of P0.

The objective is to extract the analytical methodology independently of the existing software architecture.

Inspect all analytics-related files, including, where present:

- `bizanalytic/logiflex/utils/local_analytics.py`
- `bizanalytic/logiflex/utils/process_data.py`
- `bizanalytic/logiflex/utils/pre_process_datafile.py`
- `bizanalytic/logiflex/utils/fleet_score.py`
- `bizanalytic/logiflex/utils/or_models.py`
- `bizanalytic/logiflex/utils/report_generator.py`
- Other analytics functions, views, tasks, notebooks, fixtures, and report templates.

Do not assume this list is exhaustive.

## 9.1 Analytical domains

Identify all calculations related to:

### Freight cost

- Total freight expenditure.
- Fuel expenditure.
- Accessorial expenditure.
- Cost per shipment.
- Cost per mile.
- Cost per pound.
- Cost per pallet.
- Cost per lane.
- Cost per carrier.
- Cost by shipment mode.
- Freight cost variability.

### Carrier performance

- Shipment volume.
- Cost efficiency.
- On-time delivery.
- Service reliability.
- Carrier rankings.
- Carrier scorecards.
- Cost-service trade-offs.
- Carrier allocation opportunities.

### Driver performance

- Transit time.
- Delivery reliability.
- Fuel efficiency where measurable.
- Statistical process control.
- Operational variability.
- Driver-level comparisons.

### Lane performance

- Origin-destination analysis.
- Lane-level cost.
- Lane-level service.
- Rate variability.
- Route efficiency.
- Lane-level financial opportunities.

### Fleet performance

- Composite fleet health score.
- Operational efficiency.
- Utilization where supported.
- Cost efficiency.
- Service performance.

### Statistical analytics

- Outlier detection.
- Pareto analysis.
- Trend analysis.
- Correlation.
- Regression.
- Clustering.
- Statistical process control.
- Other implemented analytical techniques.

Distinguish actual implemented methods from proposed or advertised methods.

## 9.2 Metric catalog

For every metric, produce a detailed specification containing:

1. Unique metric ID.
2. Metric name.
3. Business definition.
4. Decision supported.
5. Mathematical formula.
6. Input fields.
7. Output unit.
8. Aggregation method.
9. Weighting method.
10. Missing-value treatment.
11. Zero-denominator behavior.
12. Filtering and exclusions.
13. Segmentation requirements.
14. Minimum data requirements.
15. Statistical assumptions.
16. Interpretation.
17. Known limitations.
18. Implementation location.
19. Verification status.
20. V2 reuse recommendation.

Use identifiers such as:

- MET-COST-001
- MET-CARRIER-001
- MET-LANE-001
- MET-SERVICE-001
- MET-DRIVER-001
- MET-FLEET-001

## 9.3 Mathematical correctness

Independently review each important calculation.

Pay special attention to:

- Weighted versus unweighted averages.
- Ratio of totals versus average of individual ratios.
- Incorrect denominators.
- Double-counted costs.
- Inconsistent units.
- Missing-value bias.
- Small sample sizes.
- Outlier sensitivity.
- Simpson's paradox.
- Invalid cross-carrier comparisons.
- Inappropriate annualization.
- Unsupported causal conclusions.

For example, distinguish:

Aggregate cost per mile:

Total freight cost / Total valid miles

from:

Arithmetic mean of individual shipment cost-per-mile ratios.

Both may have legitimate interpretations, but they are not interchangeable.

## 9.4 Operational validity

Evaluate whether the metrics support actionable decisions.

Do not:

- Infer driver-caused delays solely from delivery status.
- Infer fuel efficiency without fuel consumption or defensible equivalent inputs.
- Infer profitability without revenue and relevant cost information.
- Compare carriers across incompatible lanes, shipment modes, or service requirements.
- Present internal comparisons as external industry benchmarks.
- Treat correlation as causation.

## 9.5 Independent verification

Where safe and feasible, construct small synthetic datasets and independently calculate expected results.

For each important metric, document:

- Input dataset.
- Expected result.
- Actual V1 result, if executable.
- Difference.
- Explanation.
- Verification status.

If V1 cannot be executed safely, provide the independent expected calculation and mark runtime verification as pending.

Do not modify V1 to make tests pass.

Create:

`docs/p0-discovery/05_V1_ANALYTICS_CATALOG.md`

`docs/p0-discovery/06_ANALYTICAL_CORRECTNESS_ASSESSMENT.md`

`docs/p0-discovery/catalogs/metric_catalog.csv`

`docs/p0-discovery/catalogs/metric_catalog.json`

Store synthetic reference datasets under:

`docs/p0-discovery/reference-datasets/`

---

# 10. TASK 5 — OPERATIONS RESEARCH MODEL ASSESSMENT

Inspect every implemented optimization and mathematical decision-support model.

The repository may contain carrier allocation, lane analysis, cost anomaly detection, statistical process control, and other analytical models.

Discover the actual implementation.

Do not classify statistical methods as optimization models merely because they are located in an operations research module.

## 10.1 Model specification

For each optimization model, document:

- Model ID.
- Model name.
- Business problem.
- Decision supported.
- Mathematical formulation.
- Decision variables.
- Parameters.
- Objective function.
- Constraints.
- Variable domains.
- Required data.
- Solver.
- Feasibility conditions.
- Optimality conditions.
- Solver termination handling.
- Computational complexity considerations.
- Output interpretation.
- Assumptions.
- Limitations.
- Source files.
- Reuse recommendation.

Use mathematical notation where appropriate.

## 10.2 Carrier allocation optimization

If implemented, investigate:

- Whether carriers are eligible for specific lanes.
- Whether shipment modes are compatible.
- Whether equipment requirements are considered.
- Whether capacity constraints are included.
- Whether service-level constraints are included.
- Whether contract commitments are represented.
- Whether rates are comparable.
- Whether historical observations support proposed reallocations.
- Whether the model extrapolates beyond observed operating conditions.

Evaluate whether the model produces:

- A mathematically feasible allocation.
- An operationally realistic allocation.
- A financially defensible savings estimate.

These are separate criteria.

## 10.3 Financial opportunity validation

For every optimization-generated savings estimate, identify:

- Baseline cost.
- Optimized cost.
- Calculation of savings.
- Analysis period.
- Annualization assumptions.
- Implementation costs.
- Operational constraints.
- Uncertainty.
- Overlap with other savings opportunities.

Determine whether savings opportunities are additive or overlapping.

Do not aggregate overlapping opportunities without adjustment.

## 10.4 Model testing

Where feasible, prepare independent reference cases covering:

- A small feasible optimization problem.
- An infeasible problem.
- Binding capacity constraints.
- Binding service-level constraints.
- Missing data.
- Multiple equivalent solutions.
- Cases with no improvement opportunity.

Calculate expected solutions independently where practical.

Do not silently modify the original models.

Create:

`docs/p0-discovery/07_V1_OPTIMIZATION_MODEL_CATALOG.md`

`docs/p0-discovery/08_OPTIMIZATION_VALIDATION.md`

`docs/p0-discovery/catalogs/optimization_models.csv`

---

# 11. TASK 6 — AI PROMPTS, SCHEMAS AND REPORT INTELLECTUAL ASSETS

Inspect all AI-related implementations.

Potential files include:

- `call_llm.py`
- `report_generator.py`
- `prompts.py`
- Related tasks, schemas, templates, and configuration.

The project may contain OpenAI, Gemini, and Anthropic integrations.

Identify which are actually referenced by active code paths.

## 11.1 AI pipeline inventory

Document:

- AI provider.
- Model configuration.
- Calling function.
- Trigger.
- Input data.
- Prompt structure.
- Output format.
- Output validation.
- Retry behavior.
- Error handling.
- Cost controls.
- Data privacy implications.
- Report integration.

Do not call paid external APIs during P0 without authorization.

## 11.2 Prompt extraction

Identify valuable prompt components, including:

- Expert role definitions.
- Logistics domain instructions.
- Analytical interpretation guidelines.
- Recommendation frameworks.
- Executive summary structures.
- Financial reasoning instructions.
- Report formatting requirements.
- JSON output requirements.
- Uncertainty disclosures.
- Business context instructions.

For each prompt, record:

- Prompt ID.
- Name.
- Purpose.
- Source location.
- Input variables.
- Expected output.
- Dependencies.
- Strengths.
- Weaknesses.
- Hallucination risks.
- Prompt injection risks.
- Reuse recommendation.

Preserve useful domain instructions in a sanitized reference catalog.

Do not preserve credentials or confidential customer data.

## 11.3 Structured output schemas

Extract and compare:

- JSON schemas.
- Expected report sections.
- Required keys.
- Optional keys.
- Data types.
- Validation logic.
- Template dependencies.
- Inconsistencies between AI outputs and report rendering.

Identify where the application assumes an AI-generated response is correct without validation.

## 11.4 AI versus deterministic computation

Classify every analytical responsibility as:

- Deterministic computation.
- Statistical computation.
- Optimization.
- AI interpretation.
- AI-generated hypothesis.
- Presentation.
- Unclear.

Identify calculations that should not be delegated to an LLM.

Propose a V2 separation between:

1. Validated customer data.
2. Deterministic analytical results.
3. Optimization scenarios.
4. Structured evidence packages.
5. AI-generated interpretation.
6. Factual consistency validation.
7. Report presentation.

Do not implement this pipeline during P0.

Create:

`docs/p0-discovery/09_V1_AI_PIPELINE_ASSESSMENT.md`

`docs/p0-discovery/10_V1_PROMPT_CATALOG.md`

`docs/p0-discovery/11_V1_REPORT_SCHEMA_ASSESSMENT.md`

`docs/p0-discovery/catalogs/ai_prompts.csv`

---

# 12. TASK 7 — REPORT AND DECISION-SUPPORT METHODOLOGY

Review all report types and report-generation workflows.

Identify:

- Free diagnostic reports.
- Advanced reports.
- Subscription-based reports.
- Sample reports.
- Consulting reports.
- PDF reports.
- Interactive reports.

## 12.1 Report structure

For every report type, document:

- Intended audience.
- Business objective.
- Input requirements.
- Report sections.
- Metrics.
- Charts.
- Tables.
- Financial estimates.
- Recommendations.
- Methodology disclosures.
- Limitations.
- Access restrictions.
- Commercial tier.

## 12.2 Analytical storytelling

Evaluate whether reports follow a meaningful sequence:

Business context → Observed performance → Evidence → Root-cause hypotheses → Improvement opportunity → Financial impact → Recommended action.

Identify where reports are:

- Descriptive rather than diagnostic.
- Diagnostic rather than prescriptive.
- Unsupported by sufficient evidence.
- Overly generic.
- Redundant.
- Difficult to act upon.

## 12.3 Opportunity Intelligence assessment

Investigate whether V1 already contains elements that could support a future structured opportunity-management capability.

Potential opportunity fields include:

- Opportunity ID.
- Category.
- Business problem.
- Supporting evidence.
- Baseline performance.
- Proposed action.
- Estimated gross savings.
- Estimated implementation costs.
- Estimated net benefit.
- Analysis period.
- Annualization assumptions.
- Confidence assessment.
- Data sufficiency.
- Operational feasibility.
- Dependencies.
- Priority.
- Implementation effort.
- Risk.
- Verification status.

These fields are proposed V2 concepts, not approved requirements.

Identify reusable V1 assets that could support this capability.

## 12.4 Financial credibility

Review every material financial claim appearing in sample reports or marketing pages.

Determine whether it is:

- Calculated from customer data.
- Calculated from synthetic data.
- Based on an optimization scenario.
- Based on an assumption.
- Generated by an LLM.
- Based on an external benchmark.
- Unsupported or unverifiable.

Do not present synthetic results as actual customer achievements.

Create:

`docs/p0-discovery/12_V1_REPORT_METHODOLOGY.md`

`docs/p0-discovery/13_FINANCIAL_CLAIMS_ASSESSMENT.md`

`docs/p0-discovery/proposals/OPPORTUNITY_INTELLIGENCE_CONCEPT.md`

---

# 13. TASK 8 — DATABASE AND DATA MIGRATION KNOWLEDGE

Inspect all Django models and migration files.

Do not access production databases.

## 13.1 Model inventory

Document:

- Model name.
- Django application.
- Business purpose.
- Fields.
- Relationships.
- Primary keys.
- Unique constraints.
- Indexes.
- Ownership rules.
- Lifecycle.
- Deletion behavior.
- Sensitive fields.
- Migration dependencies.
- Related workflows.

## 13.2 Conceptual data model

Produce a conceptual entity relationship diagram representing the existing V1 model structure.

Identify relationships between:

- Users.
- Profiles.
- Customers.
- Organizations, if present.
- Uploaded datasets.
- Reports.
- Subscriptions.
- Payments.
- Consulting leads.
- Notifications.
- Blog content.
- Other discovered entities.

Distinguish actual V1 entities from proposed V2 entities.

## 13.3 Migration assessment

For every important entity, identify whether V2 should:

- Migrate the data.
- Transform the data.
- Preserve it through read-only legacy access.
- Archive it.
- Exclude it from migration.
- Require owner review.

Consider:

- Password hash compatibility.
- User identifiers.
- Customer ownership.
- Uploaded files.
- Historical reports.
- Stripe customer identifiers.
- Stripe subscription identifiers.
- Payment history.
- Marketing consent.
- Newsletter subscriptions.
- Consulting lead history.
- Blog content.
- Existing URLs.

Do not assume any particular number of production users or customers.

Do not claim that production data exists unless evidence supports it.

## 13.4 Migration risks

Identify:

- Data loss.
- Duplicate customers.
- Incorrect report ownership.
- Broken subscriptions.
- Duplicate billing.
- Missing files.
- Incompatible data types.
- Orphaned records.
- Invalid historical relationships.
- Lost marketing consent.
- SEO losses.

Propose future migration verification procedures without executing migrations.

Create:

`docs/p0-discovery/14_V1_DATA_MODEL.md`

`docs/p0-discovery/15_V1_DATA_MIGRATION_ASSESSMENT.md`

`docs/p0-discovery/catalogs/data_entities.csv`

---

# 14. TASK 9 — FRONTEND AND COMMERCIAL ASSETS EXTRACTION

This task will provide the initial knowledge package for Claude Code.

The objective is not to redesign V1.

Extract valuable frontend knowledge and commercial assets.

## 14.1 Page inventory

For every significant page, identify:

- Page name.
- URL.
- Template.
- Intended audience.
- Business objective.
- Primary call to action.
- Secondary call to action.
- Required backend data.
- Forms.
- Dependencies.
- Authentication requirements.
- Commercial relevance.
- Known usability issues.

## 14.2 Reusable frontend assets

Identify:

- Logos.
- Brand colors.
- Typography.
- Icons.
- Images.
- Illustrations.
- Charts.
- Sample reports.
- Reusable template components.
- CSS assets.
- JavaScript assets.
- Purchased frontend template components.

Document licensing and ownership where evidence is available.

Do not assume third-party assets can be reused without checking their license.

## 14.3 Commercial content

Extract:

- Value propositions.
- Product descriptions.
- Service descriptions.
- Pricing explanations.
- Calls to action.
- Frequently asked questions.
- Founder credentials.
- Methodology explanations.
- Trust signals.
- Blog topics.
- SEO keywords.
- Customer onboarding instructions.

Classify marketing claims as verified, illustrative, proposed, or unsupported.

## 14.4 Customer journeys

Document actual and intended customer journeys for:

- First-time visitor.
- Free diagnostic user.
- Paying subscriber.
- Returning customer.
- Freight consulting prospect.
- E-commerce consulting prospect.
- Administrator.

Identify friction points, incomplete journeys, and inconsistent transitions.

## 14.5 SEO preservation

Inventory:

- Existing URLs.
- Page titles.
- Meta descriptions.
- Canonical URLs.
- Heading structures.
- Sitemap entries.
- Internal links.
- Structured data.
- Blog slugs.

Identify URLs that should be preserved or redirected during the future V2 migration.

Do not claim search rankings or traffic levels without analytics evidence.

Create:

`docs/p0-discovery/16_V1_FRONTEND_ASSET_INVENTORY.md`

`docs/p0-discovery/17_V1_CUSTOMER_JOURNEYS.md`

`docs/p0-discovery/18_V1_COMMERCIAL_CONTENT_AND_SEO.md`

`docs/p0-discovery/catalogs/page_inventory.csv`

`docs/p0-discovery/catalogs/url_inventory.csv`

---

# 15. TASK 10 — TECHNICAL DEBT AND SECURITY LESSONS

Identify architectural and engineering mistakes that should not be reproduced in V2.

Inspect:

- Django settings.
- URL configuration.
- Dependencies.
- Models.
- Views.
- Forms.
- Utility modules.
- Tasks.
- Signals.
- Templates.
- JavaScript.
- Authentication.
- Billing.
- File handling.
- Deployment configuration.

## 15.1 Technical debt

Identify:

- Duplicate functionality.
- Conflicting settings modules.
- Oversized views.
- Business logic embedded in HTTP handlers.
- Inconsistent data contracts.
- Unused code.
- Legacy processing pipelines.
- Circular dependencies.
- Fragile error handling.
- Unnecessary dependencies.
- Hardcoded business rules.
- Poor separation of concerns.
- Missing automated tests.
- Inefficient database queries.
- Untraceable financial calculations.

Do not classify code as obsolete solely because of its filename or age.

Trace references and active entry points.

## 15.2 Security

Investigate:

- Exposed secrets.
- Unsafe DEBUG settings.
- Missing authorization.
- Insecure direct object references.
- Cross-customer data exposure.
- Unsafe file uploads.
- Public media exposure.
- Missing rate limits.
- CSRF issues.
- Webhook verification.
- Duplicate payment processing.
- Unsafe AI-generated HTML.
- Prompt injection.
- Sensitive information in logs.
- Dependency vulnerabilities.
- Insecure token handling.

Do not perform destructive security testing or attack the live website.

## 15.3 Engineering lessons

For each significant issue, document:

- Issue ID.
- Description.
- Evidence.
- Severity.
- Business impact.
- Root cause, if supported.
- V1 remediation recommendation.
- V2 prevention principle.
- Required future test.
- Related intellectual assets.

If an urgent production security issue is discovered, notify the project owner immediately.

Do not wait until the final report to disclose a critical finding.

Create:

`docs/p0-discovery/19_V1_TECHNICAL_DEBT_AND_LESSONS.md`

`docs/p0-discovery/20_V1_SECURITY_FINDINGS.md`

---

# 16. TASK 11 — REUSABLE INTELLECTUAL ASSETS REGISTER

Consolidate all valuable assets discovered during the assessment.

An intellectual asset is not limited to source code.

It may include:

- Business rules.
- Domain knowledge.
- Mathematical formulas.
- Optimization formulations.
- Statistical methods.
- Data contracts.
- Data validation rules.
- Analytical heuristics.
- AI prompts.
- Output schemas.
- Report methodologies.
- Customer workflows.
- Commercial content.
- Synthetic datasets.
- Test cases.
- Visual assets.
- SEO assets.
- Operational knowledge.

## 16.1 Asset classification

Assign every material asset one of four reuse decisions.

### RETAIN

The asset is valuable, sufficiently reliable, and can be reused with minimal adaptation.

### REFACTOR

The underlying knowledge or functionality is valuable, but the existing implementation requires improvement.

### REBUILD

The business capability is valuable, but the existing implementation should not be carried into V2.

### RETIRE

The asset is obsolete, redundant, unsupported, commercially irrelevant, or otherwise unsuitable for V2.

If evidence is insufficient, mark the decision as provisional and require owner review.

## 16.2 Asset register

For every asset, document:

- Asset ID.
- Asset name.
- Asset category.
- Description.
- Business value.
- Technical value.
- Source location.
- Evidence classification.
- Verification status.
- Dependencies.
- Licensing status.
- Known risks.
- Reuse decision.
- Reuse rationale.
- Required improvements.
- Proposed V2 destination.
- Responsible agent.
- Approval status.

Use identifiers such as:

- IA-BR-001: Business rule.
- IA-MET-001: Analytical metric.
- IA-OR-001: Optimization model.
- IA-AI-001: AI prompt or schema.
- IA-REP-001: Report methodology.
- IA-DAT-001: Data contract.
- IA-UX-001: Frontend asset.
- IA-MKT-001: Commercial asset.

## 16.3 Reuse scoring framework

Evaluate each important asset using a 1–5 scale across:

- Business value.
- Analytical or technical correctness.
- Implementation quality.
- V2 relevance.
- Ease of adaptation.
- Differentiation potential.

Use the following proposed weights:

| Criterion | Weight |
|---|---:|
| Business value | 25% |
| Correctness | 25% |
| Implementation quality | 10% |
| V2 relevance | 20% |
| Ease of adaptation | 10% |
| Differentiation potential | 10% |

Calculate:

Weighted score = sum of each criterion score multiplied by its weight.

The resulting score ranges from 1 to 5 when all criteria are scored.

Do not invent scores when evidence is missing.

Use N/A for unknown criteria and mark the overall score as provisional or unavailable.

Do not automatically normalize away missing correctness evidence.

The score is a prioritization aid, not an automatic reuse decision.

An asset with a critical correctness, security, privacy, or licensing problem cannot be classified as ready for direct reuse regardless of its numerical score.

## 16.4 Priority classification

Classify assets as:

- P0: Essential knowledge that must be preserved before redevelopment.
- P1: High-value assets for the initial V2 release.
- P2: Useful assets for later enhancement.
- P3: Low-priority or experimental assets.

Create:

`docs/p0-discovery/21_REUSABLE_INTELLECTUAL_ASSETS_REGISTER.md`

`docs/p0-discovery/22_V1_REUSE_ASSESSMENT.md`

`docs/p0-discovery/catalogs/intellectual_assets.csv`

`docs/p0-discovery/catalogs/intellectual_assets.json`

---

# 17. TASK 12 — SAFE REFERENCE DATASETS AND VALIDATION CASES

Create a sanitized, reproducible reference dataset package for future V2 development.

Do not copy production customer data.

Use synthetic data or existing demonstrably synthetic datasets.

## 17.1 Dataset categories

Where appropriate, prepare:

1. A small dataset of approximately 20 shipments with manually verifiable results.
2. A realistic dataset of approximately 200 shipments.
3. A dataset containing missing and invalid values.
4. A dataset containing known cost anomalies.
5. A dataset containing comparable carrier alternatives.
6. A dataset containing incompatible carrier alternatives.
7. A feasible carrier allocation scenario.
8. An infeasible optimization scenario.
9. A dataset containing overlapping savings opportunities.
10. A dataset with insufficient information for specific analyses.

Use fixed random seeds for generated datasets.

## 17.2 Expected results

For every reference dataset, document:

- Dataset purpose.
- Generation methodology.
- Schema version.
- Expected valid and invalid records.
- Expected metric values.
- Expected warnings.
- Expected optimization behavior.
- Expected limitations.
- Known assumptions.

Independently calculate expected values.

Do not generate expected outputs exclusively from the V1 functions being assessed.

That would reproduce existing errors rather than detect them.

Store the datasets and expected outputs under:

`docs/p0-discovery/reference-datasets/`

Create:

`docs/p0-discovery/23_REFERENCE_DATASETS_AND_TEST_CASES.md`

These datasets are reference fixtures, not production benchmarks.

---

# 18. TASK 13 — INFRASTRUCTURE AND DEPLOYMENT KNOWLEDGE

V2 will eventually be deployed on the same VPS as V1 under a temporary domain or subdomain.

The proposed temporary address is:

`v2.bizanalytic.com`

The actual address requires project owner approval.

Extract available deployment knowledge from the repository.

Identify:

- Python version.
- Django version.
- Dependency requirements.
- PostgreSQL configuration.
- Redis configuration.
- Celery configuration.
- Gunicorn configuration.
- Nginx configuration.
- Environment variable requirements.
- Static and media storage.
- Email configuration.
- Backup scripts.
- Logging.
- Deployment scripts.
- CI/CD workflows.

Distinguish repository configuration from verified production configuration.

Do not connect to the VPS unless separately authorized.

## 18.1 Future isolation requirements

Document requirements for:

- Separate application directories.
- Separate virtual environments.
- Separate database and database user.
- Separate application service accounts.
- Separate Gunicorn services and sockets.
- Separate Celery workers and queues.
- Isolated Redis configuration.
- Separate media and static directories.
- Separate environment variables.
- Separate logs.
- Stripe test mode.
- Safe email configuration.
- Protected staging access.
- Resource limits.
- Independent backups.

## 18.2 Infrastructure unknowns

Identify information required during later deployment phases, including:

- VPS CPU.
- Available RAM.
- Disk capacity.
- Current resource utilization.
- Operating system.
- Database location.
- Existing service configuration.
- Current backup strategy.
- Domain and DNS configuration.
- TLS configuration.

Do not infer these details from unrelated projects.

Create:

`docs/p0-discovery/24_V1_INFRASTRUCTURE_KNOWLEDGE.md`

---

# 19. TASK 14 — PREPARE THE CLAUDE CODE HANDOFF

Produce a concise but comprehensive knowledge package specifically for Claude Code.

Claude Code should not need to inspect the entire legacy backend to understand the product.

The handoff must contain:

## 19.1 Product context

- Business vision.
- Target customers.
- Existing commercial offerings.
- Product terminology.
- Value propositions.
- Important business rules.
- Customer personas, clearly labeled as verified or proposed.

## 19.2 Functional context

- Public website requirements.
- Customer journeys.
- Account workflows.
- Upload workflows.
- Data validation workflows.
- Report workflows.
- Subscription workflows.
- Consulting workflows.

## 19.3 Analytical context

- Important KPIs.
- KPI definitions.
- Metric units.
- Report sections.
- Chart requirements.
- Financial impact terminology.
- Data-quality indicators.
- Analytical limitations.
- Opportunity Intelligence concept.

## 19.4 Frontend states

Document the need to represent:

- Empty state.
- Loading state.
- Uploading state.
- Validation state.
- Partial success.
- Analysis in progress.
- Report generation in progress.
- Analysis failure.
- Insufficient data.
- Report available.
- Subscription restriction.
- Payment failure.
- Expired access.
- Unauthorized access.

## 19.5 Commercial and design context

- Existing brand assets.
- Existing marketing content.
- Existing page inventory.
- Important SEO URLs.
- Trust and credibility requirements.
- Assets that may be reused.
- Assets requiring license verification.
- Unsupported claims that must not be repeated.

Do not authorize frontend implementation.

Do not impose a final visual design.

The design system will be developed and approved during Phase 3.

Create:

`docs/p0-discovery/25_CLAUDE_CODE_HANDOFF.md`

---

# 20. TASK 15 — V2 REQUIREMENTS SEED AND OPEN DECISIONS

Prepare a preliminary knowledge-based input for Phase 1.

This is not the final V2 product requirements document.

Identify:

- Essential capabilities.
- Desirable capabilities.
- Future capabilities.
- Existing features that should be retired.
- Unresolved business rules.
- Unresolved data semantics.
- Analytical methodology decisions.
- Commercial decisions.
- Security requirements.
- Data migration requirements.
- Frontend requirements.
- Infrastructure requirements.

## 20.1 Decision register

Create an owner decision register.

For every unresolved decision, include:

- Decision ID.
- Decision statement.
- Context.
- Available options.
- Advantages.
- Disadvantages.
- Technical implications.
- Commercial implications.
- Recommended option.
- Evidence.
- Dependencies.
- Priority.
- Approval status.

Examples of potential decisions:

- Initial customer segment.
- Organization-based versus individual accounts.
- Free report limitations.
- Paid subscription allowances.
- Supported input formats.
- Canonical shipment data contract.
- Fleet Health Score methodology.
- Carrier allocation constraints.
- Financial opportunity calculation methodology.
- AI provider strategy.
- Report retention.
- Consulting lead workflow.
- Migration of historical reports.
- Temporary staging domain.

Do not treat these examples as predetermined decisions.

Discover additional decisions from the assessment.

## 20.2 V2 scope recommendation

Recommend an initial V2 scope that preserves the most valuable existing functionality while avoiding unnecessary complexity.

Explicitly identify features that should not be developed during the initial release.

Create:

`docs/p0-discovery/26_V2_REQUIREMENTS_SEED.md`

`docs/p0-discovery/27_OWNER_DECISION_REGISTER.md`

`docs/p0-discovery/catalogs/open_decisions.csv`

---

# 21. REQUIRED DOCUMENTATION STRUCTURE

Produce the following structure in the separate V2 documentation workspace:

```text
docs/
└── p0-discovery/
    ├── README.md
    ├── EXECUTIVE_SUMMARY.md
    ├── 00_ASSESSMENT_BASELINE.md
    ├── 01_V1_FEATURE_INVENTORY.md
    ├── 02_V1_BUSINESS_RULES.md
    ├── 03_V1_WORKFLOWS.md
    ├── 04_V1_DATA_CONTRACT_ASSESSMENT.md
    ├── 05_V1_ANALYTICS_CATALOG.md
    ├── 06_ANALYTICAL_CORRECTNESS_ASSESSMENT.md
    ├── 07_V1_OPTIMIZATION_MODEL_CATALOG.md
    ├── 08_OPTIMIZATION_VALIDATION.md
    ├── 09_V1_AI_PIPELINE_ASSESSMENT.md
    ├── 10_V1_PROMPT_CATALOG.md
    ├── 11_V1_REPORT_SCHEMA_ASSESSMENT.md
    ├── 12_V1_REPORT_METHODOLOGY.md
    ├── 13_FINANCIAL_CLAIMS_ASSESSMENT.md
    ├── 14_V1_DATA_MODEL.md
    ├── 15_V1_DATA_MIGRATION_ASSESSMENT.md
    ├── 16_V1_FRONTEND_ASSET_INVENTORY.md
    ├── 17_V1_CUSTOMER_JOURNEYS.md
    ├── 18_V1_COMMERCIAL_CONTENT_AND_SEO.md
    ├── 19_V1_TECHNICAL_DEBT_AND_LESSONS.md
    ├── 20_V1_SECURITY_FINDINGS.md
    ├── 21_REUSABLE_INTELLECTUAL_ASSETS_REGISTER.md
    ├── 22_V1_REUSE_ASSESSMENT.md
    ├── 23_REFERENCE_DATASETS_AND_TEST_CASES.md
    ├── 24_V1_INFRASTRUCTURE_KNOWLEDGE.md
    ├── 25_CLAUDE_CODE_HANDOFF.md
    ├── 26_V2_REQUIREMENTS_SEED.md
    ├── 27_OWNER_DECISION_REGISTER.md
    ├── P0_COMPLETION_REPORT.md
    ├── catalogs/
    │   ├── feature_inventory.csv
    │   ├── business_rules.csv
    │   ├── data_dictionary.csv
    │   ├── metric_catalog.csv
    │   ├── metric_catalog.json
    │   ├── optimization_models.csv
    │   ├── ai_prompts.csv
    │   ├── data_entities.csv
    │   ├── page_inventory.csv
    │   ├── url_inventory.csv
    │   ├── intellectual_assets.csv
    │   ├── intellectual_assets.json
    │   └── open_decisions.csv
    ├── proposals/
    │   ├── PROPOSED_V2_DATA_CONTRACT.md
    │   └── OPPORTUNITY_INTELLIGENCE_CONCEPT.md
    └── reference-datasets/
        ├── README.md
        ├── datasets/
        └── expected-results/
```

The documentation structure may be consolidated if that materially improves maintainability.

However:

- Do not omit any assessment domain.
- Explain any consolidation.
- Preserve traceability.
- Avoid duplicating the same content across multiple documents.
- Use cross-references where appropriate.

---

# 22. EXECUTION STRATEGY

Do not attempt to produce all deliverables through one unstructured analysis.

Execute the assessment in five sequential work packages.

## WP1 — Discovery and business knowledge

Tasks:

- Assessment baseline.
- Feature inventory.
- Business rules.
- Workflows.
- Data contracts.

Checkpoint:

- Repository structure understood.
- Major business workflows identified.
- Evidence gaps documented.

## WP2 — Analytical intellectual assets

Tasks:

- Analytics catalog.
- Mathematical correctness.
- Operations research.
- AI prompts and schemas.
- Report methodology.
- Financial claims.

Checkpoint:

- Critical formulas and models documented.
- Major analytical risks identified.
- Reusable domain knowledge extracted.

## WP3 — Technical and commercial assets

Tasks:

- Database models.
- Migration assessment.
- Frontend assets.
- Customer journeys.
- Commercial content.
- SEO.
- Technical debt.
- Security.

Checkpoint:

- Technical and commercial assets documented.
- Critical security findings escalated.
- V2 prevention principles identified.

## WP4 — Consolidation and handoff

Tasks:

- Intellectual assets register.
- Reuse assessment.
- Reference datasets.
- Infrastructure knowledge.
- Claude Code handoff.

Checkpoint:

- Assets classified.
- Reuse decisions justified.
- Reference fixtures available.
- Frontend knowledge package complete.

## WP5 — Phase 1 preparation

Tasks:

- V2 requirements seed.
- Owner decision register.
- Executive summary.
- P0 completion report.

Checkpoint:

- Owner has sufficient information to approve the transition to Phase 1.

After each work package, update:

`docs/p0-discovery/README.md`

Record:

- Completed tasks.
- Remaining tasks.
- Important findings.
- Blockers.
- Evidence gaps.
- Documents created or updated.
- Next work package.

If execution limits prevent completing the entire phase in one session, stop at a coherent checkpoint.

Provide explicit resume instructions.

Do not claim P0 is complete when only some work packages are complete.

---

# 23. QUALITY AND ACCEPTANCE CRITERIA

P0 may be considered complete only when the following conditions are satisfied.

## 23.1 Repository coverage

- All significant Django applications have been inspected.
- Active and alternative settings configurations have been identified.
- Major URL entry points have been traced.
- Relevant models, views, tasks, forms, utilities, and templates have been inspected.
- Significant dependencies have been documented.

## 23.2 Business knowledge

- Major business workflows are documented.
- Material business rules have unique identifiers.
- Conflicting business rules are identified.
- Historical requirements are distinguished from actual implementation.

## 23.3 Analytical knowledge

- Material KPIs have documented formulas.
- Input fields and units are identified.
- Important assumptions are documented.
- Optimization models have mathematical specifications.
- Financial calculation risks are identified.
- Verification limitations are disclosed.

## 23.4 Reusable assets

- Material intellectual assets are registered.
- Reuse decisions are justified.
- Assets requiring additional validation are flagged.
- Licensing and confidentiality restrictions are documented.

## 23.5 Frontend knowledge

- Major pages and customer journeys are documented.
- Existing reusable frontend assets are identified.
- SEO-sensitive URLs are cataloged.
- Claude Code handoff is complete.

## 23.6 Security and migration

- Critical security findings have been communicated.
- Sensitive values have not been reproduced.
- Production systems have not been modified.
- Potential migration requirements and risks are documented.

## 23.7 Documentation quality

- Findings are traceable to evidence.
- Unknown information is clearly marked.
- CSV and JSON catalogs are syntactically valid.
- Identifiers are unique and consistent.
- Cross-references resolve correctly.
- Proposed V2 decisions are distinguished from approved requirements.
- No documents contain fabricated test results.

---

# 24. FINAL EXECUTIVE REPORT

Create:

`docs/p0-discovery/EXECUTIVE_SUMMARY.md`

The executive summary must answer:

1. What has actually been developed in V1?
2. What are its most valuable intellectual assets?
3. Which analytical methods are credible and reusable?
4. Which methods require correction or validation?
5. Which capabilities should be rebuilt from scratch?
6. Which existing capabilities should be retired?
7. What are the greatest technical risks?
8. What are the greatest analytical and financial risks?
9. What are the greatest security risks?
10. What knowledge must Claude Code receive?
11. What are the likely migration requirements?
12. What should be included in the initial V2 release?
13. What should be excluded?
14. What decisions must the project owner make before Phase 1?

Include a concise asset summary showing actual assessment counts:

| Category | Retain | Refactor | Rebuild | Retire | Pending review |
|---|---:|---:|---:|---:|---:|
| Business rules | | | | | |
| Analytics | | | | | |
| Optimization | | | | | |
| AI and reporting | | | | | |
| Data contracts | | | | | |
| Backend functionality | | | | | |
| Frontend assets | | | | | |
| Commercial assets | | | | | |

Populate the table from the actual asset register.

Do not invent counts.

---

# 25. P0 COMPLETION REPORT

Create:

`docs/p0-discovery/P0_COMPLETION_REPORT.md`

Include:

## A. Execution summary

- Assessment date.
- Inspected repository.
- Inspected branch.
- Commit SHA.
- Work packages completed.
- Scope limitations.

## B. Deliverables

List every created document and catalog.

## C. Key findings

Summarize the most important verified findings.

## D. Tests and verification

Document:

- Commands executed.
- Tests executed.
- Tests passed.
- Tests failed.
- Tests not executed.
- Reasons for missing verification.

Do not claim tests were executed if they were not.

## E. Intellectual assets

Summarize:

- Total assets identified.
- Assets recommended for retention.
- Assets recommended for refactoring.
- Assets recommended for rebuilding.
- Assets recommended for retirement.
- Assets requiring further review.

## F. Risks and blockers

Identify:

- Critical risks.
- Unresolved analytical issues.
- Missing production information.
- Missing business decisions.
- Missing evidence.
- Potential licensing restrictions.

## G. Owner approval checklist

Provide a prioritized list of decisions requiring project owner approval.

Separate:

- Decisions blocking Phase 1.
- Decisions that can wait until Phase 2.
- Decisions that can wait until implementation.

## H. Phase readiness

Provide one of the following recommendations:

- READY FOR PHASE 1.
- CONDITIONALLY READY FOR PHASE 1.
- NOT READY FOR PHASE 1.

Explain the recommendation.

## I. Integrity confirmation

Confirm whether:

- V1 source files remained unchanged.
- V1 Git state remained unchanged.
- No production database was accessed.
- No production services were modified.
- No live payments were triggered.
- No customer communications were sent.
- No secrets were disclosed.
- No V2 application code was implemented.

If any statement cannot be confirmed, explain why.

---

# 26. GIT AND FILE MANAGEMENT

All assessment deliverables must be stored separately from V1.

If the V2 repository already exists and the owner has authorized repository writes, use a dedicated branch:

`docs/p0-knowledge-extraction`

Commit documentation in logical work-package groups.

Suggested commit messages:

- `docs(p0): establish V1 assessment baseline`
- `docs(p0): extract features and business rules`
- `docs(p0): document analytics and optimization assets`
- `docs(p0): assess technical and commercial assets`
- `docs(p0): consolidate intellectual asset register`
- `docs(p0): prepare Phase 1 and Claude Code handoff`

Do not push directly to main.

Do not push remotely without authorization.

Do not commit:

- Credentials.
- Production customer data.
- Unsanitized environment files.
- Unlicensed third-party assets.
- Entire legacy repository copies.
- Unnecessary generated artifacts.

If Git is unavailable, preserve the documentation in the authorized local workspace and report the limitation.

---

# 27. FINAL STOP CONDITION

After completing P0:

1. Present the executive summary.
2. Present the most valuable reusable intellectual assets.
3. Present critical analytical and security findings.
4. Present the proposed reuse classifications.
5. Present unresolved decisions.
6. Present the Claude Code handoff location.
7. Present the completion report.
8. Request project owner approval.

STOP.

Do not proceed to Phase 1 automatically.

Do not create the final V2 product requirements document.

Do not scaffold the V2 application.

Do not begin backend development.

Do not begin frontend development.

Do not deploy anything.

---

# 28. FIRST ACTION

Begin with Work Package 1.

Establish the assessment baseline and inspect the repository structure.

Identify the actual active application architecture, major business capabilities, and significant dependencies.

Verify that V1 remains untouched.

Then proceed through the authorized P0 work packages.

Prioritize evidence, analytical correctness, intellectual asset preservation, and practical usefulness over documentation volume.

The objective is not to produce impressive documentation.

The objective is to ensure that BizAnalytic V2 inherits the valuable knowledge of V1 without inheriting its technical debt, unsupported assumptions, or architectural limitations.

Begin P0-C now.