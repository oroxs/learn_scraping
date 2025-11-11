"""
Web Scraping Sederhana dengan Selenium + BeautifulSoup
Target: https://www.seek.com.au
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
import pandas as pd

# ===========================================
# BAGIAN 1: SETUP BROWSER
# ===========================================
print("Membuka browser...")
driver = webdriver.Chrome()
driver.maximize_window()

# ===========================================
# BAGIAN 2: Searching DENGAN SELENIUM
# ===========================================
# print("\n=== PROSES Searching Job ===")

# Buka halaman login
url_login = "https://www.seek.com.au/jobs"
driver.get(url_login)
time.sleep(2)

# Isi email
print("Mengisi Keyword...")
email_field = driver.find_element(By.NAME, "keywords")
email_field.send_keys("Software Engginer")

# Isi password
print("Mengisi Where...")
password_field = driver.find_element(By.NAME, "where")
password_field.send_keys("Sydney")

# Klik tombol seek
print("Klik tombol seek...")
seek_button = driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
seek_button.click()
time.sleep(2)
JOBS = []

# 1) Get ALL row divs (remove the trailing [1])
rows_xpath = "/html/body/div[1]/div/div[6]/div/section/div[2]/div/div/div[1]/div/div/div/div/div[1]/div/div[1]/div[2]/div[2]/div"

rows = WebDriverWait(driver, 10).until(
    EC.presence_of_all_elements_located((By.XPATH, rows_xpath))
)

# 2) Loop rows and use RELATIVE XPaths (prefix with .//)
for idx, row in enumerate(rows, start=1):
    try:
        title = row.find_element(By.XPATH, ".//*[@data-automation='jobTitle']").text
    except Exception:
        title = ""

    try:
        company = row.find_element(By.XPATH, ".//*[@data-type='company']").text
    except Exception:
        company = ""

    JOBS.append({"Title": title, "Company": company})

df = pd.DataFrame(JOBS)
print(df)