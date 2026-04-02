import requests
from bs4 import BeautifulSoup

def research_details():
    url = "http://dat.taydo.store:55/index.php"
    search_url = "http://dat.taydo.store:55/getHvSoNhieu.php"
    session = requests.Session()
    
    # Login
    login_data = {
        'txtTaiKhoan': '92005',
        'txtMatKhau': '@92005@',
        'txtSubmit': 'Đăng Nhập'
    }
    session.post(url, data=login_data)
    
    # Search for the same student used in tests
    search_data = {
        'submitGetHV': 'ALL',
        'DsKhoaHoc': 'ALL',
        'MaDK': '92206004072'
    }
    
    print("Searching for student...")
    response = session.post(search_url, data=search_data)
    
    with open("search_results_raw.html", "w", encoding="utf-8") as f:
        f.write(response.text)
    print("Saved search_results_raw.html")

    # Now look for the button in the first row
    soup = BeautifulSoup(response.text, 'html.parser')
    btn = soup.find('button', {'class': 'LoadPhienSQL'})
    if btn:
        print(f"Found button: {btn}")
        print(f"Value: {btn.get('value')}")
    else:
        # Maybe it's not a button or has different class
        btns = soup.find_all('button')
        print(f"Found {len(btns)} buttons in total")
        for b in btns[:5]:
            print(f"Button: {b}")

if __name__ == "__main__":
    research_details()
