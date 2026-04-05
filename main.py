"""
Selenium Webdriver + Python Requests script. Zazzle does not provide bulk delete feature via
regular user interface. I accidently uploaded ~200 contacts incorrectly and did not want to
delete each one by one.
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import requests
import time
import re

from contacts import get_contacts

# --- CONFIG ---
EMAIL = "email"
PASSWORD = "password"

DELETE_URL = "https://www.zazzle.com/svc/z3/connections/delete"

# --- SETUP DRIVER ---
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
wait = WebDriverWait(driver, 15)

# Go to Zazzle Homepage
driver.get("https://www.zazzle.com/")

# Select and Click the Sign in Button
sign_in_button = wait.until(EC.presence_of_element_located((By.XPATH, "/html/body/div[2]/div[1]/div[2]/div/header/div[1]/div[2]/div/button")))
sign_in_button.click()

# Log in Modal
email_input = wait.until(EC.presence_of_element_located((By.NAME, "login_username")))
email_input.send_keys(EMAIL)
input("Press enter to continue...") # Sometimes there is a "Are you human?" challenge

time.sleep(5)  # allow page to load fully

password_input = driver.find_element(By.NAME, "login_password")
password_input.send_keys(PASSWORD)

time.sleep(5)

# Wait until the My Account Icon is loaded (Cannot see icon when logged out)
element = wait.until(EC.visibility_of_element_located((By.CLASS_NAME, "Header2021RightContent_accountIcon")))

# Navigate to contacts page
wait.until(EC.url_contains("zazzle.com"))
driver.get("https://www.zazzle.com/my/account/contacts")

time.sleep(5)  # allow page to load fully

# Copy cookies over from Selenium to Requests Session prepare post requests
session = requests.Session()
for cookie in driver.get_cookies():
    session.cookies.set(cookie['name'], cookie['value'])

csrf_token = None
cookies_dict = session.cookies.get_dict()

# Lookthrough html for CSRF User Session Token (in Script tag at bottom of page)
match = re.search(r"\"csrf\":\"(.[^\"]*)", driver.page_source)
if match:
    csrf_token = match.group(1)

print("CSRF Token:", csrf_token)
if csrf_token is None:
    driver.quit()

# Set Header, most importantly the CRSF Token
headers = {
    "accept": "application/json",
    "content-type": "application/json",
    "origin": "https://www.zazzle.com",
    "referer": "https://www.zazzle.com/my/account/contacts",
    "user-agent": "Mozilla/5.0",
    "X-Csrf-Token": csrf_token
}

# Loop through connection ids, this data was gathered manually via Network tab
# witin Google Chrome
for cid in get_contacts():
    payload = {
        "connectionsUserId": cid,
        "client": "js"
    }

    response = session.post(
        DELETE_URL,
        headers=headers,
        json=payload
    )

    print(f"\nDeleting: {cid}")
    print("Status:", response.status_code)

    try:
        print(response.json())
    except:
        print(response.text)
