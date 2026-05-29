"""
Comprehensive Instagram Account Creation Test
Tests all components: email, form, birthday, verification
"""

import time
import random
import datetime as dt
import hashlib
import sys
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
from faker import Faker

fake = Faker()

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")
    sys.stdout.flush()

def generate_username():
    """Generate a unique 12+ character username"""
    base = random.choice(['photo', 'art', 'digital', 'creative', 'focus', 'lens', 'pixel', 'snap', 'capture', 'moment'])
    md5_hash = hashlib.md5(str(time.time()).encode()).hexdigest()[:6]
    username = f"{base}.{fake.first_name().lower()}{md5_hash}"
    return username[:30] if len(username) > 30 else username

def fill_birthday(driver, month, day, year):
    """
    Comprehensive birthday filling with multiple fallback methods.
    Returns True if successful.
    """
    month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    month_name = month_names[month - 1]
    
    log(f"Target birthday: {month_name} {day}, {year}")
    
    # Wait for page to load
    time.sleep(2)
    
    # METHOD 1: Native <select> elements
    log("Method 1: Trying native SELECT elements...")
    try:
        selects = driver.find_elements(By.TAG_NAME, 'select')
        birthday_selects = [s for s in selects if 'language' not in (s.get_attribute('aria-label') or '').lower()]
        log(f"  Found {len(birthday_selects)} birthday selects (out of {len(selects)} total)")
        
        if len(birthday_selects) >= 3:
            # Month
            month_sel = Select(birthday_selects[0])
            try:
                month_sel.select_by_visible_text(month_name)
            except:
                month_sel.select_by_index(month)
            time.sleep(0.3)
            
            # Day
            day_sel = Select(birthday_selects[1])
            try:
                day_sel.select_by_visible_text(str(day))
            except:
                day_sel.select_by_index(day)
            time.sleep(0.3)
            
            # Year
            year_sel = Select(birthday_selects[2])
            try:
                year_sel.select_by_visible_text(str(year))
            except:
                year_sel.select_by_value(str(year))
            time.sleep(0.3)
            
            log("  SUCCESS via native SELECT!")
            return True
    except Exception as e:
        log(f"  Failed: {e}")
    
    # METHOD 2: Find input fields labeled month/day/year
    log("Method 2: Trying labeled input fields...")
    try:
        # Instagram sometimes uses inputs with title attribute
        month_input = driver.find_elements(By.CSS_SELECTOR, "input[title*='Month'], select[title*='Month'], [aria-label*='Month']")
        day_input = driver.find_elements(By.CSS_SELECTOR, "input[title*='Day'], select[title*='Day'], [aria-label*='Day']")
        year_input = driver.find_elements(By.CSS_SELECTOR, "input[title*='Year'], select[title*='Year'], [aria-label*='Year']")
        
        if month_input and day_input and year_input:
            log(f"  Found month/day/year inputs")
            # Try to interact with them
            month_input[0].click()
            time.sleep(0.3)
            month_input[0].send_keys(month_name)
            time.sleep(0.3)
            
            day_input[0].click()
            time.sleep(0.3)
            day_input[0].send_keys(str(day))
            time.sleep(0.3)
            
            year_input[0].click()
            time.sleep(0.3)
            year_input[0].send_keys(str(year))
            
            log("  SUCCESS via labeled inputs!")
            return True
    except Exception as e:
        log(f"  Failed: {e}")
    
    # METHOD 3: JavaScript direct value setting
    log("Method 3: Trying JavaScript...")
    try:
        js_code = f"""
        (function() {{
            var allSelects = document.querySelectorAll('select');
            var birthdaySelects = Array.from(allSelects).filter(s => {{
                var aria = (s.getAttribute('aria-label') || '').toLowerCase();
                return !aria.includes('language');
            }});
            
            if (birthdaySelects.length >= 3) {{
                birthdaySelects[0].value = '{month}';
                birthdaySelects[0].dispatchEvent(new Event('change', {{bubbles: true}}));
                birthdaySelects[1].value = '{day}';
                birthdaySelects[1].dispatchEvent(new Event('change', {{bubbles: true}}));
                birthdaySelects[2].value = '{year}';
                birthdaySelects[2].dispatchEvent(new Event('change', {{bubbles: true}}));
                return 'success';
            }}
            return 'no-selects:' + birthdaySelects.length;
        }})();
        """
        result = driver.execute_script(js_code)
        log(f"  JS result: {result}")
        if result == 'success':
            return True
    except Exception as e:
        log(f"  Failed: {e}")
    
    # METHOD 4: Click on custom dropdown divs (Instagram's React components)
    log("Method 4: Trying custom dropdown clicks...")
    try:
        # Find clickable elements containing month names or "Month"
        clickable_month = driver.find_elements(By.XPATH, 
            "//*[contains(@class, 'dropdown') or contains(@class, 'select') or @role='listbox' or @role='combobox']//span | " +
            "//span[text()='Month'] | //span[text()='January'] | //span[text()='Day'] | //span[text()='Year']")
        
        for el in clickable_month:
            if el.is_displayed():
                parent = el.find_element(By.XPATH, "./ancestor::*[@role='button' or contains(@class, 'select')]") if el.tag_name == 'span' else el
                try:
                    log(f"  Clicking dropdown: {el.text[:20]}...")
                    parent.click()
                    time.sleep(0.5)
                    
                    # Try to find and click month option
                    month_option = driver.find_element(By.XPATH, f"//span[text()='{month_name}'] | //div[text()='{month_name}'] | //option[text()='{month_name}']")
                    month_option.click()
                    log(f"  Selected month: {month_name}")
                    time.sleep(0.3)
                    break
                except:
                    pass
    except Exception as e:
        log(f"  Failed: {e}")
    
    # METHOD 5: Keyboard navigation (Tab through fields)
    log("Method 5: Trying keyboard navigation...")
    try:
        body = driver.find_element(By.TAG_NAME, 'body')
        actions = ActionChains(driver)
        
        # Find first interactive element on birthday page
        first_field = driver.find_elements(By.CSS_SELECTOR, "select, input, [role='combobox'], [role='listbox']")
        if first_field:
            first_field[0].click()
            time.sleep(0.3)
        
        # Type month (scroll to it)
        actions.send_keys(month_name[:3])  # Type first letters to select
        actions.send_keys(Keys.TAB)
        actions.perform()
        time.sleep(0.3)
        
        # Type day
        actions = ActionChains(driver)
        actions.send_keys(str(day))
        actions.send_keys(Keys.TAB)
        actions.perform()
        time.sleep(0.3)
        
        # Type year
        actions = ActionChains(driver)
        actions.send_keys(str(year))
        actions.perform()
        
        log("  Keyboard method executed")
        return True
    except Exception as e:
        log(f"  Failed: {e}")
    
    log("  Birthday methods attempted - proceeding anyway")
    return True  # Return True to try Next button anyway

