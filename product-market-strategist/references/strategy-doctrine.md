# Strategy Doctrine

Use this module to turn product and market evidence into a choice. Do not use it to decorate a tactic list with strategic language.

## Contents

- [Operating sequence](#operating-sequence)
- [Build the diagnosis](#build-the-diagnosis)
- [Generate real options](#generate-real-options)
- [Choose and commit](#choose-and-commit)
- [Resolve framework tensions](#resolve-framework-tensions)
- [Write the decision record](#write-the-decision-record)
- [Quality gate](#quality-gate)

## Operating sequence

Run **diagnosis -> choice -> coherent action** in that order.

1. Establish product truth, decision scope, constraints, and evidence coverage.
2. Diagnose the critical challenge that prevents the product from winning now.
3. Generate two to four mutually distinguishable ways to address that challenge.
4. Test what must be true for each option.
5. Choose one primary strategy and one fallback.
6. State exclusions, capabilities, coherent actions, measures, and reversal evidence.

Reject any supposed strategy that is only an objective, aspiration, slogan, audience description, channel list, content calendar, or collection of improvements.

## Build the diagnosis

Write a Rumelt-style kernel before recommending tactics:

```yaml
diagnosis:
  critical_challenge: "The one constraint, behavior, or market dynamic that matters most"
  product_truth_ids: [PRD-CAPA-0001]
  evidence_ids: [EVD-20260712-0001, EVD-20260712-0014]
  mechanism: "Why the challenge causes the observed outcome"
  counterevidence: [EVD-20260712-0022]
  confidence: low | medium | high
guiding_policy: "The governing approach for overcoming the challenge"
coherent_actions: []
```

Diagnose all five areas, but compress the result to the decisive issue:

- **Customer:** job, trigger, circumstance, switching forces, roles, price sensitivity, behavior, and non-consumption.
- **Category:** actual alternatives, expectations, entry points, distribution, growth, and structural change.
- **Company/product:** current capabilities, proof, brand assets, unit economics, operating limits, and strategic advantages.
- **Competition/status quo:** activity systems, switching barriers, substitutes, internal build, manual work, and doing nothing.
- **Performance/context:** acquisition, activation, retention, contribution, prior tests, timing, regulation, and external shocks.

Label each premise as fact, estimate, inference, hypothesis, or unknown. Cite evidence IDs for every material market premise. Treat missing or conflicting evidence as a decision risk, not as permission to invent certainty.

## Generate real options

Generate two to four options that differ in at least two of these choices:

- where to play: segment, job, occasion, geography, category, or distribution context;
- how to win: value mechanism, relative advantage, experience, availability, trust, or economics;
- objective and time horizon;
- required capabilities or activity system;
- explicit exclusions.

Express each option as a Porter/Martin choice system:

```yaml
option_id: DEC-OPTION-0001
where_to_play: "..."
how_to_win: "..."
objectives: [{metric: "...", target: "...", by: "..."}]
required_capabilities: []
management_systems: []
reinforcing_activities: []
tradeoffs: []
will_not_do: []
must_be_true:
  customer: []
  competition: []
  capabilities: []
  channels: []
  economics: []
evidence_for: []
evidence_against: []
```

Do not create cosmetic options that converge on the same target, promise, and channel mix. Include the status quo only when preserving it is a legitimate choice with modeled consequences.

## Choose and commit

Compare options on:

- urgent and valuable demand;
- advantage versus actual alternatives;
- proof and credibility;
- category intelligibility;
- contribution economics and payback;
- durability and defensibility;
- channel and operating compatibility;
- evidence quality and counterevidence.

Expose raw inputs, missing dimensions, weights, and sensitivity. Use scores to structure judgment; never let a weighted total conceal a failed hard gate.

Apply these hard gates:

- Reject an option whose primary promise lacks credible proof unless the strategy explicitly funds proof creation before scaling.
- Reject an option with no plausible path to positive contribution economics.
- Reject an option that requires unavailable capacity, access, authorization, or capital inside the decision horizon.
- Downgrade an option when the supposed competitor advantage is based only on absence of evidence.
- Mark the result `underdetermined` when evidence gaps dominate the ranking.

Run a sensitivity pass at base assumptions and plausible +/-20% weight or input changes. Label the choice:

- **stable:** remains first across most plausible assumptions;
- **sensitive:** changes under reasonable assumptions;
- **underdetermined:** missing evidence determines the answer.

## Resolve framework tensions

Apply these binding rules:

| Tension | Decision rule |
|---|---|
| Broad reach vs narrow ICP | Choose an economically viable playing field and initial wedge. Reach broadly within that field for memory; prioritize high-fit or in-market buyers for activation and sales. |
| Porter focus vs penetration growth | Use Porter to choose the arena and value system. Use penetration, availability, and memory principles to grow within that arena. |
| Differentiation vs distinctiveness | Seek a real advantage where evidence supports one. Build recognizable assets and availability whether or not every buyer perceives uniqueness. |
| JTBD vs segments/personas | Use JTBD to explain demand causality. Use behavioral, firmographic, demographic, and buying-role variables to size, reach, qualify, and serve. |
| Existing category vs category creation | Prefer the existing frame when it creates correct expectations. Create a category only when existing frames materially mislead and the company can fund sustained education. |
| Brand vs activation | Use brand work to build future memory and availability; use activation to convert nearer demand. Derive the mix from stage, category, price, cycle, margin, and availability. |
| Search vs latent demand | Treat search as expressed attention. Triangulate with switching behavior, workaround spend, reviews, sales, non-consumption, category entry points, and commitment. |
| Testing vs consistency | Test execution, audience, offer, and mechanics frequently. Hold positioning and distinctive assets stable long enough to build memory and learn. |
| Attribution vs causality | Use attribution for operations. Use experiments, calibrated modeling, longitudinal results, and triangulation for causal budget claims. |

Do not apply a famous ratio, law, or framework outside its empirical domain without stating the transfer assumption.

## Write the decision record

Produce one record with exactly these sections:

1. **Diagnosis:** the critical challenge, mechanism, and evidence.
2. **Primary strategy:** where to play, how to win, objective, capabilities, and coherent actions.
3. **Fallback:** the next-best option and the condition under which it becomes primary.
4. **Lean into:** the few capabilities, messages, entry points, or motions to emphasize.
5. **Do not lean into:** explicit audiences, claims, channels, categories, or features to deprioritize.
6. **Rejected options:** why each lost and the decisive evidence.
7. **Countercase:** the strongest argument against the primary choice.
8. **Reversal evidence:** observable thresholds that would invalidate or change the choice.
9. **Cheapest decision-changing test:** owner, cost/time cap, metric, threshold, and decision rule.
10. **Traceability:** product-truth IDs, evidence IDs, claim IDs, assumptions, confidence, and refresh date.

Phrase the primary strategy as a commitment, not a menu. If the result is sensitive or underdetermined, still recommend the best current action, but constrain it to learning rather than scale.

## Quality gate

Do not pass the strategy forward unless:

- the diagnosis explains the evidence better than a generic growth problem;
- the guiding policy directly addresses the diagnosis;
- actions reinforce one another and fit operating reality;
- tradeoffs make the choice meaningfully different from rejected options;
- the primary recommendation cites decisive evidence and counterevidence;
- the decision states exclusions and reversal conditions;
- tactics, positioning, economics, and measurement are mutually consistent;
- the team can identify what to do next, what to stop, and what must be learned.
