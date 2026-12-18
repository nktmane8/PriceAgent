# Commercial Pilot: India B2B Price Intelligence

**Status:** Proposal and hypotheses to validate; not a claim that the current product is production-ready for B2B customers.

## Executive decision

Position PriceAgent as a **competitor price and promotion intelligence service for Indian D2C brands and mid-market online retailers**. Start with a service-assisted, read-only pilot. Do not lead with a consumer affiliate comparison site.

### Initial customer

An Indian D2C/e-commerce brand with 20–200 priority SKUs, 3–10 named competitor sources, and a founder, category manager, or e-commerce lead who currently checks competitor prices manually.

### Value proposition

"Know when competitors change the price, discount, or availability of your priority products—with source evidence and a clear action list."

The buyer pays to reduce manual monitoring and make faster, better-evidenced pricing decisions—not for an AI chatbot. Keep the product read-only initially; never automatically change a customer's prices.

## Existing capabilities and gaps

The repository documents region-aware product discovery, effective-price calculations, sourced review insights, OAuth-protected REST/MCP access, price history, asynchronous jobs, and admin metrics.

The repository also states that PostgreSQL/Valkey/worker deployment has not yet been proven in production. Release gates remain for infrastructure wiring, restart/recovery, load, backup/restore, external MCP, and security review.

A B2B monitoring subscription additionally needs:
- Customer workspaces and tenant isolation.
- CSV catalog/SKU import and durable competitor URL-to-SKU mappings.
- Scheduled refresh policies and per-customer quotas.
- Deterministic product matching with confidence scores and human review.
- Price, discount, shipping, and availability observations with timestamps and source URLs.
- Evidence capture where legally and technically permitted.
- Alert rules, email delivery, unsubscribe, and delivery logs.
- Customer dashboard, exports, audit trail, and billing.
- Clear freshness/coverage status and an explicit unknown state when a source cannot be checked.

Do not sell scheduled monitoring, guaranteed coverage, or real-time alerts until implemented and measured.

## Narrow MVP

### Phase 0 — paid validation (first 7–14 days)

Offer a manually supervised competitor-pricing audit to 5 design partners:
1. Customer provides a CSV of 20–50 SKUs and competitor URLs.
2. Operator checks a defined subset on an agreed schedule.
3. Customer receives a weekly report with observed price, discount, availability, timestamp, source link, confidence, and exceptions.
4. Review findings with the buyer and quantify time saved and decisions taken.

This validates willingness to pay before building a full multi-tenant platform.

### Phase 1 — productized pilot

- Workspace and customer isolation.
- CSV import and URL/SKU mapping.
- Scheduled checks with bounded retries and per-tenant quotas.
- Observation history and evidence links.
- Email alerts for threshold changes.
- CSV export and weekly digest.
- Admin view for failed sources, cost per check, freshness, and coverage.
- Manual review queue for uncertain product matches.

### Explicit non-goals for the first release

- Automatic repricing or writing prices back to marketplaces.
- Guaranteed coverage of every retailer.
- Bypassing CAPTCHAs, logins, bot protections, or access controls.
- Scraping in violation of retailer terms or applicable law.
- AI recommendations without evidence and explainable rules.
- Consumer affiliate monetization as the core business model.

## Proposed pricing hypotheses

These are test prices, not validated market rates. Quote in INR and test with buyers.

| Offer | Proposed price | Scope hypothesis |
|---|---:|---|
| Paid pricing audit | ₹9,999 one-time | 20 SKUs, up to 3 competitor sources, one evidence-backed report |
| Starter pilot | ₹14,999/month | Up to 50 SKUs, weekly checks, weekly digest |
| Growth pilot | ₹29,999/month | Up to 200 SKUs, daily checks where supported, alerts and exports |
| Custom | From ₹59,999/month | Larger catalog, custom sources, agreed refresh/SLA after feasibility review |

Before accepting payment, calculate actual provider/search, infrastructure, support, and manual-review costs. Set quotas to prevent unbounded search spend. Never promise a refresh frequency a source cannot support.

## Market evidence and competitive position

- Prisync publishes URL-based plans starting at $99/month for up to 100 products. Higher tiers add dynamic pricing, alerts, history, and API access. This confirms an established paid category, not demand for this specific offer.
- Shopify India's guide describes tools such as Prisync and Price2Spy as business-oriented, with competitor monitoring, stock movement, dynamic pricing, and integrations.
- Flipkart Commerce Cloud markets competitive intelligence for retailers and brands, including multi-channel monitoring, AI product matching, triggers, and pricing optimization. This demonstrates enterprise competition.
- KPMG India's 2026 consumer-sector report highlights channel- and micro-market-specific pricing as a strategic consideration. Treat this as category context, not proof of willingness to buy from PriceAgent.

