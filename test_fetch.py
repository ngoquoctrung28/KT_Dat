import sys
import os
import json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
import streamlit as st
from ai_utils import fetch_dat_for_student_bg

# Mock credentials
st.session_state = type('SessionState', (object,), {
    'dat_logged_in': False,
    'openai_api_key': ''
})()

res, err = fetch_dat_for_student_bg(cccd="", name="Nguyễn Hoàng An", khoa_short="C1k15", birth_date="08/07/2000")
print(f"Error: {err}")
if res:
    print(f"Result MaHocVien: {res.get('Mã học viên')}")
    print(f"Result Khóa: {res.get('Khóa')}")
