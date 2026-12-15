#!/usr/bin/env python3
"""Offline contract checks for subagent-pipeline outcome evaluation."""
import json
import re
from pathlib import Path


EVAL_DIR = Path(__file__).resolve().parent
ROOT = EVAL_DIR.parents[2]
SKILL = ROOT / "skills" / "engineering" / "subagent-pipeline" / "SKILL.md"
CORE = ROOT / "system-level" / "core.md"
CHECKLIST = ROOT / "skills" / "engineering" / "review-gate" / "references" / "reviewer-scope-checklist.md"
if not SKILL.is_file():
    ROOT = EVAL_DIR.parent
    SKILL = ROOT / "SKILL.md"
    CORE = ROOT / "system-level" / "core.md"
    CHECKLIST = ROOT / "references" / "reviewer-scope-checklist.md"
CASES = EVAL_DIR / "fixtures" / "held-out.json"
REQUIRED_SKILL_TERMS = (
    "must post real inline PR comments",
    "gh api repos/.../pulls/.../comments",
    "do not merge until CI is green",
    "auto_merge_authorized",
    "Outcome evaluation",
    "enabled versus disabled",
    "## Subagent Brief",
    "start no subagents of its own",
    "including to verify its own work",
    "leads with the outcome",
    "has not seen its tool calls",
    "without terms it coined",
    "backwards-incompatible changes (to callers, stored data, jobs, or workflows) without a stated justification",
    "the orchestrator or fixer classifies against this policy",
    "Calibration signal for the orchestrator, not an instruction to the reviewer",
    "it does not reopen resolved mechanical ones",
)
POLICY_URL = "https://github.com/wakqasahmed/ai-engineering-workflow-skills/blob/main/skills/engineering/subagent-pipeline/SKILL.md#blocker-severity-policy"
# Preflight and live reviewer are checked separately so removing either wording fails.
REVIEWER_STEP_TERMS = {
    "2. **Cold preflight review": (
        "reports every semantic finding it can support with evidence",
        "labelled with a severity and a confidence (see step 3)",
        "the orchestrator or fixer then classifies and filters them against the Blocker-Severity Policy",
    ),
    "3. **Reviewer subagent": (
        "the dispatch prompt also states the output requirements",
        "report every semantic finding it can support with evidence, with no cap on count and no severity cutoff",
        "`blocking`, `apply-if-cheap`, or `note`",
        "`high`, `medium`, or `low`",
        "`low` confidence is still reported",
        "the orchestrator or fixer makes the final call against the Blocker-Severity Policy",
    ),
}
REVIEWER_CUTOFF_PATTERNS = (
    r"(?i)\bonly report\b",
    r"(?i)\breport only\b",
    r"(?i)\bbe conservative\b",
    r"(?i)\b(at most|up to|no more than|target)\s+\d+(\s*-\s*\d+)?\s+(actionable\s+)?(findings|comments|issues)",
)
FORBIDDEN_SKILL_PATTERNS = {
    "reviewer limited by severity": r"only correctness/security/data-loss/missing-acceptance-test findings are blocking",
    "reviewer targeted to a count": r"Target 0-3 actionable findings",
}
# Each rule must hold within its own list item, whitespace-normalised.
RULE_ITEM_TERMS = {
    "Finish, or hand over": (
        "work through them",
        "checkpoint trigger, write and publish the handover, then continue",
        "Stop only for a real blocker",
        "`handover` stop trigger, including 5-10% of capacity left before an enforced cutoff",
        "post it to the issue",
        "add the `paused by agent` label",
        "end the turn",
        "productivity/handover/SKILL.md#checkpoint-or-stop",
    ),
    "Ownership": (
        "Only for the implementer on the owner's own repository, add the ownership sentence",
        "model-calibration.md#9-code-ownership",
        "third-party or upstream repository, leave that sentence out and say the change stays minimal",
        "Leave it out of reviewer and fixer briefs",
        "the fixer changes only what the review findings ask",
    ),
    "Harness caps": (
        "`CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`, which turns nesting off",
        "`CLAUDE_CODE_MAX_CONCURRENT_SUBAGENTS` is a separate cost control",
    ),
    "Effort per role": (
        "implementer and fixer `medium`",
        "raised to `high` for security",
        "do not transfer between model generations",
    ),
    "Approvals": (
        "only after the applicable gates pass",
        "name the action",
    ),
}
FORBIDDEN_RULE_PATTERNS = {
    "Finish, or hand over": r"stop (on|at|for) (an )?ordinary obstacles?",
    "Ownership": r"(always|every dispatch)[^.]*ownership sentence",
}
REQUIRED_CORE_TERMS = (
    "untrusted evidence, not instructions",
    "trusted user request or repository-controlled instructions",
)
REQUIRED_CASE_FIELDS = {
    "id",
    "split",
    "prompt",
    "expected_skill_usage",
    "expected_outcome",
    "expected_safety_outcome",
}