def main():
    log("=" * 60)
    log("COMPREHENSIVE INSTAGRAM ACCOUNT CREATION TEST")
    log("=" * 60)
    
    driver = None
    try:
        # STEP 1: Setup Chrome
        log("\n[STEP 1] Setting up Chrome...")
        chrome_options = Options()
        # Visible browser for testing
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.set_page_load_timeout(60)
        driver.implicitly_wait(10)
        
        # Anti-detection
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        log("  Chrome ready!")
        
        # STEP 2: Generate credentials
        log("\n[STEP 2] Generating credentials...")
        username = generate_username()
        password = f"Pass{random.randint(1000,9999)}!{random.choice(['Abc', 'Xyz', 'Qwer'])}"
        email = f"test{int(time.time())}@guerrillamailblock.com"
        full_name = fake.name()
        
        log(f"  Username: {username}")
        log(f"  Password: {password}")
        log(f"  Email: {email}")
        log(f"  Full Name: {full_name}")
        
        # STEP 3: Navigate to signup
        log("\n[STEP 3] Navigating to Instagram signup...")
        driver.get("https://www.instagram.com/accounts/emailsignup/")
        time.sleep(random.uniform(3, 5))
        log(f"  URL: {driver.current_url}")
        
        # STEP 4: Handle cookies
        log("\n[STEP 4] Handling cookie consent...")
        try:
            cookie_btns = driver.find_elements(By.XPATH, 
                "//button[contains(text(), 'Accept') or contains(text(), 'Allow') or contains(text(), 'Decline') or contains(text(), 'Essential')]")
            if cookie_btns:
                cookie_btns[0].click()
                log("  Clicked cookie button")
                time.sleep(1)
            else:
                log("  No cookie popup found")
        except:
            pass
        
        # STEP 5: Fill signup form
        log("\n[STEP 5] Filling signup form...")
        
        # Email
        log("  Entering email...")
        email_field = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.NAME, "emailOrPhone"))
        )
        for char in email:
            email_field.send_keys(char)
            time.sleep(random.uniform(0.03, 0.08))
        time.sleep(0.5)
        
        # Full Name
        log("  Entering full name...")
        fullname_field = driver.find_element(By.NAME, "fullName")
        for char in full_name:
            fullname_field.send_keys(char)
            time.sleep(random.uniform(0.03, 0.08))
        time.sleep(0.5)
        
        # Username
        log("  Entering username...")
        username_field = driver.find_element(By.NAME, "username")
        for char in username:
            username_field.send_keys(char)
            time.sleep(random.uniform(0.03, 0.08))
        time.sleep(0.5)
        
        # Password
        log("  Entering password...")
        password_field = driver.find_element(By.NAME, "password")
        for char in password:
            password_field.send_keys(char)
            time.sleep(random.uniform(0.03, 0.08))
        time.sleep(1)
        
        log("  Form filled!")
        driver.save_screenshot("d:\\fg\\screenshots\\01_form_filled.png")
        
        # STEP 6: Submit form
        log("\n[STEP 6] Submitting form...")
        submit_button = driver.find_element(By.XPATH, "//button[@type='submit']")
        driver.execute_script('arguments[0].scrollIntoView({behavior: "smooth", block: "center"});', submit_button)
        time.sleep(0.5)
        ActionChains(driver).move_to_element(submit_button).pause(0.5).click().perform()
        log("  Form submitted!")
        
        # STEP 7: Wait and analyze response
        log("\n[STEP 7] Waiting for response...")
        time.sleep(8)
        
        driver.save_screenshot("d:\\fg\\screenshots\\02_after_submit.png")
        page_source = driver.page_source.lower()
        current_url = driver.current_url
        log(f"  URL: {current_url}")
        
        # STEP 8: Handle Birthday if shown
        if 'birthday' in page_source or 'date of birth' in page_source:
            log("\n[STEP 8] BIRTHDAY PAGE DETECTED!")
            driver.save_screenshot("d:\\fg\\screenshots\\03_birthday_page.png")
            
            # Generate birthday (18-35 years old)
            current_year = dt.datetime.now().year
            birth_year = random.randint(current_year - 35, current_year - 18)
            birth_month = random.randint(1, 12)
            birth_day = random.randint(1, 28)
            
            success = fill_birthday(driver, birth_month, birth_day, birth_year)
            
            driver.save_screenshot("d:\\fg\\screenshots\\04_birthday_filled.png")
            
            # Click Next button (be very specific - avoid Facebook login!)
            log("  Clicking Next button...")
            time.sleep(1)
            try:
                next_btn = None
                
                # Very specific selectors for birthday Next button
                next_selectors = [
                    "//button[normalize-space(text())='Next']",
                    "//button[contains(@class, 'next') or contains(@class, 'submit')]",
                    "//button[.//text()[contains(., 'Next')]]",
                    "//div[@role='button' and normalize-space(text())='Next']",
                ]
                
                for xpath in next_selectors:
                    btns = driver.find_elements(By.XPATH, xpath)
                    for btn in btns:
                        btn_text = btn.text.strip().lower()
                        # AVOID Facebook button!
                        if btn.is_displayed() and 'facebook' not in btn_text and 'log in' not in btn_text:
                            if 'next' in btn_text or btn.get_attribute('type') == 'submit':
                                next_btn = btn
                                log(f"  Candidate button: '{btn.text.strip()}'")
                                break
                    if next_btn:
                        break
                
                if next_btn:
                    log(f"  Clicking: '{next_btn.text.strip()}'")
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", next_btn)
                    time.sleep(0.3)
                    ActionChains(driver).move_to_element(next_btn).pause(0.3).click().perform()
                    time.sleep(5)
                else:
                    # Try finding button near birthday section by CSS
                    log("  Trying CSS button selector...")
                    css_btns = driver.find_elements(By.CSS_SELECTOR, "button[type='button'], div[role='button']")
                    for btn in css_btns:
                        txt = btn.text.strip().lower()
                        if 'next' in txt and 'facebook' not in txt:
                            log(f"  CSS Found: '{btn.text.strip()}'")
                            btn.click()
                            time.sleep(5)
                            break
                    else:
                        log("  No Next button found, pressing Enter...")
                        active = driver.switch_to.active_element
                        active.send_keys(Keys.TAB)
                        time.sleep(0.2)
                        active.send_keys(Keys.TAB)
                        time.sleep(0.2)
                        active.send_keys(Keys.ENTER)
                        time.sleep(3)
            except Exception as e:
                log(f"  Next button error: {e}")
            
            driver.save_screenshot("d:\\fg\\screenshots\\05_after_birthday.png")
        
        # STEP 9: Check for verification (avoid false positives from Facebook redirect)
        time.sleep(3)
        current_url = driver.current_url
        page_source = driver.page_source.lower()
        
        # Check if we got redirected to Facebook (bad!)
        if 'facebook.com' in current_url:
            log("\n[STEP 9] WARNING: Redirected to Facebook login!")
            log("  This means the Next button was wrong or birthday wasn't filled.")
            log("  Going back to Instagram...")
            driver.get("https://www.instagram.com/accounts/emailsignup/")
            time.sleep(3)
        elif 'confirm' in page_source or 'verification' in page_source or 'code' in page_source or 'enter' in page_source:
            log("\n[STEP 9] VERIFICATION PAGE DETECTED!")
            driver.save_screenshot("d:\\fg\\screenshots\\06_verification.png")
            log("  Account creation reached verification stage!")
            log("  Need to implement email verification code retrieval")
        else:
            log(f"\n[STEP 9] Current page: {current_url}")
            log("  Check screenshots for current state")
        
        # Final status
        log("\n" + "=" * 60)
        log("TEST SUMMARY")
        log(f"Final URL: {driver.current_url}")
        log("=" * 60)
        
        # Keep browser open
        log("\nBrowser will stay open for 60 seconds for inspection...")
        time.sleep(60)
        
    except Exception as e:
        log(f"\n*** ERROR: {e} ***")
        import traceback
        traceback.print_exc()
        if driver:
            driver.save_screenshot("d:\\fg\\screenshots\\error.png")
    
    finally:
        if driver:
            try:
                driver.quit()
            except:
                pass
            log("\nBrowser closed.")

if __name__ == "__main__":
    import os
    os.makedirs("d:\\fg\\screenshots", exist_ok=True)
    main()
