#!/usr/bin/env python3
"""
Complete Instagram Account Creation Test
Tests: Account creation -> Birthday -> Verification -> Login -> Follow @asaguscorp
"""

import time
import random
import sys
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def test_full_account_creation():
    """Run complete account creation flow"""
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    from selenium.webdriver.chrome.service import Service
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait, Select
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.webdriver.common.action_chains import ActionChains
    from selenium.webdriver.common.keys import Keys
    from webdriver_manager.chrome import ChromeDriverManager
    from instagram_multi_bot_system import AccountGenerator
    from proxy_manager import AdvancedProxyManager

    print("=" * 70)
    print("INSTAGRAM FULL FLOW TEST")
    print("=" * 70)

    # Step 1: Initialize
    print("\n[1/8] Initializing...")
    proxy_manager = AdvancedProxyManager()
    generator = AccountGenerator(proxy_manager)

    # Step 2: Generate credentials
    print("\n[2/8] Generating credentials...")
    email_data = generator.generate_email()
    username = generator.generate_username()
    password = generator.generate_password()
    full_name = generator.fake.name()

    print(f"  Email: {email_data['email']} ({email_data['provider']})")
    print(f"  Username: {username} (len={len(username)})")
    print(f"  Password: {password}")
    print(f"  Full Name: {full_name}")

    # Step 3: Setup browser (non-headless for testing)
    print("\n[3/8] Setting up browser...")
    chrome_options = Options()
    # chrome_options.add_argument("--headless=new")  # Comment out for visible testing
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

    account_created = False
    
    try:
        # Step 4: Navigate to signup
        print("\n[4/8] Navigating to Instagram signup...")
        driver.get("https://www.instagram.com/accounts/emailsignup/")
        time.sleep(random.uniform(3, 5))
        print(f"  Page: {driver.title}")

        # Handle cookie consent
        try:
            cookie_btns = driver.find_elements(By.XPATH, "//button[contains(text(), 'Accept') or contains(text(), 'Allow') or contains(text(), 'Only Allow Essential')]")
            if cookie_btns:
                cookie_btns[0].click()
                time.sleep(1)
                print("  Cookie consent handled")
        except:
            pass

        # Step 5: Fill signup form
        print("\n[5/8] Filling signup form...")
        
        # Email
        email_field = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.NAME, "emailOrPhone"))
        )
        email_field.click()
        time.sleep(0.3)
        for c in email_data['email']:
            email_field.send_keys(c)
            time.sleep(random.uniform(0.05, 0.1))
        print(f"  ✓ Email: {email_data['email']}")
        time.sleep(0.5)

        # Full name
        name_field = driver.find_element(By.NAME, "fullName")
        name_field.click()
        time.sleep(0.3)
        for c in full_name:
            name_field.send_keys(c)
            time.sleep(random.uniform(0.05, 0.1))
        print(f"  ✓ Name: {full_name}")
        time.sleep(0.5)

        # Username
        user_field = driver.find_element(By.NAME, "username")
        user_field.click()
        time.sleep(0.3)
        for c in username:
            user_field.send_keys(c)
            time.sleep(random.uniform(0.05, 0.1))
        print(f"  ✓ Username: {username}")
        time.sleep(2)  # Wait for username validation

        # Check username availability
        page_src = driver.page_source.lower()
        if "isn't available" in page_src or "is taken" in page_src:
            print("  ! Username not available, regenerating...")
            username = generator.generate_username()
            user_field.clear()
            time.sleep(0.3)
            for c in username:
                user_field.send_keys(c)
                time.sleep(0.05)
            print(f"  ✓ New username: {username}")
            time.sleep(1)

        # Password
        pass_field = driver.find_element(By.NAME, "password")
        pass_field.click()
        time.sleep(0.3)
        for c in password:
            pass_field.send_keys(c)
            time.sleep(random.uniform(0.05, 0.1))
        print(f"  ✓ Password entered")
        time.sleep(1)

        # Submit form
        print("\n[6/8] Submitting form...")
        submit_btn = driver.find_element(By.XPATH, "//button[@type='submit']")
        driver.execute_script('arguments[0].scrollIntoView({behavior: "smooth", block: "center"});', submit_btn)
        time.sleep(0.5)
        ActionChains(driver).move_to_element(submit_btn).pause(0.5).click().perform()
        time.sleep(random.uniform(5, 8))
        
        print(f"  Current URL: {driver.current_url}")

        # Step 6: Handle Birthday Page
        page_source = driver.page_source.lower()
        body_text = driver.find_element(By.TAG_NAME, 'body').text.lower()
        
        if 'birthday' in page_source or 'add your birthday' in body_text:
            print("\n[6b/8] Birthday page detected - filling...")
            
            import datetime as dt
            current_year = dt.datetime.now().year
            birth_year = random.randint(current_year - 30, current_year - 20)
            birth_month = random.randint(1, 12)
            birth_day = random.randint(1, 28)
            
            month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                          'July', 'August', 'September', 'October', 'November', 'December']
            
            # Find birthday selects (exclude language selector)
            selects = driver.find_elements(By.TAG_NAME, 'select')
            birthday_selects = [s for s in selects if 'language' not in (s.get_attribute('aria-label') or '').lower()]
            
            if len(birthday_selects) >= 3:
                try:
                    # Month
                    Select(birthday_selects[0]).select_by_visible_text(month_names[birth_month - 1])
                    time.sleep(0.5)
                    print(f"  ✓ Month: {month_names[birth_month - 1]}")
                    
                    # Day
                    Select(birthday_selects[1]).select_by_visible_text(str(birth_day))
                    time.sleep(0.5)
                    print(f"  ✓ Day: {birth_day}")
                    
                    # Year
                    Select(birthday_selects[2]).select_by_visible_text(str(birth_year))
                    time.sleep(0.5)
                    print(f"  ✓ Year: {birth_year}")
                    
                except Exception as e:
                    print(f"  ! Select failed, trying JS: {e}")
                    driver.execute_script(f"""
                        var selects = Array.from(document.querySelectorAll('select'))
                            .filter(s => !s.getAttribute('aria-label')?.toLowerCase().includes('language'));
                        if (selects.length >= 3) {{
                            selects[0].value = '{birth_month}';
                            selects[0].dispatchEvent(new Event('change', {{bubbles: true}}));
                            selects[1].value = '{birth_day}';
                            selects[1].dispatchEvent(new Event('change', {{bubbles: true}}));
                            selects[2].value = '{birth_year}';
                            selects[2].dispatchEvent(new Event('change', {{bubbles: true}}));
                        }}
                    """)
                    print(f"  ✓ Birthday set via JS: {month_names[birth_month-1]} {birth_day}, {birth_year}")
                
                # Click Next
                time.sleep(1)
                try:
                    next_btn = driver.find_element(By.XPATH, "//button[contains(text(), 'Next')]")
                    next_btn.click()
                    print("  ✓ Clicked Next")
                    time.sleep(5)
                except:
                    driver.find_element(By.TAG_NAME, 'body').send_keys(Keys.ENTER)
                    time.sleep(3)
            
            print(f"  Current URL: {driver.current_url}")

        # Step 7: Handle Verification
        print("\n[7/8] Checking for verification...")
        page_source = driver.page_source.lower()
        
        if 'confirm' in page_source or 'code' in page_source or 'verify' in page_source:
            print("  Email verification required!")
            print("  Waiting for verification code...")
            
            code = None
            for i in range(45):  # 90 seconds
                code = generator.email_manager.get_verification_code(email_data, retries=1)
                if code:
                    print(f"  ✓ Code received: {code}")
                    break
                if i % 5 == 0:
                    print(f"  Checking... ({i*2}s)")
                time.sleep(2)
            
            if code:
                # Enter code
                try:
                    code_input = driver.find_element(By.NAME, "email_confirmation_code")
                    for digit in code:
                        code_input.send_keys(digit)
                        time.sleep(0.2)
                    print("  ✓ Code entered")
                    
                    # Submit
                    submit_btns = driver.find_elements(By.XPATH, "//button[@type='submit' or contains(text(), 'Confirm') or contains(text(), 'Next')]")
                    if submit_btns:
                        submit_btns[0].click()
                        time.sleep(5)
                        print("  ✓ Verification submitted")
                        account_created = True
                except Exception as e:
                    print(f"  ! Error entering code: {e}")
            else:
                print("  ! No verification code received")
        
        # Check final state
        print("\n[8/8] Final status check...")
        current_url = driver.current_url.lower()
        page_text = driver.find_element(By.TAG_NAME, 'body').text[:200]
        
        print(f"  URL: {current_url}")
        print(f"  Page text: {page_text[:100]}...")
        
        if 'feed' in current_url or 'onetap' in current_url:
            print("\n  *** ACCOUNT CREATED SUCCESSFULLY! ***")
            account_created = True
            
            # Save account info
            account_info = {
                'username': username,
                'password': password,
                'email': email_data['email'],
                'full_name': full_name
            }
            print(f"\n  Account: {account_info}")
            
        elif 'challenge' in current_url:
            print("\n  ! Challenge detected - may need manual verification")
        elif 'emailsignup' in current_url:
            print("\n  ! Still on signup page - submission may have failed")
        
        # Save screenshot
        driver.save_screenshot("final_result.png")
        print("\n  Screenshot: final_result.png")

    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        driver.save_screenshot("error_screenshot.png")

    finally:
        input("\nPress Enter to close browser...")
        driver.quit()

    print("\n" + "=" * 70)
    print("TEST COMPLETE")
    print("=" * 70)
    
    return account_created


if __name__ == "__main__":
    test_full_account_creation()
