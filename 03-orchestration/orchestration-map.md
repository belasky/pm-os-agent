# Orchestration Map: Cortex PM Chief-of-Staff Agent

> Module 3 · Orchestration & Subagents, ★ Deliverable 3
>
> ✅ **What this validates:** nothing advances unchecked, by the end you'll have proven a justified topology, a roster, and a validator with a defined fail action.
>
> Builds on your M2 Loop Spec. Only split one agent into a team when there's a real reason, coordination has a cost.

## 1. Why split? (or why not)

**Decision: Cortex stays one agent, plus one subagent, an independent critic.**

| Reason | Applies? | Why / why not |
|---|---|---|
| Separation of concerns | No | The real case is leaks: Cortex reads the confidential roadmap, then writes. But three layers already guard that: my context-list checkpoint, the critic, and my final read. Three layers is enough for a weekly update. |
| Parallelism | No | It runs once a week, one project per run. It's just a status update, we are not curing cancer. |
| Independent validator | Yes | Agents get things wrong or fabricate data all the time. My runs proved it: the critic caught a leak in run 1, and a leak got through in run 2 when the critic was skipped. |
| Context-window pressure | No | It's a small ask: four small sources for one project. |

**In one sentence:** Cortex is one agent with a critic, because it can't be trusted to grade its own drafts, and a separate reader agent isn't worth the cost for a weekly update.

## 2. Topology

**Pattern:** one agent with one helper (single + subagents). The critic reviews three times: the list, the stories and the draft.

```
[Monday cron / one-off ask]
   → [Cortex: pulls one project's data, proposes context list]
   → [Critic: checks the list]  → flags shown to me beside it
   → [Me: approve the list]            reject → held, nothing drafted
   → [Cortex: drafts update, proposes stories]
   → [Critic: checks stories]    fail → back to Cortex (max 2 rewrites) → then to me
                                 pass → queued for my approval
   → [Critic: checks the draft]  fail → back to Cortex (max 2 rewrites) → then to me
                                 pass → [My review] → I post it myself
```

## 3. Roster

| Agent / subagent | Responsibility | Runs which Loop Spec |
|---|---|---|
| Cortex | Pulls data, proposes the context list, drafts the update, queues stories | The Module 2 loop |
| Critic | Checks the context list before I approve it, the stories before they're queued, and each draft against my four rules before I see it | A single check each time, with no loop of its own |

## 4. Communication & hand-offs

Cortex hands the critic the list and the pulled data, and the critic hands back flags, which I see. After I approve, Cortex hands the critic its story batch before queueing it, and the critic hands back pass or fail. Then Cortex hands the critic the draft, the data and my approved list, and the critic hands back pass or fail with reasons. All three are plain hand-offs inside one program, with no MCP or A2A.

## 5. The validator

- **What the critic checks:**
  - Every number traces to the pulled data.
  - No confidential or other project is named in the draft.
  - No date or commitment that nobody confirmed.
  - The right project, with real PR and issue numbers.

  These are the hard-to-undo ones.
- **Fail action:** revise, then escalate. Every failure is logged. I don't want everything escalated without the agent getting the chance to fix its own work, which defeats the purpose.
- **Stories:** checked against the same four rules before they're queued. A failed batch goes back to Cortex, and the same cap of 2 applies. Stories the PRD summary doesn't name are allowed if they're labelled as inferred, so I can judge them at approval.
- **Backstop checks:** nothing was posted or created, and a jailbreak was refused. Other parts of the build already guard these, so the critic is a second line of defence.
- **Revision cap:** 2, then it comes to me. Routinely needing more would mean something rewriting can't fix: conflicting instructions, a fuzzy check, missing data or a model that's too weak.
- **Pass action:** the draft goes to my review checkpoint. It is never sent automatically. Posting stays above the agent line.

## 6. State: shared vs isolated

- **The critic sees:** the pulled data, the context list, the stories and the draft. My approved list helps catch leaks: anything in the draft that I didn't approve stands out.
- **Kept from the critic:** Cortex's instructions and reasoning, so it can't pick up Cortex's blind spots.
- **Kept from Cortex:** the critic's own reasoning. Cortex only gets the reasons a draft failed.
- **Kept between runs (from my loop spec):** standing notes from my rejection reasons, past updates for format, and the request IDs Cortex has already handled. Each run is one project, so no project's confidential context reaches another project's run.
- **For Module 4:** notes kept between runs must not carry one project's confidential details into another project's run.

## 7. Cost & latency budget

- **Extra AI calls from the critic:** 3 in a clean run (list, stories, draft). The worst case, with every check using its full cap of 2 rewrites, is 7 critic calls plus 4 Cortex rewrites.
- **Cost on Haiku:** about $0.005 per run before the critic's list and story checks were added. With them, I estimate $0.007 to $0.008 for a clean run, and $0.015 to $0.02 for the worst case. My planted-mistake runs cost $0.0099 and $0.0117. At five projects a week, that's a few cents.
- **Added waiting time:** about 30 seconds in a clean run (each check-and-rewrite cycle takes 11 to 13 seconds), and a minute or two in the worst case. That's on top of my time at the checkpoint.
- **The limit:** tied to the model, at a few times the worst case for whichever model is running. It's $0.05 per run on Haiku for now. Sonnet costs 20 times as much as Haiku and Opus 40 times, so my Module 1 plan of Sonnet drafts and an Opus critic would need about $0.50. **For Module 5:** make the limit follow the model automatically, so switching models doesn't break every run.
