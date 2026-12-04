from datetime import datetime, timedelta, timezone


SESSION_TIMEOUT = timedelta(minutes=30)


def start_login_session(state):
    state["login_started_at"] = datetime.now(timezone.utc)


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
