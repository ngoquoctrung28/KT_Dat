import requests
import time
import re
import unicodedata

class Server2Scraper:
    """Scraper logic for Secondary Server (IP 116.102.98.199)"""
    BASE_URL = "http://116.102.98.199:8088/api"
    LOGIN_URL = f"{BASE_URL}/Login"
    SEARCH_URL = f"{BASE_URL}/Trainee/Search"

    def __init__(self, username="ttshcantho", password="@ttshcantho"):
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.token = None
        self.is_logged_in = False

    def login(self):
        """Authenticates and retrieves dynamic token"""
        try:
            login_data = {
                "Username": self.username,
                "Password": self.password
            }
            # Add common headers for .NET Core APIs
            self.session.headers.update({
                "Content-Type": "application/json",
                "Accept": "application/json, text/plain, */*"
            })
            response = self.session.post(self.LOGIN_URL, json=login_data, timeout=10)
            if response.status_code == 200:
                resp_json = response.json()
                self.token = resp_json.get('Token') or resp_json.get('token')
                if self.token:
                    self.session.headers.update({"Authorization": f"Bearer {self.token}"})
                    self.is_logged_in = True
                    return True, "Success"
            return False, f"Login failed: {response.text}"
        except Exception as e:
            return False, str(e)

    def search_student(self, query):
        """Search student on Server 2 using CCCD or Name"""
        if not self.is_logged_in:
            ok, msg = self.login()
            if not ok: return [{"_error": f"Login failed: {msg}"}]

        try:
            # Based on Port 8088 discovery
            search_payload = {
                "searchTerm": query,
                "page": 1,
                "pageSize": 20
            }
            response = self.session.post(self.SEARCH_URL, json=search_payload, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                items = data.get('items') or data.get('Items') or data.get('data') or []
                if isinstance(data, list):
                    items = data
                return self.normalize_results(items)
            
            return [{"_error": f"Status {response.status_code}: {response.text[:200]}"}]
        except Exception as e:
            return [{"_error": str(e)}]

    def normalize_results(self, items):
        """Normalize Server 2 JSON response to Unified Schema"""
        normalized = []
        for item in items:
            # Handle varied key names (traineeName vs studentName)
            full_name = (item.get('traineeName') or item.get('studentName') or 'N/A').upper()
            cccd = item.get('idCard') or item.get('studentCccd') or 'N/A'
            student_code = item.get('traineeCode') or item.get('studentCode') or 'N/A'
            
            # Parse Duration (e.g., "23h55" -> float hours)
            duration_str = item.get('totalDuration', '0h0')
            hours = self.parse_duration(duration_str)
            
            # Distance
            km = float(item.get('totalDistance', 0))
            
            # Map Course string
            course_name = (item.get('courseName') or item.get('courseInfo') or '').upper()
            target_km, target_hours, target_night = 810.0, 24.0, 4.0 # Defaults
            
            short_course = "B2"
            if "B1" in course_name:
                target_km, target_hours, target_night = 710.0, 24.0, 4.0
                short_course = "B1"
            elif "C1" in course_name:
                target_km, target_hours, target_night = 825.0, 24.0, 1.5
                short_course = "C1"
            elif "C" in course_name:
                target_km, target_hours, target_night = 825.0, 24.0, 4.0
                short_course = "C"

            # Helper for percentage calculation
            def get_pct(val, target):
                if target <= 0: return 0
                return min(100, round((val / target) * 100, 1))

            night_val = float(item.get('totalNightDistance', 0))

            res = {
                "id": f"S2_{student_code or cccd}", # Essential for UI unique key
                "full_name": full_name,
                "cccd": cccd,
                "student_code": student_code,
                "course": course_name,
                "short_course": short_course,
                "avatar": None, # Skip images for performance
                "metrics": {
                    "km": {
                        "val": km,
                        "target": target_km,
                        "pct": get_pct(km, target_km),
                        "display_val": f"{km} km",
                        "display_target": f"{target_km} km"
                    },
                    "hours": {
                        "val": hours,
                        "target": target_hours,
                        "pct": get_pct(hours, target_hours),
                        "display_val": self.format_float_to_duration(hours),
                        "display_target": f"{int(target_hours)}h"
                    },
                    "night": {
                        "val": night_val,
                        "target": target_night,
                        "pct": get_pct(night_val, target_night),
                        "display_val": self.format_float_to_duration(night_val),
                        "display_target": f"{int(target_night)}h00p"
                    }
                },
                "_source": "Server Dự phòng (116.102.98.199)",
                "_is_failover": True
            }
            normalized.append(res)
        return normalized

    @staticmethod
    def parse_duration(s):
        """Converts '23h55' to 23.916 float"""
        try:
            match = re.search(r'(\d+)h(\d+)', s)
            if match:
                h, m = match.groups()
                return float(h) + float(m)/60.0
            return float(s)
        except: return 0.0

    @staticmethod
    def format_float_to_duration(hours_float):
        try:
            h = int(hours_float)
            m = int(round((hours_float - h) * 60))
            return f"{h}h{m:02d}p"
        except: return "0h00p"

class MasterFailoverController:
    """Orchestrates Primary and Secondary search flows"""
    
    @staticmethod
    def get_unified_data(course_id, query):
        """Dual-Server Searching with 5s Failover Policy"""
        from core.dat_lookup import DatScraper, fetch_dat_server_data
        
        all_matches = []
        
        # --- PHASE 1: PRIMARY SERVER (Taydo) ---
        try:
            # We use a wrapper with a shorter inner timeout if possible, 
            # but for simplicity we rely on the requests timeout in DatScraper.
            # print(f"DEBUG: Attempting Primary Server for {query}...")
            primary_results = fetch_dat_server_data("92005", "@92005@", course_id, query)
            if primary_results:
                for r in primary_results:
                    r['_source'] = "Server Chính (Taydo)"
                    r['_is_failover'] = False
                all_matches.extend(primary_results)
        except Exception as e:
            print(f"DEBUG: Primary Server Error: {e}")

        # --- PHASE 2 & 3: FAILOVER DETECT & ACTIVATE ---
        # Trigger if Primary failed OR returned no matches
        if not all_matches:
            # print(f"DEBUG: Activating Failover Engine for {query}...")
            s2 = Server2Scraper()
            s2_results = s2.search_student(query)
            if s2_results:
                all_matches.extend(s2_results)
        
        return all_matches
