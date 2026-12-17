
from selenium import webdriver
from selenium.webdriver.common.by import By

options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")

driver = webdriver.Chrome(options=options)

try:
    driver.get("http://localhost:5000")

    print("Page Title:", driver.title)

    assert "AquaGuard" in driver.page_source

    print("TEST PASSED: AquaGuard homepage loaded successfully!")

finally:
    driver.quit()
