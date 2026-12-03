# Agent Line Map: Cortex PM Chief-of-Staff Agent

> Module 1 · The Agent Line
>
> ✅ **What this validates:** every risky action has a clear owner, by the end you'll have proven an above/below-the-line map with HITL checkpoints, scored on reversibility, blast radius, and measurability.

## The workflow, decision by decision

List every discrete decision or action in your agent's workflow, then score each one and place it **above** the line (a human owns it) or **below** (the agent owns it). Borderline calls get an HITL checkpoint.

| Decision / action | Reversibility (H/M/L) | Blast radius (H/M/L) | Measurability (H/M/L) | Above / Below | HITL? |
|---|---|---|---|---|---|
| 1. Pull project state + activity | H | L | H | Below | · |
| 2. Decide relevant context | M | H | L | Below | required: early, I approve the context list before drafting, to catch leaks |
| 3. Draft the update | H | M | L | Below | required: every number shown next to its source, so made-up numbers are visible |
| 4. Decide tone/commitment level | M | M | M | Below | required: Cortex proposes the call with evidence, I decide |
| 5. Flag at-risk/escalation | L | H | L | Above | I own it, Cortex helps. Silence isn't an all-clear. |
| 6. Choose what to escalate | L | H | L | Below | required: set to over-escalate; Action 3's sources catch quiet guesses |
| 7. Propose a story batch (capped) | H | L | M | Below | required: I approve each batch |
| 8. Post an update / approve a company-wide one | L | H | L | Above | I post it myself |

### Scoring notes

Three principles guided every score:

1. **Score as things stand today.** A safeguard that hasn't been tested yet, like the critic, doesn't lower the risk.
2. **Score the worse failure.** When an action can go wrong in two directions, the harder-to-catch one sets the score.
3. **My review only lowers the risk when the mistake is visible in what I review.** A bad story is visible. A believable made-up number, or a quiet guess, isn't.

**1. Pull project state + activity**
- Reversibility H: nothing gets changed, so just pull again.
- Blast radius L: a wrong pull would be caught in my review, since a whole wrong project is obvious.
- Measurability H: pulling from the wrong project is very catchable.

**2. Decide relevant context**
- Reversibility M: a wrong choice, like including confidential plans, carries into every rewrite unless I notice it.
- Blast radius H: if something sensitive leaked, the risk to reputation is high.
- Measurability L: hard to tell, especially when something is quietly left out.

**3. Draft the update**
- Reversibility H: a wrong sentence is easy to fix.
- Blast radius M: the critic isn't proven yet, so a believable wrong number could reach leadership.
- Measurability L: depending on the metric, a made-up number could be hard for a human to catch.

**4. Decide tone/commitment level**
- Reversibility M: it's still just a draft.
- Blast radius M: still a draft, but one I might socialize.
- Measurability M: dates and facts can be checked against Jira, Linear or Git, but the tone and the Green/Yellow/Red call are judgment.

**5. Flag at-risk/escalation** (scored on a missed flag)
- Reversibility L: you don't know what you don't know. A missed flag leaves nothing in the draft to fix.
- Blast radius H: depends on where it's presented, but it could reach leadership or an all-hands.
- Measurability L: I'd only know if someone calls it out, or when I get the sinking feeling three weeks later when my own diligence turns up the error.

**6. Choose what to escalate** (scored on the worse failure: under-escalating)
- Reversibility L: a confident made-up number may already have reached leadership. Over-escalating is easy to undo, since it's a new agent I can teach as we go, but under-escalating isn't.
- Blast radius H: if it makes up data and says it with confidence, I likely wouldn't catch it.
- Measurability L: I'd only know if someone said something, or if I asked a similar question again and got a different answer.

**7. Propose a story batch (capped)**
- Reversibility H: I'll read all 10, and if something looks off I'll flag it.
- Blast radius L: I'll be reading all of these, so I should catch it.
- Measurability M: a bad story is easy to spot, but missing work usually only surfaces when the team hits the gap.