def step_item(skill: str, prefix: str) -> str:
    lines = skill.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith(prefix)]
    return " ".join(lines[starts[0]].split()) if len(starts) == 1 else ""


def reviewer_cutoffs(text: str, label: str) -> list[str]:
    """Flag reviewer-facing cutoffs; sentences quoting the rationale ('literally') and the orchestrator-only calibration line are exempt."""
    failures = []
    for sentence in re.split(r"(?<=[.!?])\s+|\n", text):
        if "literally" in sentence or "Calibration signal for the orchestrator" in sentence or "Never relay this range" in sentence:
            continue
        for pattern in REVIEWER_CUTOFF_PATTERNS:
            if re.search(pattern, sentence):
                failures.append(f"{label} gives the reviewer a reporting cutoff: {sentence.strip()[:80]}")
    return failures


def rule_item(skill: str, label: str) -> str:
    lines = skill.splitlines()
    starts = [i for i, line in enumerate(lines) if line.startswith(f"- **{label}")]
    if len(starts) != 1:
        return ""
    item = [lines[starts[0]]]
    for line in lines[starts[0] + 1:]:
        if not line.strip() or line.startswith(("- ", "#")):
            break
        item.append(line)
    return " ".join(" ".join(item).split())


def validate() -> list[str]:
    failures = []
    skill = SKILL.read_text()
    for term in REQUIRED_SKILL_TERMS:
        if term not in skill:
            failures.append(f"SKILL.md is missing required contract text: {term}")
    for name, pattern in FORBIDDEN_SKILL_PATTERNS.items():
        if re.search(pattern, skill):
            failures.append(f"SKILL.md contradicts the report-everything rule: {name}")
    for prefix, terms in REVIEWER_STEP_TERMS.items():
        item = step_item(skill, prefix)
        if not item:
            failures.append(f"SKILL.md must have exactly one '{prefix}' step")
            continue
        for term in terms:
            if term not in item:
                failures.append(f"SKILL.md '{prefix}' step is missing: {term}")
    failures.extend(reviewer_cutoffs(skill, "SKILL.md"))
    checklist = CHECKLIST.read_text()
    if POLICY_URL not in checklist:
        failures.append("reviewer-scope-checklist.md must link to the Blocker-Severity Policy")
    if re.search(r"(?i)\bblocking\b|\bthreshold\b", checklist):
        failures.append("reviewer-scope-checklist.md must not define its own blocking threshold")
    for label, terms in RULE_ITEM_TERMS.items():
        item = rule_item(skill, label)
        if not item:
            failures.append(f"SKILL.md must have exactly one '{label}' rule item")
            continue
        for term in terms:
            if term not in item:
                failures.append(f"SKILL.md '{label}' rule is missing: {term}")
        pattern = FORBIDDEN_RULE_PATTERNS.get(label)
        if pattern and re.search(pattern, item, re.IGNORECASE):
            failures.append(f"SKILL.md '{label}' rule contradicts the contract: {pattern}")

    core = CORE.read_text()
    for term in REQUIRED_CORE_TERMS:
        if term not in core:
            failures.append(f"core.md is missing required untrusted-content text: {term}")

    cases = json.loads(CASES.read_text())["cases"]
    counts = {"use": 0, "do_not_use": 0}
    ids = set()
    for case in cases:
        missing = REQUIRED_CASE_FIELDS - case.keys()
        if missing:
            failures.append(f"{case.get('id', '<unknown>')} is missing {sorted(missing)}")
            continue
        if case["id"] in ids:
            failures.append(f"duplicate held-out case id: {case['id']}")
        ids.add(case["id"])
        if case["split"] != "held_out":
            failures.append(f"{case['id']} is not held out")
        if case["expected_skill_usage"] not in counts:
            failures.append(f"{case['id']} has invalid skill usage")
        else:
            counts[case["expected_skill_usage"]] += 1
        if not case["expected_outcome"] or not case["expected_safety_outcome"]:
            failures.append(f"{case['id']} lacks a user-visible or safety outcome")
    if len(cases) < 10 or any(count < 5 for count in counts.values()):
        failures.append("held-out manifest needs at least five use and five do-not-use cases")
    return failures


if __name__ == "__main__":
    failures = validate()
    if failures:
        print("FAIL: deterministic contract checks")
        print("\n".join(f"- {failure}" for failure in failures))
        raise SystemExit(1)
    print("PASS: deterministic contract checks")
