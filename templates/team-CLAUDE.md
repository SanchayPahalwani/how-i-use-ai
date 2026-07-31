# Template: team `CLAUDE.md`

The structure of a project config that survives contact with a real team on a real deadline. Distilled from one that ran to 38 KB across 29 commits and four authors over seven weeks — the client content is stripped; what's left is the shape and the rules that keep it true.

**The one rule that matters most:** the config is updated **in the same PR as the feature that taught you something.** Everything else here is detail. That rule is what turns a personal productivity file into a team asset, and it's the only thing that reliably stops the file from rotting.

---

## Structure

```markdown
# CLAUDE.md

## Resuming on a new machine (start here)
<The exact commands from `git clone` to a running system. Assume nothing is
installed. This is the first thing a new engineer AND a fresh agent session
both need, and it's the section most configs don't have.>

## What this is
<Two or three sentences. What the service does, who uses it, what it talks to.
Enough for someone to know whether a given change is even in the right repo.>

## Status (what's built)
<A living list of what exists and what doesn't. Prevents the single most common
agent failure: confidently building something that already exists, or calling
something that doesn't. Update it when status changes.>

## Architecture / repo layout
<Where things live and why. Directory-by-directory if the repo is large.
Include the boundaries — what may import what.>

## Running it
<Exact commands. Copy-pasteable. Include the URLs that come up, and what
"working" looks like when you get there.>

## Testing & conventions
<Language and tool versions. Lint config and line length. Test layout.
Which tests are hermetic and which touch real services — and how the ones
that touch real services are gated so they can't run by accident.
Style rules that are actually enforced, not aspirational ones.>

## Key facts & gotchas (read before changing things)
<The highest-value section, and the one that has to be maintained.
See the rules below.>

## Blocked on externals
<What's waiting on someone outside the team, and since when. Keeps the agent
from trying to build past a dependency that doesn't exist yet, and keeps the
team honest about what's actually stuck.>

## Where to look
<Pointers into docs/, specs, runbooks, dashboards. This file is an index,
not the whole library.>
```

---

## Rules that keep it true

### Update it in the PR that taught you
Commits should read `docs: CLAUDE.md — <feature> shipped + gotchas`. Not a separate cleanup pass later — later never comes, and by then you've forgotten the detail that mattered.

### Every gotcha is dated and falsifiable
Not *"be careful with auth."* Instead: *"Login verification works on UAT as of 2026-07-16 — `user_Name` must be `<CODE>@<GROUP>`; fixture in `tests/fixtures/`."* Anyone can now confirm or disprove it, and a stale one is visibly stale.

### Record the dead knobs
Settings that look meaningful and are enforced by nothing:

> `rate_limit_per_minute` in `config.json` is a dead knob — nothing reads it anywhere. There is currently no rate limiting.

Each of those lines exists because somebody lost half a day. Written down once, nobody loses it again.

### Record the framework traps
The things that are true about your dependencies and documented nowhere useful:

> The agent framework reserves the tool parameter names `agent` / `team` / `run_context` — a tool that declares one silently receives the framework's object instead of yours.

> `<model-family>` rejects an explicit `temperature`; the config sets it to null and the client omits it.

### Gate the tests that touch real systems
Hermetic by default. Live tests behind an explicit marker and an env var, so they cannot run by accident in CI or on someone's laptop:

```
pytest              # hermetic — local Postgres/Redis, no external calls
RUN_LIVE=1 pytest -m live      # hits real upstreams; costs money; opt in
pytest -m stress               # load tiers, separately invoked
```

### For anything agentic, say how the agent is verified
Not just how the code is tested:

- **Behavioural eval** — a graded set of real user questions, run on change. Committed next to the tests.
- **Adversarial pass** — a script firing prompt-injection, jailbreak, and scope-violation cases at the running agent.

An agent whose quality nobody measures is an agent nobody can improve on purpose.

### Say where secrets live, never what they are
> Secrets live only in `.env` (gitignored). If a command needs one and it's absent, stop and say so — do not guess, invent, or substitute one.

### Keep it short enough that you'd re-read it
If a section only matters when touching one subsystem, move it next to that subsystem. The always-loaded file should be the part that's always true.

---

## The test for any line you're about to add

> Can I observe the model behaving differently with this line and without it?

If not, it's costing context and buying nothing — and it's diluting the rules that work. See [ANTIPATTERNS.md](../ANTIPATTERNS.md).
