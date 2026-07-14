# Copy Handoff Contract

Export a model-portable copy brief after the strategic choice, positioning, proof, offer, and channel role are settled. Keep the handoff factual and decision-linked. Do not draft the final asset here.

## Contents

- [When to export](#when-to-export)
- [Required artifacts](#required-artifacts)
- [Field rules](#field-rules)
- [Claim and proof boundary](#claim-and-proof-boundary)
- [Voice evidence](#voice-evidence)
- [Angle hypotheses](#angle-hypotheses)
- [Quality gate](#quality-gate)
- [Companion-skill routing](#companion-skill-routing)

## When to export

Export the handoff when:

- a strategy or launch plan requires downstream copy assets;
- the user requests copy after product, market, position, and offer decisions;
- a channel plan names landing pages, ads, email, outbound, pricing, checkout, app-store, or product microcopy;
- another model or team needs to execute the approved strategy without reconstructing assumptions.

Do not export a publish-ready handoff while product truth, target segment, offer terms, or load-bearing proof remain unresolved. Use `evidence_mode: provisional` and enumerate the blocking evidence instead.

## Required artifacts

Create these under `.agents/product-market/` or return them inline:

1. `copy-brief.yaml` — normalized decision, reader, offer, proof, voice, channel, outcome, and constraints.
2. `message-map.md` — readable hierarchy from trigger and current belief to promise, mechanism, proof, objection, offer, and CTA.
3. `angle-matrix.json` — two to five materially different, evidence-linked expression hypotheses when alternatives are useful.

Reuse the templates in `assets/templates/`. Preserve `PRD-*`, `EVD-*`, `DMD-*`, `DEC-*`, `CLM-*`, and `EXP-*` IDs.

## Field rules

Require:

- decision and as-of date;
- geography, jurisdiction, and language;
- asset, channel, placement, traffic source, and destination;
- reader segment, role, trigger, job, stakes, and actual alternative;
- funnel stage and explicitly labeled awareness hypothesis;
- current belief/behavior and desired next belief/action;
- product mechanism and differentiated capability/value;
- offer, price, material terms, availability, fulfillment, exclusions, and risk reversal;
- claim IDs and status, objections, and proof requirements;
- CTA and commitment level;
- voice sources, distinctive assets, and prohibited tonal moves;
- accessibility, legal, policy, format, and operational constraints;
- primary commercial outcome, quality horizon, guardrails, and minimum worthwhile effect.

Write `unknown` rather than guessing. Separate verified fields from assumptions. Name the owner who can resolve each load-bearing unknown.

## Claim and proof boundary

For every `CLM-*`, include:

- exact approved or proposed wording;
- express and reasonable implied meaning;
- claim type;
- `EVD-*` and `PRD-*` support;
- population, geography, time window, denominator, and typicality where relevant;
- required qualifier and placement;
- approval owner;
- status: `approved`, `qualified`, `test_only`, or `prohibited`;
- verified and refresh dates.

Do not treat a testimonial as substantiation. Do not expect a footnote to cure a misleading headline. Do not promote `test_only` or `prohibited` wording into publishable copy.

## Voice evidence

Link approved positive and negative brand examples rather than assigning only adjectives. Separate:

- company voice;
- founder/expert language;
- attributable customer language;
- third-party commentary.

For each source, record provenance, date, channel, audience, approval/rights status, and why it is representative. Customer language may guide concepts and vocabulary; it does not become product truth or a publishable quotation without provenance and permission.

## Angle hypotheses

For each angle include:

- angle ID and name;
- reader trigger and belief/tension;
- promise and mechanism;
- load-bearing claim and proof IDs;
- observed objection addressed;
- awareness/occasion fit;
- evidence strength;
- risk, exclusion, or failure condition;
- causal hypothesis and downstream outcome;
- status: `supported`, `exploratory`, `rejected`, or `selected`.

Generate materially different angles. Do not fill a quota with synonyms. Select one primary and one fallback only when the strategic evidence supports the choice.

## Quality gate

Before handoff verify:

- product and roadmap are separated;
- every material claim has status and proof scope;
- offer terms and availability are explicit;
- audience, promise, offer, and CTA match the selected channel role;
- awareness remains a hypothesis unless directly researched;
- voice sources are attributable and usable;
- no customer language, proof, urgency, scarcity, comparison, or certainty is invented;
- outcomes and guardrails favor qualified commercial value over clicks or opens;
- unknowns and decision owners are visible;
- downstream copy cannot accidentally present an internal hypothesis as an approved fact.

## Companion-skill routing

When `evidence-led-copywriter` is available, direct it to consume the three handoff artifacts plus the current product truth, proof ledger, and strategy decision. The copy skill owns channel-native expression, editing, variants, and copy tests. This strategy skill continues to own upstream truth, demand, choice, positioning, offer, channel role, and proof status.

If the companion is unavailable, deliver the same files. Do not create a hidden dependency or embed copywriting formulas into this strategist.

