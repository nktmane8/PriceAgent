# B2B Pilot Technical Design — Tenant-Safe Observation MVP

**Status:** Proposed design; not implemented. Engineering gate before coding customer-facing B2B workflows.

## 1. Scope

Support a service-assisted pilot where a customer uploads a small product catalog and the operator configures approved competitor URLs. The system records source observations and produces evidence-backed reports.

First release is read-only. It does not reprice products, promise universal marketplace coverage, or bypass authentication, CAPTCHAs, bot controls, or retailer restrictions.

## 2. Architecture decision

Keep the current FastAPI modular monolith and PostgreSQL as the system of record. Reuse the existing worker/queue only after its deployed reliability gates pass. Do not introduce Kafka, Kubernetes, or a Java rewrite for this pilot.

Flow: customer workspace -> catalog import -> source mapping -> scheduled check -> permitted source adapter -> normalized observation -> confidence/review -> alert/report.

External provider calls must be bounded by per-tenant quotas, global concurrency limits, timeouts, retry budgets, and cost ceilings.

## 3. Data model

All tenant-owned tables include workspace_id NOT NULL. Every read and write is scoped by the authenticated principal's workspace membership. Never trust a workspace ID supplied in a request without checking membership.

### workspaces
- id UUID PRIMARY KEY
- name TEXT NOT NULL
- created_at TIMESTAMPTZ NOT NULL
- status TEXT CHECK active/suspended/deleted

### workspace_members
- workspace_id UUID REFERENCES workspaces(id)
- user_id BIGINT REFERENCES users(id)
- role TEXT CHECK owner/admin/analyst/viewer
- created_at TIMESTAMPTZ NOT NULL
- Primary key (workspace_id,user_id)

### catalog_products
- id UUID PRIMARY KEY
- workspace_id UUID NOT NULL REFERENCES workspaces(id)
- sku TEXT NOT NULL
- title TEXT NOT NULL
- brand TEXT
- variant TEXT
- gtin TEXT
- created_at, updated_at TIMESTAMPTZ NOT NULL
- Unique (workspace_id,sku)

### competitor_sources
- id UUID PRIMARY KEY
- workspace_id UUID NOT NULL REFERENCES workspaces(id)
- name TEXT NOT NULL
- base_url TEXT NOT NULL
- access_method TEXT (approved_api, customer_provided_feed, manual, other_approved)
- terms_reviewed_at TIMESTAMPTZ
- status TEXT (active, paused, unsupported)
- created_at TIMESTAMPTZ NOT NULL

### product_source_mappings
- id UUID PRIMARY KEY
- workspace_id UUID NOT NULL REFERENCES workspaces(id)
- catalog_product_id UUID NOT NULL
- competitor_source_id UUID NOT NULL
- source_product_url TEXT NOT NULL
- source_sku TEXT
- match_method TEXT NOT NULL
- match_confidence NUMERIC(5,4)
- review_status TEXT (pending, approved, rejected)
- created_at, updated_at TIMESTAMPTZ NOT NULL
- Unique (workspace_id,catalog_product_id,competitor_source_id,source_product_url)

### price_observations
- id UUID PRIMARY KEY
- workspace_id UUID NOT NULL REFERENCES workspaces(id)
- mapping_id UUID NOT NULL
- observed_at TIMESTAMPTZ NOT NULL
- status TEXT (observed, unavailable, blocked, parse_error, unsupported)
- currency CHAR(3)
- listed_price NUMERIC(14,2)
- discount_amount NUMERIC(14,2)
- shipping_amount NUMERIC(14,2)
- effective_price NUMERIC(14,2)
- availability TEXT
- source_url TEXT NOT NULL
- evidence_ref TEXT
- parser_version TEXT
- confidence NUMERIC(5,4)
- error_code TEXT
- Index (workspace_id,mapping_id,observed_at DESC)

Do not store fabricated zero values for unknown prices. Use NULL and an explicit status. Effective price is NULL unless all required components are known and the calculation rule is defined for that source.

### monitoring_schedules
- id UUID PRIMARY KEY
- workspace_id UUID NOT NULL REFERENCES workspaces(id)
- mapping_id UUID NOT NULL
- cadence TEXT (weekly, daily; expand only after capacity validation)
- next_run_at TIMESTAMPTZ NOT NULL
- enabled BOOLEAN NOT NULL
- created_at, updated_at TIMESTAMPTZ NOT NULL

### alert_rules
- id UUID PRIMARY KEY
- workspace_id UUID NOT NULL REFERENCES workspaces(id)
- mapping_id UUID NOT NULL
- rule_type TEXT (price_drop_percent, price_below, availability_change)
- threshold NUMERIC(14,4)
- enabled BOOLEAN NOT NULL
- created_at TIMESTAMPTZ NOT NULL

