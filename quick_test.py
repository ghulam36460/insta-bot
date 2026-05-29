#!/usr/bin/env python3
"""Quick test of Instagram account creation flow with birthday handling"""

import time
import random
import sys
import logging

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

def main():
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait, Select
    from selenium.webdriver.support import expected_conditions as EC
    from webdriver_manager.chrome import ChromeDriverManager
    from instagram_multi_bot_system import AccountGenerator
    from proxy_manager import AdvancedProxyManager

    print("=" * 60)
    print("INSTAGRAM ACCOUNT CREATION TEST")
    print("=" * 60)

    # Initialize
    print("\n[1] Initializing...")
    proxy_manager = AdvancedProxyManager()
    generator = AccountGenerator(proxy_manager)

    # Generate credentials
    print("\n[2] Generating credentials...")
    email_data = generator.generate_email()
    username = generator.generate_username()
    password = generator.generate_password()
    full_name = generator.fake.name()

    print(f"    Email: {email_data['email']} ({email_data['provider']})")
    print(f"    Username: {username} (len={len(username)})")
    print(f"    Password: {password}")
    print(f"    Full Name: {full_name}")

    # Setup browser
    print("\n[3] Setting up browser...")
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
    chrome_options.add_experimental_option("useAutomationExtension", False)

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.set_page_load_timeout(60)
    driver.implicitly_wait(10)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    print("    Browser ready")

    try:
        # Navigate to signup with retry
        print("\n[4] Navigating to Instagram signup...")
        max_retries = 3
        for attempt in range(max_retries):
            try:
                driver.get("https://www.instagram.com/accounts/emailsignup/")
                time.sleep(random.uniform(4, 6))
                
                # Verify page loaded correctly
                if "emailOrPhone" in driver.page_source:
                    print(f"    Page loaded: {driver.title}")
                    break
                else:
                    print(f"    Attempt {attempt+1}: Page didn't load correctly, retrying...")
                    time.sleep(2)
            except Exception as e:
                print(f"    Attempt {attempt+1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(3)
        else:
            raise Exception("Failed to load signup page after multiple attempts")

        # Handle cookie consent
        try:
            cookie_btns = driver.find_elements(By.XPATH, "//button[contains(text(), 'Accept') or contains(text(), 'Allow')]")
            if cookie_btns:
                cookie_btns[0].click()
                time.sleep(1)
        except:
            pass

        # Fill signup form
        print("\n[5] Filling signup form...")
        
        email_field = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.NAME, "emailOrPhone"))
        )
        for c in email_data['email']:
            email_field.send_keys(c)
            time.sleep(0.05)
        print(f"    Email entered: {email_data['email']}")
        time.sleep(0.5)

        name_field = driver.find_element(By.NAME, "fullName")
        for c in full_name:
            name_field.send_keys(c)
            time.sleep(0.05)
        print(f"    Name entered: {full_name}")
        time.sleep(0.5)

        user_field = driver.find_element(By.NAME, "username")
        for c in username:
            user_field.send_keys(c)
            time.sleep(0.05)
        print(f"    Username entered: {username}")
        time.sleep(1)

        pass_field = driver.find_element(By.NAME, "password")
        for c in password:
            pass_field.send_keys(c)
            time.sleep(0.05)
        print(f"    Password entered")
        time.sleep(1)

        # Submit form
        print("\n[6] Submitting form...")
        submit_btn = driver.find_element(By.XPATH, "//button[@type='submit']")
        submit_btn.click()
        time.sleep(random.uniform(5, 8))

        # Check what page we're on
        print("\n[7] Checking result...")
        current_url = driver.current_url
        page_source = driver.page_source.lower()
        body_text = driver.find_element(By.TAG_NAME, "body").text

        print(f"    URL: {current_url}")
        
        # Print first part of visible text
        print(f"\n    Visible page text:")
        for line in body_text.split('\n')[:15]:
            if line.strip():
                print(f"      {line.strip()[:60]}")

        # Check for birthday page
        if 'birthday' in page_source or 'date of birth' in page_source or 'add your birthday' in body_text.lower():
            print("\n    >>> BIRTHDAY PAGE DETECTED <<<")
            
            # Try to find and fill birthday selectors
            # Instagram uses custom selects - look for them
            birthday_handled = False
            
            # Try clicking on birthday input area to reveal selects
            try:
                # Look for the birthday input container
                birthday_selectors = [
                    "//span[contains(text(), 'Birthday') or contains(text(), 'birthday')]",
                    "//*[contains(@aria-label, 'Month')]",
                    "//*[contains(@aria-label, 'Day')]",
                    "//*[contains(@aria-label, 'Year')]",
                    "//select[@title='Month:']",
                    "//select[@title='Day:']",
                    "//select[@title='Year:']",
                ]
                
                for selector in birthday_selectors:
                    try:
                        elem = driver.find_element(By.XPATH, selector)
                        print(f"    Found: {selector[:40]}... -> {elem.tag_name}")
                    except:
                        pass
                
                # Try using JavaScript to find select elements
                selects = driver.execute_script("return document.querySelectorAll('select')")
                print(f"    Found {len(selects)} select elements via JS")
                
                # Check for combobox elements (Instagram's custom selects)
                comboboxes = driver.find_elements(By.XPATH, "//*[@role='combobox']")
                print(f"    Found {len(comboboxes)} combobox elements")
                
            except Exception as e:
                print(f"    Birthday handling error: {e}")

        # Check for verification page
        elif 'confirm' in page_source or 'verification' in page_source or 'code' in page_source:
            print("\n    >>> EMAIL VERIFICATION PAGE <<<")
            print("    Waiting for verification code from email...")
            
            # Try to get code
            for i in range(30):
                code = generator.email_manager.get_verification_code(email_data, retries=1)
                if code:
                    print(f"    Verification code: {code}")
                    break
                print(f"    Checking for code... ({i+1}/30)")
                time.sleep(2)
            else:
                print("    No verification code received")

        # Check for success
        elif 'welcome' in body_text.lower() or '/accounts/onetap/' in current_url:
            print("\n    >>> ACCOUNT CREATED SUCCESSFULLY <<<")

        else:
            print("\n    >>> UNKNOWN STATE <<<")

        # Save screenshot
        driver.save_screenshot("test_screenshot.png")
        print(f"\n    Screenshot saved: test_screenshot.png")

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        driver.save_screenshot("error_screenshot.png")

    finally:
        driver.quit()
        print("\n" + "=" * 60)
        print("TEST COMPLETE")
        print("=" * 60)


if __name__ == "__main__":
    main()
