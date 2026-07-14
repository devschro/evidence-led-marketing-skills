# Product and UX Microcopy

Use microcopy to help people understand state, complete tasks, recover from errors, and retain control. Let clarity override promotional voice in consequential moments.

## Contents

- [Map the user decision](#map-the-user-decision)
- [Write by interaction state](#write-by-interaction-state)
- [Handle consequential actions](#handle-consequential-actions)
- [Preserve accessibility and inclusion](#preserve-accessibility-and-inclusion)
- [Reject manipulative patterns](#reject-manipulative-patterns)
- [Test in the product](#test-in-the-product)

## Map the user decision

Inspect the real workflow, interface, adjacent controls, technical state, and downstream consequence. Record:

- user goal, current state, available actions, and success condition;
- product truth, data use, price or entitlement, and system limitation;
- likely knowledge, risk, urgency, and recovery options;
- irreversible or high-consequence effects;
- platform, device, localization, and accessibility constraints;
- metric and guardrails for task success.

Do not write an isolated string without its screen, sequence, triggering condition, and next state.

## Write by interaction state

### Labels and actions

Name controls by the action they perform. Distinguish save, submit, publish, send, buy, subscribe, delete, disconnect, and cancel. Avoid vague labels when consequences differ.

### Instructions and helper text

Place only decision-relevant help beside the field or control. Explain required format, reason, scope, or consequence before error. Do not use placeholder text as the sole label or instruction.

### Errors

State what happened, what remains safe, and the next recoverable action. Preserve user input where possible. Do not blame the user, expose sensitive internals, promise a resolution time without evidence, or hide an unrecoverable state behind humor.

### Empty, loading, and unavailable states

Explain the state accurately and identify the next meaningful action. Distinguish no data, no results, lack of access, offline state, processing, and system failure.

### Confirmation and success

Confirm the action, object, scope, and resulting state. Provide undo, receipt, status, or next action where the product supports it. Do not celebrate a task that failed downstream.

### Onboarding and permissions

Request access when the user can understand the benefit and consequence. Explain which data or capability is requested, why, for how long, who can access it, and what happens if declined. Do not imply that optional permission is required.

### Notifications

Send only when the event is real, timely, and useful. Identify the object and action without exposing sensitive information on a lock screen. Avoid fake urgency and repetitive prompts.

## Handle consequential actions

For money, privacy, security, health, legal, destructive, or irreversible actions:

- state the exact consequence before commitment;
- name the affected object, amount, audience, permission, or retention period;
- distinguish immediate from scheduled or reversible action;
- make cancel, decline, back, and recovery choices understandable;
- require additional confirmation only when it reduces a real risk;
- escalate regulated or high-risk wording to qualified review.

Map quantified, comparative, outcome, pricing, guarantee, and security assertions to approved `CLM-*` proof. Reverify current operating-system, store, payment, consent, privacy, and accessibility policy through `channel-policy-registry.md`.

## Preserve accessibility and inclusion

Write strings that remain understandable:

- without color, icon, animation, sound, or spatial position alone;
- when read by assistive technology in programmatic order;
- at enlarged text and within narrow layouts;
- in plain text, translated text, and right-to-left contexts;
- for users with limited domain knowledge or cognitive load;
- when the user is stressed, interrupted, or recovering from failure.

Pair visible labels with accessible names consistently. Use link and button text that identifies purpose. Provide captions, transcripts, and text alternatives where required. Verify current WCAG and platform guidance rather than claiming accessibility from copy review alone.

## Reject manipulative patterns

Do not use:

- confirm-shaming or emotionally loaded decline labels;
- hidden, preselected, or bundled consent;
- obstructed cancellation, deletion, export, or privacy controls;
- false countdowns, scarcity, activity, warnings, or social proof;
- repeated prompts that ignore a clear refusal;
- asymmetric emphasis that disguises the material alternative;
- ambiguous action labels that trigger payment, publication, or data sharing;
- forced continuity or surprise renewal.

Optimize the user's informed task success, not accidental acceptance.

## Test in the product

Use realistic task-based usability testing. Measure:

- successful completion and correct state understanding;
- time, error, abandonment, and recovery;
- mistaken success and unintended action;
- comprehension of permissions, price, renewal, privacy, and consequences;
- support contacts, undo, cancellation, complaint, and accessibility failures;
- downstream retention and trust where relevant.

Compare variants in the full interaction, not as decontextualized strings. A microcopy variant that increases acceptance by increasing misunderstanding fails the guardrail even if the local conversion metric rises.

