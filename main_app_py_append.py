
# ============================================
# COPY TOÀN BỘ TỪ app.py - KHÔNG THAY ĐỔI
# ============================================
# Phần này chứa toàn bộ code từ app.py
# Chỉ đổi tên function khi trùng với main.py
# Giữ nguyên 100% logic và UI

# Import additional modules needed by app.py
import concurrent.futures
from functools import lru_cache

# Renamed functions to avoid conflicts with main.py
def app_display_detailed_sessions_ui(df_session):
    """Copy from app.py - display_detailed_sessions_ui"""
    if df_session.empty:
        st.info("Không có dữ liệu phiên học nào.")
        return
        
    st.markdown(f"**Tổng số phiên học:** {len(df_session)}")
    
    st.markdown("""
    <style>
    .session-card {
        background-color: var(--secondary-background-color);
        color: var(--text-color);
        border-top: 4px solid var(--primary-color);
        border-radius: 10px;
        padding: 16px;
        margin-bottom: 16px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .session-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
    }
    .session-card.invalid {
        border-top-color: #ef4444;
    }
    .session-card.warning {
        border-top-color: #f59e0b;
    }
    .session-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
        padding-bottom: 8px;
        border-bottom: 1px solid rgba(128, 128, 128, 0.2);
        font-size: 1.1em;
        font-weight: 700;
    }
    .session-body {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
        margin-bottom: 8px;
        font-size: 0.95em;
    }
    .badge-valid {
        background-color: rgba(16, 185, 129, 0.15);
        color: #10b981;
        border: 1px solid rgba(16, 185, 129, 0.3);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85em;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .badge-invalid {
        background-color: rgba(239, 68, 68, 0.15);
        color: #ef4444;
        border: 1px solid rgba(239, 68, 68, 0.3);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85em;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .badge-warning {
        background-color: rgba(245, 158, 11, 0.15);
        color: #f59e0b;
        border: 1px solid rgba(245, 158, 11, 0.3);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85em;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .note-box {
        margin-top: 12px;
        padding: 10px 14px;
        border-radius: 6px;
        background-color: rgba(128, 128, 128, 0.05);
        border-left: 4px solid #6b7280;
        font-size: 0.9em;
    }
    .note-error {
        background-color: rgba(239, 68, 68, 0.05);
        border-left-color: #ef4444;
        color: #ef4444;
    }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="sessions-container" style="max-height: 550px; overflow-y: auto; padding-right: 12px; padding-top: 5px;">', unsafe_allow_html=True)
    
    for idx, row in df_session.iterrows():
        tt = str(row.get('TT', '')).strip()
        if tt == '1':
            status_text = 'Hợp lệ'
            card_class = "session-card"
            badge_class = "badge-valid"
        elif tt == '0':
            status_text = 'Không hợp lệ'
            card_class = "session-card invalid"
            badge_class = "badge-invalid"
        else:
            status_text = f"Lỗi ({tt})"
            card_class = "session-card invalid"
            badge_class = "badge-invalid"
            
        nd = str(row.get('N/D', '')).strip()
        nd_html = ""
        if nd and nd != 'None' and nd != 'nan':
            nd_html = f"<div class='note-box'>📸 <b>Tỷ lệ nhận diện:</b> {nd}</div>"
            
        dn_full = str(row.get('Thời Gian ĐN', '')).strip()
        dn_time = dn_full[:19] if len(dn_full) >= 19 else dn_full
        note_text = dn_full[19:].strip() if len(dn_full) > 19 else ""
        if note_text.startswith("-"):
            note_text = note_text[1:].strip()
            
        note_html = ""
        if note_text:
            note_html = f"<div class='note-box note-error'>⚠️ <b>Vi phạm:</b> {note_text}</div>"
            
        card_html = f'''<div class="{card_class}">
<div class="session-header"><span>🚘 Phiên {idx + 1}</span><span class="{badge_class}">{status_text}</span></div>
<div class="session-body"><span title="Thời gian đăng nhập">🕒 ĐN: <b>{dn_time}</b></span><span title="Thời gian đăng xuất">🚪 ĐX: <b>{row.get('Thời Gian ĐX', '')}</b></span></div>
<div class="session-body"><span title="Tổng thời gian">⏱️ TTG: <b>{row.get('Tổng TG', '')}</b></span><span title="Tổng quãng đường">📏 TQĐ: <b>{row.get('Tổng QĐ', '')}</b></span></div>{nd_html}{note_html}</div>'''
        
        st.markdown(card_html, unsafe_allow_html=True)
        
    st.markdown('</div>', unsafe_allow_html=True)


def app_run_full_dat_lookup(only_missing=False):
    """Copy from app.py - run_full_dat_lookup (multi-threaded version)"""
    if not st.session_state.dat_table:
        return 0
        
    total_students = len(st.session_state.dat_table)
    progress_bar = st.progress(0)
    status_text = st.empty()
    log_container = st.expander("🕒 Nhật ký tra cứu thời gian thực", expanded=True)
    
    updated_count = 0
    skipped_count = 0
    failed_details = []
    log_messages = []
    
    if 'dat_scraper' not in st.session_state:
        st.session_state.dat_scraper = DatScraper()
    scraper = st.session_state.dat_scraper
    
    if not getattr(scraper, 'is_logged_in', False) and not st.session_state.get('dat_logged_in', False):
        success, msg = scraper.login()
        if success:
            st.session_state.dat_logged_in = True
        else:
            st.warning(f"Lỗi đăng nhập DAT trước khi tra cứu: {msg}")
            return 0
            
    if not scraper.courses:
         scraper.get_courses()
    
    tasks = []
    for i, row in enumerate(st.session_state.dat_table):
        if not isinstance(row, dict): continue
        
        cccd = str(row.get('CCCD', '')).strip()
        name = str(row.get('Họ và tên', '')).strip()
        
        if only_missing:
            km = str(row.get('Tổng km', '')).strip()
            gio = str(row.get('Tổng giờ', '')).strip()
            if (km and km != '0' and km != '0.0') or (gio and gio != '0' and gio != '0.0'):
                skipped_count += 1
                continue
                
        if cccd or name:
            tasks.append({
                'index': i,
                'row': row,
                'cccd': cccd,
                'name': name,
                'birth_date': str(row.get('Ngày sinh', '')).strip(),
                'khoa_short': str(row.get('Khóa', '')).strip()
            })
            
    processed_count = skipped_count
    
    def fetch_task(task_data):
        display_name = task_data['name'] if task_data['name'] else task_data['cccd']
        fetched_data, err = fetch_dat_for_student_bg(
            task_data['cccd'], 
            task_data['name'], 
            task_data['khoa_short'], 
            task_data['birth_date'],
            scraper=scraper
        )
        return task_data, display_name, fetched_data, err

    progress_bar.progress(processed_count / total_students if total_students > 0 else 0)
    
    if tasks:
        MAX_WORKERS = 5
        with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            future_to_task = {executor.submit(fetch_task, t): t for t in tasks}
            
            for future in concurrent.futures.as_completed(future_to_task):
                task_data, display_name, fetched_data, err = future.result()
                processed_count += 1
                row = task_data['row']
                
                status_text.text(f"Đang kiểm DAT: {display_name} ({processed_count}/{total_students})")
                
                if fetched_data:
                    row['Họ và tên'] = fetched_data.get('Họ và tên', task_data['name'])
                    row['CCCD'] = fetched_data.get('CCCD', task_data['cccd'])
                    row['Ngày sinh'] = fetched_data.get('Ngày sinh', task_data['birth_date'])
                    row['Mã học viên'] = fetched_data.get('Mã học viên', '')
                    row['Tổng km'] = fetched_data.get('Tổng km', '0')
                    row['Tổng giờ'] = fetched_data.get('Tổng giờ', '0')
                    row['Đêm'] = fetched_data.get('Đêm', '0')
                    if fetched_data.get('Mã khoá'):
                        row['Mã khoá'] = fetched_data['Mã khoá']
                        
                    if fetched_data.get('Khóa') and fetched_data.get('Khóa') != '.':
                        row['Khóa'] = fetched_data['Khóa']
                    
                    khoa = str(row.get('Khóa', '')).strip()
                    row['Trạng thái'] = check_trang_thai_dat(
                        khoa, row['Tổng km'], row['Tổng giờ'], row['Đêm']
                    )
                    updated_count += 1
                    log_messages.append(f"✅ {display_name}: Thành công")
                else:
                    failed_details.append({'name': display_name, 'cccd': task_data['cccd'], 'error': err})
                    log_messages.append(f"❌ {display_name}: {err}")
                    
                log_container.text("\n".join(log_messages[-10:]))
                progress_bar.progress(processed_count / total_students)
                
    status_text.empty()
    progress_bar.empty()
    
    if updated_count > 0:
        save_dat_table()
        if 'dat_table_editor' in st.session_state:
            del st.session_state['dat_table_editor']
            
    if failed_details:
        with st.expander(f"⚠️ Chi tiết {len(failed_details)} học viên không cập nhật được", expanded=only_missing == False):
            st.write("Nguyên nhân thất bại:")
            for item in failed_details[:50]:
                st.write(f"- **{item['name']}** ({item['cccd']}): {item['error']}")
            if len(failed_details) > 50:
                st.write(f"... và {len(failed_details) - 50} học viên khác.")
            st.info("💡 Mẹo: Nếu báo 'Không tìm thấy', hãy kiểm tra CCCD hoặc Tên có đúng với trên website không.")
            
    return updated_count, skipped_count


def app_sync_sheet1_to_sheet2():
    """Copy from app.py - sync_sheet1_to_sheet2"""
    if not st.session_state.student_table:
        if st.session_state.dat_table:
            st.session_state.dat_table = []
            save_dat_table()
            st.rerun()
        return

    if 'dat_deleted_keys' not in st.session_state:
        st.session_state.dat_deleted_keys = set()

    s1_cccd_map = {}
    s1_name_khoa_map = {}
    
    for s in st.session_state.student_table:
        cccd = normalize_cccd(s.get('CCCD', ''))
        name = normalize_name(s.get('Họ và tên', ''))
        khoa = str(s.get('Khoá', '')).strip()
        
        if cccd:
            s1_cccd_map[cccd] = s
        if name and khoa:
            s1_name_khoa_map[f"{name}_{khoa}"] = s

    final_dat_table = []
    changed = False
    
    for row in st.session_state.dat_table:
        cccd = normalize_cccd(row.get('CCCD', ''))
        name = normalize_name(row.get('Họ và tên', ''))
        khoa = str(row.get('Khóa', '')).strip()
        
        exists_in_s1 = False
        if cccd and cccd in s1_cccd_map:
            exists_in_s1 = True
        elif name and khoa and f"{name}_{khoa}" in s1_name_khoa_map:
            exists_in_s1 = True
            
        if exists_in_s1:
            final_dat_table.append(row)
        else:
            changed = True

    dat_cccd_set = {normalize_cccd(r.get('CCCD', '')) for r in final_dat_table if normalize_cccd(r.get('CCCD', ''))}
    dat_name_khoa_set = {f"{normalize_name(r.get('Họ và tên', ''))}_{str(r.get('Khóa', '')).strip()}" for r in final_dat_table}

    for s in st.session_state.student_table:
        cccd = normalize_cccd(s.get('CCCD', ''))
        name = normalize_name(s.get('Họ và tên', ''))
        khoa = str(s.get('Khoá', '')).strip()
        
        if not name and not cccd: continue
        
        key = f"{name}_{khoa}"
        if key in st.session_state.dat_deleted_keys: continue

        is_in_dat = False
        if cccd and cccd in dat_cccd_set:
            is_in_dat = True
        elif name and khoa and f"{name}_{khoa}" in dat_name_khoa_set:
            is_in_dat = True
            
        if not is_in_dat:
            new_row = {
                'STT': len(final_dat_table) + 1,
                'Họ và tên': s.get('Họ và tên', ''),
                'Mã học viên': '',
                'CCCD': s.get('CCCD', ''),
                'Ngày sinh': s.get('Ngày sinh', ''),
                'Mã khoá': '',
                'Khóa': khoa,
                'Tổng km': '',
                'Tổng giờ': '',
                'Đêm': '',
                'Trạng thái': 'Không đạt'
            }
            final_dat_table.append(new_row)
            if cccd: dat_cccd_set.add(cccd)
            if name and khoa: dat_name_khoa_set.add(f"{name}_{khoa}")
            changed = True

    for i, row in enumerate(final_dat_table):
        row['STT'] = i + 1
        
    if changed:
        st.session_state.dat_table = final_dat_table
        save_dat_table()
        st.info("🔄 Phát hiện thay đổi học viên, đang tự động kiểm DAT lại tất cả...")
        updated, skipped = app_run_full_dat_lookup()
        if updated > 0:
            st.success(f"✅ Đã tự động cập nhật DAT cho {updated} học viên.")
        st.rerun()

