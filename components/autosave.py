"""One fictional campus per browser profile. No data is sent to Supabase."""

import json
from uuid import uuid4
import streamlit as st
from modules.state import Campus

# Use a component instead of interpolating user-controlled JSON into scripts.
_browser = st.components.v2.component(
    "campusflow_local",
    js="""
    export default function({data, setStateValue}) {
        const key = "campusflow.snapshot.v1";
        try {
            const current = JSON.parse(localStorage.getItem(key) || "null");
            if (data.action === "load") {
                setStateValue("reply", {action:"load", current});
            } else if (data.action === "save") {
                if (current?.version === data.version) return;
                if ((current?.version ?? null) !== data.previous) {
                    setStateValue("reply", {action:"conflict"});
                    return;
                }
                localStorage.setItem(key, JSON.stringify({
                    version:data.version, records:data.records
                }));
                setStateValue("reply", {action:"saved", version:data.version});
            }
        } catch {
            setStateValue("reply", {action:"unavailable"});
        }
    }
    """,
)


def restore_browser(current):
    db = Campus()
    if current is None:
        return db, None
    if not isinstance(current, dict) or not isinstance(current.get("version"), str):
        raise ValueError("Invalid browser backup")
    records = current.get("records")
    if len(json.dumps(records)) > 2000000:
        raise ValueError("Invalid browser backup")
    db.load(records)
    return db, current["version"]


def sync():
    state = st.session_state
    rev = state.get("revision", 0)
    action = state.get("local_mode", "load")
    payload = {"action": action}
    if action == "ready" and rev != state.local_revision:
        payload = dict(
            action="save",
            version=state.local_session + str(rev),
            previous=state.local_version,
            records=state.campus.snapshot(),
        )

    def receive():
        reply = state.campus_browser.reply
        if reply["action"] == "load":
            if "local_mode" in state or state.get("revision", 0):
                state.local_mode = "conflict"
                return
            try:
                state.campus, state.local_version = restore_browser(
                    reply.get("current")
                )
                state.local_session = uuid4().hex + "-"
                state.local_revision = 0
                state.local_mode = "ready"
            except (ValueError, TypeError, RecursionError):
                state.local_mode = "unavailable"
        elif reply["action"] == "saved":
            version = reply["version"]
            if version.startswith(state.local_session):
                state.local_revision = int(version.split("-")[-1])
                state.local_version = version
        else:
            state.local_mode = (
                "conflict" if reply["action"] == "conflict" else "unavailable"
            )

    _browser(key="campus_browser", data=payload, on_reply_change=receive)
    if action == "conflict":
        st.warning(
            "Another tab changed this campus. Export your work before reloading. Autosave paused."
        )
    elif action == "unavailable":
        st.warning("Browser storage unavailable. Export your session before leaving.")
    if action != "ready":
        return "Session only · Export before refreshing."
    if payload["action"] == "save":
        return "Saving in this browser…"
    return (
        "Saved in this browser"
        if state.local_version
        else "Autosave on · This browser only"
    )
