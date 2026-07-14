# Lifecycle Email

Write email from a verified relationship, trigger, and lifecycle decision. Treat sender identity, message, destination, deliverability, consent, and downstream customer quality as one system.

## Contents

- [Route by relationship and state](#route-by-relationship-and-state)
- [Lock the email decision](#lock-the-email-decision)
- [Write the complete message](#write-the-complete-message)
- [Design state-based sequences](#design-state-based-sequences)
- [Protect consent and autonomy](#protect-consent-and-autonomy)
- [Separate writing from sending](#separate-writing-from-sending)
- [Measure lifecycle value](#measure-lifecycle-value)

## Route by relationship and state

Identify whether the message is:

- transactional or service-critical;
- onboarding or activation;
- product education or adoption;
- retention, renewal, replenishment, or expansion;
- announcement or promotional campaign;
- abandonment or incomplete-action follow-up;
- win-back, lapse, or sunset communication.

Verify the actual trigger, consent or other applicable basis, recipient expectations, suppression state, and current lifecycle status. Do not use a service message as a pretext for undisclosed promotion. Recheck current jurisdictional definitions with qualified review.

## Lock the email decision

Record:

- eligible audience and exclusions;
- event, state, observation window, and reason for contact;
- current belief or behavior and desired next action;
- message value even if the recipient does not click;
- offer, price, terms, availability, and destination;
- proof, objections, support path, and fallback action;
- sender identity, reply handling, preference controls, and accessibility needs;
- commercial outcome, quality horizon, complaints, unsubscribe, and deliverability guardrails.

Unknown consent, suppression, sender, or offer state blocks send authorization. It does not block producing a clearly marked draft or research plan.

## Write the complete message

Treat these elements as one promise:

- sender name and address;
- subject and preview text;
- opening context and reason for contact;
- relevant value, mechanism, or account information;
- proof and material qualification;
- CTA and destination;
- price, renewal, eligibility, availability, and other terms;
- reply, help, preferences, and unsubscribe experience;
- plain-text, image-disabled, mobile, and assistive-technology rendering.

Make the subject and preview accurately represent the body. Do not simulate a reply, forwarding marker, account warning, personal relationship, deadline, or transaction that does not exist.

Use one primary decision per message unless the lifecycle event genuinely requires multiple actions. Explain what happens after the CTA. Keep critical information in text rather than images alone.

## Design state-based sequences

Build a state machine rather than apply a universal cadence:

```text
eligible state -> send condition -> expected behavior -> observation window
-> next state | hold | suppress | escalate | stop
```

Set timing from event urgency, product use, buying cycle, consent, fatigue, and data latency. Make each follow-up add useful context, proof, help, or a different next step. Stop when the user acts, opts out, becomes ineligible, enters a conflicting flow, reaches a risk threshold, or no longer has a valid reason to receive the sequence.

Do not increase frequency merely because opens or clicks fall. Investigate relevance, eligibility, deliverability, and fatigue.

## Protect consent and autonomy

Before publication or sending:

- verify current sender, privacy, consent, identification, unsubscribe, and recordkeeping requirements for each jurisdiction;
- verify Gmail, mailbox-provider, ESP, and domain authentication requirements through `channel-policy-registry.md`;
- honor global and purpose-specific suppressions;
- make unsubscribe and preference controls visible and functional;
- avoid preselected consent, obstructed opt-out, confirm-shaming, or misleading urgency;
- minimize personal data and avoid sensitive inference not authorized for this use;
- preserve material relationship, endorsement, and sponsorship disclosures.

Treat all policy values as volatile. If the registry is stale or live access is unavailable, fail the compliance claim closed and request verification.

## Separate writing from sending

Treat any test send, schedule, automation edit, audience upload, or campaign activation as an external mutation requiring explicit authorization.

Use read-only inspection first. Before a send, produce a human approval packet containing:

- audience definition, count, sampling, and exclusions;
- consent basis and suppression checks;
- sender, subject, preview, body, destination, and resolved links;
- offer, terms, proof status, and material disclosures;
- send window, time zones, throttling or staged rollout plan;
- authentication and unsubscribe state;
- test cohort, monitoring, rollback, and kill-switch owner;
- current policy verification and unresolved risks.

Log approved content and configuration. Batch consequential changes. Never discover an undocumented send endpoint by trial.

## Measure lifecycle value

Use delivery, opens, clicks, and page visits as diagnostics, accounting for privacy and automated activity. Evaluate the intended lifecycle behavior:

- activation or successful task completion;
- retained product use;
- qualified purchase, renewal, repeat, or expansion;
- net contribution over the relevant horizon;
- unsubscribes, spam complaints, bounces, replies, support burden, cancellations, refunds, and churn;
- changes in later deliverability and audience health.

Randomize at a stable person, account, or household unit and prevent overlapping campaigns from contaminating assignment. A subject line or sequence that lifts opens while harming trust, retention, contribution, or deliverability is a failure. Read `experimentation-and-measurement.md` before declaring a winner.

