import sys
sys.stdout.reconfigure(encoding='utf-8')
import time
import json
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

def run_test():
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    options.set_capability("goog:loggingPrefs", {"performance": "ALL"})

    try:
        driver = webdriver.Chrome(options=options)
        driver.execute_cdp_cmd('Network.setUserAgentOverride', {"userAgent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'})
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    except Exception as e:
        print(f"Lỗi khởi tạo Chrome: {e}")
        return

    print("Khởi động browser thành công.")
    driver.get("https://shlxcgdbcantho.huelms.com/user/login")
    time.sleep(3)

    print("Đang tìm form đăng nhập...")
    try:
        # SPA usually has inputs with types or placeholder
        user_input = driver.find_element(By.CSS_SELECTOR, "input[type='text'], input[name='username'], input[placeholder*='Tài khoản'], input[placeholder*='username']")
        pass_input = driver.find_element(By.CSS_SELECTOR, "input[type='password'], input[name='password'], input[placeholder*='Mật khẩu']")
        
        user_input.send_keys("admin4")
        pass_input.send_keys("Trung@24")
        with open("lms_debug.txt", "w", encoding="utf-8") as f:
            f.write("--- BEFORE LOGIN ---\n")
            f.write(driver.find_element(By.TAG_NAME, "body").text[:2000])

        from selenium.webdriver.common.keys import Keys
        pass_input.send_keys(Keys.RETURN)
        print("Đã ấn Enter để submit form.")
        
        time.sleep(5)
        
        with open("lms_debug.txt", "a", encoding="utf-8") as f:
            f.write("\n\n--- AFTER LOGIN ---\n")
            f.write(driver.find_element(By.TAG_NAME, "body").text[:2000])
        
        print(f"URL hiện tại: {driver.current_url}")
        
        try:
            error_elems = driver.find_elements(By.CSS_SELECTOR, ".error, .alert, .text-danger, .invalid-feedback, div[role='alert']")
            if error_elems:
                with open("lms_debug.txt", "a", encoding="utf-8") as f:
                    f.write("\n\n--- ERRORS ---\n")
                    for el in error_elems:
                        if el.text.strip():
                            f.write(f"- {el.text.strip()}\n")
        except Exception as ex:
            pass
            
    except Exception as e:
        print(f"Không thể thao tác form đăng nhập: {e}")
        print("HTML hiện tại:")
        print(driver.page_source[:2000])
        driver.quit()
        return

    # In ra URL để xem đã vào trang admin chưa
    print(f"URL sau đăng nhập: {driver.current_url}")
    
    # Dump local storage
    local_storage = driver.execute_script("return window.localStorage;")
    print("\nLocal Storage keys sau đăng nhập:")
    for key in local_storage:
        val_str = str(local_storage[key])
        print(f"  {key}: {val_str[:100] if len(val_str) > 100 else val_str}")

    # Extract network logs to see API calls
    logs = driver.get_log("performance")
    print("\nCác request API được gọi:")
    found_api = False
    for entry in logs:
        try:
            log = json.loads(entry["message"])["message"]
            if log["method"] == "Network.requestWillBeSent":
                request_url = log["params"]["request"]["url"]
                if "api" in request_url.lower() or "shlxc" in request_url.lower():
                    print(f"  API Call: {log['params']['request']['method']} {request_url}")
                    found_api = True
        except Exception:
            pass
            
    if not found_api:
        print("Không bắt được Network log API. In ra các HTML body:")
        print(driver.page_source[:5000])

    driver.quit()

if __name__ == "__main__":
    run_test()
