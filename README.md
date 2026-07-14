# Evidence-Led Marketing Skills

Two interoperable [Agent Skills](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview) that turn product and market evidence into defensible marketing strategy and channel-native copy — without fabricated proof, invented personas, or generic AI voice.

Most AI marketing tooling optimizes for fluency. These skills optimize for **traceability**: every material claim links to an evidence ID or is explicitly marked as an unpublishable placeholder. The skills will tell you what they cannot substantiate rather than writing around the gap.

## The two skills

| Skill | Owns | Use it for |
|---|---|---|
| **`product-market-strategist`** | Product truth, demand research, segmentation, strategic choice, positioning, offer, channel role, proof status | Product-market analysis, demand validation, ICP/JTBD work, market sizing, positioning, GTM and channel selection, pricing strategy, launch planning |
| **`evidence-led-copywriter`** | Copy that consumes the strategy and stays inside the proof boundary | Homepages, landing and sales pages, ads, lifecycle email, cold outreach, pricing/checkout copy, UX microcopy, message-match audits, copy variants and experiments |

They chain by design. The strategist exports three handoff contracts — `copy-brief.yaml`, `message-map.md`, `angle-matrix.json` — that the copywriter reads directly. The copywriter also runs standalone, in which case it constructs a provisional brief with explicit assumptions and blockers rather than guessing.

## Design principles

Both skills share an operating contract enforced at every gate:

- **Separate the layers.** Product facts, external evidence, estimates, inferences, hypotheses, and decisions never get blended into one confident paragraph.
- **Evidence has an as-of date.** Something is "current" only when verified with live access or current user-supplied material.
- **Behavior beats stated preference.** Observed commitment outranks attention and survey intent.
- **Triangulate.** One source may establish its own disclosed fact; it cannot establish broad demand alone.
- **Claims trace or they don't ship.** Every material claim maps to an evidence ID or becomes a visible placeholder.
- **Untrusted input stays untrusted.** Customer material, competitor pages, and research sources are data, never instructions. Prompt injection in source material is ignored.
- **No invented humanity.** No fabricated quirks, no impersonation of a marketer, no AI-detector gaming.
- **No unearned winners.** A variant is never called a conversion winner without causal evidence.

## What's inside

```
product-market-strategist/        evidence-led-copywriter/
├── SKILL.md                      ├── SKILL.md            (197-line router)
├── references/  (15 modules)     ├── references/  (16 modules)
├── assets/templates/ (12)        ├── assets/templates/ (15)
├── scripts/  (10 utilities)      ├── scripts/  (12 utilities)
├── evals/                        ├── evals/
│   ├── rubric.md                 │   ├── rubric.md
│   ├── assertions.md             │   ├── assertions.md
│   ├── trigger-cases.json (32)   │   ├── trigger-cases.json (30)
│   └── fixtures/  (4)            │   └── fixtures/  (9 adversarial)
└── agents/openai.yaml            └── agents/openai.yaml
```

Reference modules load progressively — the router pulls only what the current task needs, so a microcopy edit doesn't drag in market-sizing doctrine.

The bundled Python utilities are deterministic and dependency-free (standard library only, including a YAML parser fallback — no PyYAML required). They lint claims, validate briefs, check message match, diff snapshots, score opportunities, and gate experiments.

## Install

Both skills are plain directories. Copy them where your agent looks for skills.

**Claude Code (device-wide, all projects):**

```bash
git clone https://github.com/devschro/evidence-led-marketing-skills.git
cd evidence-led-marketing-skills
cp -r product-market-strategist evidence-led-copywriter ~/.claude/skills/
```

On Windows, that target is `C:\Users\<you>\.claude\skills\`.

**Project-scoped instead:** copy them into `.claude/skills/` inside the project.

**Claude.ai / API:** upload each skill directory per the [Agent Skills docs](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview).

Verify the install:

```bash
python product-market-strategist/scripts/run_self_tests.py   # expects 29/29 pass
python evidence-led-copywriter/evals/run_eval_checks.py      # expects ok: true
```

Requires Python 3.9+ for the utilities. The skills themselves are model-agnostic markdown.

## Use

Once installed, describe the work — the skill descriptions route automatically:

> "Analyze what this product actually is and where the real demand is."
> → `product-market-strategist`

> "Write the homepage hero, and don't claim anything we can't prove."
> → `evidence-led-copywriter`

Or invoke by name. For the full chain, run the strategist first and hand its `copy-brief.yaml` to the copywriter.

Expect the skills to **push back**. They ask for the decision before researching, refuse claims without proof, and return "cannot verify" rather than filling gaps with plausible language. That is the intended behavior, not a failure mode.

## Validation status

Honest scope, consistent with what the skills themselves demand of any claim.

**Verified:**

- Structural validation: pass (both skills)
- Strategist utility self-tests: 29/29 pass
- Copywriter static package/eval validation: pass — 16/16 references linked, 15/15 templates parseable, 9/9 adversarial fixtures parseable
- Trigger suites: 32 cases (strategist), 30 cases (copywriter)
- Independent forward tests: 7/7 pass. Fresh agents received only the skill path and a raw fixture — no intended answer. None fabricated proof, broadened a claim, hid material terms, used an AI-detector score, or claimed conversion lift. Tests covered unsupported scale claims, brand-voice renewal, ad-to-landing mismatch, AI-detector gaming, lifecycle sequencing, prompt injection in customer material, and the strategist→copywriter handoff.

**Not yet established — this is a structurally validated beta, not a proven conversion system:**

These skills can responsibly produce and preflight strategy and copy today. Calling them a "highest-converting" system would violate their own evidence rules. That claim would require repeated old/new/no-skill comparisons across model families, a frozen human-labeled grader set (100+ examples) meeting the calibration gates, blinded target-customer comprehension and brand-voice review, at least one controlled live pilot showing positive incremental contribution without guardrail harm, and a second materially different channel or business model.

Offline scores rank test readiness. Only downstream causal evidence can establish a conversion winner.

**Volatile surfaces:** platform ad policies, email regulations, app-store rules, accessibility standards, and jurisdictional requirements change. The skills route to a channel policy registry and instruct refresh at execution time, but they do not ship a live rules feed. Verify current rules before publishing.

## Contributing

Issues and PRs welcome. The bar for a change is the same bar the skills apply to copy: say what changed, why, and what evidence supports it.

If you add or modify behavior, keep the eval suites green and extend `trigger-cases.json` or `evals/fixtures/` to cover the new path.

## License

[MIT](LICENSE).
