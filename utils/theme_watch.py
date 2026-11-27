"""Rerun the app when the viewer switches light/dark mode.

Changing the theme from the app menu re-colours Streamlit's own widgets in the
browser but does not rerun the script, so anything Python drew for one mode
(the SVG scenes and the header logo) would stay in the old colours until a page
refresh. This invisible component watches the app's computed `color-scheme`
(Streamlit flips it between "light" and "dark") and sends the new mode back as a
trigger, which reruns the script with the right palette.

Plain CSS colours do not need this: utils/art.py writes them with `light-dark()`,
so they switch instantly in the browser.
"""

from __future__ import annotations

import streamlit as st

KEY = "td_theme_watch"
MODE_STATE = "_td_mode"

_WATCHER = st.components.v2.component(
    "teduh_theme_watcher",
    html="<span></span>",
    js="""
export default function (component) {
  const { data, setTriggerValue } = component
  const app = document.querySelector('[data-testid="stApp"]')
  if (!app) return

  const current = () =>
    getComputedStyle(app).colorScheme.includes("dark") ? "dark" : "light"

  // The mode Python drew this run. Ask for a rerun whenever the page differs.
  window.__tdDrawnMode = data && data.mode ? data.mode : "light"
  const check = () => {
    const now = current()
    if (now !== window.__tdDrawnMode) {
      window.__tdDrawnMode = now
      setTriggerValue("mode", now)
    }
  }

  // One observer per page: replace the previous run's, which holds a stale callback.
  if (window.__tdThemeObserver) window.__tdThemeObserver.disconnect()
  window.__tdThemeObserver = new MutationObserver(check)
  window.__tdThemeObserver.observe(app, { attributes: true, attributeFilter: ["class", "style"] })
  check()
}
""",
)


def _remember_mode() -> None:
    mode = st.session_state[KEY].mode
    if mode in ("light", "dark"):
        st.session_state[MODE_STATE] = mode


def current_mode() -> str:
    """The viewer's mode: the watcher's report if we have one, else Streamlit's guess."""
    mode = st.session_state.get(MODE_STATE)
    if mode in ("light", "dark"):
        return mode
    return "dark" if st.context.theme.type == "dark" else "light"


def theme_watcher() -> None:
    """Mount the (hidden) watcher. Call once per run, from the entrypoint."""
    _WATCHER(key=KEY, data={"mode": current_mode()}, on_mode_change=_remember_mode)
