# Notes on `settings.json`

This is a **redacted subset** of my real settings file, not the whole thing. What's removed: allowlist entries containing client and employer repository paths, and one machine-local convenience setting that isn't defensible as a recommendation. Everything present is real.

The interesting part isn't the contents — it's the shape.

## The allowlist is the file with real history

My actual allowlist is around fifty entries and none of them were planned. Each one exists because at some moment I was asked for permission, decided the answer was permanently yes for that exact command, and wrote it down. That's the whole method:

- **Allow the specific command, not the tool.** `Bash(uv run pytest*)`, not `Bash(*)`. The value of a permission prompt is entirely in what it still stops.
- **Read-only and idempotent things get allowed early.** Test runs, type checks, `gh api` reads, process listing. These are asked constantly and are safe to grant once.
- **Anything that writes outside the repo, spends money, or leaves the machine stays a prompt.** Every time. The friction is the point.
- **Never grant permission to make the prompts stop.** That's the failure mode this file is one bad afternoon away from at any time — and the reason to prune it occasionally rather than let it accrete.

An allowlist is a record of decisions. If you can't remember why an entry is there, that's a good argument for deleting it and letting yourself be asked again.

## `additionalDirectories`

Only `/tmp`, deliberately. Scratch work goes somewhere that isn't a project, so a stray write can't land in a repo. Anything broader is a decision to be made per project, not globally.

## `effortLevel` and model

Set high because the work I use this for is design review, debugging, and planning — tasks where a wrong answer costs more than the extra latency. For mechanical work the trade runs the other way, and it's worth actually making that trade rather than defaulting.

## What isn't here: hooks

I don't currently run hooks, and I'd rather say that than pad the file. The place I *do* enforce things mechanically is CI — see [`deploy-to-babou`](https://github.com/SanchayPahalwani/deploy-to-babou), where the agent's safety invariant is a failing build rather than a setting. That's the layer I trust for anything that actually matters.
