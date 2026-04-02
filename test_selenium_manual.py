import sys
sys.stdout.reconfigure(encoding='utf-8')
import time
import json
import os
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

def run_interceptor():
    print("Đang mở trình duyệt Chrome cho bạn đăng nhập. Bạn hãy đăng nhập bình thường nhé...")
    options = Options()
    # options.add_argument('--headless') # BỎ HEADLESS ĐỂ BẠN THẤY
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1200,800')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    # Bật Performance Logging để bắt network
    options.set_capability("goog:loggingPrefs", {"performance": "ALL"})
    
    try:
        driver = webdriver.Chrome(options=options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    except Exception as e:
        print(f"Lỗi khởi động Chrome: {e}")
        return

    driver.get("https://shlxcgdbcantho.huelms.com/user/login")
    
    # Wait for the user to login manually
    print(">>> HÃY ĐĂNG NHẬP VÀO TRANG WEB <<<")
    print("Script sẽ đợi 90 giây để bạn thao tác...")
    
    requests_data = []
    
    # Capture logs in a loop
    for i in range(90):
        time.sleep(1)
        try:
            logs = driver.get_log("performance")
            for entry in logs:
                msg = json.loads(entry["message"])["message"]
                method = msg["method"]
                if method == "Network.requestWillBeSent" or method == "Network.requestWillBeSentExtraInfo":
                    requests_data.append(msg)
        except Exception:
            pass

    print("\nĐã hết thời gian chụp Network, đang ghi vào file JSON...")
    
    driver.quit()
    
    # Save the data
    with open("lms_network.json", "w", encoding="utf-8") as f:
        json.dump(requests_data, f, indent=2, ensure_ascii=False)
        
    print("=> Hoàn tất. Đã lưu vào lms_network.json")

if __name__ == "__main__":
    run_interceptor()
