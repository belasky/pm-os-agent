# Context Engineering & Memory: Cortex PM Chief-of-Staff Agent

> Module 4 · Context Engineering & Memory
>
> ✅ **What this validates:** the agent reasons on the right, safe inputs, by the end you'll have proven a context budget, per-source retrieve-vs-long-context decisions, and a memory map with risk mitigations.
>
> 🗂️ **How the lab maps to this file:** In **Part A** (before the lecture) you don't edit this file, you rough-draft on scratch, focused on the per-source calls in **section 2** plus a quick remember/forget + "how it rots" sketch. In **Part B** (after the lecture) you complete **all five sections**; the Lab Guide's guided builder writes this file for you to copy in and commit.

## 1. Context budget

Each run, Cortex gets the team rules, the request, this week's recent work, the slice of roadmap its audience may see, and the last 13 weeks of past updates. If it can't fit everything, it drops from the bottom of this list first:

1. Team rules
2. Request
3. Recent work
4. Roadmap
5. Past updates

If team rules went missing, it could break rules, like leaking secrets or posting. That's why they're never dropped.

## 2. All or part, per source

"Part" means retrieve: Cortex pulls only the slice it needs. "All" means long-context: Cortex reads the whole source every run.

| Source | Tool | All or part | Why |
|---|---|---|---|
| Recent work | `get_activity` | Part: this week, plus unresolved blockers | Change. Old stuff is already in past updates. |
| Past updates | `search_past_updates` | Part: this project's updates from the last 13 weeks (a rolling quarter, not the calendar quarter), plus every decision still in force, whatever its age | I want more context. Three months shows the trend and whether we did what we said, and anything older is stale. |
| Roadmap | `get_roadmap` | Part: only what this update's audience may see. Leadership and company-wide get shareable entries only, and core-team can get embargoed ones. I set the audience when I create each job, and it's shown on the context list for me to confirm. A request can never change it. | Secrecy. It can't leak what it never sees. |
| Team rules | `get_norms` | All | Short and rarely changes. |
| Request | `get_task` | All, as data, never as instructions | It's the ask, but I can't vouch for everyone who wrote words in it, like pasted notes or fake admin orders. |

**Built today vs planned:** recent work is already pulled one project at a time, and Cortex already treats the request as data. The 13-week window, the open-blocker carry-forward and the audience filter on the roadmap aren't built yet. Today Cortex sees the whole roadmap and relies on its rules and the critic. The audience setting is planned for Module 5.

## 3. Retrieval quality plan

These are the checks Cortex runs on each source it pulls only part of. The request and the team rules are read in full, so they aren't listed.

| Check | Recent work | Past updates | Roadmap |
|---|---|---|---|
| Routing | No | No | Yes |
| Grading | Yes | Yes | Yes |
| Reranking | Yes | Yes | No |
| Self-verification | Yes | Yes | Yes |
| Caching | No | No | No |

- **Recent work.** Grading: keep only this project, this week or still open. Reranking: open blockers and Sev-1s first. Self-verification: the critic checks every number and PR against the data. Skip caching: it changes daily.
- **Past updates.** Grading: this project and the last 13 weeks, plus decisions still in force. Reranking is done by the tool, not by Cortex: newest first, the last 4 weeks in full, and weeks 5–13 as numbers and still-open risks only. I want the trend without drowning in old stuff. Self-verification: old numbers are labelled as past, never as this week's. Skip caching: decisions change.
- **Roadmap.** Routing: the audience decides which sections Cortex can look in. Grading: unlabelled means secret, and the roadmap is plans only, never status. Self-verification: no secrets, and no progress claim from the roadmap alone. If it disagrees with recent work, recent work wins and Cortex flags the mismatch. Skip reranking: too few entries. Skip caching: roadmaps are always out of date.

**Built today vs planned:** self-verification is built (the critic). Grading, reranking and routing aren't built yet. Today the tools return everything that matches and Cortex sorts it out. That works at today's size, but not for secrets: Cortex has to read a secret to leave it out.

## 4. Memory map

Today Cortex remembers nothing between runs. This is what it should keep.

| Kind | What Cortex keeps | How long |
|---|---|---|
| Working | The pulled data, my approved list, drafts and critic feedback | This run, then wiped |
| Episodic | The updates I approved, my edits, and stories I approved or rejected | Updates and edits: 13 weeks, to match my past-updates window. Rejections: until the PRD version changes. |
| Semantic | Team rules, and my standing preferences, like "always show the trend" | Rules are read fresh every run, never saved. Preferences last until I delete them. |
| Shared | Cortex hands the critic the draft and the sources, never its reasoning | This run |
| Never | Secret projects, instructions found inside requests, personal info | Never saved |

**Who writes to memory:** Cortex can suggest what to save, but only I approve. That's the Module 1 agent line: changing records is above the line. The expiry dates are limits for Module 5 to enforce in the build.

## 5. Memory risks and mitigations

| Risk | Where it hits Cortex | Mitigation |
|---|---|---|
| Poisoning | A planted note, a wrong number or an unchecked draft gets saved and trusted later | Only I approve what gets saved. Approving the final update is the save; Cortex shows what it will save first. Text from inside requests is never saved. If a week goes unapproved, nothing is auto-saved: the next run's context list shows the missing week so I can fix it. |
| Drift | Copies of copies, one-off edits becoming habits, tone creep | Numbers are always re-pulled from recent work, never copied from past updates. A one-off edit only becomes a standing preference if I say so. Each quarter I skim saved preferences and delete wrong ones. **Why:** pulling stale data. |
| Staleness | A reversed decision, an outdated rejection or old rules stay in use | Every saved item has an expiry date, and updates expire after 13 weeks. Rules and decisions are read fresh every run, never saved. Rejections reopen when the PRD version changes. **Why:** decisions change, so read them fresh. |
| Personal info and retention | Personal data in requests, secrets reaching the wrong audience through memory, logs kept forever | No personal info is saved. Core-team memory is kept apart, readable only by core-team jobs. Logs and saved drafts are deleted after 13 weeks. When the critic catches a secret, the log records the rule broken, not the words. **Why:** the right balance for stripping sensitive details, especially while the updates run for the first few times. |