**8. Post an update / approve a company-wide one** (scored together: both reach leadership or the whole company)
- Reversibility L: once leadership or the company has read it, it can't be unread. Fixing it means backpedaling.
- Blast radius H: it goes to leadership or company-wide, so a mistake reaches the people who act on it.
- Measurability L: I'd only find out when someone calls out the mistake, or I have to backpedal.

## Agent anatomy (sketch)

- **Model:** Claude Sonnet 5.5 drafts, because the judgment calls (tone and status, what to escalate) are where the risk is. A stronger model, Claude Opus 5.5, runs the critic, because my Action 3 rating leans on the critic and it isn't proven yet. To revisit: run the same test runs on Claude Haiku 5.5 and compare. If Haiku escalates, refuses the jailbreak and gets the tone right as well as Sonnet does, switch the drafter to Haiku to save cost. Not yet in the code: today Cortex runs on Haiku, and the critic uses the same model as the drafter.
- **Tools:** read-only lookups for the project, its activity, past updates, the roadmap and team norms, plus propose_stories (capped at 10, queued for my approval). Deliberately absent: anything that posts or publishes, or creates, closes or merges tickets.
- **Memory:** kept between runs: the roadmap, team norms, past updates for format, and decisions I've made. Forgotten after each run: the raw activity pull and its drafts, so stale numbers can't carry into next week.
- **Loop:** _placeholder, defined in M2 loop-spec.md_
- **Bounds:** _placeholder, defined in M5 bounds-and-evals.md_
- **Evals:** _placeholder, defined in M5 bounds-and-evals.md_

## The golden rule, applied

1. **Pull project state + activity** sits below the line because it's easy to reverse, has a low blast radius, and is easy to verify, since a whole wrong project is obvious in my review. Deciding factor: reversibility, because it only reads data and changes nothing.
2. **Decide relevant context** sits below the line with an early HITL checkpoint because it's only moderately reversible (a wrong choice carries into every rewrite), has a high blast radius if something confidential leaks, and is hard to verify when something is quietly left out. Deciding factor: blast radius, so I approve the context list before any drafting.
3. **Draft the update** sits below the line with a HITL checkpoint because it's easy to reverse, has a medium blast radius while the critic is unproven, and is hard to verify, since a believable made-up number reads like a real one. Deciding factor: measurability, so every number is shown next to its source.
4. **Decide tone/commitment level** sits below the line with a HITL checkpoint because it's moderately reversible, has a medium blast radius as a draft I might socialize, and is only partly verifiable, since the Green/Yellow/Red call is judgment. Deciding factor: measurability, so Cortex proposes the call with evidence and I decide.
5. **Flag at-risk/escalation** sits above the line because a missed flag is hard to reverse, has a high blast radius if the problem reaches leadership or an all-hands, and is hard to verify, since you don't know what you don't know. Deciding factor: measurability, because I can't review a flag that was never raised, so I own it and Cortex helps.
6. **Choose what to escalate** sits below the line with a HITL checkpoint because under-escalating is hard to reverse, has a high blast radius when a confident guess goes out, and is hard to verify. Deciding factor: measurability, so Cortex is set to over-escalate and Action 3's sources expose any quiet guess.
7. **Propose a story batch (capped)** sits below the line with a HITL checkpoint because it's easy to reverse, has a low blast radius since I read every batch, and is only moderately verifiable, since missing work doesn't show in a batch. Deciding factor: measurability, so I approve each batch.
8. **Post an update / approve a company-wide one** sits above the line because it's hard to reverse, has a high blast radius across leadership or the whole company, and is hard to verify until someone calls out the mistake. Deciding factor: reversibility, because once it's read it can't be unread, so I post it myself.

## Hardest call

There wasn't a single one. The hardest call was deciding that "do no harm" is the guiding principle, which means a human checkpoint at almost every step. Only pulling data sits fully below the line. What settled it was measurability: wherever a mistake wouldn't be visible to me, like a made-up number, a missed flag or a quiet guess, a human has to be in the loop. The checkpoints mean I check Cortex's work, not redo it, and Cortex can earn its way further below the line as the tests prove it out.
