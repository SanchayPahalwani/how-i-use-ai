# Template: spec → plan → wave

The discipline that sits above the config: **every feature gets a dated design spec and a dated plan, committed to the repo, before code exists.**

Sixteen plans and nine specs deep in practice on one project. The point isn't paperwork. It's that **you can review an agent's intent instead of its diff** — and by the time there's a diff, the expensive decisions have already been made.

Layout:

```
docs/
  specs/2026-06-17-ticketing-integration-design.md    ← what and why
  plans/2026-06-17-ticketing-integration.md           ← how, in order
```

Dated filenames, because the second-most-useful thing about these documents is being able to see what you believed in June.

---

## The spec — what and why

```markdown
# <Feature> — design
**Date:** YYYY-MM-DD · **Author:** · **Status:** draft | in review | accepted

## Problem
<What's broken or missing, in terms of the outcome, not the implementation.>

## Goals
<One or two. If there are three unrelated goals, this is three specs —
otherwise you can't attribute a regression to a change.>

## Non-goals
<Explicit. This is the section that prevents scope creep three weeks later,
and the one most designs skip.>

## Current state
<How it works today, including the parts that are wrong. Name the known bugs
and open questions in the existing system — the ones the new design will
inherit if nobody decides.>

## Proposed design
<The shape. Data flow. What changes, what doesn't.>

## Trade-offs considered
<What else you'd have done, and the specific reason you didn't.
"We chose X" without "over Y, because Z" is an assertion, not a design.>

## Failure modes
<What happens when each dependency is slow, down, or lying.
Retryable vs terminal. What's idempotent and how you know.
What's atomic with what, and what happens when the pair splits.>

## Rollout
<Flags — one per independently-revertible change, not one for everything.
Promotion gates as numbers, not dates. The rollback trigger, and who can pull it.>

## What we'll measure
<Before-numbers and after-numbers. A latency goal with no measurement plan
is a wish.>

## Open questions
<Never empty. A design with no open questions is a design that hasn't met
reality. Each one gets an owner and a date, or it becomes next quarter's
incident.>
```

**The one that costs the most when skipped is "Open questions."** An unanswered question in a design doc doesn't stay a question — it becomes an assumption, then a bug, then an incident, and by then nobody remembers it was ever open.

---

## The plan — how, in order

```markdown
# <Feature> — plan
**Spec:** docs/specs/YYYY-MM-DD-<feature>-design.md

## Waves
Work that can proceed in parallel is one wave. A wave ends where the next
one needs its output.

### Wave 1
- **Task 1:** <outcome> — files: `a.py`, `tests/test_a.py`
- **Task 2:** <outcome> — files: `b.py`, `tests/test_b.py`

### Wave 2 (needs wave 1)
- **Task 3:** <outcome> — files: `c.py`

## Verification
<The command that proves the whole thing works, end to end.>
```

Each task becomes a brief, and each brief comes back as a report — see [agent-wave-report.md](./agent-wave-report.md). The file list in the task is the same file list the report is asserted against; that's the join between planning and verification, and it's the reason the plan names files at all.

---

## Why this holds up under deadline pressure

The instinct under pressure is to skip the spec and start coding. What actually happens: the agent — or the engineer — makes the ambiguous calls silently, and you discover which ones in review, when changing them is expensive.

Writing the spec first costs twenty minutes and moves every one of those decisions to the cheapest possible moment. It also means that when someone asks *"why is it built this way?"* six weeks later, the answer is a file with a date on it rather than an argument.
