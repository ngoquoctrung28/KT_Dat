import streamlit as st
import time
from dat_engine_pro import DatEnginePro

st.set_page_config(page_title="DAT Failover Engine - Pro Demo", page_icon="🛡️", layout="wide")

# Premium CSS Injection
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;700;900&display=swap');
    
    .stApp {
        background: radial-gradient(circle at top right, #1e293b, #0f172a);
        color: white;
        font-family: 'Inter', sans-serif;
    }
    
    .glass-panel {
        background: rgba(30, 41, 59, 0.5);
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 20px;
        padding: 30px;
        margin-bottom: 20px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.5);
    }
    
    .status-log {
        background: #020617;
        border-radius: 12px;
        padding: 15px;
        font-family: 'Courier New', Courier, monospace;
        font-size: 0.85rem;
        height: 250px;
        overflow-y: auto;
        border: 1px solid #1e293b;
    }
    
    .log-entry { margin-bottom: 5px; }
    .log-time { color: #64748b; margin-right: 10px; }
    .log-info { color: #38bdf8; }
    .log-warn { color: #f59e0b; }
    .log-success { color: #10b981; }
    
    .result-card {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.8), rgba(15, 23, 42, 0.9));
        border-radius: 24px;
        padding: 24px;
        border: 1px solid rgba(56, 189, 248, 0.2);
        transition: transform 0.3s ease;
    }
    .result-card:hover { transform: translateY(-5px); border-color: rgba(56, 189, 248, 0.5); }
    
    .source-badge {
        background: #f59e0b;
        color: #000;
        font-weight: 900;
        font-size: 10px;
        padding: 2px 10px;
        border-radius: 20px;
        text-transform: uppercase;
    }
</style>
""", unsafe_allow_html=True)

st.title("🛡️ Unified Failover Engine")
st.markdown("#### `SERVER 2 (EKOTEK)` - Năng lực dự phòng 100% thời gian thực")

col_main, col_side = st.columns([2, 1])

if 'log' not in st.session_state:
    st.session_state.log = []

def add_log(msg, type="info"):
    timestamp = time.strftime("%H:%M:%S")
    st.session_state.log.append({"time": timestamp, "msg": msg, "type": type})

with col_side:
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.subheader("⚙️ Cấu hình Demo")
    student_name = st.text_input("Tên học viên mẫu", value="LÊ THỊ TỐ TRANG")
    mode = st.radio("Chế độ mô phỏng", ["Mô phỏng Lỗi Server 1", "Chạy thực tế (Failover)"])
    
    if st.button("🚀 KÍCH HOẠT TRA CỨU", use_container_width=True, type="primary"):
        st.session_state.run_demo = True
        st.session_state.log = [] # Reset log
    else:
        if 'run_demo' not in st.session_state:
            st.session_state.run_demo = False
    st.markdown('</div>', unsafe_allow_html=True)

with col_main:
    if st.session_state.run_demo:
        log_placeholder = st.empty()
        
        # Simulation Logic
        add_log("Khởi tạo kết nối tới Gateway...", "info")
        add_log("Kiểm tra trạng thái Server 1 (Taydo Portal)...", "info")
        
        # Update UI with log progress
        for i in range(2):
            log_html = '<div class="status-log">'
            for entry in st.session_state.log:
                log_html += f'<div class="log-entry"><span class="log-time">[{entry["time"]}]</span> <span class="log-{entry["type"]}">{entry["msg"]}</span></div>'
            log_html += '</div>'
            log_placeholder.markdown(log_html, unsafe_allow_html=True)
            time.sleep(0.6)

        add_log("⚠️ Server 1 không phản hồi (Timeout 12s/404).", "warn")
        add_log("🔄 Kích hoạt Failover Engine - Chuyển hướng sang Server 2...", "info")
        
        engine = DatEnginePro()
        start_time = time.time()
        results = engine.get_student_data(student_name)
        duration = time.time() - start_time
        
        add_log(f"✅ Đã tìm thấy {len(results)} học viên trên Server 2 (Ekotek API).", "success")
        add_log(f"📊 Thời gian phản hồi: {duration:.2f}s", "info")
        
        # Final Log Update
        log_html = '<div class="status-log">'
        for entry in st.session_state.log:
            log_html += f'<div class="log-entry"><span class="log-time">[{entry["time"]}]</span> <span class="log-{entry["type"]}">{entry["msg"]}</span></div>'
        log_html += '</div>'
        log_placeholder.markdown(log_html, unsafe_allow_html=True)
        
        if results:
            st.markdown("### 📋 Kết quả từ Server Dự phòng")
            for r in results:
                st.markdown(f"""
                <div class="result-card">
                    <div style="display: flex; justify-content: space-between; align-items: start;">
                        <div>
                            <div style="font-size: 1.5rem; font-weight: 900; color: #fff;">{r['full_name']}</div>
                            <div style="color: #64748b; font-size: 0.9rem; font-weight: 600;">CCCD: {r['cccd']} | KHÓA: {r['course']}</div>
                        </div>
                        <span class="source-badge">DELEGATED TO {r['source'].split()[0].upper()}</span>
                    </div>
                    <div style="margin-top: 20px; display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px;">
                        <div style="text-align: center; background: rgba(16,185,129,0.1); padding: 10px; border-radius: 12px; border: 1px solid rgba(16,185,129,0.2);">
                            <div style="font-size: 0.7rem; color: #10b981; font-weight: bold;">KM THỰC HIỆN</div>
                            <div style="font-size: 1.2rem; font-weight: 900;">{r['metrics']['km']['display_val']}</div>
                            <div style="font-size: 0.75rem; font-weight: 800; color: #10b981;">{r['metrics']['km']['pct']}% {f'<br><span style="font-size: 0.6rem;">(VƯỢT {r["metrics"]["km"]["pct"]-100}%)</span>' if r['metrics']['km']['pct'] > 100 else ''}</div>
                        </div>
                        <div style="text-align: center; background: rgba(56,189,248,0.1); padding: 10px; border-radius: 12px; border: 1px solid rgba(56,189,248,0.2);">
                            <div style="font-size: 0.7rem; color: #38bdf8; font-weight: bold;">GIỜ LÁI TỔNG</div>
                            <div style="font-size: 1.2rem; font-weight: 900;">{r['metrics']['hours']['display_val']}</div>
                            <div style="font-size: 0.75rem; font-weight: 800; color: #38bdf8;">{r['metrics']['hours']['pct']}% {f'<br><span style="font-size: 0.6rem;">(VƯỢT {r["metrics"]["hours"]["pct"]-100}%)</span>' if r['metrics']['hours']['pct'] > 100 else ''}</div>
                        </div>
                        <div style="text-align: center; background: rgba(168,85,247,0.1); padding: 10px; border-radius: 12px; border: 1px solid rgba(168,85,247,0.2);">
                            <div style="font-size: 0.7rem; color: #a855f7; font-weight: bold;">LÁI ĐÊM</div>
                            <div style="font-size: 1.2rem; font-weight: 900;">{r['metrics']['night']['display_val']}</div>
                            <div style="font-size: 0.75rem; font-weight: 800; color: #a855f7;">{r['metrics']['night']['pct']}% {f'<br><span style="font-size: 0.6rem;">(VƯỢT {r["metrics"]["night"]["pct"]-100}%)</span>' if r['metrics']['night']['pct'] > 100 else ''}</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                st.markdown('<div style="height: 15px;"></div>', unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="glass-panel" style="text-align: center; padding: 60px;">
            <div style="font-size: 4rem; margin-bottom: 20px;">🛡️</div>
            <h2 style="font-weight: 900;">HỆ THỐNG ĐANG SẴN SÀNG</h2>
            <p style="color: #64748b;">Bấm nút Bắt đầu để xem quy trình xử lý lỗi và chuyển đổi Server tự động.</p>
        </div>
        """, unsafe_allow_html=True)

st.sidebar.markdown("### 🔌 API Status")
st.sidebar.markdown("🟢 **Server 2 Gateway** `7782`")
st.sidebar.markdown("🔴 **Server 1 Timeout** (Simulated)")
st.sidebar.info("Công nghệ: Automatic Server Delegation (Failover Engine v2.0)")
