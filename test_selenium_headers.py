import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options

def run():
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    # Enable performance logging to capture network requests
    options.set_capability("goog:loggingPrefs", {"performance": "ALL"})
    
    driver = webdriver.Chrome(options=options)
    driver.execute_cdp_cmd('Network.setUserAgentOverride', {"userAgent": 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'})
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    # Try logging in
    driver.get("https://shlxcgdbcantho.huelms.com/user/login")
    time.sleep(3)
    try:
        user_input = driver.find_element(By.CSS_SELECTOR, "input[type='text'], input[placeholder*='Tài khoản']")
        pass_input = driver.find_element(By.CSS_SELECTOR, "input[type='password'], input[placeholder*='Mật khẩu']")
        user_input.send_keys("admin04")
        pass_input.send_keys("Trung@24")
        pass_input.send_keys(Keys.RETURN)
        time.sleep(5)
    except Exception as e:
        print(f"Error logging in: {e}")
        driver.quit()
        return

    # Check cookies
    cookies = driver.get_cookies()
    print("=== COOKIES ===")
    for c in cookies:
        print(f"{c['name']} = {c['value']}")

    # Check headers from performance logs
    logs = driver.get_log("performance")
    print("\n=== NETWORK REQUESTS ===")
    for entry in logs:
        try:
            msg = json.loads(entry["message"])["message"]
            if msg["method"] == "Network.requestWillBeSent":
                req = msg["params"]["request"]
                url = req["url"]
                if "api" in url.lower() or "shlxcgdbc" in url.lower():
                    headers = req.get("headers", {})
                    if "Token" in headers or "Authorization" in headers or "X-Token" in headers or "jwt" in headers or "session" in url.lower():
                        print(f"URL: {url}")
                        print(f"Headers: {headers}")
            if msg["method"] == "Network.requestWillBeSentExtraInfo":
                headers = msg["params"].get("headers", {})
                print(f"Extra Info Headers: {headers}")
        except Exception:
            pass

    driver.quit()

if __name__ == "__main__":
    run()
