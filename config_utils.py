import streamlit as st
import os
from pathlib import Path

# --- PERSISTENT STORAGE CONFIGURATION (Render-aware) ---
RENDER_DATA_ROOT = "/data"
IS_RENDER = os.path.exists(RENDER_DATA_ROOT) and os.access(RENDER_DATA_ROOT, os.W_OK)

def get_persistent_path(sub_path: str) -> str:
    """Returns a path within the persistent storage directory if on Render, otherwise local."""
    base = RENDER_DATA_ROOT if IS_RENDER else "."
    full_path = os.path.join(base, sub_path)
    # Ensure parent directory exists
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    return full_path

def init_session_state():
    """Initializes all necessary session state variables."""
    if 'student_table' not in st.session_state:
        st.session_state.student_table = []
    if 'dat_table' not in st.session_state:
        st.session_state.dat_table = []
    if 'lt_table' not in st.session_state:
        st.session_state.lt_table = []
    if 'cabin_table' not in st.session_state:
        st.session_state.cabin_table = []
    if 'report_dat_1' not in st.session_state:
        st.session_state.report_dat_1 = []
    if 'report_lt_1' not in st.session_state:
        st.session_state.report_lt_1 = []
    if 'report_cabin_1' not in st.session_state:
        st.session_state.report_cabin_1 = []
    if 'dat_table_2' not in st.session_state:
        st.session_state.dat_table_2 = []
    if 'lt_table_2' not in st.session_state:
        st.session_state.lt_table_2 = []
    if 'cabin_table_2' not in st.session_state:
        st.session_state.cabin_table_2 = []
    if 'final_exam_names' not in st.session_state:
        st.session_state.final_exam_names = ""
    if 'dataframes' not in st.session_state:
        st.session_state.dataframes = {}
    if 'combined_df' not in st.session_state:
        st.session_state.combined_df = None
    if 'last_extracted_data' not in st.session_state:
        st.session_state.last_extracted_data = None
    if 'dat_deleted_keys' not in st.session_state:
        st.session_state.dat_deleted_keys = set()
    if 'sync_config' not in st.session_state:
        st.session_state.sync_config = {
            'sync_enabled': False,
            'remote_url': '',
            'local_url': '',
            'auto_sync_interval': 600,
            'last_sync': None,
            'last_auto_sync_time': None
        }
    if 'page_size' not in st.session_state:
        st.session_state.page_size = 100
    if 'current_page' not in st.session_state:
        st.session_state.current_page = 0
    if 'search_results' not in st.session_state:
        st.session_state.search_results = None
    if 'dat_courses' not in st.session_state:
        st.session_state.dat_courses = {"ALL": "Tất cả các khóa"}
    if 'dat_results' not in st.session_state:
        st.session_state.dat_results = []
    if 'dat_logged_in' not in st.session_state:
        st.session_state.dat_logged_in = False
    if 'openai_api_key' not in st.session_state:
        try:
            st.session_state.openai_api_key = st.secrets.get("OPENAI_API_KEY", "")
        except:
            st.session_state.openai_api_key = ""
    
    # Load data from disk ONLY once at startup
    if 'data_loaded' not in st.session_state:
        import db_utils
        from data_manager import load_initial_data, migrate_json_to_sqlite, sync_from_du_lieu_folder
        
        # 1. Initialize Database
        db_utils.init_database()
        
        # 2. Run Migration (only once if DB is empty)
        migrate_json_to_sqlite()
        
        # 3. Load data from persistent storage
        load_initial_data()
        
        # 4. Auto-sync from 'Dữ liệu' folder (Git-based data)
        sync_from_du_lieu_folder()
        
        st.session_state.data_loaded = True

def setup_page_config():
    """Sets up the Streamlit page configuration."""
    st.set_page_config(
        page_title="Hệ thống Quản lý Đào tạo & DAT",
        page_icon="🚀",
        layout="wide",
        initial_sidebar_state="expanded"
    )
