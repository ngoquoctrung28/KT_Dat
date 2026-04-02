import requests
from bs4 import BeautifulSoup

def explore():
    index_url = "http://dat.taydo.store:55/index.php"
    target_url = "http://dat.taydo.store:55/tim-kiem-hv-ct.php"
    session = requests.Session()
    
    # Fetch index page first to get cookies
    print(f"Fetching {index_url}...")
    response = session.get(index_url)
    
    # Perform login
    login_data = {
        'txtTaiKhoan': '92005',
        'txtMatKhau': '@92005@',
        'txtSubmit': 'Đăng Nhập'
    }
    
    print(f"Logging in via {index_url}...")
    try:
        response = session.post(index_url, data=login_data)
        print(f"Login Response Headers: {response.headers}")
        # print snippet to file instead of console to avoid encoding issues
        with open("login_snippet.txt", "w", encoding="utf-8") as f:
            f.write(response.text[:1000])
        print("Written login_snippet.txt")
        
        # Try fetching the target page again
        print(f"Fetching target page: {target_url}")
        response = session.get(target_url)
        print(f"Target Page Status: {response.status_code}")
        print(f"Target Page URL: {response.url}")
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        with open("target_page.html", "w", encoding="utf-8") as f:
            f.write(response.text)
        print("Saved target_page.html for inspection.")
        
        # Extract ListKhoaHoc from target_page.html
        import json
        import re
        
        script_match = re.search(r'const ListKhoaHoc = (\{.*?\});', response.text)
        if script_match:
            list_khoa_hoc_json = script_match.group(1)
            # The JSON in the JS might not be perfectly valid JSON (e.g. unquoted keys or trailing commas)
            # but in this case it looks like a simple object. 
            # Let's try to parse it or just use it as a string if needed.
            # For the POST request, it seems it expects the whole object? 
            # No, looking at loadPhienSQL.js: ListKhoaHoc : ListKhoaHoc
            # It sends the whole object.
            
            # Since we can't easily execute JS, let's try to mock it.
            # Wait, the data : { ... ListKhoaHoc : ListKhoaHoc } in jQuery 
            # usually serializes the object.
            
            # Let's try to just send a simple search first.
            search_url = "http://dat.taydo.store:55/getHvSoNhieu.php"
            search_data = {
                'submitGetHV': 'ALL',
                'DsKhoaHoc': 'ALL',
                'MaDK': '92206004072' # Test CCCD
                # ListKhoaHoc is also sent but maybe it's optional or for something else
            }
            
            print(f"Searching for CCCD 92206004072 via {search_url}...")
            response = session.post(search_url, data=search_data)
            print(f"Search Status: {response.status_code}")
            
            with open("search_result.html", "w", encoding="utf-8") as f:
                f.write(response.text)
            print("Saved search_result.html for inspection.")
        else:
            print("Could not find ListKhoaHoc in target page.")

    except Exception as e:
        print(f"Error during login or search: {e}")

if __name__ == "__main__":
    explore()
