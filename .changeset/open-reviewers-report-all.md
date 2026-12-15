---
"ai-engineering-workflow-skills": minor
---

Reviewers in `subagent-pipeline` and `review-gate` now report every semantic finding they can support with evidence, each labelled with a severity (`blocking`, `apply-if-cheap`, or `note`) and a confidence, with no cap on count and no severity cutoff. Anthropic's Opus 5 guide notes that "only report high-severity issues" or "be conservative" is followed literally and the model reports less; it recommends reporting everything and filtering in a separate pass. The orchestrator or fixer now does that filtering against the Blocker-Severity Policy, which stays the only definition of what blocks. The "Target 0-3" line is now a calibration signal for the orchestrator rather than a reviewer instruction, `review-gate` adds an optional fast-then-thorough two-pass pattern for high-risk PRs, and resolved mechanical findings stay out of scope. Both contract checks assert the rule.
