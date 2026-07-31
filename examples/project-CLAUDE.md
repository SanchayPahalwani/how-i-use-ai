# Example: a real project config, 49 lines

Included because it's the corrective to the 4,110-line file in [ANTIPATTERNS.md](../ANTIPATTERNS.md). Same author, same year. Every section here earns its place, and the most valuable one is the list of things the agent is **forbidden** to build.

Client name redacted; the domain rules are public regulation and are left intact, because they're the part that shows what "domain-specific context" actually means in a config.

Read it against one question: *which of these lines could I delete without changing what the model does?* The answer is none of them.

---

```markdown
# Project: <Client> Trial Demo (private-mortgage servicing slice)

A near-complete vertical slice of a trial scope for an AI-native ops tool for Canadian private
mortgage lenders. This is a **trial deliverable, not production**. Optimize for a tight, complete,
obviously domain-specific slice — **senior restraint over breadth**.

## What we're building (the four flows)
1. Idempotent CSV loan-tape import with a change audit.
2. One case (borrower/loan) detail screen with an activity timeline.
3. One LLM borrower-email classifier with constrained structured output.
4. An event-driven activity log; the timeline is a projection of events.

Full spec lives in `docs/`. **Read the relevant doc before working on a flow.**

## Locked constraints (founder-given — do not relitigate)
- **Postgres** required.
- **Multi-tenant by `lender_id`.** Every table carries it; the loan's natural key is the pair
  `(lender_id, loan_id)`, never `loan_id` alone.
- **Idempotent CSV imports.** Re-importing an identical file is a no-op (0 inserted / 0 updated / N unchanged).
- **Append-only event log.** Events are insert-only; never UPDATE or DELETE them.
- Stack is contractor's choice — **default: Next.js + TypeScript + Postgres** (swap to Python + FastAPI + React
  if that's the stronger language; the spec is stack-agnostic). Confirm this in the first planning pass.

## The two opinions we will defend in writing (see DECISIONS.md)
1. **Import:** content-hash upsert through a staging table, snapshot semantics, atomic. → relational-modeling judgment.
2. **Events:** append-only log as system-of-record + maintained current-state tables (NOT pure event-sourcing),
   because the locked 20-table model and the query patterns (maturity, arrears) don't call for replay. → architecture judgment.

## Faithfulness to the founder's locked model
The founder's real 20-table schema is **not yet released**. Build only the ~5–7 tables the four flows need,
shaped so they obey the constraints above, so that when the real schema lands it's a **reconciliation, not a rebuild**.
**Do not invent or "improve" their model.** Log respectful open questions in DECISIONS.md instead.

## Non-goals (do NOT build — over-building signals poor prioritization)
- No auth / login / SSO. Seed 1–2 lenders; carry `lender_id` everywhere; mention RLS as the production backstop only.
- No full 20-table implementation.
- No renewal workflow build-out. (Note it as the obvious next slice; do not build it.)
- No multi-model routing.
- No production hardening (rate limits, retries, observability) beyond a one-line note that you'd add it.

## Domain rules the code must respect (detail in docs/01)
- **Payments Canada Rule H1:** a returned PAD may be re-presented **within 30 days** of the original transaction
  date, for the **exact same amount** (NOT including the NSF fee). Surface this deadline on NSF cases.
- Ontario-realistic data only: rates ~8.99–10.99%, ~75% LTV, 1-year terms, GTA/Ontario addresses, PAD payments.

## Working conventions
- Small, reviewable changes. Build the vertical slice end-to-end, not breadth-first.
- Update DECISIONS.md as you make decisions — the decisions doc is itself a graded deliverable.
- Use the lender's vocabulary in code and UI (maturity, lien position, PAD return, promise-to-pay, arrears).
```

---

## Why this one works

**It says what not to build.** Five explicit non-goals, with the reason attached: *over-building signals poor prioritization*. Agents default to helpfulness, and helpfulness on an unbounded scope is how they waste you. This is the section most configs don't have and the one that saves the most time.

**It marks which constraints are not up for debate.** *"founder-given — do not relitigate."* Without that line, an agent will happily propose a better schema every session, and you will re-argue it every session.

**It names the failure mode specific to this project.** *"Do not invent or 'improve' their model. Log respectful open questions instead."* That's a rule you only write after watching it happen.

**It carries real domain rules.** Payments Canada Rule H1, realistic Ontario rate ranges. This is the difference between a config that makes an agent faster and one that makes it *correct* — no amount of general instruction substitutes for the thirty-day re-presentment window.

**The enforcement is named, not assumed.** The append-only rule doesn't stop at "don't UPDATE or DELETE" — the spec requires the mechanism (database privileges or a trigger) and requires the choice be recorded in `DECISIONS.md`. Rules the code can't verify are wishes.

**Every line changes behaviour.** That's the test. Nothing here is "write clean code."
