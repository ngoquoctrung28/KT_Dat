from datetime import datetime, timedelta, timezone
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components


SESSION_TIMEOUT = timedelta(minutes=30)
SESSION_COOKIE = "kt_dat_session"

_cookie_component = components.declare_component(
    "kt_dat_auth_cookie",
    path=str(Path(__file__).resolve().parents[1] / "components" / "auth_cookie"),
)


def start_login_session(state, started_at=None):
    state["login_started_at"] = started_at or datetime.now(timezone.utc)


def login_session_expired(state, now=None):
    started_at = state.get("login_started_at")
    if started_at is None:
        return False
    current_time = now or datetime.now(timezone.utc)
    if started_at.tzinfo is None:
        started_at = started_at.replace(tzinfo=timezone.utc)
    return current_time - started_at >= SESSION_TIMEOUT


def clear_login_session(state):
    state.pop("login_started_at", None)


def _cookie_secure():
    try:
        headers = st.context.headers
        forwarded_proto = headers.get("X-Forwarded-Proto", "")
        if forwarded_proto:
            return forwarded_proto.split(",", 1)[0].strip().lower() == "https"
        return not headers.get("Host", "").startswith(("localhost", "127.0.0.1"))
    except Exception:
        return False


def _cookie_command(method, value=None, key=None):
    return _cookie_component(
        method=method,
        cookie=SESSION_COOKIE,
        value=value,
        max_age=int(SESSION_TIMEOUT.total_seconds()),
        secure=_cookie_secure(),
        default={"ready": False, "value": None},
        key=key or f"session-cookie-{method}",
    ) or {"value": None}


def get_session_cookie():
    """Return ``(ready, session_id)`` from the browser cookie component."""
    result = _cookie_command("get", key="get-session-cookie")
    if not isinstance(result, dict):
        return False, None
    return bool(result.get("ready")), result.get("value") or None


def set_session_cookie(value):
    _cookie_command("set", value=value, key="set-session-cookie")


def clear_session_cookie():
    _cookie_command("delete", key="delete-session-cookie")
