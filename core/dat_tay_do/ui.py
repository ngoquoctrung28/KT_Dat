import html
from pathlib import Path

import jinja2
import streamlit as st
import streamlit.components.v1 as components

from .config import get_tay_do_config
from .errors import TayDoError
from .lookup import build_lookup_service


def _get_client(username):
    if st.session_state.get("tay_do_client_user") != username:
        st.session_state.pop("tay_do_client", None)
        st.session_state.tay_do_client_user = username
        st.session_state.tay_do_search_results = []
        st.session_state.tay_do_selected_index = None
        st.session_state.tay_do_lookup_completed = False

    if "tay_do_client" not in st.session_state:
        from .client import TayDoClient

        st.session_state.tay_do_client = TayDoClient()
    return st.session_state.tay_do_client


def clear_tay_do_state():
    for key in (
        "tay_do_client",
        "tay_do_client_user",
        "tay_do_search_results",
        "tay_do_selected_index",
        "tay_do_course",
        "tay_do_student_name",
        "tay_do_courses",
        "tay_do_lookup_completed",
    ):
        st.session_state.pop(key, None)


def _render_record(record):
    metrics = record.get("metrics") or {}
    known = [metrics.get(key, {}).get("pct") for key in ("km", "hours", "night")]
    has_targets = all(isinstance(value, (int, float)) and not isinstance(value, bool) for value in known)
    completed = has_targets and all(value >= 100 for value in known)
    status_text = "✨ Hoàn thành DAT" if completed else "⏳ Chưa hoàn thành DAT" if has_targets else "Chưa đủ định mức"
    status_class = "status-complete" if completed else "status-pending"

    template_path = Path(__file__).resolve().parents[2] / "templates" / "tay_do.html"
    template = jinja2.Environment(autoescape=True).from_string(template_path.read_text(encoding="utf-8"))
    avatar = record.get("avatar") or ""
    if not isinstance(avatar, str) or not avatar.startswith(("data:image/png;base64,", "data:image/jpeg;base64,", "data:image/jpg;base64,", "data:image/webp;base64,")):
        avatar = ""
    html_content = template.render(
        record=record,
        avatar=avatar,
        metrics=metrics,
        status_text=status_text,
        status_class=status_class,
    )
    components.html(html_content, height=780, scrolling=True)


def _render_student_list(results):
    st.markdown("### 👥 Danh sách học viên")
    st.markdown("💡 *Bấm Xem báo cáo để xem thông tin chi tiết.*")
    for index, record in enumerate(results):
        name = html.escape(str(record.get("full_name") or "Không có dữ liệu"))
        cccd = html.escape(str(record.get("cccd") or "Không có dữ liệu"))
        course = html.escape(str(record.get("short_course") or record.get("course") or "Không có dữ liệu"))
        avatar = record.get("avatar") or ""
        if isinstance(avatar, str) and avatar.startswith(("data:image/png;base64,", "data:image/jpeg;base64,", "data:image/jpg;base64,", "data:image/webp;base64,")):
            avatar_content = f'<img src="{html.escape(avatar, quote=True)}" alt="" style="width: 100%; height: 100%; object-fit: cover;">'
        else:
            avatar_content = '<span aria-hidden="true" style="font-size: 1.8rem;">&#128100;</span>'
        km = (record.get("metrics") or {}).get("km") or {}
        percent = km.get("pct")
        if isinstance(percent, (int, float)) and not isinstance(percent, bool):
            value, label = f"{percent}%", "TIẾN ĐỘ KM"
        elif km.get("val") is not None and km.get("display_val"):
            value, label = km["display_val"], "TỔNG KM · Chưa có định mức"
        else:
            value, label = "", "Chưa có định mức"
        progress = (
            f'<div style="font-size: 1.5rem; font-weight: 900; color: #10B981;">{html.escape(str(value))}</div>'
            if value else ""
        )
        progress += f'<div style="font-size: 0.75rem; color: #94a3b8; font-weight: bold;">{label}</div>'
        st.markdown(
            f'''<div style="background: rgba(30, 41, 59, 0.4); backdrop-filter: blur(10px); border: 1px solid rgba(255, 255, 255, 0.05); border-radius: 20px; padding: 20px; margin-bottom: 15px; display: flex; align-items: center; gap: 20px;">
                <div style="width: 60px; height: 60px; border-radius: 50%; border: 2px solid #10B981; overflow: hidden; flex-shrink: 0; display: flex; align-items: center; justify-content: center;">{avatar_content}</div>
                <div style="flex-grow: 1; min-width: 0;">
                    <div style="font-size: 1.25rem; font-weight: 900; color: #fff; margin-bottom: 4px; overflow-wrap: anywhere;">{name}</div>
                    <div style="font-size: 0.8rem; color: #94a3b8; font-weight: 600; overflow-wrap: anywhere;">🆔 {cccd} &nbsp; | &nbsp; 🎓 {course}</div>
                </div>
                <div style="text-align: right;">{progress}</div>
            </div>''',
            unsafe_allow_html=True,
        )
        if st.button(f"🔎 Xem báo cáo: {record.get('full_name') or 'Không có dữ liệu'}", key=f"tay_do_select_{index}", use_container_width=True, type="secondary"):
            st.session_state.tay_do_selected_index = index
            st.rerun()


