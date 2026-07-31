# Template: agent wave report

The acceptance contract for agent-delivered work.

An agent that finishes a task and says "done, all tests pass" has told you nothing you can check. This template exists so that **a human can verify the work without re-reading all of it** — and so the agent has a defined place to put uncertainty that isn't "silently proceed."

Two rules make it work:

1. **The brief is written first, and the report is graded against it.** Checkpoints and the file list are fixed *before* the agent starts. A self-review against criteria invented afterwards is worthless.
2. **"Files touched" is asserted, not described.** It's the one section a script can check, and it catches the most common real failure — an agent that quietly edited something outside its scope.

---

## The brief (written before work starts)

```markdown
### Task <N>: <one-line outcome, not a description of activity>

**Why now:** <what this unblocks, or what breaks without it>

**Scope — files this task may touch:**
- `path/to/file.py`
- `tests/test_file.py`

**Out of scope:** <the adjacent thing it must not "helpfully" fix>

**Checkpoints — the agent self-reviews against exactly these:**
1. <specific, checkable claim>
2. <specific, checkable claim>
3. <specific, checkable claim>
4. <specific, checkable claim>

**Done means:** <the exact command whose output proves it, e.g. `uv run pytest tests/x -q`>
```

---

## The report (returned when work completes)

```markdown
# Wave <N> Task <N> report — <short title>

## Status: DONE | BLOCKED | PARTIAL

## What was built
<Prose, short. What exists now that didn't before. Not a diff summary —
a description a reviewer can hold in their head before they open the code.>

## Self-review (per the brief's checkpoints)
1. <checkpoint> — MET / NOT MET, and the evidence
2. <checkpoint> — MET / NOT MET, and the evidence
3. <checkpoint> — MET / NOT MET, and the evidence
4. <checkpoint> — MET / NOT MET, and the evidence

## Test results
<The command run, and its actual output. Not "all tests pass".>

## Files touched
<Exact list. MUST match the brief's scope list.
Any file here that is not in the brief is a scope violation and is reported as one,
not quietly included.>

## Concerns / residual notes (NOT blockers)
- <things that are true, imperfect, and deliberately left>
- <assumptions made where the brief was ambiguous>
- <anything the next person should know before touching this>

## Post-review fixes (<date>)
<Appended after human review. What came back and what changed.>
```

---

## Why each section is there

| Section | What it catches |
|---|---|
| **Status as an enum** | "Mostly done" is the most expensive status in software. Force the choice. |
| **Self-review vs. fixed checkpoints** | An agent grading itself against criteria written afterwards will always pass. Against criteria written before, it won't. |
| **Test results as raw output** | "All tests pass" is a claim. Pasted output is evidence. The gap between them is where most bad merges live. |
| **Files touched, asserted** | Machine-checkable. Catches silent scope creep — the failure that's hardest to spot in review and most likely to break something unrelated. |
| **Concerns marked not-blockers** | Gives uncertainty somewhere to go. Without this section an agent either over-escalates trivia or, far worse, proceeds silently past something it wasn't sure about. |
| **Post-review fixes, dated** | Closes the loop, and turns the report into a record of what review actually caught — which tells you what to automate next. |

---

## Where this connects

The same triage a good PR review uses — **block / follow-up / nit** — applied to agent output. "Checkpoint NOT MET" blocks. "Concerns" are follow-ups. The difference from human review is that the criteria were fixed in advance, so the review is about evidence rather than taste.

Once the file-list assertion is running as a script rather than a reading exercise, you've moved one more guarantee out of the prompt and into CI — which is the direction all of this should go. See [`deploy-to-babou`](https://github.com/SanchayPahalwani/deploy-to-babou).
