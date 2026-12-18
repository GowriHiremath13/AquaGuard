
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

options = webdriver.ChromeOptions()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-extensions")
options.add_argument("--disable-background-networking")

driver = webdriver.Chrome(options=options)

try:
    driver.set_page_load_timeout(20)

    driver.get("http://localhost:5000")

    WebDriverWait(driver, 10).until(
        lambda d: "AquaGuard" in d.title
    )

    print("Page Title:", driver.title)

    assert "AquaGuard" in driver.page_source

    print("TEST PASSED: AquaGuard homepage loaded successfully!")

finally:
    driver.quit()
