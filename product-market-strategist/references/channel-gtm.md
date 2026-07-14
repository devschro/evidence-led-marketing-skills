# Channel and Go-to-Market Decisions

Use this module after the strategy, position, offer, price assumptions, and operating constraints are explicit. Select channels as current product-market-channel-model choices, not as a timeless tactic list.

## Contents

- [Preflight current evidence](#preflight-current-evidence)
- [Map the plausible channel set](#map-the-plausible-channel-set)
- [Score channel hypotheses](#score-channel-hypotheses)
- [Build the channel portfolio](#build-the-channel-portfolio)
- [Design channel tests](#design-channel-tests)
- [Write the GTM artifact](#write-the-gtm-artifact)
- [Quality gate](#quality-gate)

## Preflight current evidence

State the analysis as-of date, geography, audience, stage, price, sales cycle, contribution model, capacity, authorized data sources, and channel-policy constraints.

For every current channel claim, record:

- source and evidence ID;
- observation/publication/access dates;
- audience and geographic match;
- metric definition and denominator;
- whether evidence shows attention, behavior, commitment, or causal commercial effect;
- known bias, coverage, and limitation.

Treat ad libraries as evidence that an ad ran, not that it was profitable. Treat platform estimates as directional unless method and scope support stronger inference. If current evidence cannot be accessed, label recommendations `provisional` and prescribe the export or live test needed.

## Map the plausible channel set

Consider the full plausible landscape before concentrating:

- product-led discovery, onboarding, invitation, collaboration, and referral loops;
- owned lifecycle, community, events, webinars, and customer education;
- organic and paid search;
- creator, social, video, podcast, newsletter, professional media, and sponsorship;
- marketplaces, app stores, retail, distributors, resellers, affiliates, partners, and integrations;
- outbound sales, account-based motions, field sales, channel sales, and procurement paths;
- PR, analyst relations, thought leadership, and category education;
- local listings, maps, neighborhood/community, and referral networks;
- physical availability, merchandising, demonstration, trial, and point of sale.

Map where buyers pay attention, learn, evaluate, seek proof, transact, implement, renew, and refer. Distinguish user, champion, buyer, payer, gatekeeper, and partner behavior. Include product, sales, success, fulfillment, and availability work as parts of GTM.

## Score channel hypotheses

Score each candidate 0-5 and expose inputs:

| Dimension | Weight |
|---|---:|
| Audience access or concentration | 20% |
| Intent or buying-moment fit | 15% |
| Message and format fit | 15% |
| Projected contribution economics | 20% |
| Measurement quality | 10% |
| Speed to useful learning | 10% |
| Compounding or owned value | 10% |

Subtract explicit platform, policy, brand, dependency, sales, capacity, and operational risks. Do not impute missing inputs to the midpoint. Run bear/base/bull assumptions through:

```text
reachable audience -> qualified response -> activation -> paid conversion
-> net contribution within payback window -> retention/expansion/referral
```

Bound sustainable CAC by realized contribution inside the chosen payback window. Include labor, creative, tools, discounts, channel fees, sales effort, implementation, service, returns, and fulfillment. Separate demand existence from the company's ability to reach and serve it.

Apply Bullseye discipline:

1. Generate hypotheses across the plausible set.
2. Run the cheapest tests that produce decision-relevant evidence.
3. Concentrate only after a channel clears traction, economics, and operating gates.
4. Continue monitoring dependency and saturation.

## Build the channel portfolio

For a constrained team, default to:

- one **primary acquisition motion**;
- one **supporting demand-creation or demand-capture motion**;
- one **owned retention/relationship asset**.

Treat this as a capacity heuristic, not a universal law. Add channels only when they perform a distinct job, reinforce the strategy, and have an owner.

Classify each motion:

- **Create future demand:** build memory, category understanding, CEP linkage, trust, or distribution.
- **Capture current demand:** intercept an active buying situation and help evaluation/action.
- **Activate:** help a new customer reach value.
- **Retain/expand:** reinforce realized value and open the next relevant use case.
- **Compound:** create owned audience, product loop, partner network, content asset, data advantage, or referrals.

Balance broad reach within the chosen economic playing field with targeted activation. Do not mistake an early sales wedge for proof that only a tiny audience can buy.

## Design channel tests

Specify before spending:

- channel, audience, buying moment, and role;
- demand-creation/capture/activation/retention job;
- message, creative format, offer, landing or sales path;
- required assets, access, integration, inventory, and owner;
- budget and time cap;
- baseline and expected bear/base/bull economics;
- primary metric, guardrails, attribution limits, and data-quality checks;
- minimum threshold to continue, stop rule, scale rule, and review date;
- evidence that would change the portfolio.

Use qualified behavior and commercial contribution, not cheap clicks, impressions, followers, or platform ROAS alone. Cover the actual buying and retention cycle before declaring failure or success. Fix obvious tracking, message, availability, or funnel defects before interpreting channel fit.

## Write the GTM artifact

For every selected or rejected channel, produce:

```yaml
channel_id: DEC-CHANNEL-0001
status: primary | supporting | owned | test | rejected
job: create | capture | activate | retain | compound
audience_and_buying_moment: "..."
current_evidence_ids: []
message_and_offer: "..."
assets_and_distribution_mechanics: []
owner: "..."
budget_and_cadence: "..."
dependencies_and_capacity: []
economics:
  bear: {}
  base: {}
  bull: {}
metrics:
  leading: []
  lagging: []
experiment_id: EXP-0001
continue_threshold: "..."
stop_rule: "..."
scale_rule: "..."
review_date: YYYY-MM-DD
risks: []
rejection_reason: "Required when status is rejected"
reversal_evidence: []
```

Also provide a sequenced 30/60/90-day or buying-cycle-adjusted roadmap with owners, dependencies, budget, capacity, and decision points.

## Quality gate

Reject the plan when it is merely `SEO + social + paid`, uses stale examples as current evidence, omits rejected channels, assumes active ads worked, ignores retention or fulfillment, hides sales labor from CAC, scales beyond capacity, or lacks thresholds. Pass only when every motion fits the chosen buyer, position, market, economics, product, operating system, and measurement capability.
