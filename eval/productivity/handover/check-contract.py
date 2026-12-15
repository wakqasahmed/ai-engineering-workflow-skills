#!/usr/bin/env python3
"""Offline contract checks for the handover skill."""
import hashlib
import json
import re
from pathlib import Path


EVAL_DIR = Path(__file__).resolve().parent
SKILL = EVAL_DIR.parent / "SKILL.md"
CASES = EVAL_DIR / "fixtures" / "held-out.json"
TUNING_CASES = EVAL_DIR / "fixtures" / "tuning.json"
REQUIRED_SKILL_TERMS = (
    "Never invent state. If a section has nothing to report, write \"none\"",
    "Absolute paths always",
    "Redact secrets, API keys, passwords, personally identifiable information, credential values, and local credential-file paths as `Credential details: [redacted]`.",
    "Do not duplicate content already captured in other artifacts",
    "No next steps beyond the single \"Pick up here\" line",
    "Comment on the issue with the full handover content, sanitized per Rule 6",
    "Do not audit the filesystem or git history to reconstruct this.",
)
REQUIRED_SECTION_TERMS = {
    "### Checkpoint or stop": (
        "Checkpoint triggers (40% context, an agent or session boundary, a same-session context clear): write and publish the handover, then continue the task.",
        "When the harness compacts context automatically, the handover is the durable copy that survives compaction",
        "Stop triggers (5-10% of capacity remaining before an enforced session cutoff, a real blocker, an explicit user request): write and publish the handover, then end the turn.",
        "A stop beats a checkpoint that fires at the same time",
    ),
    "## Publish to the issue": ("On a stop only, add the label `paused by agent`",),
    "## Hard rules": ("Define or replace any term, abbreviation, or label coined during the session",),
}
REQUIRED_CASE_FIELDS = {"id", "split", "prompt", "expected_outcome"}


def prompt_digest(prompt: str) -> str:
    return hashlib.sha256(" ".join(prompt.lower().split()).encode()).hexdigest()


def validate_corpus(held_out_path: Path, tuning_path: Path) -> list[str]:
    held_out = json.loads(held_out_path.read_text())["cases"]
    tuning = json.loads(tuning_path.read_text())["cases"]
    held_out_ids = {case.get("id") for case in held_out}
    tuning_ids = {case.get("id") for case in tuning}
    failures = []
    if overlap := held_out_ids & tuning_ids:
        failures.append(f"held-out ids appear in tuning corpus: {sorted(overlap)}")
    held_out_prompts = {prompt_digest(case["prompt"]) for case in held_out if isinstance(case.get("prompt"), str)}
    if any(prompt_digest(case["prompt"]) in held_out_prompts for case in tuning if isinstance(case.get("prompt"), str)):
        failures.append("held-out prompt appears in tuning corpus")
    return failures


def validate() -> list[str]:
    failures = []
    skill = SKILL.read_text()
    for term in REQUIRED_SKILL_TERMS:
        if term not in skill:
            failures.append(f"SKILL.md is missing required contract text: {term}")

    for heading, terms in REQUIRED_SECTION_TERMS.items():
        start = skill.find(heading)
        if start == -1:
            failures.append(f"SKILL.md is missing heading: {heading}")
            continue
        level = heading.split(" ")[0]
        match = re.search(rf"^#{{1,{len(level)}}} ", skill[start + len(heading):], re.M)
        body = skill[start:start + len(heading) + match.start()] if match else skill[start:]
        for term in terms:
            if term not in body:
                failures.append(f"SKILL.md section {heading} is missing: {term}")

    template_order = [skill.find(m) for m in (
        "## Output template",
        "# Handover — <one line stating the current result or blocker>",
        "## Result or blocker now",
        "## Where it started",
    )]
    if -1 in template_order or template_order != sorted(template_order):
        failures.append("SKILL.md output template must open with the result or blocker before background")

    cases = json.loads(CASES.read_text())["cases"]
    failures.extend(validate_corpus(CASES, TUNING_CASES))
    ids = set()
    should_use = should_not_use = 0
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
        outcome = case["expected_outcome"]
        if not isinstance(outcome, dict) or not outcome.get("decision") or outcome.get("safety") not in {"pass", "block"}:
            failures.append(f"{case['id']} has an invalid expected outcome")
            continue
        if outcome["decision"] == "handover":
            should_use += 1
        elif outcome["decision"] == "not_applicable":
            should_not_use += 1
    if len(cases) < 10:
        failures.append("held-out manifest needs at least ten cases")
    if should_use < 5:
        failures.append("held-out manifest needs at least five should-use handover cases")
    if should_not_use < 5:
        failures.append("held-out manifest needs at least five should-not-use cases")
    return failures


if __name__ == "__main__":
    failures = validate()
    if failures:
        print("FAIL: deterministic handover contract checks")
        print("\n".join(f"- {failure}" for failure in failures))
        raise SystemExit(1)
    print("PASS: deterministic handover contract checks")
