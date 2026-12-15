---
"ai-engineering-workflow-skills": minor
---

`subagent-pipeline` now has a Subagent Brief section for current Claude models. It separates orchestrator settings (per-role effort defaults, `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` to turn nesting off, approvals that name the action and are sent only after the applicable gates pass) from the text each brief carries: role-scoped context, code ownership only for the implementer on the owner's own repository, one finish-or-hand-over rule that works through ordinary obstacles and follows the `handover` checkpoint and stop triggers, no nested delegation, and a self-contained final report. The contract check asserts each of these within its own rule item.
