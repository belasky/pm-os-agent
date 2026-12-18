# Build Insights: Cortex PM Chief-of-Staff Agent

> Module 6 · ★ Deliverable 4, what you learned building it
>
> ✅ **What this validates:** you can reflect on what building it taught you, by the end you'll have proven the friction, the learning, and the aha that changes how you'd design your next agent.

## Friction

Balancing the need for a human in the loop with actually getting any value from the agent. Everything still waits on me for approval, in a terminal that's hard to read and easy to ignore.

## Learning

1. Better rules matter more than a bigger model. When I tested the critic, Opus caught 12 of 18 planted mistakes, the same as Haiku, at 35 times the cost. Adding two missing rules took Haiku to 18 of 18.
2. Nothing works straight out of the box. We'll need to run it 8 times before we change its permissions in a way that actually saves me time.

## Aha moment

Just like any other product, you need a concrete answer to "why" and "why now" before you build something. I started without a clear sense of my own time savings, or how it might save time for other team members, and with no clear sense of what's next: what building this might allow us as a team to do.

## What you'd do differently

Cortex in its current form isn't that useful to me in my current product role. I'd abstract the task, so I was less focused on Cortex and more focused on how to build any set of agents.
