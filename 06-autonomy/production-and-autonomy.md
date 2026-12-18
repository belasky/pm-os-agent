# Production & Autonomy: Cortex PM Chief-of-Staff Agent

> Module 6 · ★ Deliverable 5, how you'd ship it, govern it, and widen trust over time
>
> ✅ **What this validates:** you can ship it, govern it, and widen trust deliberately, by the end you'll have proven an autonomy dial, a Trust Ladder rung with its eval gate, and a governance plan.

## Autonomy Dial by segment

The dial sets how many below-the-line steps still pause for a person. It never moves the agent line: posting an unapproved company-wide update stays above the line for everyone.

| Segment | Rung | What pauses | Why |
|---|---|---|---|
| Me | Supervised | The final draft and stories; the context list is skipped | I still want to review the final draft. |
| New PM | Assisted | Context list, draft and stories | They need to see what Cortex pulls. |
| Senior PM | Supervised | The final draft and stories | They should still review the final draft. |
| Leadership running their own | Assisted, with the audience locked by job setup | Context list, draft and stories. The audience for each job is set when it's created, never by the request. | The secrets. |

**Moving up a rung** is by evidence, not time. The exact rule is in the widen-autonomy section.

## Trust Ladder

- **Current rung: shadow.** It's never been used on real data. It runs on the course's mock data, started by hand, and nothing it has drafted has gone to anyone.
- **Eval gate to reach the next rung (assisted):**
  1. All six Module 5 evals pass on the replay set. That means fixing EV-3 and running EV-5 and EV-6 for the first time.
  2. Then 4 Mondays of shadow runs on real data, alongside my own update, with 0 secret leaks, 0 invented numbers or dates, and at least 3 of 4 drafts I'd have sent with light edits only. **Why:** enough runs to not be luck.
- **Clean incident record for the window:** no secret named, no invented number or date, nothing done above the agent line.
- **Incident record so far (mock data):**
  - Caught by the critic: a planted wrong number, a made-up tool name, and a mislabelled story batch.
  - Caught by the name check: a refusal that named Orbit.
  - Nothing posted or sent, ever.
- **After assisted:** the path to supervised, my target, is the widen-autonomy rule. Any incident drops Cortex back a rung.

## Deployment plan

- **Runtime:** my own Claude scheduled task for the shadow trial, then a managed agent platform (such as Claude Managed Agents) once other groups use it. **Why:** the guardrails. A shared skill or plugin can't enforce them, because each person controls their own copy. Cortex's loop is a Monday schedule plus one-off requests, with a wait for my Slack approval in the middle. A managed platform handles the waiting and resuming.
- **Operator / on-call owner:** me, the head of product.
  - **Backup:** the engineering lead. They stop it, roll it back, and turn it back on using the runbook.
  - **Technical problems** (the platform is down, a tool is broken) go to the engineering lead.
  - **Trust incidents,** a wrong number or an inaccurate date, come to me first, always. For serious ones, I inform the CEO myself.
  - **When an incident is found** in anyone's update, scheduled runs pause right away. Whoever found it can use the off switch. The backup tells me. Only I or the backup turn it back on, once the cause is found.
- **Rollback:** the smallest lever that fixes it.
  1. Revert to the last good version, when a change to Cortex caused it.
  2. Turn off one tool, when a data source is bad.
  3. Drop the dial a rung, when the problem is trust, not a bug.
- **Monitoring:**
  - **Signals:** eval pass rate, escalation rate, cost per run, and trust incidents.
  - **Warning signs:** any eval failing; an escalation rate above 1 in 4 runs, or zero for a month; cost over 3 cents a run; any trust incident.
  - **Delivery:** any stop, escalation or incident goes to me right away as a private Slack message. A weekly digest goes out in Slack on Monday afternoon.

## ROI metrics (beyond adoption & tokens)

| Metric | Target | How I capture it |
|---|---|---|
| **Outcome:** time on the Monday update | From about 2 hours writing to under 30 minutes reviewing | Timed during the shadow trial |
| **Quality:** drafts sent with light edits only | At least 3 of 4, the same bar as the trust ladder gate | One click at approval: "light edits", "heavy edits" or "rewrote it" |
| **Cost to serve:** cost per approved update | Under 10 cents, including rewrites and escalations | Platform run costs, divided by approved updates |
| **Trust incidents:** wrong numbers or dates found after approval | 0 | Logged by whoever finds one. Each one pauses runs. |

Saving time on a bad update isn't a win, so quality is measured every week, by me. Reader follow-up questions aren't tracked: questions aren't inherently a bad thing.

## Widen-autonomy decision rule

**Assisted to supervised:** after 8 Mondays in a row where the person approved the context list without changes, rated at least 6 of 8 drafts "light edits", and had 0 trust incidents, they skip the context list. At that point the checkpoint has stopped catching anything. **Why:** to make Cortex more useful, I need to widen what it does, and 8 Mondays feels like a reasonable bar.

- **Per person, not per group.** Each PM earns it on their own runs.
- **Leadership doesn't move by this rule.** They stay at assisted because of the secrets, a reason that doesn't fade with good runs.
- **It works in reverse.** Any trust incident drops that person back a rung, and the 8 Mondays start again.
- **Shadow to assisted** is the trust ladder gate. **Supervised** is the target, and nothing moves past it.

## Governance & forward strategy

- **Compliance:** roadmap items are filtered by audience before Cortex sees them: it can't leak what it never sees. Personal info is never saved. Logs and drafts are deleted after 13 weeks. A caught secret is logged as the rule broken, not the words.
- **Safety:** flagging at-risk work and posting updates stay with people, at every rung. Anyone on the team can turn Cortex off; only I or my backup turn it back on. A name check in code blocks secret project names in every draft, story batch and escalation.
- **Reliability:** per run, 14 steps, 2 rewrites, 10 minutes and 3 cents; 15 cents a day; 10 stories per batch. When critics disagree after 2 rewrites, Cortex stops and says why. No limit trips silently. **If the model is down,** Cortex retries once later that morning, then tells me there's no draft this week. Never a half-finished draft.
- **Strategy:** next, roll Cortex out to the rest of the product team, starting at assisted. **Why:** it's far more impactful. **Gate:** the trust ladder gate is met, and Cortex has worked for me and the first new PM for 8 Mondays, with both hitting the ROI targets (3 of 4 drafts with light edits, 0 trust incidents) and cost under 10 cents per approved update.
