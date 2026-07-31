"""Persistent LibreWolf Selenium session for iterative testing from separate Bash calls.

See SKILL.md in this directory. create() once, then attach() in every later call.
Env config: LW_PROFILE (profile COPY dir), LW_EXECUTOR (geckodriver URL),
LW_SESSION_FILE (where the session id is saved), LW_HEADLESS=1, LW_BINARY.
"""

import json
import os
import urllib.request

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.remote.webdriver import WebDriver

EXECUTOR = os.environ.get("LW_EXECUTOR", "http://localhost:4444")
SESS = os.environ.get("LW_SESSION_FILE", "/tmp/lw_session.json")
PROFILE = os.environ.get("LW_PROFILE", "/tmp/lwprofile")
BIN = os.environ.get("LW_BINARY", "/Applications/LibreWolf.app/Contents/MacOS/librewolf")


def create():
    """Launch LibreWolf on the profile COPY and persist the session id for attach().

    The session is created with a raw HTTP POST, NOT webdriver.Remote(): sessions
    created through the Selenium client handshake can be torn down by geckodriver
    seconds after the creating process exits (observed with selenium 4.44), which
    breaks the create-once/attach-later pattern. A raw POST has no client binding.
    """
    args = ["-profile", PROFILE, "-no-remote"]  # -no-remote: never join the user's instance
    if os.environ.get("LW_HEADLESS") == "1":
        args.append("-headless")
    caps = {
        "capabilities": {
            "alwaysMatch": {
                "browserName": "firefox",
                "moz:firefoxOptions": {"binary": BIN, "args": args},
            }
        }
    }
    req = urllib.request.Request(
        EXECUTOR + "/session",
        data=json.dumps(caps).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        sid = json.load(r)["value"]["sessionId"]
    json.dump({"executor": EXECUTOR, "session_id": sid}, open(SESS, "w"))
    return attach()


def attach():
    """Reconnect to the live session from a fresh process (Bash calls share no state)."""
    s = json.load(open(SESS))
    orig = WebDriver.execute

    def _e(self, c, p=None):
        if c == "newSession":
            return {"value": {"sessionId": s["session_id"], "capabilities": {}}}
        return orig(self, c, p)

    WebDriver.execute = _e
    try:
        d = webdriver.Remote(command_executor=s["executor"], options=Options())
    finally:
        WebDriver.execute = orig
    d.session_id = s["session_id"]
    return d


def shadow(d, host_css, inner_css):
    """Element inside an open shadow root; result is click()/send_keys()-able."""
    return d.execute_script(
        "return document.querySelector(arguments[0]).shadowRoot.querySelector(arguments[1])",
        host_css,
        inner_css,
    )


def clickables(d, limit=80):
    """Visible clickable texts — quick page orientation."""
    els = d.find_elements(
        By.XPATH,
        "//button|//a|//*[@role='button']|//input[@type='submit']|//*[@role='tab']",
    )
    out = []
    for e in els:
        try:
            if e.is_displayed():
                t = (
                    e.text
                    or e.get_attribute("aria-label")
                    or e.get_attribute("value")
                    or ""
                ).strip()
                if t:
                    out.append(t[:90])
        except Exception:
            pass
    return out[:limit]
