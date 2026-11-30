import streamlit as st

from .config import get_tay_do_config
from .errors import TayDoError
from .lookup import build_lookup_service


def _get_client(username):
    if st.session_state.get("tay_do_client_user") != username:
        st.session_state.pop("tay_do_client", None)
        st.session_state.tay_do_client_user = username
        st.session_state.tay_do_search_results = []
        st.session_state.tay_do_selected_index = 0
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


def _render_metric(label, metric):
    value = metric.get("val")
    display_value = metric.get("display_val") or "Không có dữ liệu"
    display_target = metric.get("display_target") or "Chưa cung cấp"
    if value is None:
        st.metric(label, "Không có dữ liệu")
        st.caption(f"Nguồn không cung cấp {label.lower()}")
    else:
        st.metric(label, display_value)
        st.caption(f"Định mức nguồn: {display_target}")


def _render_record(record):
    st.subheader(record.get("full_name", "Không có dữ liệu"))
    st.caption(
        f"Trung tâm: DAT Tây Đô · Mã học viên: {record.get('student_code', 'Không có dữ liệu')} · "
        f"CCCD: {record.get('cccd', 'Không có dữ liệu')}"
    )
    st.markdown(f"**Khóa học:** {record.get('course', 'Không có dữ liệu')}")

    columns = st.columns(3)
    for column, (key, label) in zip(columns, (("km", "Tổng KM"), ("hours", "Tổng giờ"), ("night", "Lái đêm"))):
        with column:
            _render_metric(label, record.get("metrics", {}).get(key, {}))

    metrics = record.get("metrics", {})
    known = [metrics.get(key, {}).get("pct") for key in ("km", "hours", "night")]
    if all(value is not None for value in known):
        status = "✨ Hoàn thành DAT" if all(value >= 100 for value in known) else "⏳ Chưa hoàn thành DAT"
        st.info(status)
    else:
        st.warning("Chưa đủ định mức từ dữ liệu DAT Tây Đô để đánh giá tiến độ.")
    st.caption("Nguồn dữ liệu: DAT Tây Đô port 68 · Chỉ đọc")


def render_tay_do_search_ui(username):
    config = get_tay_do_config()
    if not config.enabled:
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
                        st.session_state.tay_do_selected_index = 0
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

    if len(results) > 1:
        labels = [
            f"{index + 1}. {record.get('full_name', 'Không có dữ liệu')} · {record.get('course', 'Không có dữ liệu')}"
            for index, record in enumerate(results)
        ]
        selected = st.selectbox("Chọn kết quả", labels, key="tay_do_result_selector")
        st.session_state.tay_do_selected_index = labels.index(selected)

    record = results[st.session_state.get("tay_do_selected_index", 0)]
    with st.container(border=True):
        _render_record(record)
