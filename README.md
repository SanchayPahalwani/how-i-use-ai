# How I actually use AI

My AI configuration, and — more usefully — the two versions of it I got wrong first.

I'm an engineering manager. I run a pod that ships agent products, and I use these tools every day, both to build and to manage. What follows is the current state, the reasoning behind it, and the mistakes that produced it. Sections 1 and 2 are the interesting ones.

---

## 1. What I got wrong: the 4,000-line config

My first serious `CLAUDE.md` was **4,110 lines**. I had written down everything I knew about the project: architecture, every command, every convention, every gotcha, in one file that loaded on every single turn.

It didn't work, and the failure mode is worth naming precisely:

- **It competes with the task for context.** Every token spent on a rule the model doesn't need this turn is a token not spent on the code it's actually reading.
- **It gets skimmed.** Long context is not read uniformly. A rule buried at line 3,000 is a rule you have written down and not applied.
- **It rots silently.** Nobody re-reads 4,000 lines to check whether line 812 is still true, so it stops being true and you don't find out until the model confidently does the wrong thing.

> **A config that doesn't fit in working memory isn't a config. It's a wiki nobody opens.**

The rule I took from it, and the one I apply to every line I write now:

> **Every line in a config should be falsifiable.** I should be able to observe the model behaving differently with it and without it. If I can't, I delete it.

That single test removes most of what people put in these files. "Write clean code." "Follow best practices." "Be careful with production." None of them change a single token of output. They cost context and buy nothing, and worse — they dilute the rules that *do* work.

See [ANTIPATTERNS.md](./ANTIPATTERNS.md) for the full list, with the fixes.

---

## 2. What it became: not a file, a loop

The config I run today isn't really a file. It's an operating system for how the team works with agents, and the file is one component of it.

The numbers, from the project it's running on now: **331 commits over seven weeks, five contributors, 16 plan documents and 9 design specs committed to the repo as first-class artifacts.** The `CLAUDE.md` itself is 38 KB across 29 commits from four authors — and one of my engineers started it, not me. That last part matters more than the rest.

The loop, and the four properties that make it work:

### Spec → plan → agent wave → report. All four are committed.

Every feature gets a dated design spec and a dated plan in the repo *before* code exists. Not in someone's notebook — in `docs/`, reviewed, with a filename that starts with the date. See [templates/spec-and-plan.md](./templates/spec-and-plan.md).

This is not process for its own sake. It's the only way I've found to review an agent's *intent* rather than its diff. By the time there's a diff, the expensive decisions are already made.

### Agent work comes back as a structured report, and the structure is the contract

This is the piece I'd bring to any team first. Agent-delivered work returns a report with fixed sections — and the sections are chosen so that a human can verify the work without re-reading all of it:

- **Self-review against the brief's checkpoints** — the agent grades itself against criteria written *before* it started
- **Files touched — asserted to match the brief's file list** — this one is machine-checkable, and it's the highest-value line in the whole template
- **Concerns and residual notes, explicitly marked not-blockers** — so the agent has somewhere to put uncertainty that isn't "silently proceed"

> **"Files touched exactly matches the brief" is the difference between trusting an agent and verifying one.**

Template: [templates/agent-wave-report.md](./templates/agent-wave-report.md).

### The config ships in the same PR as the feature

Commits in that repo read `docs: CLAUDE.md — <feature> shipped + gotchas`. The rule is simple: **if you learned something the hard way, it lands in the gotchas section in the PR that taught you.**

Every gotcha is dated and falsifiable — "verified 2026-07-16," with the exact command or fixture, not "be careful with auth." And the section records **dead knobs**: settings that look meaningful and are enforced by nothing, anywhere. Each of those lines exists because someone lost half a day to it, and now nobody else will.

That single rule — update in the shipping PR — is what turns a personal productivity file into a team asset.

Template: [templates/team-CLAUDE.md](./templates/team-CLAUDE.md).

### It encodes how we verify the *agent*, not just the code

For anything agentic, the config specifies:

- hermetic tests by default; live tests behind an explicit marker so they can't run by accident
- a **behavioural eval** graded against real user questions, run on change
- an **adversarial red-team script** firing prompt-injection, jailbreak, and scope-violation cases at the running agent

An agent without an eval is a system whose quality nobody is measuring. That's the part most teams skip, and it's the part that decides whether any of the rest was worth doing.

---

## 3. Where it goes: the invariant belongs in CI

**→ [`deploy-to-babou`](https://github.com/SanchayPahalwani/deploy-to-babou)** *(public, working, verifiable in one command)*

On every merge, a headless `claude -p` agent drives an MCP server to draft a launch campaign from the deploy context — and deliberately stops before publishing. The interesting part isn't the agent. It's that **the safety boundary is not a sentence in a prompt asking it to behave**:

- CI **fails** if the agent ever calls `ExportProject`. The invariant is asserted against the agent's actual tool calls.
- `npm run verify` is green on a fresh clone with **zero credentials** — a bundled mock MCP server lets a real agent run offline.

> **An agent isn't trustworthy because the prompt says be careful. It's trustworthy because CI fails when it misbehaves.**

That's the direction all of this points. Prompts express intent; CI expresses guarantees. Anything an agent can *do* — as opposed to suggest — should have a machine-checked invariant around it.

---

## 4. The layers — where behaviour actually lives

My **global `CLAUDE.md` is empty, on purpose.** A file that always loads gets skimmed by the model and stops being read by me. Behaviour goes where it is enforced:

| Layer | What it's for | Example here |
|---|---|---|
| **Rule** | Conditional behaviour, loaded when relevant | [`rules/context7.md`](./rules/context7.md) — triggers, exact commands, **explicit negative scope**, failure handling |
| **Skill** | Knowledge I paid for once, so nobody pays again | [`skills/driving-librewolf/`](./skills/driving-librewolf/) — every row in its gotchas table cost real debugging time |
| **Permissions** | What the agent may do without asking | [`settings.json`](./settings.json) — an allowlist grown one decision at a time |
| **Project config** | How *this* codebase works | [`templates/team-CLAUDE.md`](./templates/team-CLAUDE.md), and a real 49-line one in [`examples/project-CLAUDE.md`](./examples/project-CLAUDE.md) |
| **CI** | What must be true regardless of what the model decides | `deploy-to-babou` |

`rules/context7.md` is the one I'd point at as a model of a well-formed rule. It has trigger conditions, the exact commands to run, an explicit **"Do not use for"** list, and a defined behaviour on failure ("do not silently fall back to training data"). Every clause changes what the model does. Nothing in it is a vibe.

---

## Notes on what's here

These are the artifacts I can share. The team config described in section 2 is client work under NDA, so this repo contains its **structure and the rules that make it work**, not its contents — no client identifiers, endpoints, or fixtures. The shape is the part that transfers anyway.

My dotfiles aren't a git repo, so there's no commit history to show for the files in this repo. The history is in the client config I can't publish, and in `deploy-to-babou`, which is public.
