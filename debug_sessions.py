import sys
import os
import re
from bs4 import BeautifulSoup

# Add current dir to path
sys.path.append(os.getcwd())

import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def mock_parse_test():

    print("--- TESTING SESSION PARSER ---")
    
    mock_html = """
    <table><tr><td>STT</td><td>Bắt đầu</td><td>Kết thúc</td><td>KM</td><td>Giờ</td><td>Trạng thái</td></tr></table>
    <table>
        <tr>
            <td>1</td>
            <td>23/10/2023 07:34:21</td>
            <td>23/10/2023 09:45:10</td>
            <td>45,5</td>
            <td>2h10</td>
            <td>Hợp lệ</td>
        </tr>
        <tr>
            <td>2</td>
            <td>24/10/2023 13:00:00</td>
            <td>24/10/2023 15:30:00</td>
            <td>60.2</td>
            <td>2.5</td>
            <td>Hợp lệ</td>
        </tr>
    </table>
    """
    
    # Logic extracted from Server1Scraper._parse_sessions_html
    def parse(html):
        soup = BeautifulSoup(html, 'html.parser')
        tables = soup.find_all('table')
        if len(tables) < 2: return []
        
        session_table = tables[-1]
        rows = session_table.find_all('tr')
        sessions = []
        for row in rows[1:]:
            cols = row.find_all('td')
            if len(cols) < 6: continue
            
            start_raw = cols[1].get_text(strip=True)
            end_raw = cols[2].get_text(strip=True)
            km_raw = cols[3].get_text(strip=True).replace(',', '.')
            hrs_raw = cols[4].get_text(strip=True).replace(',', '.')
            
            try: km = float(re.search(r"[-+]?\d*\.\d+|\d+", km_raw).group(0))
            except: km = 0.0
            
            try:
                m = re.search(r'(\d+)h(\d+)', hrs_raw)
                if m: hrs = float(m.group(1)) + float(m.group(2))/60.0
                else: hrs = float(re.search(r"[-+]?\d*\.\d+|\d+", hrs_raw).group(0))
            except: hrs = 0.0

            sessions.append({
                "start": start_raw,
                "end": end_raw,
                "km": km,
                "hrs": hrs,
                "display_hrs": hrs_raw,
                "status": cols[5].get_text(strip=True)
            })
        return sessions

    results = parse(mock_html)
    for s in results:
        print(f"Session: {s['start']} -> {s['end']} | KM: {s['km']} | Hrs: {s['hrs']} ({s['display_hrs']}) | Status: {s['status']}")
    
    if len(results) == 2 and results[0]['km'] == 45.5 and results[0]['hrs'] > 2.1:
        print("\n✅ PARSER TEST PASSED!")
    else:
        print("\n❌ PARSER TEST FAILED!")

if __name__ == "__main__":
    mock_parse_test()
