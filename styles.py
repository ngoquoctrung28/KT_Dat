import streamlit as st

def apply_custom_styles():
    """Applies custom CSS styles to the Streamlit app."""
    st.markdown("""
<style>
/* ===== GLOBAL STYLES ===== */
:root {
    --primary-color: #3b82f6; /* Modern Blue */
    --primary-gradient: linear-gradient(135deg, #2563eb 0%, #3b82f6 100%);
    --secondary-color: #64748b;
    --success-color: #10b981;
    --warning-color: #f59e0b;
    --error-color: #ef4444;
    --bg-color: #020617;
    --card-bg: rgba(30, 41, 59, 0.7);
    --glass-bg: rgba(15, 23, 42, 0.8);
    --text-primary: #f8fafc;
    --text-secondary: #94a3b8;
    --border-color: rgba(255, 255, 255, 0.1);
    --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.3);
    --shadow-md: 0 4px 12px -2px rgba(0, 0, 0, 0.5);
    --shadow-lg: 0 12px 24px -6px rgba(0, 0, 0, 0.6);
    --radius-sm: 8px;
    --radius-md: 12px;
    --radius-lg: 16px;
}

/* Main Container */
.main .block-container {
    padding: 1rem 1.5rem !important;
    max-width: 100% !important;
    background: transparent !important;
}

.stApp {
    background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%);
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica Neue', Arial, sans-serif;
    color: #ffffff !important;
}

.stApp * {
    color: #ffffff !important;
}

.stApp p, .stApp span, .stApp div, .stApp label {
    color: #ffffff !important;
}

/* ===== TYPOGRAPHY ===== */
h1 {
    color: #ffffff !important;
    font-weight: 700 !important;
    font-size: 2rem !important;
    margin: 0 0 1rem 0 !important;
    padding-bottom: 0.5rem !important;
    border-bottom: 3px solid var(--primary-color);
    display: inline-block;
    text-shadow: 2px 2px 4px rgba(0, 0, 0, 0.5);
}

h2 {
    color: #ffffff !important;
    font-weight: 600 !important;
    font-size: 1.5rem !important;
    margin: 1rem 0 0.5rem 0 !important;
    padding-bottom: 0.25rem !important;
}

h3 {
    color: #ffffff !important;
    font-weight: 600 !important;
    font-size: 1.25rem !important;
    margin: 0.75rem 0 0.5rem 0 !important;
}

h4 {
    color: #ffffff !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    margin: 0.5rem 0 0.25rem 0 !important;
}

.stMarkdown {
    color: #ffffff !important;
    margin-bottom: 0.5rem !important;
    line-height: 1.5 !important;
}

.stMarkdown p {
    margin-bottom: 0.25rem !important;
}

/* ===== CARDS & CONTAINERS ===== */
.element-container {
    margin-bottom: 0.75rem !important;
    width: 100% !important;
    max-width: 100% !important;
    background: var(--card-bg) !important;
    backdrop-filter: blur(8px) !important;
    border-radius: var(--radius-md) !important;
    padding: 1rem !important;
    box-shadow: var(--shadow-sm) !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    border: 1px solid var(--border-color) !important;
}

.element-container:hover {
    box-shadow: var(--shadow-lg) !important;
    border-color: rgba(59, 130, 246, 0.5) !important;
    transform: translateY(-2px) !important;
}

/* ===== INPUT FIELDS ===== */
div[data-testid="stTextInput"],
div[data-testid="stSelectbox"],
div[data-testid="stMultiSelect"],
div[data-testid="stNumberInput"] {
    margin-bottom: 0.5rem !important;
    width: 100% !important;
}

.stTextInput>div>div>input,
.stSelectbox>div>div>select,
.stNumberInput>div>div>input {
    border: 1px solid var(--border-color) !important;
    border-radius: var(--radius-sm) !important;
    padding: 0.5rem 0.75rem !important;
    font-size: 0.9rem !important;
    transition: all 0.2s ease !important;
    background: #1e293b !important;
    color: #ffffff !important;
    font-weight: 500 !important;
    opacity: 1 !important;
}

.stTextInput>div>div>input::placeholder,
.stSelectbox>div>div>select option {
    color: rgba(255, 255, 255, 0.9) !important;
    opacity: 1 !important;
}

.stTextInput>div>div>input:focus,
.stSelectbox>div>div>select:focus,
.stNumberInput>div>div>input:focus {
    border-color: var(--primary-color) !important;
    box-shadow: 0 0 0 3px rgba(30, 58, 138, 0.3) !important;
    outline: none !important;
    background: #1e293b !important;
    color: #ffffff !important;
    opacity: 1 !important;
}

/* === NEW STREAMLIT SELECTBOX & MULTISELECT FIX === */
/* Xóa bỏ mọi nền mờ, background ảo, overlay của thẻ input che khuất chữ */
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
div[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
    background-color: #020617 !important;
    border-color: #1e293b !important;
}

div[data-testid="stSelectbox"] div[data-baseweb="select"] *,
div[data-testid="stMultiSelect"] div[data-baseweb="select"] * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
    text-shadow: none !important;
    mix-blend-mode: normal !important;
}

div[data-testid="stSelectbox"] input,
div[data-testid="stMultiSelect"] input {
    background-color: transparent !important; /* KHÔNG để màu nền che khuất chữ */
}

/* Icon dropdown */
div[data-testid="stSelectbox"] svg,
div[data-testid="stMultiSelect"] svg {
    fill: #ffffff !important;
    color: #ffffff !important;
}

/* Dropdown menu items */
div[data-baseweb="popover"] ul li,
div[role="listbox"] ul li {
    background-color: #0f172a !important;
    color: #ffffff !important;
}

div[data-baseweb="popover"] ul li:hover,
div[role="listbox"] ul li:hover {
    background-color: #1e293b !important;
    color: #60a5fa !important;
}

/* Đảm bảo chữ trong input luôn rõ ràng khi đang nhập */
.stTextInput>div>div>input:not(:placeholder-shown) {
    color: #ffffff !important;
    opacity: 1 !important;
    font-weight: 500 !important;
}

/* ===== BUTTONS ===== */
.stButton {
    margin: 0.25rem 0 !important;
}

.stButton>button {
    background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 50%, #2563eb 100%) !important;
    color: #ffffff !important;
    border-radius: var(--radius-md) !important;
    border: 1px solid rgba(255, 255, 255, 0.1) !important;
    font-weight: 700 !important;
    padding: 0.75rem 1.5rem !important;
    font-size: 0.9rem !important;
    width: 100% !important;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.1) !important;
    transition: all 0.2s ease !important;
    text-transform: uppercase !important;
    letter-spacing: 1px !important;
}

.stButton>button:hover {
    background: linear-gradient(135deg, #1e40af 0%, #2563eb 50%, #3b82f6 100%) !important;
    box-shadow: 0 6px 12px rgba(0, 0, 0, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.2) !important;
    transform: translateY(-2px) !important;
    border-color: rgba(255, 255, 255, 0.2) !important;
}

.stButton>button:active {
    transform: translateY(0) !important;
    box-shadow: var(--shadow-sm) !important;
}

/* Secondary buttons */
button[kind="secondary"] {
    background: linear-gradient(135deg, #334155 0%, #475569 100%) !important;
    color: #ffffff !important;
    border: 1px solid var(--border-color) !important;
}

button[kind="secondary"]:hover {
    background: linear-gradient(135deg, #475569 0%, #64748b 100%) !important;
    border-color: var(--primary-color) !important;
    box-shadow: var(--shadow-md) !important;
}

/* ===== TABS ===== */
.stTabs [data-baseweb="tab-list"] {
    gap: 0.5rem !important;
    margin: 1rem 0 !important;
    border-bottom: 2px solid var(--border-color) !important;
    padding-bottom: 0.5rem !important;
    background: rgba(15, 23, 42, 0.5) !important;
    border-radius: var(--radius-md) !important;
    padding: 0.5rem !important;
}

.stTabs [data-baseweb="tab"] {
    color: rgba(255, 255, 255, 0.7) !important;
    font-weight: 500 !important;
    padding: 0.75rem 1.5rem !important;
    border-radius: var(--radius-sm) var(--radius-sm) 0 0 !important;
    transition: all 0.2s ease !important;
    background: transparent !important;
}

.stTabs [data-baseweb="tab"]:hover {
    color: #60a5fa !important;
    background: rgba(30, 58, 138, 0.2) !important;
}

.stTabs [aria-selected="true"] {
    color: #ffffff !important;
    font-weight: 700 !important;
    background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%) !important;
    border-bottom: 3px solid #60a5fa !important;
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.3) !important;
}

/* ===== ALERTS ===== */
.stInfo {
    background: linear-gradient(135deg, rgba(30, 58, 138, 0.2) 0%, rgba(30, 64, 175, 0.15) 100%) !important;
    border-left: 4px solid #3b82f6 !important;
    padding: 0.75rem 1rem !important;
    border-radius: var(--radius-md) !important;
    box-shadow: var(--shadow-sm) !important;
    margin: 0.5rem 0 !important;
    color: #e0e7ff !important;
    border: 1px solid rgba(59, 130, 246, 0.3) !important;
}

.stSuccess {
    background: linear-gradient(135deg, rgba(5, 150, 105, 0.2) 0%, rgba(16, 185, 129, 0.15) 100%) !important;
    border-left: 4px solid #10b981 !important;
    padding: 0.75rem 1rem !important;
    border-radius: var(--radius-md) !important;
    box-shadow: var(--shadow-sm) !important;
    margin: 0.5rem 0 !important;
    color: #d1fae5 !important;
    border: 1px solid rgba(16, 185, 129, 0.3) !important;
}

.stWarning {
    background: linear-gradient(135deg, rgba(217, 119, 6, 0.2) 0%, rgba(245, 158, 11, 0.15) 100%) !important;
    border-left: 4px solid #f59e0b !important;
    padding: 0.75rem 1rem !important;
    border-radius: var(--radius-md) !important;
    box-shadow: var(--shadow-sm) !important;
    margin: 0.5rem 0 !important;
    color: #fef3c7 !important;
    border: 1px solid rgba(245, 158, 11, 0.3) !important;
}

.stError {
    background: linear-gradient(135deg, rgba(220, 38, 38, 0.2) 0%, rgba(239, 68, 68, 0.15) 100%) !important;
    border-left: 4px solid #ef4444 !important;
    padding: 0.75rem 1rem !important;
    border-radius: var(--radius-md) !important;
    box-shadow: var(--shadow-sm) !important;
    margin: 0.5rem 0 !important;
    color: #fee2e2 !important;
    border: 1px solid rgba(239, 68, 68, 0.3) !important;
}

/* ===== TABLES ===== */
[data-testid="stDataFrame"],
[data-testid="stDataEditor"] {
    margin: 0.5rem 0 !important;
    width: 100% !important;
    border-radius: var(--radius-md) !important;
    overflow: hidden !important;
    box-shadow: var(--shadow-md) !important;
    background: var(--card-bg) !important;
}

[data-testid="stDataFrame"] table,
[data-testid="stDataEditor"] table {
    width: 100% !important;
    border-collapse: separate !important;
    border-spacing: 0 !important;
}

[data-testid="stDataFrame"] table thead,
[data-testid="stDataEditor"] table thead {
    background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 50%, #2563eb 100%) !important;
}

[data-testid="stDataFrame"] table th,
[data-testid="stDataEditor"] table th {
    color: #ffffff !important;
    font-weight: 700 !important;
    padding: 0.5rem 0.75rem !important;
    text-align: left !important;
    border: none !important;
    font-size: 0.9rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.5px !important;
}

[data-testid="stDataFrame"] table td,
[data-testid="stDataEditor"] table td {
    padding: 0.5rem 0.75rem !important;
    border-bottom: 1px solid var(--border-color) !important;
    background: var(--card-bg) !important;
    color: #e2e8f0 !important;
    font-size: 0.9rem !important;
}

[data-testid="stDataFrame"] table td input,
[data-testid="stDataEditor"] table td input {
    color: #ffffff !important;
    background: rgba(30, 41, 59, 0.5) !important;
}

[data-testid="stDataFrame"] table td input:focus,
[data-testid="stDataEditor"] table td input:focus {
    color: #ffffff !important;
    background: rgba(30, 58, 138, 0.3) !important;
}

[data-testid="stDataFrame"] table tbody tr:hover,
[data-testid="stDataEditor"] table tbody tr:hover {
    background: rgba(30, 58, 138, 0.2) !important;
    border-left: 3px solid #3b82f6 !important;
}

/* ===== METRICS ===== */
[data-testid="stMetricContainer"] {
    background: var(--card-bg) !important;
    padding: 0.75rem !important;
    border-radius: var(--radius-md) !important;
    box-shadow: var(--shadow-sm) !important;
    margin-bottom: 0.5rem !important;
    transition: transform 0.2s ease !important;
}

[data-testid="stMetricContainer"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: var(--shadow-md) !important;
}

[data-testid="stMetricValue"] {
    font-size: 2rem !important;
    font-weight: 800 !important;
    background: linear-gradient(135deg, #60a5fa 0%, #3b82f6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-shadow: 0 4px 8px rgba(0, 0, 0, 0.2) !important;
}

/* ===== SIDEBAR ===== */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a 0%, #1e293b 100%) !important;
    padding: 0.75rem 1rem !important;
    box-shadow: var(--shadow-lg) !important;
    border-right: 2px solid var(--border-color) !important;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #ffffff !important;
    margin: 0.5rem 0 !important;
    font-size: 1rem !important;
}

[data-testid="stSidebar"] .element-container {
    margin-bottom: 0.5rem !important;
    padding: 0.5rem !important;
}

[data-testid="stSidebar"] .stButton {
    margin: 0.25rem 0 !important;
}

[data-testid="stSidebar"] .stButton>button {
    padding: 0.5rem 1rem !important;
    font-size: 0.85rem !important;
}

[data-testid="stSidebar"] hr {
    margin: 0.5rem 0 !important;
}

[data-testid="stSidebar"] [data-testid="stFileUploader"] {
    padding: 1rem !important;
    margin-bottom: 0.5rem !important;
}

[data-testid="stSidebar"] [data-testid="stExpander"] {
    margin: 0.5rem 0 !important;
}

/* ===== EXPANDERS ===== */
[data-testid="stExpander"] {
    background: var(--card-bg) !important;
    border-radius: var(--radius-md) !important;
    box-shadow: var(--shadow-sm) !important;
    margin: 0.75rem 0 !important;
    border: 1px solid var(--border-color) !important;
}

/* ===== COLUMNS ===== */
[data-testid="column"] {
    padding: 0 0.75rem !important;
    gap: 0.75rem !important;
}

[data-testid="column"]:first-child {
    padding-left: 0 !important;
}

[data-testid="column"]:last-child {
    padding-right: 0 !important;
}

/* ===== FILE UPLOADER ===== */
[data-testid="stFileUploader"] {
    background: rgba(30, 41, 59, 0.5) !important;
    border: 2px dashed var(--border-color) !important;
    border-radius: var(--radius-md) !important;
    padding: 2rem !important;
    transition: all 0.2s ease !important;
}

[data-testid="stFileUploader"]:hover {
    border-color: #3b82f6 !important;
    background: rgba(30, 58, 138, 0.2) !important;
    box-shadow: 0 4px 8px rgba(59, 130, 246, 0.2) !important;
}

/* ===== DIVIDERS ===== */
hr {
    border: none !important;
    border-top: 2px solid var(--border-color) !important;
    margin: 0.75rem 0 !important;
}

/* ===== SCROLLBAR ===== */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: var(--bg-color);
}

::-webkit-scrollbar-thumb {
    background: var(--secondary-color);
    border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
    background: var(--text-secondary);
}

/* ===== ANIMATIONS (DISABLED FOR PERFORMANCE) ===== */

/* ===== RESPONSIVE ===== */
@media (max-width: 768px) {
    .main .block-container {
        padding: 1rem !important;
    }
    
    h1 {
        font-size: 1.5rem !important;
    }
    
    h2 {
        font-size: 1.25rem !important;
    }
}

/* ===== UTILITIES ===== */
.stCaption {
    color: #ffffff !important;
    font-size: 0.85rem !important;
    margin: 0.25rem 0 !important;
    opacity: 0.9;
}

.stSpinner {
    margin: 0.5rem 0 !important;
}

.stApp>div>div>div>div {
    padding-top: 0 !important;
}

/* ===== REMOVE OVERLAYS & BLOCKING ELEMENTS ===== */
/* Loại bỏ các overlay che mất giao diện */
[data-testid="stAppViewContainer"] > div:first-child {
    pointer-events: auto !important;
}

/* Đảm bảo form có thể tương tác */
form {
    pointer-events: auto !important;
    z-index: 1 !important;
}

/* Loại bỏ backdrop blur che mất */
.main .block-container::before,
.main .block-container::after {
    display: none !important;
}

/* Đảm bảo input fields có thể tương tác và chữ rõ ràng */
input[type="text"],
input[type="number"],
select {
    pointer-events: auto !important;
    z-index: 10 !important;
    position: relative !important;
    color: #ffffff !important;
    opacity: 1 !important;
    font-weight: 500 !important;
}

/* Loại bỏ mọi effect làm chữ mờ trong input */
input[type="text"]:not(:placeholder-shown),
input[type="number"]:not(:placeholder-shown) {
    color: #ffffff !important;
    opacity: 1 !important;
    font-weight: 500 !important;
    background: #1e293b !important;
}

/* Loại bỏ các overlay từ Streamlit */
div[data-testid="stDecoration"] {
    display: none !important;
}

/* Đảm bảo không có element nào che mất form */
[data-testid="stForm"] {
    position: relative !important;
    z-index: 100 !important;
    pointer-events: auto !important;
}

[data-testid="stForm"] * {
    pointer-events: auto !important;
}

/* Loại bỏ spinner overlay che mất */
.stSpinner > div {
    pointer-events: none !important;
    z-index: 1 !important;
}

/* Đảm bảo các element trong form luôn có thể click */
[data-testid="stForm"] input,
[data-testid="stForm"] button,
[data-testid="stForm"] select {
    pointer-events: auto !important;
    z-index: 1000 !important;
    position: relative !important;
}
</style>
""", unsafe_allow_html=True)
