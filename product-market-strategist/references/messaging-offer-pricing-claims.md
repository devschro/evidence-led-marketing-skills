# Messaging, Offer, Pricing, and Claims

Use this module to translate positioning into buyer-relevant communication and an economically viable offer. Preserve the boundary between customer language, brand voice, proof, hypothesis, and publishable claim.

## Contents

- [Build the voice-of-customer evidence base](#build-the-voice-of-customer-evidence-base)
- [Match message to awareness](#match-message-to-awareness)
- [Construct the message hierarchy](#construct-the-message-hierarchy)
- [Design the offer](#design-the-offer)
- [Set price and packaging](#set-price-and-packaging)
- [Govern claims and influence](#govern-claims-and-influence)
- [Produce the artifact](#produce-the-artifact)
- [Quality gate](#quality-gate)

## Build the voice-of-customer evidence base

Mine first-party interviews, switching timelines, sales calls, support, reviews, churn, win/loss, search behavior, onboarding, and observed use before writing. Organize verbatim language by:

- struggling moment and trigger;
- functional, emotional, and social job;
- desired outcome and success language;
- status quo and considered alternatives;
- anxieties, habits, switching cost, and objections;
- decision criteria, proof needs, and buying role;
- price, budget, willingness to pay, and urgency.

Store each excerpt with source, date, segment, role, context, permission/rights status, and evidence ID. Do not fabricate quotations, clean up wording without marking the edit, or present a vivid quote as representative without corroboration.

Use VoC to determine what matters and how buyers naturally describe it. Layer the brand's own recognizable voice over that relevance. Do not produce copy by pasting customer language mechanically.

## Match message to awareness

Use Schwartz's awareness ladder as a heuristic:

| Buyer state | Lead with | Avoid |
|---|---|---|
| Unaware | Recognizable situation, tension, or Category Entry Point | Product-first jargon and premature CTA |
| Problem-aware | Problem mechanism, stakes, and a more useful frame | Exaggerating fear or assuming solution knowledge |
| Solution-aware | Approach, tradeoffs, and why this mechanism fits | Generic category claims |
| Product-aware | Relative value, proof, objections, offer, and risk reduction | Repeating basic education while hiding specifics |
| Most-aware | Timely reason to act, package, terms, availability, and clear CTA | Manufactured urgency |

Increase mechanism clarity, evidence quality, and angle freshness as market sophistication rises. Channel existing desire and buyer tension; do not claim copy can manufacture durable demand without a real job, value, availability, and credible proof.

## Construct the message hierarchy

Create one hierarchy per priority segment and buying situation:

1. **Primary promise:** one specific valuable outcome, constrained to what proof supports.
2. **Mechanism:** how the current product creates that outcome.
3. **Reasons to believe:** product proof, customer behavior, demonstrations, credible third parties, or qualified data.
4. **Message pillars:** three to five supporting ideas linked to distinct proof and objections.
5. **Objection responses:** truthfully reduce uncertainty, effort, financial risk, social risk, and switching anxiety.
6. **Call to action:** match commitment to awareness, ability, risk, and buying cycle.
7. **Recognizable expression:** preserve distinctive assets and brand voice.

Map messages by buyer role. A user, champion, economic buyer, technical reviewer, procurement lead, and regulator may share a position but require different outcomes and proof.

Apply Hopkins/Ogilvy discipline:

- Research before writing.
- Make a comprehensible, specific promise.
- Give a truthful reason why.
- Demonstrate rather than decorate.
- Seek one organizing creative idea.
- Test meaningful uncertainty while preserving brand recognition.

## Design the offer

Treat the offer as the complete value exchange, not a discount headline. Specify:

- target buyer and occasion;
- promised outcome and mechanism;
- included product/service and excluded scope;
- price, billing basis, commitment, and renewal;
- onboarding, implementation, delivery, and support;
- proof and eligibility;
- risk reducers such as trial, pilot, warranty, guarantee, cancellation, or milestone terms;
- urgency or scarcity only when operationally real;
- next step and expected time-to-value.

Reduce friction by increasing ability and improving prompt timing before adding pressure. Diagnose motivation, ability, and prompt using Fogg's model; never use it to justify obstruction, forced continuity, hidden terms, or coercive defaults.

## Set price and packaging

Price against customer value and the next-best alternative while respecting costs and feasible willingness to pay.

1. Define the economic value mechanism: revenue gained, cost avoided, risk reduced, time saved, or experience improved.
2. Identify the next-best alternative and its full monetary, labor, delay, risk, and switching cost.
3. Gather revealed-preference evidence first: paid purchases, renewals, expansion, paid pilots, deposits, choice behavior, loss reasons, procurement thresholds, and substitute spend.
4. Use interviews, monadic price tests, choice/conjoint, or other stated-preference methods as supporting evidence; expose hypothetical bias and sample limitations.
5. Model low/base/high acquisition, service, fulfillment, returns, churn, expansion, and contribution.
6. Choose the value metric and package fences that align price with realized value and buying behavior.
7. Test price, packaging, and terms with predeclared commercial and customer guardrails.

Use this minimum economics check:

```text
net revenue = price - discounts - refunds - taxes collected for remittance
contribution = net revenue - COGS - variable fulfillment/service - channel/payment fees
acquisition contribution = contribution over chosen payback window - CAC
```

Do not justify CAC with aspirational lifetime value. Use realized retention and contribution inside a declared payback horizon. Do not mistake high stated willingness to pay for purchase intent.

## Govern claims and influence

Classify every consequential public claim:

- **approved:** exact wording is supported and usable in the stated scope;
- **qualified:** usable only with specified qualifier, population, definition, date, or disclosure;
- **test-only:** hypothesis suitable for internal testing or non-public research, not publication;
- **prohibited:** false, misleading, unsubstantiated, unlawfully comparative, privacy-invasive, or outside authorized scope.

Record claim text, claim type, audience, channel, jurisdiction, product version, proof IDs, proof locator, sample/denominator, date range, qualifier, approval owner, review date, and expiry trigger.

Apply ethical influence only:

- Use authority that is relevant and verifiable.
- Use social proof that is real, representative, permissioned, and appropriately disclosed.
- Use scarcity and urgency only when objectively true.
- Disclose endorsements, incentives, material relationships, and atypical results as required.
- Avoid fake countdowns, disguised ads, fabricated reviews, confirmshaming, preselected paid options, obstructed cancellation, or fear disproportionate to evidence.

Treat testimonials as claims. Verify identity/permission, typicality, material connections, and whether the implied result is substantiated. Escalate regulated, health, financial, safety, environmental, comparative, performance, and quantified claims to qualified human/legal review for the relevant jurisdiction.

## Produce the artifact

```yaml
audience_and_situation: "..."
awareness_state: "..."
primary_promise:
  text: "..."
  claim_id: CLM-0001
  evidence_ids: []
mechanism: "..."
reasons_to_believe: []
message_pillars:
  - message: "..."
    role: "..."
    cep: "..."
    evidence_ids: []
    objection_addressed: "..."
offer:
  inclusions: []
  exclusions: []
  terms: "..."
  risk_reducers: []
pricing:
  next_best_alternative: "..."
  value_metric: "..."
  packages: []
  low_base_high_economics: {}
claim_matrix: []
what_to_emphasize: []
what_to_stop_saying: []
tests: []
reversal_evidence: []
```

## Quality gate

Do not publish or scale until:

- the promise follows from positioning and current product truth;
- each consequential claim has proof or an explicit non-public hypothesis label;
- wording preserves definitions, units, geography, population, time, and actual-versus-forecast status;
- customer language is contextualized and permissioned;
- the offer states material terms and operational exclusions;
- pricing has a value, alternative, WTP, margin, and payback rationale;
- urgency, authority, scarcity, and social proof are authentic;
- the CTA fits awareness, ability, risk, and buying cycle;
- the artifact states what not to emphasize and what evidence would reverse the choice.