### alert_deliveries
- id UUID PRIMARY KEY
- workspace_id UUID NOT NULL REFERENCES workspaces(id)
- alert_rule_id UUID NOT NULL
- observation_id UUID NOT NULL
- channel TEXT NOT NULL
- status TEXT (queued, sent, failed, suppressed)
- idempotency_key TEXT NOT NULL UNIQUE
- attempts INTEGER NOT NULL DEFAULT 0
- sent_at TIMESTAMPTZ

## 4. Tenant isolation and authorization

- Resolve the user from the existing verified OAuth identity.
- Resolve workspace membership server-side on every request.
- Use repository/service methods that require workspace_id; avoid unscoped generic fetches.
- Add PostgreSQL Row-Level Security as defense in depth only after transaction-local tenant context is reliably set and tested on every pooled connection.
- Composite foreign keys should include workspace ID where practical to prevent cross-tenant references.
- Test cross-tenant list, get, update, delete, export, job polling, and alert access.
- Admin/operator access must be explicit, role-limited, audited, and not exposed through customer APIs.

## 5. URL and SSRF protections

A customer-provided URL is untrusted input.
- Prefer approved retailer APIs, customer-provided feeds, or explicitly reviewed sources.
- Allow only HTTPS.
- Reject credentials in URLs, localhost, private, link-local, loopback, multicast, and reserved IP ranges.
- Resolve DNS and re-check every redirect target to prevent DNS rebinding and redirect-based SSRF.
- Restrict ports, redirects, response size, content types, and timeouts.
- Do not fetch arbitrary URLs from the server without source approval.
- Never defeat login walls, CAPTCHAs, bot protection, or other access controls.
- Enforce robots directives and source terms as applicable; legal review is required.

## 6. Job processing and idempotency

- monitoring_schedules generates due work; schedule generation must be idempotent.
- A job idempotency key includes workspace, mapping, scheduled window, and check type.
- PostgreSQL stores durable job state; the queue is delivery/coordination infrastructure only.
- Enforce per-workspace quotas and global provider budgets before enqueuing.
- Use bounded retries with exponential backoff and jitter for transient failures only.
- Do not retry permanent access-denied, unsupported, or policy failures.
- Use an outbox or transactional enqueue strategy so a committed schedule cannot silently lose its job.
- Persist terminal outcomes for every check, including unsupported and blocked, so coverage is measurable.

## 7. Data quality and customer-facing semantics

Every observation must include source and source URL, timestamp and timezone, product mapping identity and confidence, currency and amount semantics, status and parser version, and an evidence reference when retention is permitted.

Never display an old observation as current. UI must show last checked time, freshness state, source failures, and supported versus unsupported mappings.

Matching must be conservative: exact GTIN or verified SKU first; otherwise title/brand/variant similarity with a review threshold. Ambiguous matches remain pending and are excluded from automated comparisons.

## 8. API proposal

All routes require authentication and workspace membership.

- POST /api/v1/workspaces — create workspace.
- GET /api/v1/workspaces — list current user's workspaces.
- POST /api/v1/workspaces/{workspace_id}/catalog/import — validate/import CSV.
- GET /api/v1/workspaces/{workspace_id}/catalog — list SKUs.
- POST /api/v1/workspaces/{workspace_id}/sources — add reviewed source.
- POST /api/v1/workspaces/{workspace_id}/mappings — create mapping.
- POST /api/v1/workspaces/{workspace_id}/mappings/{id}/review — approve/reject mapping.
- GET /api/v1/workspaces/{workspace_id}/observations — query observations.
- GET /api/v1/workspaces/{workspace_id}/reports/weekly.csv — export evidence-backed observations.

Do not expose schedule creation or automated alert endpoints until source permissions and operational limits are implemented.

## 9. Delivery sequence

1. Add schema migrations and workspace membership service.
2. Add authorization tests proving cross-tenant isolation.
3. Add CSV import validation and catalog APIs.
4. Add manually configured source mappings and review workflow.
5. Add one permitted source adapter and deterministic observation parser.
6. Add observation history and CSV report.
7. Add scheduled execution, quotas, and monitoring after worker reliability is proven.
8. Add alerting only after idempotent delivery and unsubscribe are complete.

## 10. Definition of done for the first pilot

- Automated tests cover tenant isolation for every route and data operation.
- No customer can access another customer's SKU, source, observation, report, or job.
- One permitted source adapter has documented terms/access review.
- Observation precision is measured on a human-verified sample.
- Unknown, stale, blocked, and parse-error states are distinct.
- Provider spend and per-tenant quotas are enforced.
- PostgreSQL backup/restore and worker restart tests pass.
- Privacy, terms, retention, deletion, and customer contract language are reviewed.
- No marketing copy promises unsupported sources, accuracy, freshness, or uptime.
