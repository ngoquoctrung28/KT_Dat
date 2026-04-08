import streamlit as st
import jinja2
import os
from core.scraper import scraper

# Configure Streamlit
st.set_page_config(
    page_title="DAT PRO - Premium Dashboard",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Initialize Session State
if 'search_clicked' not in st.session_state:
    st.session_state.search_clicked = False
if 'student_record' not in st.session_state:
    st.session_state.student_record = None

# Custom CSS for Streamlit hide/style
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stApp { margin-top: -100px; }
</style>
""", unsafe_allow_html=True)

def render_premium_ui(record=None, courses=None):
    """Render the dashboard using the Premium template"""
    template_path = os.path.join("templates", "index.html")
    if not os.path.exists(template_path):
        st.error("Template 'templates/index.html' not found!")
        return

    with open(template_path, "r", encoding="utf-8") as f:
        template_str = f.read()

    # Create Jinja2 environment for server-side rendering
    template = jinja2.Template(template_str)
    
    # Render with Data
    html_content = template.render(
        courses=courses or {},
        record=record,
        # Helper to decide if we show stats or not
        show_stats=True if record else False
    )
    
    # Inject into Streamlit
    st.components.v1.html(html_content, height=1000, scrolling=True)

# LOAD DATA
with st.spinner("Đang chuẩn bị hệ thống..."):
    courses = scraper.get_courses()

# UI LOGIC
# Since we are using an iframe (st.components.v1.html), we need a way to trigger search from Streamlit's sidebar or a top bar
# OR, we handle the UI search in the HTML and use a workaround to pass results (but that's complex).
# SIMPLER: Use Streamlit inputs for search, and the Premium HTML for the display.

with st.sidebar:
    st.title("👤 Tra cứu học viên")
    if not courses:
        st.warning("⚠️ Không thể lấy danh sách khóa học!")
        if st.button("🔄 Thử lại"): st.rerun()
        course_options = ["---"]
    else:
        course_options = ["--- Chọn khóa học ---"] + list(courses.values())
    
    selected_course = st.selectbox("Khóa học", options=course_options)
    student_name = st.text_input("Họ và tên", placeholder="Nhập tên tiếng Việt...")
    
    if st.button("🚀 TRA CỨU", use_container_width=True, type="primary"):
        if selected_course.startswith("---") or not student_name.strip():
            st.error("Vui lòng chọn khóa và nhập tên!")
        else:
            # Find course ID
            cid = "ALL"
            for k, v in courses.items():
                if v == selected_course: cid = k; break
            
            with st.spinner("Đang tìm kiếm dữ liệu..."):
                results = scraper.search_student(cid, student_name)
                found = None
                for r in results:
                    if student_name.lower() in r['full_name'].lower() or student_name in r['cccd']:
                        found = r
                        break
                
                if found:
                    st.session_state.student_record = found
                    st.session_state.search_clicked = True
                else:
                    st.error("Không tìm thấy học viên!")

# RENDER MAIN AREA
if st.session_state.student_record:
    render_premium_ui(record=st.session_state.student_record, courses=courses)
else:
    # Show empty dashboard or splash
    render_premium_ui(record=None, courses=courses)
