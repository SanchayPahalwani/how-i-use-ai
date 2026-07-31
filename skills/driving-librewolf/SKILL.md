---
name: driving-librewolf
description: Use when asked to test, drive, screenshot, or automate a web page in the LibreWolf browser ("test it in LibreWolf"), when automation must run with the user's real LibreWolf profile/privacy settings, or when geckodriver fails with "Process unexpectedly closed with status 0". macOS machine-specific.
---

# Driving LibreWolf

## Overview

LibreWolf is a Firefox fork: drive it with **geckodriver + Selenium** pointed at the LibreWolf binary. Two rules cover almost everything:
1. Always drive a **copy** of a user profile — never the profile in place.
2. Keep **one persistent browser across Bash calls** with the bundled `lw.py`: `create()` once, `attach()` in every later call.

Chrome MCP, preview_* tools, and Playwright **cannot** drive LibreWolf (Playwright needs its own patched Firefox build).

## Quick start

```bash
# Pick a profile: ~/Library/Application Support/librewolf/profiles.ini
#   "AI" profile (ns3qmq8y.default) = default choice for automation;
#   "Work"/"Personal" only when the task needs their logins/cookies.
SRC="$HOME/Library/Application Support/librewolf/Profiles/ns3qmq8y.default"
rsync -a --exclude cache2 --exclude startupCache --exclude shader-cache \
      --exclude lock --exclude .parentlock --exclude user.js "$SRC/" /tmp/lwprofile/
# one geckodriver = one browser session; if the default port is taken, use a fresh one
PORT=4444; lsof -nP -i :$PORT -sTCP:LISTEN >/dev/null 2>&1 && PORT=$((20000 + RANDOM % 10000))
(/opt/homebrew/bin/geckodriver --port $PORT --log warn >/tmp/gd-$PORT.log 2>&1 &)
curl -s --retry 10 --retry-delay 1 --retry-connrefused "http://localhost:$PORT/status" >/dev/null \
  && echo "geckodriver ready on $PORT"   # readiness wait — don't create before this
```

```python
# create() needs LW_PROFILE + LW_EXECUTOR=http://localhost:$PORT (+ LW_SESSION_FILE if not default).
# attach() needs only LW_SESSION_FILE — the executor URL is persisted inside the session file.
import sys; sys.path.insert(0, "$HOME/.claude/skills/driving-librewolf")
import lw
d = lw.create()                  # FIRST Bash call only: launches the browser
d = lw.attach()                  # every later Bash call: same live browser
d.get("http://localhost:8000"); print(d.title)
lw.shadow(d, "#widget-host", ".launcher").click()   # element in shadow DOM
d.save_screenshot("/tmp/shot.png")                  # then Read the png to LOOK at it
```

Selenium is installed for system `python3`; otherwise `uv run --with selenium python3 ...`.
Config env vars (read by lw.py): `LW_PROFILE`, `LW_EXECUTOR`, `LW_SESSION_FILE`, `LW_HEADLESS=1`, `LW_BINARY`.

## Gotchas (each cost real debugging time)

| Symptom / need | Fix |
|---|---|
| "Process unexpectedly closed with status 0" | The profile's `user.js` sets `marionette.port=0`. **Always `--exclude user.js`** in the rsync. Some profiles lack `user.js`, so it can work once and break on the next profile. |
| Browser dies ~5s after the `create()` Bash call ends; `attach()` → "Failed to decode response from marionette"; gd log: "Failed to close browser connection" | Sessions made via Selenium's `webdriver.Remote()` get torn down when the creating process exits. `lw.create()` already avoids this (raw HTTP POST under the hood). If writing custom driver code, create the session via curl/urllib, then attach with Selenium. |
| `SessionNotCreatedException: Session is already started` | That geckodriver already owns a session (possibly a zombie). `curl -X DELETE http://localhost:<port>/session/<id>` to clear it, or use a different port. |
| Why copy the profile at all? | The original is locked while the user's browser runs, and geckodriver writes automation prefs into whatever profile it drives. |
| Attach to the user's already-open window | Impossible — Marionette is enabled only at launch. Launch a copy via geckodriver instead. |
| Second concurrent browser | One geckodriver hosts ONE session. Start another geckodriver on a new port and set `LW_EXECUTOR`, `LW_SESSION_FILE`, and a fresh `LW_PROFILE` copy. |
| `-headless` logs "Crash Annotation GraphicsCriticalError: RenderCompositorSWGL failed mapping default framebuffer" | Red herring on this machine — the headless session works anyway. Don't debug it. |
| Clicks/keys silently ignored on streaming or chat UIs | The app is often still "busy" after the reply text looks complete; double-submit guards swallow the click. Poll the app's idle signal (e.g. send button `disabled` == false), never text presence alone. |
| Is the panel/dialog really open? | Don't trust `display`; check the app's own state class (e.g. `classList.contains('open')`) or a screenshot. |
| Done testing | `d.quit()` closes the test browser; stop the geckodriver **you** started; `rm -rf` the profile copy. **Never** kill browser/driver processes you didn't start — the user's own LibreWolf may be running. |