Sources:
- https://prisync.com/alternative/price2spy/
- https://www.shopify.com/in/blog/ecommerce-price-monitoring-tools
- https://www.flipkartcommercecloud.com/retail-competitive-pricing
- https://assets.kpmg.com/content/dam/kpmgsites/in/pdf/2026/03/winning-indias-consumer-decade-the-precision-led-gtm-blueprint-for-cxos.pdf

## Differentiation to test

Do not compete head-on with enterprise platforms on breadth or crawler scale. Test a narrower proposition:
- India-first onboarding and human-assisted SKU mapping.
- Transparent source evidence and timestamps.
- Landed-price breakdown only where shipping/tax data is actually available.
- Local-market and pin-code observations only where permitted and reliable.
- Weekly decision-ready reports for smaller brands that do not need an enterprise suite.

Potential wedge: service-assisted competitor monitoring for one category (beauty/personal care, home/kitchen, or consumer electronics accessories). Select the category only after buyer interviews and source-access checks.

## 14-day go-to-market experiment

### Days 1–2: validate pain
- Build a list of 50 Indian D2C brands in one category.
- Identify founder/e-commerce/category manager contacts through public business channels.
- Conduct 10 short discovery calls.
- Ask how competitor prices are tracked, how often, what decisions are delayed, and what evidence is needed.
- Do not pitch before understanding their workflow.

### Days 3–4: sell the audit
- Send a concise sample report using public, permitted sources.
- Offer the ₹9,999 paid audit to qualified buyers.
- Ask for a paid commitment, not a vague expression of interest.
- Limit the pilot to 5 customers to protect delivery quality.

### Days 5–10: deliver manually supervised reports
- Record source, timestamp, currency, product match, observed price, discount, availability, and confidence.
- Flag missing or ambiguous data instead of inventing a value.
- Track operator minutes and variable cost per SKU/source/check.
- Ask customers which findings changed an actual decision.

### Days 11–14: convert or stop
- Offer a monthly pilot only to customers who received useful findings.
- Measure paid conversion, weekly active usage, renewal intent, report accuracy, source coverage, cost-to-serve, and gross margin.
- Stop or change the niche if customers will not pay or source reliability is too low.

## Sales funnel targets (experiment targets, not forecasts)

| Funnel stage | 14-day target |
|---|---:|
| Qualified accounts researched | 50 |
| Personalized outreaches | 40 |
| Discovery conversations | 10 |
| Paid audits | 3–5 |
| Monthly pilot conversions | 1–3 |

These are experiment targets, not expected results. Replace them with observed conversion rates.

## Unit economics and scale gates

Gross margin = (subscription revenue - variable data/search cost - compute - payment fees - direct support cost) / subscription revenue.

Track:
- Cost per successful SKU-source observation.
- Percentage of scheduled checks completed.
- Exact-match precision from a human-reviewed sample.
- Stale/failed source rate.
- Alert precision and delivery latency.
- Customer-reported hours saved.
- Logo retention and expansion.

Do not scale paid acquisition until onboarding is repeatable, contribution margin is positive, data is reliable, and renewal is demonstrated.

## Trust, compliance, and platform constraints

- Obtain legal review of source access, terms, privacy, retention, and customer contracts.
- Respect robots directives, retailer terms, authentication boundaries, rate limits, and applicable law. Do not bypass technical access controls.
- Keep customer catalogs and observations tenant-isolated.
- Encrypt secrets, restrict admin access, audit exports, and define deletion/retention controls.
- Disclose coverage limitations and data freshness in the UI and every report.
- Keep affiliate or sponsored relationships separate from ranking logic and disclose them.
- Amazon Associates India restricts price-tracking/price-alert functionality unless approved in writing, and has strict requirements for displayed prices and reviews. Do not assume an affiliate model is compatible; obtain written program guidance and use permitted APIs/data only.

Sources:
- https://affiliate-program.amazon.in/help/operating/participation/
- https://affiliate-program.amazon.in/help/operating/linking
- https://affiliate-program.amazon.in/help/operating/agreement

## Revenue ambition reality check

A $1 million sales target is not a credible overnight forecast. For scale context, $1 million in annual recurring revenue requires, for example:
- 100 customers averaging $10,000 annual contract value; or
- 500 customers averaging $2,000 annual contract value.

These are arithmetic scenarios, not demand forecasts. The next milestone is 3–5 paid pilots and proof of renewal—not a headline revenue claim.

## Immediate engineering priority

1. Run and validate the existing production release gates before exposing customer data.
2. Build the smallest tenant-safe catalog + URL mapping + scheduled observation workflow.
3. Add auditable evidence and a human-review path for uncertain matches.
4. Add alerting and customer reporting.
5. Add billing only after costs and willingness to pay are measured.

**Decision rule:** build only what a paying pilot customer needs to receive a reliable weekly competitor-pricing report. Avoid a Java migration, Kubernetes, Kafka, and broad agent orchestration until business and operational evidence justify them.
