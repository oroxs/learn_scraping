from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import pandas as pd

driver = webdriver.Chrome()

driver.get('https://id.carousell.com/categories/mobile-phones-338/')

while True:
    try:
        WebDriverWait(driver,5).until(EC.presence_of_element_located((By.XPATH,"//*[@id='main']/div[2]/div/section[3]/div[1]/div[1]/button"))).click()
        time.sleep(2)
    except Exception as e:
        print(e)
        break

mobile = []
rows = driver.find_elements(By.XPATH, "//*[@id='main']/div[2]/div/section[3]/div[1]/div[1]/div[2]/div/div/div[1]/a[2]")

for data in rows:
    judul = data.find_element(By.XPATH, "./p[1]").text
    harga = data.find_element(By.XPATH, "./div[2]/p").text
    kondisi = data.find_element(By.XPATH,"p[2]").text

    dt_carousel = {
        'Judul' : judul,
        'Harga' : harga,
    }

    mobile.append(dt_carousel)

df = pd.DataFrame(mobile)
print(df)

#saving the excel
df.to_excel('Carousel.xlsx', index=False)
print("Dataframe is writen to Excel file successfully.")

driver.quit()
