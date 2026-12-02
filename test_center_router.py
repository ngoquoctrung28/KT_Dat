from types import SimpleNamespace
from unittest.mock import MagicMock

from core import center_router


class SessionState(dict):
    def __getattr__(self, name):
        return self.get(name)

    def __setattr__(self, name, value):
        self[name] = value


def test_user_with_tay_do_permission_sees_switch_when_feature_is_not_configured(monkeypatch):
    streamlit = MagicMock()
    streamlit.session_state = SessionState()
    streamlit.radio.return_value = "DAT TÂY ĐÔ (chưa cấu hình)"
    monkeypatch.setattr(center_router, "st", streamlit)
    monkeypatch.setattr(center_router.db_mongo, "get_user", lambda username: {"username": username})
    monkeypatch.setattr(
        center_router.db_mongo,
        "get_dat_permissions",
        lambda username: {"can_tho": True, "tay_do": True},
    )
    monkeypatch.setattr(center_router, "is_admin_user", lambda user, username: False)
    monkeypatch.setattr(
        center_router,
        "get_tay_do_config",
        lambda: SimpleNamespace(enabled=False),
    )
    render_tay_do = MagicMock()
    monkeypatch.setattr(center_router, "render_tay_do_search_ui", render_tay_do)
    monkeypatch.setattr(center_router, "render_user_search_ui", MagicMock())

    center_router.render_center_search_ui("quoctrung")

    streamlit.radio.assert_called_once()
    assert "DAT TÂY ĐÔ (chưa cấu hình)" in streamlit.radio.call_args.args[1]
    render_tay_do.assert_called_once_with("quoctrung")
