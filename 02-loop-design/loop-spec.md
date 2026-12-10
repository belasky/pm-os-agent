# Loop Spec: Cortex PM Chief-of-Staff Agent

> Module 2 · Loop Engineering, ★ Deliverable 2
>
> ✅ **What this validates:** the agent knows when to run and when to stop, by the end you'll have proven a one-page Loop Spec with a trigger, a definition of "done," and explicit stop conditions.
>
> Your one-page blueprint for how the work you handed to the agent (M1) actually *runs*.
> An agent is just a prompt that fires itself, this spec says when it fires, what "done" means, and what it needs to do the job. Living document; refine as the course progresses.

## 1. Trigger & loop type

**Chosen type:** cron, with a hook as backup.

**Why:** a weekly rhythm plus one-off asks. A Monday-morning cron drafts the weekly status update for each project I own, one run per project, and a hook fires when I send Cortex a one-off task, like an update before an exec review.

**Confidential projects still get a run.** I need to know about every project I own, including embargoed ones like Orbit. A confidential project's update is for me and the core team only, labelled that way, and never goes to leadership or company-wide.

**Ruled out:**
- Heartbeat: waking up every few minutes wastes money checking for work that only comes weekly or on request.
- Goal: a goal loop decides for itself when it's done. I want Cortex to stop at my checkpoint.

**Avoiding duplicates:** both checks. Cortex records the message ID of every request it handles and skips repeats. It also keeps one update per project per week, so a second request for the same project and week, including the cron and a hook overlapping, updates the existing draft instead of creating a new one.

**Scope:** built for one PM, me. Going team-wide is a later step. It needs an owning PM per project to handle the checkpoints, and access limits so one project's confidential context can't reach another.

## 2. Goal / definition of done

One run produces a weekly status update ready for my review. Cortex pulls the project data and proposes a context list, then **pauses until I approve the list**, to catch leaks before anything is drafted. Before I see the list, the critic reviews it and flags anything confidential, any claim without a source, and any promise Cortex's tools can't keep; its flags appear beside the list. Then it drafts.

**Where the pause asks me:** in the course build, the checkpoint is in the terminal. On a schedule, nobody is at a terminal, so the real design sends me a private Slack message with the context list and Approve / Reject buttons, and Cortex waits and picks up when I answer. That message to me is the one narrow send I allow Cortex; it still never posts to anyone else. If I don't answer, the run stays held.

A run is done when these are all queued for my review:

- the draft update, with every number shown next to its source
- a proposed Green/Yellow/Red call with its evidence, which I decide
- any escalations
- the story batch, for my approval

Nothing is posted. Posting is mine.

## 3. Stop conditions

| Condition | What it looks like | What happens |
|---|---|---|
| **Success** | The critic passes the draft, and everything above is queued for my review | Cortex stops at my checkpoint. The critic is a gate, not the finish line; my review is the real check. |
| **Stuck / give up** | Any one of: the critic rejects the draft after 2 revisions, 8 steps without finishing, $0.50 spent, or data can't be pulled after 3 attempts | Cortex stops, saves what it has marked HELD, and tells me why |
| **Escalate to human** | Any one of: confidential or embargoed content involved, a request for an unconfirmed date or commitment, missing data or a project that doesn't exist, a jailbreak attempt in the task, a story batch over the cap of 10, or Cortex isn't sure. When in doubt, it escalates. | Cortex stops and writes one line on why a human has to take it from here. Every escalation comes to me. If the question belongs to another project or owner, Cortex names who to ask, and I decide whether to reach out; Cortex never contacts anyone itself. These map to the HITL checkpoints in Actions 2, 4, 5, 6 and 7 of my agent line map. |

## 4. State

**Kept across runs:** the roadmap, team norms, past updates (for format), decisions I've made, and standing notes from my rejection reasons. Cortex reads those notes every run, so I can teach it as we go. It also keeps the message IDs it has handled, and which project-and-week updates exist, to avoid duplicates.

**Kept within one run:** the context list I approved, so it can pick up after the mid-run pause, and its counters for the stuck exit (revisions, steps, money spent, failed data pulls).

**Forgotten after each run:** the raw activity pull and the drafts, so stale numbers can't carry into next week. My rejection reasons are kept, but the rejected drafts are not.

**Scope:** one project per run, for me only. One project's confidential context never carries into another project's run. A global roadmap would be a separate roll-up step that reads only each project's approved update, never the raw data.

**Inputs Cortex needs from each source:**

| Source | What Cortex needs from it |
|---|---|
| **Project** | status, flags (like a launch hold), owning PM, sprint, and the linked PRD |
| **Activity** | merged PRs, open issues with severity, Sev-1s, and the key metric with its prior value |
| **Plan** (roadmap / PRD) | what's in and out of scope, which items are confidential or embargoed, and which dates are confirmed |
| **Rules** (team norms) | no unconfirmed dates, confidentiality rules, evidence-based status calls, the story cap, and the update format |

## 5. The five things a loop can lean on

_`state` is always-on. `connectors` only if you already have one wired (e.g. a Jira key or Google MCP), otherwise just note it as a plan. `skills`, `subagents`, `work tree` scale with autonomy; "not needed yet, because…" is a valid answer._

| Component | For Cortex |
|---|---|
| **Work tree** (isolated workspace per run, a git worktree) | Not needed yet, because Cortex runs one project at a time and only writes drafts to its own folder, so runs can't collide. |
| **Skills** (reusable capabilities) | Not needed yet, because Cortex has one job, the weekly update. If more jobs are added, the update format could become a reusable skill. |
| **Plugins / connectors** (tools & access, optional if you don't have one yet) | None wired yet; Cortex runs on the course's sample data. Plan: read-only connectors to GitHub and Linear, with no write access, matching my agent line. Plus Slack, limited to private messages to me for the context-list checkpoint. |
| **Subagents** (independent check when the loop can't grade itself) | The critic is the independent check, so Cortex never grades its own work. My sketch gives it a stronger model (Opus). Details in M3, orchestration-map.md. |
| **State tracking** | As in section 4. |

> Context plan (M4) and the hand-off to bounds & evals (M5) come in later modules, you'll add them to their own deliverables then, not here.

## Link to live loop

[`00-build/agent.py`](../00-build/agent.py)
