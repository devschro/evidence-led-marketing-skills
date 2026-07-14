# Measurement and Experimentation

Use this module to make the strategy falsifiable, separate operational attribution from causal evidence, and define when to stop, iterate, or scale.

## Contents

- [Start from the decision](#start-from-the-decision)
- [Build the KPI tree](#build-the-kpi-tree)
- [Choose the evidence design](#choose-the-evidence-design)
- [Specify trustworthy experiments](#specify-trustworthy-experiments)
- [Interpret without overclaiming](#interpret-without-overclaiming)
- [Write the artifacts](#write-the-artifacts)
- [Quality gate](#quality-gate)

## Start from the decision

For each objective, state:

- the commercial decision that measurement must inform;
- the behavioral mechanism expected to create the outcome;
- the unit of analysis, population, geography, product version, and time horizon;
- baseline, target, minimum meaningful effect, owner, and decision date;
- the evidence standard required before scaling or reversing strategy.

Do not begin with available dashboard metrics. Begin with the strategy's causal chain and instrument only what is needed to observe, diagnose, and decide.

## Build the KPI tree

Connect leading behavior to commercial outcome:

```text
eligible market and availability
-> reached in relevant buying situations
-> qualified attention or response
-> evaluation and activation
-> paid conversion and net revenue
-> contribution within payback window
-> retention, repeat, expansion, referral
```

Define each metric with:

- exact name and business meaning;
- numerator, denominator, exclusions, unit, currency, and time window;
- event or CRM-stage logic and deduplication rule;
- source system, owner, freshness, and known data gaps;
- segment and cohort breakdowns;
- baseline, target, guardrail, and alert threshold.

Include mental/physical availability, CEP linkage, penetration, distribution, and distinctive-asset measures when the strategy depends on future demand or brand memory. Include support, complaint, refund, fairness, privacy, reliability, and capacity guardrails where relevant.

Do not optimize an easy proxy that can move while the intended customer or commercial outcome worsens. Track both total incremental scale and efficiency.

## Choose the evidence design

Use the strongest feasible method for the decision:

1. **Randomized controlled test:** prefer user, account, store, market, or eligible-impression randomization when treatment can be assigned cleanly.
2. **Holdout or geo experiment:** use when individual assignment is impossible but comparable units and sufficient scale exist.
3. **Switchback or time-block design:** use for marketplaces or operational systems when treatment spillover can be controlled.
4. **Quasi-experiment:** use difference-in-differences, synthetic control, regression discontinuity, or matched cohorts only when assumptions can be defended and tested.
5. **Marketing mix modeling:** use for aggregate allocation questions when experiments are impractical; expose priors, collinearity, lag, saturation, uncertainty, and calibration.
6. **Attribution:** use for operational pathing and diagnostics, not as proof that the credited touch caused the outcome.
7. **Before/after observation:** treat as weak causal evidence unless alternative explanations are ruled out.

Account for contamination, spillovers, interference, novelty, seasonality, promotions, inventory, sales changes, product releases, and concurrent campaigns. State why the chosen design is credible and what it cannot establish.

## Specify trustworthy experiments

Predeclare:

```yaml
experiment_id: EXP-0001
decision: "What will change based on the result"
hypothesis:
  audience: "..."
  intervention: "..."
  mechanism: "..."
  expected_outcome: "..."
evidence_ids: []
unit_of_randomization: "..."
unit_of_analysis: "..."
eligibility_and_exclusions: "..."
control: "..."
treatment: "..."
primary_metric: "..."
guardrail_metrics: []
diagnostic_metrics: []
baseline: "..."
minimum_detectable_effect: "..."
power_and_alpha: "..."
sample_size_basis: "..."
duration_and_buying_cycle: "..."
spend_or_exposure_cap: "..."
data_quality_checks: []
stop_rule: "..."
scale_rule: "..."
decision_rule: "..."
owner: "..."
review_date: YYYY-MM-DD
```

Use one primary outcome. Treat secondary metrics as diagnostic unless multiple testing is handled explicitly. Choose a duration that covers delayed conversion, sales cycle, implementation, return/refund window, or retention behavior needed for the decision.

Before reading lift, verify:

- assignment and exposure integrity;
- sample-ratio mismatch;
- missing, duplicated, or late events;
- invariant metric movement;
- pre-period balance;
- bot, fraud, internal, or test traffic;
- instrumentation changes;
- practical effect size and confidence interval, not only a significance threshold.

Do not stop early for a convenient result unless a predeclared sequential method supports it. Do not rerun segments until a favorable story appears.

## Interpret without overclaiming

Report:

- absolute and relative effect with uncertainty;
- total incremental outcome and contribution economics;
- affected population and valid time/geography/product scope;
- guardrail movement and operational side effects;
- data-quality findings and protocol deviations;
- whether the result supports, weakens, or leaves the mechanism unresolved;
- replication, follow-up, rollout, rollback, or strategy implications.

Distinguish:

- `no detected effect` from `evidence of no meaningful effect`;
- statistical significance from business importance;
- local test validity from generalizability;
- platform-reported attribution from incremental outcome;
- short-term response from long-term customer or brand effect.

If a test is underpowered, contaminated, or stopped incorrectly, mark it inconclusive. Do not promote it to proof in the claim ledger.

## Write the artifacts

Create or update:

- **KPI tree:** metric definitions, source, owner, baseline, target, guardrail, cadence, and quality status.
- **Experiment backlog:** ranked by decision value, uncertainty, cost, risk, and time to useful learning.
- **Experiment record:** immutable pre-registration followed by dated result and decision sections.
- **Measurement limitations:** attribution caveats, blind spots, lag, missing data, and causal ceiling.

Rank tests by expected decision value, not novelty. Fix obvious defects directly. Experiment when uncertainty is material and the result could change action.

## Quality gate

Do not pass until:

- every primary strategy objective maps to a defined commercial and behavioral metric;
- definitions preserve unit, denominator, scope, and time;
- experiments state owner, cap, duration, MDE or meaningful threshold, guardrails, stop, and scale rules;
- the design covers the real buying/retention cycle;
- causal language matches design strength;
- data quality is checked before outcome interpretation;
- contribution and total incremental scale are visible;
- the team can identify what happened, what probably caused it with what confidence, and what decision follows.