def render_tay_do_search_ui(username):
    config = get_tay_do_config()
    if not config.enabled:
        st.warning(
            "DAT Tây Đô chưa được bật trên Streamlit Cloud. "
            "Admin cần thêm ENABLE_DAT_TAY_DO=true và DAT_TAYDO_PASSWORD trong Secrets."
        )
        return
    if not config.password:
        st.warning("DAT Tây Đô đang bật nhưng chưa cấu hình biến môi trường DAT_TAYDO_PASSWORD.")
        return

    client = _get_client(username)
    service = build_lookup_service(username, client=client)

    with st.sidebar:
        st.markdown("### 🔎 Tra cứu DAT Tây Đô")
        try:
            courses = service.get_courses()
            st.session_state.tay_do_courses = courses
            if courses:
                st.success("Đã tải danh sách khóa")
            else:
                st.warning("Nguồn không trả về danh sách khóa học.")
        except TayDoError as exc:
            st.error(exc.user_message)
            courses = st.session_state.get("tay_do_courses", {})

        options = [("ALL", "Tất cả khóa")] + list(courses.items())
        labels = [label for _, label in options]
        if labels:
            selected_label = st.selectbox("Khóa học", labels, key="tay_do_course")
            selected_course = next((value for value, label in options if label == selected_label), "ALL")
        else:
            selected_course = "ALL"
            st.selectbox("Khóa học", ["Không có dữ liệu"], disabled=True, key="tay_do_course_empty")

        query = st.text_input("Mã học viên hoặc CCCD", key="tay_do_student_name")
        if st.button("🚀 TRA CỨU DAT TÂY ĐÔ", use_container_width=True, type="primary"):
            if not query.strip():
                st.error("Vui lòng nhập mã học viên hoặc CCCD.")
            else:
                with st.spinner("Đang tra cứu DAT Tây Đô..."):
                    try:
                        st.session_state.tay_do_search_results = service.search_students(selected_course, query)
                        st.session_state.tay_do_lookup_completed = True
                        st.session_state.tay_do_selected_index = None
                    except TayDoError as exc:
                        st.session_state.tay_do_search_results = []
                        st.session_state.tay_do_lookup_completed = False
                        st.error(exc.user_message)

    results = st.session_state.get("tay_do_search_results", [])
    if not results:
        if st.session_state.get("tay_do_lookup_completed"):
            st.info("Không tìm thấy học viên phù hợp trên DAT Tây Đô.")
        else:
            st.info("Nhập mã học viên hoặc CCCD và thực hiện tra cứu DAT Tây Đô.")
        return

    selected_index = st.session_state.get("tay_do_selected_index")
    if len(results) > 1 and (not isinstance(selected_index, int) or not 0 <= selected_index < len(results)):
        _render_student_list(results)
        return

    record = results[selected_index if len(results) > 1 else 0]
    if len(results) > 1 and st.button("⬅️ Trở lại danh sách", key="tay_do_back_to_list", use_container_width=True):
        st.session_state.tay_do_selected_index = None
        st.rerun()
    with st.container(border=True):
        _render_record(record)
