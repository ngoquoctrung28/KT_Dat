import streamlit as st

from core.dat_lookup import render_user_search_ui
from core.dat_permissions import is_admin_user
from core.dat_tay_do.config import get_tay_do_config
from core.dat_tay_do.ui import clear_tay_do_state, render_tay_do_search_ui
from core.mongodb_manager import db_mongo


def clear_center_session_state():
    for key in (
        "scraper",
        "search_results",
        "selected_record",
        "active_dat_center",
        "_dat_user_context",
        "admin_dat_lookup_open",
    ):
        st.session_state.pop(key, None)
    clear_tay_do_state()


def _clear_can_tho_state():
    for key in ("scraper", "search_results", "selected_record"):
        st.session_state.pop(key, None)


def render_center_search_ui(username, force_admin=False):
    user = db_mongo.get_user(username) or {}
    permissions = db_mongo.get_dat_permissions(username)
    admin = force_admin or is_admin_user(user, username)
    can_tho = admin or permissions.get("can_tho", True)
    tay_do_config = get_tay_do_config()
    can_tay_do = admin or permissions.get("tay_do", False)

    if not can_tho:
        _clear_can_tho_state()
    if not can_tay_do:
        clear_tay_do_state()

    centers = []
    if can_tho:
        centers.append(("can_tho", "DAT CẦN THƠ"))
    if can_tay_do:
        tay_do_label = "DAT TÂY ĐÔ" if tay_do_config.enabled else "DAT TÂY ĐÔ (chưa cấu hình)"
        centers.append(("tay_do", tay_do_label))

    if not centers:
        st.warning("Tài khoản chưa được cấp quyền truy cập trung tâm DAT nào. Vui lòng liên hệ Admin.")
        return

    if len(centers) == 1:
        selected_center = centers[0][0]
        st.session_state.active_dat_center = selected_center
    else:
        labels = [label for _, label in centers]
        current = st.session_state.get("active_dat_center")
        if current not in {center_id for center_id, _ in centers}:
            current = centers[0][0]
        current_label = next(label for center_id, label in centers if center_id == current)
        selected_label = st.radio(
            "Trung tâm DAT",
            labels,
            index=labels.index(current_label),
            horizontal=True,
            key="dat_center_switcher",
        )
        selected_center = next(center_id for center_id, label in centers if label == selected_label)
        st.session_state.active_dat_center = selected_center

    if selected_center == "can_tho":
        render_user_search_ui()
    else:
        render_tay_do_search_ui(username)
