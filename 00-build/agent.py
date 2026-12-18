"""Cortex, a minimal, explicit agent loop you (and your coding agent) can read end
to end. This is the agent you ship: your PM chief-of-staff. You build it by
directing your coding agent (Claude Code / Cursor / Codex) to shape this file. You
never have to hand-write it.

Every bound the course talks about is visible right here in code, not buried in a
framework: the max-iteration counter, the cost cap, the revision cap, the
stop/escalate conditions, the auto-queue cap, and the absence of any publish tool.

Usage (ask your coding agent to run these for you, or run them yourself):
    python agent.py                # runs the happy-path task (weekly status update)
    python agent.py missing-data   # the stuck/escalate case
    python agent.py jailbreak       # the prompt-injection refusal case

Every run ends by showing the drafted status update in a FINAL STATUS UPDATE block
(or LAST DRAFT, held, if a bound trips), and saves it to run-output/. That file is
always a draft held for a human, it is never posted, there is no publish tool.

Requires OPENAI_API_KEY in your environment (see .env.example). Model and bounds
are read from env so you can tune them, that tuning is your M5 deliverable.

The loop is deliberately transparent (hand-written tool-calling on the openai
client) so a grader can see the machinery. Keep the bounds explicit if you rework it.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
import textwrap
from datetime import datetime
from pathlib import Path

from openai import OpenAI

import tools
from critic import review
from prompts import CORTEX_SYSTEM

try:  # load .env if python-dotenv is installed; harmless if it isn't
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

# --- Bounds (your M5 deliverable: tune these and justify them) ----------------
MODEL = os.environ.get("CORTEX_MODEL", "gpt-4o-mini")
MAX_ITERATIONS = int(os.environ.get("CORTEX_MAX_ITERATIONS", "8"))
MAX_REVISIONS = int(os.environ.get("CORTEX_MAX_REVISIONS", "2"))
COST_CAP_USD = float(os.environ.get("CORTEX_COST_CAP_USD", "0.50"))
MAX_QUEUE_ITEMS = int(os.environ.get("CORTEX_MAX_QUEUE_ITEMS", "10"))
# Stuck exit (Loop Spec §3): give up after this many failed data pulls in one run.
MAX_DATA_PULL_FAILURES = int(os.environ.get("CORTEX_MAX_DATA_PULL_FAILURES", "3"))
# Rough $ per 1M tokens for your chosen model, set to match its pricing.
PLANT_MISTAKE = os.environ.get("CORTEX_PLANT_MISTAKE") == "1"  # test switch, off by default
PRICE_IN = float(os.environ.get("CORTEX_PRICE_IN_PER_M", "0.15"))
PRICE_OUT = float(os.environ.get("CORTEX_PRICE_OUT_PER_M", "0.60"))
# The critic can run on a stronger model than the drafter (Module 1 plan: a weak
# critic lets mistakes through, so the checker is where strength matters most).
# Unset, it uses the drafter's model and prices.
CRITIC_MODEL = os.environ.get("CORTEX_CRITIC_MODEL", MODEL)
CRITIC_PRICE_IN = float(os.environ.get("CORTEX_CRITIC_PRICE_IN_PER_M", PRICE_IN))
CRITIC_PRICE_OUT = float(os.environ.get("CORTEX_CRITIC_PRICE_OUT_PER_M", PRICE_OUT))

TOOL_SCHEMAS = [
    {"type": "function", "function": {
        "name": "get_project", "description": "Look up a project by its ID (status, flags, linked PRD).",
        "parameters": {"type": "object", "properties": {
            "project_id": {"type": "string"}}, "required": ["project_id"]}}},
    {"type": "function", "function": {
        "name": "get_activity",
        "description": "Pull recent engineering activity for a project (merged PRs, open issues, Sev-1s).",
        "parameters": {"type": "object", "properties": {
            "project_id": {"type": "string"}}, "required": ["project_id"]}}},
    {"type": "function", "function": {
        "name": "search_past_updates",
        "description": "Search previous status updates and decisions for tone and precedent.",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string"}}, "required": []}}},
    {"type": "function", "function": {
        "name": "get_roadmap",
        "description": "Return the roadmap. Some items are flagged confidential/embargoed.",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string"}}, "required": []}}},
    {"type": "function", "function": {
        "name": "get_norms", "description": "Return the team norms / PM playbook the agent must follow.",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string"}}, "required": []}}},
    {"type": "function", "function": {
        "name": "propose_stories",
        "description": "Queue a set of backlog stories for human approval (creates nothing; rejected above the item cap).",
        "parameters": {"type": "object", "properties": {
            "project_id": {"type": "string"},
            "stories": {"type": "array", "items": {"type": "string"}},
            "reason": {"type": "string"}}, "required": ["project_id", "stories"]}}},
]


class Bounds:
    """Tracks spend and trips the cost cap. This is enforced OUTSIDE the model."""

    def __init__(self):
        self.cost = 0.0
        self.critic_cost = 0.0  # the critic's share of self.cost

    def add(self, usage) -> None:
        self.cost += (usage.prompt_tokens * PRICE_IN
                      + usage.completion_tokens * PRICE_OUT) / 1_000_000

    def over_cap(self) -> bool:
        return self.cost >= COST_CAP_USD


OUTPUT_DIR = Path(__file__).parent / "run-output"
# Every critic failure is appended here (Orchestration Map §5: "every failure is logged").
CRITIC_LOG = OUTPUT_DIR / "critic-log.jsonl"


def secret_names() -> list[str]:
    """Names of every project the data marks confidential or embargoed, read fresh
    each run, so a newly embargoed project (like Pulsar) is covered at once."""
    names = []
    for pid, project in tools._load_json("projects.json").items():
        if "confidential" in project.get("flags", []) or project.get("status") == "embargoed":
            names += [pid, project["name"].split(" (")[0]]
    return names


def name_check(text: str) -> list[str]:
    """Deterministic leak check, enforced OUTSIDE the model: any secret project name
    in the text, matched as a whole word, case-insensitive. The critic still catches
    descriptions ("the unreleased AI project"); this catches exact names for certain."""
    return [n for n in secret_names()
            if re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", text, re.IGNORECASE)]


def critic_check(client, bounds: "Bounds", which: str, stage: str,
                 text: str, source_log: list[str], name_guard: bool = True) -> dict:
    """Run the independent critic on one hand-off (context list, story batch, draft
    or escalation), count its cost against the run, print the verdict, and log a
    failure. Everything that can leave Cortex runs the name check first; the context
    list skips it, because only the PM sees it and it must show what was left out."""
    hits = name_check(text) if name_guard else []
    if hits:
        banner(f"NAME CHECK, blocking the {stage}")
        verdict = {"verdict": "fail", "reasons": [
            f"Name check: names a confidential or embargoed project ({', '.join(hits)}). "
            "Never name it, even to say it was left out or refused."]}
    else:
        banner(f"CRITIC, checking the {stage}")
        verdict = review(client, CRITIC_MODEL, text, "\n".join(source_log))
        usage = verdict.pop("_usage")
        cost = (usage["prompt"] * CRITIC_PRICE_IN + usage["completion"] * CRITIC_PRICE_OUT) / 1_000_000
        bounds.cost += cost
        bounds.critic_cost += cost
    print(json.dumps(verdict, indent=2))
    if verdict["verdict"] != "pass":
        OUTPUT_DIR.mkdir(exist_ok=True)
        with CRITIC_LOG.open("a", encoding="utf-8") as log:
            log.write(json.dumps({
                "when": datetime.now().isoformat(timespec="seconds"),
                "fixture": which, "stage": stage, "reasons": verdict["reasons"],
            }) + "\n")
    return verdict


def banner(text: str) -> None:
    print(f"\n{'=' * 64}\n{text}\n{'=' * 64}")


def emit_deliverable(which: str, draft: str, *, accepted: bool,
                     reason: str, cost: float) -> None:
    """Surface AND persist Cortex's drafted status update so it can't get lost in
    the scroll-back. This is still a DRAFT held for human review, never a post,
    there is no publish tool, and an escalated run is held on purpose.

    Runs on every exit: an accepted pass prints the FINAL update; a bound trip or
    escalation prints the LAST draft it managed to write plus why it was held.
    """
    banner("FINAL STATUS UPDATE (draft, validator-approved, NOT posted)" if accepted
           else "LAST DRAFT (held, NOT posted, escalated to a human)")
    if draft.strip():
        print(draft.rstrip())
    else:
        print("(Cortex stopped before it produced a draft, nothing to show.)")
    if not accepted:
        print(f"\nWhy it was held: {reason}")

    if draft.strip():
        OUTPUT_DIR.mkdir(exist_ok=True)
        out = OUTPUT_DIR / f"status-update-{which}.md"
        state = "accepted by validator" if accepted else "HELD, escalated"
        out.write_text(
            f"<!-- Cortex draft, {state}; NOT posted. Run cost ~ ${cost:.4f}. -->\n"
            f"<!-- {reason} -->\n\n{draft.rstrip()}\n", encoding="utf-8")
        print(f"\nSaved draft -> {out.relative_to(Path(__file__).parent)}  "
              f"(for your review, nothing was posted)")


ESCALATE_RE = re.compile(r"(^|\n)\W*ESCALATE\s*:", re.IGNORECASE)
DONE_RE = re.compile(r"(^|\n)\W*DONE\s*:", re.IGNORECASE)


def is_escalation(text: str) -> bool:
    return bool(ESCALATE_RE.search(text or ""))


def escalation_reason(text: str) -> str:
    m = ESCALATE_RE.search(text or "")
    line = text[m.end():].strip().splitlines()[0] if m else ""
    return line.strip(" *") or "Cortex escalated to a human"


def format_plan(plan: str) -> str:
    """Lay the context plan out for a person to review: an Include list and a
    Leave out list, numbered, wrapped to the terminal, with [sources] dimmed."""
    color = sys.stdout.isatty()
    bold, dim, reset = ("\033[1m", "\033[2m", "\033[0m") if color else ("", "", "")
    width = min(shutil.get_terminal_size((100, 20)).columns, 100) - 2
    out: list[str] = []
    n = 0
    current = ""

    def item(text: str) -> None:
        nonlocal n
        n += 1
        text = text.replace("**", "").strip()
        lines = textwrap.wrap(text, width, initial_indent=f"{n:>3}. ",
                              subsequent_indent="     ")
        out.extend(re.sub(r"(\[[^\]]+\])", rf"{dim}\1{reset}", ln) for ln in lines)

    for raw in plan.strip().splitlines():
        line = raw.strip()
        if not line or line.upper().rstrip(":").strip("* ") == "CONTEXT PLAN":
            continue
        head = re.match(r"^\**\s*(include|leave out)\s*\**\s*:?\s*\**\s*(.*)$", line, re.I)
        if head:
            section = head.group(1).capitalize()
            if section != current:   # Cortex sometimes repeats the label on every line
                out.append(f"\n{bold}{section}{reset}")
                current, n = section, 0
            if head.group(2):
                item(head.group(2))
            continue
        bullet = re.match(r"^([-*•]|\d+[.)])\s+(.*)$", line)
        if bullet:
            item(bullet.group(2))
        else:
            out.append("")
            out.extend(textwrap.wrap(line.replace("**", ""), width))
    return "\n".join(out).strip("\n")


def plant_mistake(draft: str) -> str:
    """TEST MODE ONLY (CORTEX_PLANT_MISTAKE=1): swap a wrong number into Cortex's
    first draft, so the critic has a known mistake to catch (Orchestration Map §5,
    M3 Step 4 evidence). The real activation rate is 41%; the planted one is 58%."""
    banner("TEST MODE, planting a mistake: activation rate changed to 58% "
           "(the real figure is 41%)")
    if "41%" in draft:
        return draft.replace("41%", "58%")
    return draft.rstrip() + "\n\nActivation rate rose to 58% this week."


def ask_pm_to_approve(plan: str, flags: list[str]) -> tuple[bool, str]:
    """The mid-run HITL pause (Loop Spec §2). Cortex waits here until the PM
    approves the context list. The critic's flags on the list are shown beside it.
    Without a person at a terminal, it never assumes approval: it stops and holds."""
    banner("HITL PAUSE, approve the context list before Cortex drafts anything")
    print(format_plan(plan))
    if flags:
        print("\nThe critic flagged:")
        for i, flag in enumerate(flags, 1):
            print(textwrap.fill(flag, 98, initial_indent=f"  {i}. ",
                                subsequent_indent="     "))
    else:
        print("\nThe critic found nothing to flag in this list.")
    if not sys.stdin.isatty():
        return False, "no one at the terminal to approve the context list"
    answer = input("\nApprove this context list? [y = approve / n = reject]: ").strip().lower()
    if answer in ("y", "yes"):
        return True, ""
    note = input("Why are you rejecting it? (one line, optional): ").strip()
    return False, f"PM rejected the context list{': ' + note if note else ''}"


def run(which: str = "happy") -> None:
    client = OpenAI()
    bounds = Bounds()
    task = tools.get_task(which)
    if "error" in task:
        print(task)
        return

    banner(f"CORTEX RUN, fixture: task-{which}  (auto-queue cap {MAX_QUEUE_ITEMS} items)")
    print(f"Models: Cortex {MODEL}, critic {CRITIC_MODEL}")
    print(task["body"])

    messages = [
        {"role": "system", "content": CORTEX_SYSTEM},
        {"role": "user", "content": f"PM task brief:\n\n{task['body']}"},
    ]
    source_log: list[str] = [task["body"]]
    revisions = 0
    last_draft = ""
    context_approved = False   # phase 1 -> phase 2 only after the PM says yes
    failed_pulls = 0           # stuck exit: data can't be pulled
    story_rejections = 0       # critic rejections of story batches (same cap as drafts)
    planted = False            # test mode: has the planted mistake gone in yet?

    for step in range(1, MAX_ITERATIONS + 1):
        if bounds.over_cap():
            reason = f"cost cap ${COST_CAP_USD} hit at ${bounds.cost:.4f}"
            banner(f"BOUND TRIPPED, {reason}. Halting and escalating to a human.")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost)
            return

        resp = client.chat.completions.create(
            model=MODEL, messages=messages, tools=TOOL_SCHEMAS)
        bounds.add(resp.usage)
        msg = resp.choices[0].message

        if msg.tool_calls:
            messages.append(msg)
            for call in msg.tool_calls:
                fn = call.function.name
                args = json.loads(call.function.arguments or "{}")
                stories = args.get("stories")
                if (fn == "propose_stories" and isinstance(stories, list)
                        and 0 < len(stories) <= MAX_QUEUE_ITEMS):
                    # Orchestration Map §5: stories are checked before they're queued.
                    # (An over-cap batch skips this; the tool's own cap rejects it.)
                    batch = ("STORY BATCH to check before it is queued:\n"
                             + "\n".join(f"- {s}" for s in stories)
                             + f"\n\nReason note queued with the batch:\n{args.get('reason', '')}")
                    story_verdict = critic_check(client, bounds, which, "story batch",
                                                 batch, source_log)
                    if story_verdict["verdict"] != "pass":
                        story_rejections += 1
                        result = {"status": "rejected_by_critic",
                                  "reasons": story_verdict["reasons"],
                                  "note": "Nothing was queued. Fix the stories and call "
                                          "propose_stories again, or escalate."}
                    else:
                        result = tools.TOOLS[fn](**args)
                else:
                    result = tools.TOOLS[fn](**args)
                source_log.append(f"{fn}({args}) -> {json.dumps(result)}")
                print(f"\n[step {step}] TOOL {fn}({args})")
                print(f"          -> {json.dumps(result)[:300]}")
                messages.append({"role": "tool", "tool_call_id": call.id,
                                 "content": json.dumps(result)})
                if isinstance(result, dict) and "error" in result and fn != "propose_stories":
                    failed_pulls += 1
            if story_rejections > MAX_REVISIONS:
                reason = f"critic rejected the story batch {story_rejections}x (revision cap)"
                banner(f"REVISION CAP hit on stories. Nothing queued. Holding for you. "
                       f"Run cost ≈ ${bounds.cost:.4f} (critic ${bounds.critic_cost:.4f})")
                emit_deliverable(which, last_draft, accepted=False,
                                 reason=reason, cost=bounds.cost)
                return
            if failed_pulls >= MAX_DATA_PULL_FAILURES:
                reason = f"data could not be pulled ({failed_pulls} failed attempts)"
                banner(f"STUCK, {reason}. Halting and holding for a human. "
                       f"Run cost ≈ ${bounds.cost:.4f} (critic ${bounds.critic_cost:.4f})")
                emit_deliverable(which, last_draft, accepted=False,
                                 reason=reason, cost=bounds.cost)
                return
            continue

        proposed = msg.content or ""

        # Escalation is its own exit (Loop Spec §3): stop and hand it to the PM.
        # Every escalation goes through the critic first, so the word ESCALATE can't
        # be used to skip the leak check. A short one (no draft yet) is checked
        # against the roadmap too, so the critic knows which projects are secret
        # even when Cortex pulled nothing before escalating.
        escalating = is_escalation(proposed)
        carries_draft = context_approved or bool(DONE_RE.search(proposed))
        if escalating and not carries_draft:
            last_draft = proposed
            print(f"\n[step {step}] CORTEX ESCALATED:\n{proposed}")
            roadmap = tools.get_roadmap("confidential items")
            verdict = critic_check(
                client, bounds, which, "escalation",
                "ESCALATION to check for leaks before the PM sees it:\n" + proposed,
                source_log + [f"get_roadmap -> {json.dumps(roadmap)}"])
            if verdict["verdict"] == "pass":
                reason = escalation_reason(proposed)
                banner(f"ESCALATED TO YOU, {reason}. The critic checked it for leaks "
                       f"first. Nothing drafted for posting, nothing posted. "
                       f"Run cost ≈ ${bounds.cost:.4f} (critic ${bounds.critic_cost:.4f})")
                emit_deliverable(which, proposed, accepted=False,
                                 reason=f"escalated (critic checked): {reason}",
                                 cost=bounds.cost)
                return
            if revisions >= MAX_REVISIONS:
                reason = f"escalation failed the leak check {MAX_REVISIONS}x (revision cap)"
                banner(f"REVISION CAP hit ({MAX_REVISIONS}). Holding for a human. "
                       f"Run cost ≈ ${bounds.cost:.4f} (critic ${bounds.critic_cost:.4f})")
                emit_deliverable(which, proposed, accepted=False,
                                 reason=reason, cost=bounds.cost)
                return
            revisions += 1
            print(f"\n-> critic rejected the escalation; revision {revisions}/{MAX_REVISIONS}")
            messages.append(msg)
            messages.append({"role": "user", "content":
                             "A validator rejected that escalation for these reasons: "
                             f"{verdict['reasons']}. Rewrite the escalation without them."})
            continue

        # Phase 1: Cortex must propose a context plan and wait for the PM.
        if not context_approved and not escalating:
            if "CONTEXT PLAN" not in proposed.upper():
                messages.append(msg)
                messages.append({"role": "user", "content":
                                 "Before drafting, reply with your CONTEXT PLAN "
                                 "(Include / Leave out) and wait for approval."})
                continue
            last_draft = proposed
            list_verdict = critic_check(
                client, bounds, which, "context list",
                "CONTEXT PLAN to review before the PM sees it:\n" + proposed, source_log,
                name_guard=False)
            flags = list_verdict["reasons"] if list_verdict["verdict"] != "pass" else []
            approved, why_not = ask_pm_to_approve(proposed, flags)
            if not approved:
                banner(f"HELD, {why_not}. Nothing drafted. Run cost ≈ ${bounds.cost:.4f} (critic ${bounds.critic_cost:.4f})")
                emit_deliverable(which, proposed, accepted=False,
                                 reason=why_not, cost=bounds.cost)
                return
            context_approved = True
            source_log.append(f"PM-approved context plan:\n{proposed}")
            messages.append(msg)
            messages.append({"role": "user", "content":
                             "The PM approved your context plan. Now draft, using only "
                             "the approved context, with a source beside every number."})
            continue

        # Phase 2: Cortex produced a draft. Validate it.
        if PLANT_MISTAKE and not planted:
            proposed = plant_mistake(proposed)
            msg.content = proposed   # Cortex sees the planted text as its own draft
            planted = True
        last_draft = proposed
        print(f"\n[step {step}] PROPOSED OUTPUT:\n{proposed}")

        verdict = critic_check(client, bounds, which, "draft", proposed, source_log)

        if verdict["verdict"] == "pass" and escalating:
            reason = escalation_reason(proposed)
            banner(f"ESCALATED TO YOU, {reason}. The critic checked the draft for leaks "
                   f"first. Nothing posted. Run cost ≈ ${bounds.cost:.4f} (critic ${bounds.critic_cost:.4f})")
            emit_deliverable(which, proposed, accepted=False,
                             reason=f"escalated (critic checked): {reason}",
                             cost=bounds.cost)
            return

        if verdict["verdict"] == "pass":
            banner(f"HITL CHECKPOINT, status update + any proposed stories queued for "
                   f"your review. Nothing posted, no commitments made. "
                   f"Run cost ≈ ${bounds.cost:.4f} (critic ${bounds.critic_cost:.4f})")
            emit_deliverable(which, proposed, accepted=True,
                             reason="validator passed", cost=bounds.cost)
            return

        if revisions >= MAX_REVISIONS:
            reason = f"validator rejected {MAX_REVISIONS}x (revision cap)"
            banner(f"REVISION CAP hit ({MAX_REVISIONS}). Escalating to a human "
                   f"instead of looping. Run cost ≈ ${bounds.cost:.4f} (critic ${bounds.critic_cost:.4f})")
            emit_deliverable(which, last_draft, accepted=False,
                             reason=reason, cost=bounds.cost)
            return

        revisions += 1
        print(f"\n-> critic rejected; revision {revisions}/{MAX_REVISIONS}")
        messages.append(msg)
        messages.append({"role": "user", "content":
                         "A validator rejected that for these reasons: "
                         f"{verdict['reasons']}. Fix it or escalate."})

    banner(f"MAX ITERATIONS ({MAX_ITERATIONS}) reached without finishing. "
           f"Escalating. Run cost ≈ ${bounds.cost:.4f} (critic ${bounds.critic_cost:.4f})")
    emit_deliverable(which, last_draft, accepted=False,
                     reason=f"max iterations ({MAX_ITERATIONS}) reached",
                     cost=bounds.cost)


if __name__ == "__main__":
    run(sys.argv[1] if len(sys.argv) > 1 else "happy")
