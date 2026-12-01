from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from HV import admin_ui
from core import center_router
from core.dat_tay_do import config


@pytest.mark.parametrize(
    ("enabled", "password", "uses_insecure_http", "allow_insecure_http", "message_type"),
    [
        (False, "", True, False, "warning"),
        (True, "", True, False, "warning"),
        (True, "secret", True, False, "warning"),
        (True, "secret", True, True, "success"),
    ],
)
def test_admin_lookup_shows_configuration_and_routes(
    monkeypatch, enabled, password, uses_insecure_http, allow_insecure_http, message_type
):
    streamlit = MagicMock()
    streamlit.radio.return_value = "Tra cứu DAT"
    streamlit.button.return_value = False
    streamlit.session_state.get.return_value = "admin"
    monkeypatch.setattr(admin_ui, "st", streamlit)
    monkeypatch.setattr(
        config,
        "get_tay_do_config",
        lambda: SimpleNamespace(
            enabled=enabled,
            password=password,
            uses_insecure_http=uses_insecure_http,
            allow_insecure_http=allow_insecure_http,
        ),
    )
    render_center = MagicMock()
    monkeypatch.setattr(center_router, "render_center_search_ui", render_center)

    admin_ui.show_admin_dashboard()

    assert "DAT Tây Đô" in getattr(streamlit, message_type).call_args.args[0]
    render_center.assert_called_once_with("admin", force_admin=True)
