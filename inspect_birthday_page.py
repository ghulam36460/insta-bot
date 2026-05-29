"""
Inspect Instagram birthday page elements in detail
"""

import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
from faker import Faker
import hashlib

fake = Faker()

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")

def main():
    log("Starting Instagram birthday page inspector...")
    
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    try:
        # Navigate to signup
        driver.get("https://www.instagram.com/accounts/emailsignup/")
        time.sleep(4)
        
        # Fill form quickly
        md5_hash = hashlib.md5(str(time.time()).encode()).hexdigest()[:6]
        username = f"test.user{md5_hash}"
        email = f"test{int(time.time())}@guerrillamailblock.com"
        
        # Email
        email_field = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.NAME, "emailOrPhone"))
        )
        email_field.send_keys(email)
        time.sleep(0.5)
        
        # Full Name
        driver.find_element(By.NAME, "fullName").send_keys(fake.name())
        time.sleep(0.3)
        
        # Username
        driver.find_element(By.NAME, "username").send_keys(username)
        time.sleep(0.3)
        
        # Password
        driver.find_element(By.NAME, "password").send_keys("TestPass123!")
        time.sleep(1)
        
        # Submit
        submit = driver.find_element(By.XPATH, "//button[@type='submit']")
        submit.click()
        log("Form submitted, waiting for birthday page...")
        
        time.sleep(8)
        
        # Check if birthday page
        if 'birthday' in driver.page_source.lower():
            log("\n=== BIRTHDAY PAGE ELEMENT ANALYSIS ===\n")
            
            # Save page source
            with open("d:\\fg\\birthday_page.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            log("Page source saved to birthday_page.html")
            
            # Analyze all SELECT elements
            selects = driver.find_elements(By.TAG_NAME, 'select')
            log(f"\nSELECT elements found: {len(selects)}")
            for i, sel in enumerate(selects):
                log(f"  [{i}] aria-label: {sel.get_attribute('aria-label')}")
                log(f"      name: {sel.get_attribute('name')}")
                log(f"      title: {sel.get_attribute('title')}")
                log(f"      displayed: {sel.is_displayed()}")
                try:
                    options = sel.find_elements(By.TAG_NAME, 'option')
                    log(f"      options count: {len(options)}")
                    if options:
                        log(f"      first option: {options[0].text}")
                        if len(options) > 1:
                            log(f"      second option: {options[1].text}")
                except:
                    pass
            
            # Analyze all INPUT elements
            inputs = driver.find_elements(By.TAG_NAME, 'input')
            log(f"\nINPUT elements found: {len(inputs)}")
            for i, inp in enumerate(inputs):
                log(f"  [{i}] type: {inp.get_attribute('type')}")
                log(f"      name: {inp.get_attribute('name')}")
                log(f"      aria-label: {inp.get_attribute('aria-label')}")
                log(f"      title: {inp.get_attribute('title')}")
                log(f"      placeholder: {inp.get_attribute('placeholder')}")
            
            # Look for custom dropdown components
            log("\n=== CUSTOM DROPDOWN ANALYSIS ===")
            
            # Find elements with role=combobox or role=listbox
            comboboxes = driver.find_elements(By.CSS_SELECTOR, "[role='combobox'], [role='listbox']")
            log(f"\nCombobox/Listbox elements: {len(comboboxes)}")
            for i, cb in enumerate(comboboxes):
                log(f"  [{i}] tag: {cb.tag_name}, text: {cb.text[:50] if cb.text else 'empty'}")
            
            # Find all spans containing month names
            months = ['January', 'February', 'March', 'April', 'May', 'June',
                     'July', 'August', 'September', 'October', 'November', 'December', 'Month']
            
            log("\n=== MONTH-RELATED ELEMENTS ===")
            for month in months:
                elements = driver.find_elements(By.XPATH, f"//*[contains(text(), '{month}')]")
                if elements:
                    log(f"\n'{month}' found in {len(elements)} elements:")
                    for el in elements[:3]:  # Show first 3
                        parent = el.find_element(By.XPATH, "..") if el.tag_name != 'html' else None
                        log(f"  tag: {el.tag_name}, class: {el.get_attribute('class')[:50] if el.get_attribute('class') else 'none'}")
                        if parent:
                            log(f"  parent tag: {parent.tag_name}, parent class: {parent.get_attribute('class')[:50] if parent.get_attribute('class') else 'none'}")
            
            # Find all buttons
            log("\n=== BUTTON ELEMENTS ===")
            buttons = driver.find_elements(By.TAG_NAME, 'button')
            log(f"Button elements found: {len(buttons)}")
            for i, btn in enumerate(buttons):
                log(f"  [{i}] text: '{btn.text}', type: {btn.get_attribute('type')}, displayed: {btn.is_displayed()}")
            
            # Look for div role=button
            div_buttons = driver.find_elements(By.CSS_SELECTOR, "div[role='button']")
            log(f"\nDiv buttons found: {len(div_buttons)}")
            for i, btn in enumerate(div_buttons[:5]):
                log(f"  [{i}] text: '{btn.text[:30] if btn.text else 'empty'}'")
            
            # Specifically look for "Next" text anywhere
            log("\n=== ELEMENTS CONTAINING 'Next' ===")
            next_elements = driver.find_elements(By.XPATH, "//*[contains(text(), 'Next')]")
            log(f"Elements containing 'Next': {len(next_elements)}")
            for el in next_elements:
                log(f"  tag: {el.tag_name}, text: '{el.text}', displayed: {el.is_displayed()}")
                
            # Screenshot
            driver.save_screenshot("d:\\fg\\screenshots\\birthday_page_inspect.png")
            log("\nScreenshot saved!")
            
        else:
            log("Not on birthday page!")
            log(f"Current URL: {driver.current_url}")
        
        log("\nBrowser will stay open for inspection... (30 seconds)")
        time.sleep(30)
        
    finally:
        driver.quit()
        log("Done!")

if __name__ == "__main__":
    import os
    os.makedirs("d:\\fg\\screenshots", exist_ok=True)
    main()
