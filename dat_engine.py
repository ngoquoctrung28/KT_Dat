import requests
import re
import unicodedata
import time
from bs4 import BeautifulSoup

def normalize_text(s, accent_insensitive=False):
    """Normalizes string for robust matching: NFC, lowercase, single-spaced"""
    if not s: return ""
    s = unicodedata.normalize('NFC', str(s))
    s = " ".join(s.lower().split())
    if accent_insensitive:
        s = unicodedata.normalize('NFD', s)
        s = "".join([c for c in s if unicodedata.category(c) != 'Mn'])
        s = s.replace('đ', 'd')
        return unicodedata.normalize('NFC', s)
    return s

def format_duration(hours_float):
    try:
        h = int(hours_float)
        m = int(round((hours_float - h) * 60))
        if m == 60: h += 1; m = 0
        return f"{h}h{m:02d}p"
    except: return "0h00p"

class DatEngine:
    """MASTER DAT ENGINE (V.FINAL) - Failover Students Lookup System"""
    
    # Server 1 (Primary: Taydo)
    S1_BASE = "http://dat.taydo.store:55"
    S1_API = f"{S1_BASE}/getHvSoNhieu.php"
    
    # Server 2 (Secondary: Failover)
    S2_BASE = "http://116.102.98.199:7782/api"
    S2_LOGIN = f"{S2_BASE}/Login"
    S2_SEARCH = f"{S2_BASE}/HocVienTH"

    def __init__(self):
        self.session_s1 = requests.Session()
        self.session_s2 = requests.Session()
        self.s2_token = None

    def login_s1(self, user="92005", pwd="@92005@"):
        """Login to Server 1 (Taydo)"""
        try:
            url = f"{self.S1_BASE}/index.php"
            data = {'txtTaiKhoan': user, 'txtMatKhau': pwd, 'txtSubmit': 'Đăng Nhập'}
            resp = self.session_s1.post(url, data=data, timeout=5)
            return resp.status_code == 200
        except: return False

    def login_s2(self, user="ttshcantho", pwd="@ttshcantho"):
        """Login to Server 2 (Failover)"""
        try:
            payload = {"Username": user, "Password": pwd}
            resp = self.session_s2.post(self.S2_LOGIN, json=payload, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                self.s2_token = data.get('Token') or data.get('token')
                if self.s2_token:
                    self.session_s2.headers.update({"Authorization": f"Bearer {self.s2_token}"})
                    return True
            return False
        except: return False

    def get_student_data(self, query_cccd=None, query_name=None):
        """Main Failover Logic: Server 1 (CCCD/Name) -> Server 2 (Name Only)"""
        results = []
        
        # --- PHASE 1: SERVER 1 (Priority) ---
        query = query_cccd or query_name
        if query:
            try:
                # Login if needed
                self.login_s1()
                search_data = {'submitGetHV': 'ALL', 'DsKhoaHoc': 'ALL', 'MaDK': query}
                resp = self.session_s1.post(self.S1_API, data=search_data, timeout=8)
                if resp.status_code == 200:
                    results = self.parse_s1_results(resp.text)
            except Exception as e:
                print(f"Server 1 Error: {e}")

        # --- PHASE 2: FAILOVER TO SERVER 2 ---
        if not results and query_name:
            try:
                if not self.s2_token: self.login_s2()
                if self.s2_token:
                    # search_name for Server 2
                    params = {"soCmt": query_name, "page": 1, "limit": 20}
                    resp = self.session_s2.get(self.S2_SEARCH, params=params, timeout=8)
                    if resp.status_code == 200:
                        data = resp.json().get('Data') or []
                        results = self.normalize_s2_data(data)
            except Exception as e:
                print(f"Server 2 Failover Error: {e}")

        return results

    def parse_s1_results(self, html):
        """Parse Taydo HTML Table and normalize"""
        if not html: return []
        tr_parts = re.split(r'(?i)<tr', html)
        results = []
        for part in tr_parts[1:]:
            row_html = "<table><tr" + part + "</tr></table>"
            soup = BeautifulSoup(row_html, 'html.parser')
            cols = soup.find_all('td')
            if len(cols) < 10: continue
            
            course = cols[4].get_text(strip=True)
            cn = course.upper()
            
            # Standard Targets
            t_km, t_h, t_n = 810.0, 24.0, 4.0
            if "B1" in cn: t_km, t_h, t_n = 710.0, 12.0, 2.0
            elif "C1" in cn: t_km, t_h, t_n = 825.0, 24.0, 1.5
            elif "C" in cn: t_km, t_h, t_n = 825.0, 24.0, 4.0
            elif "B2" in cn: t_km, t_h, t_n = 810.0, 20.0, 2.0

            def parse_val(v_idx):
                try:
                    txt = cols[v_idx].get_text(strip=True).replace(',', '.')
                    m = re.search(r'(\d+)[h:p](\d+)', txt)
                    if m: return float(m.group(1)) + float(m.group(2))/60.0
                    nums = re.findall(r"[-+]?\d*\.\d+|\d+", txt)
                    return float(nums[0]) if nums else 0.0
                except: return 0.0

            km = parse_val(7)
            hours = parse_val(8)
            night = parse_val(9)

            results.append(self.create_unified_record(
                id=cols[2].get_text(strip=True),
                name=cols[5].get_text(strip=True).upper(),
                cccd=cols[3].get_text(strip=True),
                course=course,
                km=km, t_km=t_km,
                hrs=hours, t_hrs=t_h,
                night=night, t_night=t_n,
                source="Server Chính (Taydo)"
            ))
        return results

    def normalize_s2_data(self, raw_items):
        """Normalize Server 2 JSON to Unified Schema"""
        normalized = []
        for item in raw_items:
            course = item.get('TenKhoaHoc') or item.get('HangGPLX') or "N/A"
            cn = course.upper()
            
            # Standard Targets
            t_km, t_h, t_n = 810.0, 24.0, 4.0
            if "B1" in cn: t_km, t_h, t_n = 710.0, 12.0, 2.0
            elif "C1" in cn: t_km, t_h, t_n = 825.0, 24.0, 1.5
            elif "C" in cn: t_km, t_h, t_n = 825.0, 24.0, 4.0
            elif "B2" in cn: t_km, t_h, t_n = 810.0, 20.0, 2.0

            # Server 2 usually provides KM and Hours directly or as formatted strings
            def parse_s2_time(val):
                if isinstance(val, (int, float)): return float(val) / 3600.0 if val > 200 else float(val)
                if isinstance(val, str) and ':' in val:
                    parts = val.split(':')
                    return float(parts[0]) + float(parts[1])/60.0
                return 0.0

            km = float(item.get('TongQuangDuong') or 0)
            hrs = parse_s2_time(item.get('TongThoiGian') or 0)
            night = float(item.get('QuangDuongBanDem') or 0)

            normalized.append(self.create_unified_record(
                id=item.get('MaDK') or "N/A",
                name=(item.get('HoTen') or "N/A").upper(),
                cccd=item.get('SoCMT') or "N/A",
                course=course,
                km=km, t_km=t_km,
                hrs=hrs, t_hrs=t_h,
                night=night, t_night=t_n,
                source="Server Dự phòng (116.102.98.199)"
            ))
        return normalized

    def create_unified_record(self, id, name, cccd, course, km, t_km, hrs, t_hrs, night, t_night, source):
        def get_pct(v, t): return int(min(100, (v/t)*100)) if t > 0 else 0
        return {
            "id": id,
            "full_name": name,
            "cccd": cccd,
            "course": course,
            "short_course": course.split()[-1] if ' ' in course else course,
            "metrics": {
                "km": {"val": km, "target": t_km, "pct": get_pct(km, t_km), "display_val": f"{km:.2f} km", "display_target": f"{int(t_km)} km"},
                "hours": {"val": hrs, "target": t_hrs, "pct": get_pct(hrs, t_hrs), "display_val": format_duration(hrs), "display_target": f"{int(t_hrs)}h00p"},
                "night": {"val": night, "target": t_night, "pct": get_pct(night, t_night), "display_val": format_duration(night), "display_target": f"{int(t_night)}h00p"}
            },
            "_source": source,
            "_timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }

if __name__ == "__main__":
    import sys
    try:
        if sys.platform == "win32":
            import os
            os.system('chcp 65001')
    except: pass
    
    engine = DatEngine()
    print("--- [TEST] DAT Student Lookup Engine (V.FINAL) ---")
    test_name = "AN"
    print(f"Searching for: {test_name}...")
    results = engine.get_student_data(query_name=test_name)
    if results:
        print(f"Found {len(results)} results.")
        for r in results[:5]:
            # Use safe encoding for console print
            src = r.get('_source', 'Unknown')
            name = r.get('full_name', 'N/A')
            print(f"Source: {src}")
            print(f"  Name: {name.encode('ascii', 'ignore').decode()} (Original length: {len(name)})")
            print(f"  KM: {r['metrics']['km']['display_val']} ({r['metrics']['km']['pct']}%)")
            print(f"  Hrs: {r['metrics']['hours']['display_val']} ({r['metrics']['hours']['pct']}%)")
    else:
        print("No results found.")
