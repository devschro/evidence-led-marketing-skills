# Experimentation and Measurement

Use offline evaluation to earn permission to test. Use causal downstream evidence to decide whether copy created incremental commercial value without unacceptable harm.

## Contents

- [Choose the commercial objective](#choose-the-commercial-objective)
- [Separate outcomes, diagnostics, and guardrails](#separate-outcomes-diagnostics-and-guardrails)
- [Predeclare the copy experiment](#predeclare-the-copy-experiment)
- [Plan power and duration](#plan-power-and-duration)
- [Protect assignment and data quality](#protect-assignment-and-data-quality)
- [Choose fixed or sequential inference](#choose-fixed-or-sequential-inference)
- [Analyze downstream quality](#analyze-downstream-quality)
- [Use alternatives when randomization is infeasible](#use-alternatives-when-randomization-is-infeasible)
- [Make the release decision](#make-the-release-decision)

## Choose the commercial objective

Define the primary objective over a declared horizon:

```text
incremental commercial value over horizon H =
  change in net revenue
  - change in COGS and variable fulfillment
  - change in returns, refunds, credits, and chargebacks
  - change in payment, platform, marketplace, and channel fees
  - change in sales, onboarding, support, and success labor
  - incremental media, creative, and experiment cost
```

Adapt the components to the business model:

- B2B: use closed, activated, retained account contribution; treat pipeline as a provisional surrogate unless historically validated.
- Subscription: include activation, retained contribution, cancellation, refund, renewal, and support.
- Commerce: include discount, shipping, fulfillment, return, warranty, payment, and support effects.
- Marketplace: include both-side activation, match/liquidity, subsidies, take-rate contribution, and interference.
- Lead generation: measure qualification, acceptance, close, realized contribution, and sales labor.

Do not use aspirational lifetime value to justify present acquisition cost.

## Separate outcomes, diagnostics, and guardrails

Choose one primary commercial outcome for the decision. Classify other metrics:

- **diagnostic:** impression, open, click, scroll, form start, page interaction, reply, or other mechanism signal;
- **quality:** qualification, activation, implementation, retained use, renewal, repeat, or successful fulfillment;
- **guardrail:** refund, return, churn, unsubscribe, complaint, spam, chargeback, support burden, trust, accessibility, privacy, safety, reliability, or capacity;
- **data quality:** assignment/exposure mismatch, missingness, duplicate identity, bots, late events, join rate, currency, or sample-ratio mismatch.

Never let a local diagnostic overrule the primary outcome or a breached critical guardrail. Validate any early surrogate against later commercial value before using it for decisions.

## Predeclare the copy experiment

Create an immutable plan before exposure:

```yaml
experiment_id: EXP-0001
decision: "..."
hypothesis: "Changing [message mechanism] for [audience/state] will change [behavior] because [causal reason]."
brief_version: "..."
copy_hashes: []
claim_ids: []
randomization_unit: "user | account | household | store | geography"
unit_of_analysis: "..."
eligibility_and_exclusions: "..."
control: "..."
treatment: "..."
fields_changed: []
fields_held_constant: []
primary_outcome: "..."
diagnostics: []
quality_metrics: []
guardrails: []
baseline: "..."
commercial_mde: "..."
alpha_and_power: "..."
multiplicity_plan: "..."
sample_size_and_allocation: "..."
duration_and_maturity_horizon: "..."
inference_mode: "fixed_horizon | validated_sequential"
stop_ship_scale_rules: []
owner_and_review_date: "..."
```

Use `variant_manifest.py` to record exact changes. If a variant changes audience, promise, proof, price, CTA, and page together, call it a package test; do not attribute the effect to one line.

## Plan power and duration

Define the minimum detectable effect from commercial materiality, not optimism or available traffic. Estimate the smallest improvement worth the implementation, operating, and opportunity cost.

Calculate sample size from:

- baseline rate, mean, distribution, and variance;
- absolute commercial MDE;
- type-I and type-II error costs;
- assignment allocation and number of arms;
- attrition, ineligible exposure, and missing outcomes;
- clustering, repeated measures, and design effect;
- multiplicity and intended segment tests;
- expected buying, fulfillment, return, and retention horizon.

Do not silently impose a universal alpha, power, sample size, or minimum runtime. Record assumptions and sensitivity. Use a validated calculator or tested script; rare events, clustered designs, interference, heavy-tailed contribution, and sequential inference require appropriate statistical expertise.

Run long enough to cover material weekday, seasonality, sales-cycle, return, cancellation, or renewal effects. Do not stop merely because planned traffic arrived while outcomes remain immature.

## Protect assignment and data quality

Randomize at the stable unit that receives the experience and can be measured without contamination. Avoid event-level pseudo-replication when one buyer creates many events.

Before reading lift:

- validate allocation and sample-ratio mismatch;
- verify assignment, exposure, identity, eligibility, and deduplication;
- inspect missing, delayed, duplicated, bot, fraud, internal, and test events;
- confirm currency, unit, tax, refund, and contribution definitions;
- check cross-device, household, account, sales-rep, geographic, and campaign contamination;
- inspect concurrent offer, product, inventory, pricing, and tracking changes;
- verify pre-period balance when applicable.

Use intent-to-treat as the primary analysis. Triggered or exposed-only analysis may diagnose mechanism but can introduce post-randomization bias and cannot silently replace ITT.

## Choose fixed or sequential inference

Prefer fixed-horizon analysis when validated sequential infrastructure is unavailable. Freeze sample, duration, primary outcome, and analysis rules before launch.

If monitoring for efficacy, use a predeclared, vetted always-valid confidence sequence, alpha-spending, or another valid sequential design. Do not repeatedly inspect ordinary p-values and stop at a convenient result. Safety, privacy, fraud, operational failure, or severe guardrail harm may stop at any time under explicit rules.

Control multiplicity across variants, outcomes, segments, and repeated looks. Treat exploratory slices as hypotheses for confirmation. Do not promote a post-hoc favorable subgroup to the primary result.

Use current primary experimentation guidance, including:

- [Microsoft pre-experiment patterns](https://www.microsoft.com/en-us/research/articles/patterns-of-trustworthy-experimentation-pre-experiment-stage/)
- [Microsoft data-quality guidance](https://www.microsoft.com/en-us/research/group/experimentation-platform-exp/articles/data-quality-fundamental-building-blocks-for-trustworthy-a-b-testing-analysis)
- [Microsoft sample-ratio-mismatch research](https://www.microsoft.com/en-us/research/publication/diagnosing-sample-ratio-mismatch-in-online-controlled-experiments-a-taxonomy-and-rules-of-thumb-for-practitioners/)
- [NIST proportion sample sizing](https://www.itl.nist.gov/div898/handbook/prc/section2/prc242.htm)
- [Always-valid inference research](https://pubsonline.informs.org/doi/10.1287/opre.2021.2135)

## Analyze downstream quality

Report:

- absolute and relative treatment effect with uncertainty;
- total incremental commercial outcome and contribution;
- outcome maturity and valid population, geography, product version, and period;
- diagnostic chain and mechanism evidence;
- qualification, activation, retention, repeat, renewal, and fulfillment;
- all guardrail movements and practical margins;
- data-quality failures and protocol deviations;
- predeclared segment effects and interaction uncertainty;
- decision: stop, revise, replicate, ramp, hold, or scale.

Distinguish no detected effect from evidence that any meaningful effect is absent. Distinguish statistical detection from business importance. Account for novelty, primacy, learning, survivorship, and long-term behavior; preserve holdouts or reverse flights when the decision warrants it.

An increase in clicks, opens, raw conversions, or attributed revenue does not establish incremental commercial value. A copy winner must survive downstream quality and guardrails.

## Use alternatives when randomization is infeasible

For low traffic, long cycles, or constrained channels:

- run target-user comprehension and task tests;
- use within-sales-process or matched-account pilots without overstating causality;
- use staggered or geographic designs only when assumptions are defensible;
- collect deposits, purchases, accepted opportunities, retained use, or other commitment evidence;
- aggregate learning across repeated comparable decisions;
- preserve the control and uncertainty.

Do not substitute LLM preference, stakeholder voting, generic benchmarks, or before/after movement for a controlled causal result. Call the result directional or provisional according to design strength.

## Make the release decision

Ship or ramp only when:

- experiment assignment and telemetry pass validation;
- the primary commercial outcome clears the predeclared practical rule;
- the confidence interval or valid sequential bound supports the decision;
- every critical guardrail passes;
- downstream outcomes have matured sufficiently;
- claims and policy remain current;
- the result generalizes to the intended rollout population or a replication/ramp plan addresses uncertainty.

If the result is underpowered, contaminated, prematurely stopped, or commercially immature, mark it inconclusive. Preserve the control, failed hypothesis, manifest, data-quality notes, and next test.

