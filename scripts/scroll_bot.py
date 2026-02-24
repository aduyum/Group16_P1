import sys
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Grabbing arguments safely (Index 1 is URL, Index 2 is Profile)
url = sys.argv[1]
profile_path = sys.argv[2]

options = Options()
options.add_argument(f"--user-data-dir={profile_path}")
options.add_argument("--no-first-run")
options.add_argument("--start-maximized")
options.add_argument("--disable-search-engine-choice-screen")

driver = webdriver.Chrome(options=options)
driver.get(url)

print(f"Page loaded: {url}. Handling site-specific popups...")

# ================= CONSENT / POPUP HANDLING =================
wait = WebDriverWait(driver, 8)

def attempt_click(xpath_str):
    try:
        element = wait.until(EC.presence_of_element_located((By.XPATH, xpath_str)))
        driver.execute_script("arguments[0].click();", element)
        return True
    except:
        return False

try:
    if "lifehacker.com" in url:
        attempt_click("//button[contains(text(), 'I Accept')]")
            
    elif "dailymail.co.uk" in url:
        attempt_click("//button[contains(text(), 'Accept')]")
            
    elif "amazon.com" in url:
        attempt_click("//span[contains(text(), 'Dismiss')]/parent::button | //input[@data-action-type='DISMISS']")
            
except Exception as e:
    print("No popup handled. Continuing...")

time.sleep(4)

# ================= SCROLL LOGIC =================
print("Starting scroll routine...")
body = driver.find_element(By.TAG_NAME, 'body')

for _ in range(12):
    body.send_keys(Keys.PAGE_DOWN)
    time.sleep(3)
    body.send_keys(Keys.PAGE_UP)
    time.sleep(1)

driver.quit()