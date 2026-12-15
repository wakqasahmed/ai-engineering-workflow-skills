# Model calibration

Disclosed reference for [`writing-for-agents`](../SKILL.md): how current models read agent instructions, and what to write so they read them as intended. Each rule gives its reason and the source ID from the [source ledger](https://github.com/wakqasahmed/ai-engineering-workflow-skills/blob/main/SOURCES.md). The claims are model-relative: each names the models its source tested, so re-check them when you target another model or the source pages change.

## 1. Plain emphasis

Write "Use X when..." in place of "CRITICAL: You MUST use X when...".

Why: Anthropic reports that Claude Opus 4.5 and Opus 4.6 are more responsive to the system prompt than earlier models, so emphasis written to fix under-triggering on older models can make the tool or skill over-trigger on them. Normal wording carries the instruction on any model, so it is the safe default. (`ANTHROPIC-PROMPTING-01`, Tool usage)

## 2. Scoped rules

Write the scope and the reason into any absolute rule: "ask for approval before deleting files, because the user may have uncommitted work", rather than "never delete files", when the agent should keep responsibility for the action.

Why: Fable 5.2 treats an instruction that contains "never" as having no exceptions, so a bare "never" blocks the cases the author would have allowed. Keep the hard form for the deliberate guardrail, and still give its reason. (`ANTHROPIC-PROMPTING-01`, Fable 5.2: Keep caution from piling up)

## 3. Stated reasons

Attach the reason to each constraint: "the output is read aloud by a text-to-speech engine, so use no ellipses".

Why: the reason tells the model what the constraint protects, so it applies the constraint to cases the wording did not list. (`ANTHROPIC-PROMPTING-01`, Add context to improve performance)

## 4. Legacy scaffolding

Delete a generic cue when it repeats what the target model already does; keep every task-specific check.

Redundant for the named models:

- Generic self-checks and added verification steps: "double-check your answer", "re-verify before responding", "include a final verification step", "use a subagent to verify". Opus 5 verifies and self-corrects unprompted, and Anthropic reports that these lines cause over-verification on it and add cost with no quality gain. (Opus 5: Task scope and over-verification, Self-correction)
- Think-less lines: "answer directly without deliberating". On Fable 5.2 they no longer stop thinking at `medium` effort and above; lower the effort level instead. (Fable 5.2: Review prompts and harnesses designed for earlier models)

Test before removing:

- Anti-laziness lines: "be thorough", "if in doubt, use the tool". Anthropic reports over-triggering on the more proactive Claude 4.6 models, Opus 4.6 in particular. On other models, removal is a change to measure against your own runs.

Keep:

- Task-specific verification with an observable result: "run the project's tests before reporting done", "confirm the pushed branch exists on the remote". The Sonnet 5.5 guide recommends adding an explicit run-a-real-check instruction where low-effort runs report code done without one. (Sonnet 5.5: Verification on coding tasks)
- Independent review requirements. This repo's [`system-level/core.md`](https://github.com/wakqasahmed/ai-engineering-workflow-skills/blob/main/system-level/core.md) requires deterministic verification, remote-state checks, and an independent review pass for non-trivial changes; a model's own self-check does not replace them.

(`ANTHROPIC-PROMPTING-01`, sections as named above, plus best practices: Overthinking and excessive thoroughness, Migration considerations)

## 5. Explanations, not reasoning

Ask for a short explanation of the result, or a summary of the actions taken.

Why: an instruction to write the model's thinking or reasoning into the response, verbatim or in a fixed format such as `<thinking>` tags, can be refused with the `reasoning_extraction` category. Where a human needs the reasoning and you call the API, keep thinking enabled and set the thinking `display` to `"summarized"`, then read the summarized thinking blocks. Where the interface exposes no summary, the short explanation is the record. (`ANTHROPIC-PROMPTING-01`, Opus 5: Reasoning in the response; Fable 5.2: Safeguard refusals)

## 6. Caution sediment

Delete cautions in memory, notes, and instruction files whose reason no longer holds, and list the routine steps the agent may take without approval.

Why: these files collect cautions over time, some written by the model itself, and the model keeps obeying them after the reason expires: it asks for approvals nobody needs and holds routine work. "Act more freely" is too vague to undo this; a named list of routine steps does. Narrow stopping conditions such as "stop and review at the first error" to the cases that need them. Keep a confirmation step for risky or irreversible actions. (`ANTHROPIC-PROMPTING-01`, Fable 5.2: Keep caution from piling up)

## 7. Specific bounds

Write the bound as a number or a checkable condition: "3 to 5 sentences", not "a few sentences".

Why: a fuzzy bound leaves the model to pick its own, and the pick varies between runs. (`OPENAI-PROMPTING-02`, Reduce "fluffy" and imprecise descriptions)

## 8. Placement by prompt size

This split by size is this pack's synthesis of two provider sources; neither states a shared cutoff.

- OpenAI: put the instructions first and separate the input from them with `###` or `"""`. The article gives this with no size threshold. (`OPENAI-PROMPTING-02`)
- Anthropic, for Claude with long inputs of about 20k tokens or more: put the documents first and the query and instructions last. Anthropic reports up to 30 percent better responses this way on complex, multi-document inputs. (`ANTHROPIC-PROMPTING-01`, Long context prompting)

Why: both sources keep a clear boundary between instructions and input. Use the OpenAI order for short prompts and for OpenAI models, and the Anthropic order when a Claude prompt carries long documents.

## 9. Code ownership

Decide whether the agent may restructure the code before you write the prompt, and write one of these:

- Minimal change: leave the ownership sentence out and state the scope, for example "Fix the off-by-one in `parseRange` in `src/range.ts`; limit the change to that function and its tests."
- Restructure: add "You are the owner and long-term maintainer of this codebase, and its design is up to you."

Why: in Anthropic's testing on small coding tasks, Fable 5.2 tended to add to the existing structure when the prompt was silent or named another owner, even when that duplicated code. With the ownership sentence it was much more likely to consolidate duplicated code (about 75 percent of runs against under 10 percent), at about 70 to 80 percent more output tokens and with changes nobody asked for. A scope-limiting rule elsewhere in the same prompt does not cancel the sentence, so pair the sentence only with restructuring work. (`ANTHROPIC-PROMPTING-01`, Fable 5.2: Say who owns the code)

## Audit

Run this from the repository root to find candidate lines for rules 1, 4, and 5 in a skill pack. Each hit is a candidate, not a verdict: a quoted example, a task-specific check, or a deliberate guardrail can stay.

```bash
grep -rnEI --include='*.md' --exclude='model-calibration.md' \
  -e 'CRITICAL:|IMPORTANT:|You MUST|MUST (NOT|ALWAYS|NEVER)' \
  -e '[Dd]ouble-check (your|the) (answer|work)|[Rr]e-verify before|final verification step|subagent to (verify|double-check)|without deliberating|[Ii]f in doubt, use|[Bb]e thorough' \
  -e '<thinking>|([Ss]how|[Ww]rite( out)?|[Ee]xplain) your (reasoning|thinking|chain of thought)|[Tt]hink step[- ]by[- ]step' \
  skills AGENTS.md CLAUDE.md
```
