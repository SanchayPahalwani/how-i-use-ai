# Config anti-patterns

Collected from configs I wrote badly, inherited, or reviewed. Each one is a real pattern, with what it costs and what to write instead.

**The test that catches almost all of them:**

> Can I observe the model behaving differently with this line and without it?
> If not, delete it. It is costing context and buying nothing — and it dilutes the rules that work.

---

## 1. The file that doesn't fit in working memory

**Mine was 4,110 lines.** Everything I knew about the project, loaded on every turn.

Costs: it competes with the actual task for context; long context is skimmed, not read uniformly, so a rule at line 3,000 is written down but not applied; and nobody re-reads 4,000 lines to check whether line 812 is still true, so it rots silently and you find out when the model confidently does the wrong thing.

**Instead:** keep the always-loaded file short enough that you'd re-read it. Push conditional knowledge into rules and skills that load when relevant. If a section only matters when touching one subsystem, it belongs next to that subsystem.

---

## 2. Rules with no observable effect

> "Always write clean code" · "Follow best practices" · "Don't make mistakes" · "Be careful with production"

None of these change a token of output. The model was already trying to write clean code.

**Instead:** name the specific thing. "Every PR touching `services/` adds a failure-path test." "Never run migrations against anything but the local database." Concrete enough that you could write a check for it.

---

## 3. Contradictory rules

> "Ask me before doing anything." … "Also work autonomously and don't ask too many questions."

The model can't satisfy both, so it picks one, and which one it picks varies by turn. Your agent's behaviour becomes a coin flip, and you'll experience that as the model being unreliable rather than the config being broken.

**Instead:** define the boundary rather than the disposition. "Work autonomously within the repo. Ask before: touching CI, changing dependencies, or anything that leaves the machine."

---

## 4. Asking for agreement

> "Always agree with my approach unless it's really bad."

You are explicitly configuring a sycophant. The single most valuable thing a model does is disagree with you *early*, when changing course is cheap.

**Instead:** "If you think the approach is wrong, say so before implementing, with the specific failure you expect."

---

## 5. Secrets in the config

> `run with API_KEY=sk-live-... if it asks`

This is not a style issue, it's an incident. That value is now in every context window the file has been loaded into, and in the logs of every provider it was sent to. Rotate first, edit second.

**Instead:** reference the secret's location, never its value. "Credentials are in `.env` (gitignored). If a command needs one and it's absent, stop and tell me — do not guess or invent one."

---

## 6. The empty project section

> "This is a backend service. We use standard tools."

This is where all the leverage was, and it's blank. No build command, no test command, no architecture, no conventions, no definition of done. The model now guesses at exactly the things it could have known for free — and guesses differently each session.

**Instead:** the highest-value content in any config is *how to run and verify this thing*. Exact commands, copy-pasteable. See [templates/team-CLAUDE.md](./templates/team-CLAUDE.md).

---

## 7. Undefined thresholds

> "Write tests when needed" · "Refactor if it gets messy" · "Optimize where it matters"

Who decides? The model will, differently each time, and you'll read the inconsistency as flakiness.

**Instead:** make it mechanical. "Every new endpoint gets a test for the failure path, not just the happy path. Run `pytest -q` and paste the output before claiming done."

---

## 8. Undated, unfalsifiable gotchas

> "Be careful with the auth service, it's finicky."

Useless in six months, and useless to the person who didn't hit the bug.

**Instead:** date it and make it checkable. *"Login verification works on UAT as of 2026-07-16 — `user_Name` must be `<CODE>@<GROUP>`, verified with the fixture in `tests/fixtures/`."* Now it can be confirmed or falsified by anyone.

---

## 9. No record of dead knobs

Config settings that look meaningful and are enforced by nothing, anywhere. Someone will find one, assume it works, and build on it.

**Instead:** write them down explicitly. *"`rate_limit_per_minute` in `config.json` is a dead knob — nothing reads it. There is currently no rate limiting."* One line, half a day saved, every time.

---

## 10. A config nobody maintains

> "TODO: add more rules later"

A config that isn't updated stops matching the code, and once people notice it's wrong once, they stop trusting all of it.

**Instead:** make maintenance part of shipping. **If you learned it the hard way, it goes in the gotchas section in the same PR that taught you.** Treat the config as code: reviewed, dated, and owned.

---

## 11. Trusting an agent instead of verifying one

Prompts express intent. They do not express guarantees. "Don't publish anything" is a hope; a CI check that fails when the agent calls the publish tool is a guarantee.

**Instead:** for anything an agent can *do* rather than suggest, write the invariant as a check. See [`deploy-to-babou`](https://github.com/SanchayPahalwani/deploy-to-babou) — CI fails if the agent ever calls `ExportProject`, and the whole thing verifies offline with zero credentials.

---

## 12. No eval

If you can't say whether the agent got better or worse this week, you aren't managing it — you're hoping.

**Instead:** keep a small graded set of real cases and run it on change. For anything user-facing, add an adversarial pass: prompt injection, jailbreak, and scope-violation cases fired at the running agent. Both belong in the repo, next to the tests.
