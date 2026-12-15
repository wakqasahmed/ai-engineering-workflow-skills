# Model calibration

Disclosed reference for [`writing-for-agents`](../SKILL.md): how current models read agent instructions, and what to write so they read them as intended. Each rule gives its reason and the source ID from [`SOURCES.md`](../../../../SOURCES.md). The default-behaviour claims are model-relative; re-check them when the source pages change.

## 1. Plain emphasis

Write "Use X when..." in place of "CRITICAL: You MUST use X when...".

Why: Claude models from Opus 4.5 on are more responsive to the system prompt, so emphasis written to fix under-triggering on older models now makes the tool or skill over-trigger. Soften it to normal wording. (`ANTHROPIC-PROMPTING-01`, Tool usage)

## 2. Scoped rules

Write the scope and the reason into any absolute rule: "ask for approval before deleting files", rather than "never delete files", when the agent should keep responsibility for the action.

Why: Fable 5.2 treats an instruction that contains "never" as having no exceptions, so a bare "never" blocks the cases the author would have allowed. Keep the hard form for the deliberate guardrail, and still give its reason. (`ANTHROPIC-PROMPTING-01`, Fable 5.2: Keep caution from piling up)

## 3. Stated reasons

Attach the reason to each constraint: "the output is read aloud by a text-to-speech engine, so use no ellipses".

Why: the reason tells the model what the constraint protects, so it applies the constraint to cases the wording did not list. (`ANTHROPIC-PROMPTING-01`, Add context to improve performance)

## 4. Legacy scaffolding

Delete these classes of line when the pruning no-op test reaches them, because on Opus 5+ and Fable 5.2 they cost more than nothing:

- Self-check lines: "double-check your answer", "re-verify before responding". Opus 5 already catches its own mistakes; the extra check compounds with that and adds cost with no gain.
- Verification steps: "add a final verification step", "use a subagent to verify". These cause over-verification on Opus 5.
- Think-less lines: "answer directly without deliberating". Fable 5.2 keeps thinking at `medium` effort and above anyway; lower the effort level instead.
- Anti-laziness lines: "be thorough", "if in doubt, use the tool". Current models are proactive, so these cause over-triggering.

(`ANTHROPIC-PROMPTING-01`, Opus 5: Task scope and over-verification, Self-correction; Fable 5.2: Review prompts and harnesses designed for earlier models; best practices: Overthinking and excessive thoroughness, Migration considerations)

## 5. Explanations, not reasoning

Ask for a short explanation of the result, or a summary of the actions taken.

Why: an instruction to write the model's thinking or reasoning into the response, verbatim or in a fixed format such as `<thinking>` tags, can be refused with the `reasoning_extraction` category. Where a human needs the reasoning, read the summarized thinking blocks instead. (`ANTHROPIC-PROMPTING-01`, Opus 5: Reasoning in the response; Fable 5.2: Safeguard refusals)

## 6. Caution sediment

Delete cautions in memory, notes, and instruction files whose reason no longer holds, and list the routine steps the agent may take without approval.

Why: these files collect cautions over time, some written by the model itself, and the model keeps obeying them after the reason expires: it asks for approvals nobody needs and holds routine work. "Act more freely" is too vague to undo this; a named list of routine steps does. Narrow stopping conditions such as "stop and review at the first error" to the cases that need them. Keep a confirmation step for risky or irreversible actions. (`ANTHROPIC-PROMPTING-01`, Fable 5.2: Keep caution from piling up)

## 7. Specific bounds

Write the bound as a number or a checkable condition: "3 to 5 sentences", not "a few sentences".

Why: a fuzzy bound leaves the model to pick its own, and the pick varies between runs. (`OPENAI-PROMPTING-02`, Reduce "fluffy" and imprecise descriptions)

## 8. Placement by prompt size

- Short prompt: put the instructions first and separate the input from them with `###` or `"""`. (`OPENAI-PROMPTING-02`)
- Long input, about 20k tokens or more: put the documents first and the query and instructions last. Anthropic reports up to 30 percent better responses this way on complex, multi-document inputs. (`ANTHROPIC-PROMPTING-01`, Long context prompting)

Why: both sources agree on a clear boundary between instructions and input; the order changes with the size of the input.

## 9. Code ownership

State who owns the code in any instruction that sends an agent into a codebase.

- The user owns it and wants minimal change: say so, and leave out ownership language.
- The agent should improve the structure: say "You are the owner and long-term maintainer of this codebase, and its design is up to you."

Why: Fable 5.2 adds to the existing structure when the prompt is silent or names another owner, even when that duplicates code. Told the code is its own, it consolidates and makes related fixes, at a cost of more tokens and unrequested changes. A scope-limiting rule elsewhere in the prompt does not cancel the ownership sentence. (`ANTHROPIC-PROMPTING-01`, Fable 5.2: Say who owns the code)

## Audit

Run this from the repository root to find candidate lines for rules 1, 4, and 5 in a skill pack. Each hit is a candidate, not a verdict: a quoted example or a deliberate guardrail can stay.

```bash
grep -rnEI --include='*.md' --exclude='model-calibration.md' \
  -e 'CRITICAL:|IMPORTANT:|You MUST|MUST (NOT|ALWAYS|NEVER)' \
  -e '[Dd]ouble-check (your|the) (answer|work)|[Rr]e-verify before|final verification step|subagent to (verify|double-check)|without deliberating|[Ii]f in doubt, use|[Bb]e thorough' \
  -e '<thinking>|(show|write( out)?|explain) your (reasoning|thinking|chain of thought)|think step[- ]by[- ]step' \
  skills AGENTS.md CLAUDE.md
```
