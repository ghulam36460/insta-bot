"""
Simple Instagram Account Creation Test
Tests the basic flow with maximum debugging
"""

import time
import random
import datetime as dt
import hashlib
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager
from faker import Faker

fake = Faker()

def generate_username():
    """Generate a unique 12+ character username"""
    base = random.choice(['photo', 'art', 'digital', 'creative', 'focus', 'lens', 'pixel', 'snap', 'capture', 'moment'])
    md5_hash = hashlib.md5(str(time.time()).encode()).hexdigest()[:6]
    username = f"{base}.{fake.first_name().lower()}{md5_hash}"
    return username[:30] if len(username) > 30 else username

def main():
    print("=" * 60)
    print("Instagram Account Creation Test")
    print("=" * 60)
    
    driver = None
    try:
        # Setup Chrome
        print("\n[1] Setting up Chrome browser...")
        chrome_options = Options()
        # chrome_options.add_argument("--headless=new")  # Comment this for visible testing
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-infobars")
        
        # User agent
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.set_page_load_timeout(60)
        driver.implicitly_wait(10)
        
        # Anti-detection
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        print("   Chrome launched successfully!")
        
        # Generate account details
        print("\n[2] Generating account details...")
        username = generate_username()
        password = f"Pass{random.randint(1000,9999)}!{random.choice(['Abc', 'Xyz', 'Qwer'])}"
        email = f"test{int(time.time())}@guerrillamailblock.com"  # Temporary email for testing
        full_name = fake.name()
        
        print(f"   Username: {username}")
        print(f"   Password: {password}")
        print(f"   Email: {email}")
        print(f"   Full Name: {full_name}")
        
        # Navigate to signup
        print("\n[3] Navigating to Instagram signup...")
        driver.get("https://www.instagram.com/accounts/emailsignup/")
        time.sleep(random.uniform(3, 5))
        print(f"   Current URL: {driver.current_url}")
        
        # Handle cookie consent
        print("\n[4] Handling cookie consent...")
        try:
            cookie_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Accept') or contains(text(), 'Allow') or contains(text(), 'Only Allow Essential') or contains(text(), 'Decline')]")
            if cookie_buttons:
                cookie_buttons[0].click()
                print("   Clicked cookie consent button")
                time.sleep(1)
            else:
                print("   No cookie consent found")
        except Exception as e:
            print(f"   Cookie handling: {e}")
        
        # Fill form
        print("\n[5] Filling signup form...")
        
        # Email
        print("   Entering email...")
        email_field = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.NAME, "emailOrPhone"))
        )
        for char in email:
            email_field.send_keys(char)
            time.sleep(random.uniform(0.03, 0.08))
        time.sleep(0.5)
        
        # Full Name
        print("   Entering full name...")
        fullname_field = driver.find_element(By.NAME, "fullName")
        for char in full_name:
            fullname_field.send_keys(char)
            time.sleep(random.uniform(0.03, 0.08))
        time.sleep(0.5)
        
        # Username
        print("   Entering username...")
        username_field = driver.find_element(By.NAME, "username")
        for char in username:
            username_field.send_keys(char)
            time.sleep(random.uniform(0.03, 0.08))
        time.sleep(0.5)
        
        # Password
        print("   Entering password...")
        password_field = driver.find_element(By.NAME, "password")
        for char in password:
            password_field.send_keys(char)
            time.sleep(random.uniform(0.03, 0.08))
        time.sleep(1)
        
        print("   Form filled!")
        
        # Screenshot before submit
        print("\n[6] Taking screenshot before submit...")
        driver.save_screenshot("d:\\fg\\screenshots\\before_submit.png")
        print("   Saved: before_submit.png")
        
        # Submit form
        print("\n[7] Submitting form...")
        submit_button = driver.find_element(By.XPATH, "//button[@type='submit']")
        driver.execute_script('arguments[0].scrollIntoView({behavior: "smooth", block: "center"});', submit_button)
        time.sleep(0.5)
        
        ActionChains(driver).move_to_element(submit_button).pause(0.5).click().perform()
        print("   Form submitted!")
        
        # Wait and check what happens
        print("\n[8] Waiting for response...")
        time.sleep(8)
        
        print(f"   Current URL: {driver.current_url}")
        
        # Screenshot after submit
        driver.save_screenshot("d:\\fg\\screenshots\\after_submit.png")
        print("   Saved: after_submit.png")
        
        # Check page content
        page_source = driver.page_source.lower()
        body_text = driver.find_element(By.TAG_NAME, 'body').text
        
        print("\n[9] Analyzing page state...")
        
        # Check for birthday page
        if 'birthday' in page_source or 'date of birth' in page_source:
            print("   *** BIRTHDAY PAGE DETECTED ***")
            driver.save_screenshot("d:\\fg\\screenshots\\birthday_page.png")
            print("   Saved: birthday_page.png")
            
            # Wait for birthday page to fully load
            print("   Waiting for birthday page to load fully...")
            time.sleep(3)
            
            # Handle birthday
            print("\n[10] Filling birthday...")
            current_year = dt.datetime.now().year
            birth_year = random.randint(current_year - 35, current_year - 18)  # 1991-2008
            birth_month = random.randint(1, 12)
            birth_day = random.randint(1, 28)
            
            month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                          'July', 'August', 'September', 'October', 'November', 'December']
            month_name = month_names[birth_month - 1]
            
            print(f"   Birthday: {month_name} {birth_day}, {birth_year}")
            
            # Wait for select elements to appear (they may load dynamically)
            try:
                WebDriverWait(driver, 10).until(
                    lambda d: len([s for s in d.find_elements(By.TAG_NAME, 'select') 
                                  if 'language' not in (s.get_attribute('aria-label') or '').lower()]) >= 3
                )
            except:
                print("   Timeout waiting for 3 select elements")
            
            # Find select elements
            selects = driver.find_elements(By.TAG_NAME, 'select')
            print(f"   Found {len(selects)} total select elements")
            
            # Debug: print info about each select
            for i, sel in enumerate(selects):
                aria = sel.get_attribute('aria-label') or ''
                title = sel.get_attribute('title') or ''
                opt_count = len(sel.find_elements(By.TAG_NAME, 'option'))
                print(f"     select[{i}]: aria='{aria}', title='{title}', options={opt_count}")
            
            birthday_selects = [s for s in selects if 'language' not in (s.get_attribute('aria-label') or '').lower()]
            print(f"   Birthday selects (after filter): {len(birthday_selects)}")
            
            birthday_filled = False
            
            if len(birthday_selects) >= 3:
                try:
                    # Month
                    print("   Selecting month...")
                    month_sel = Select(birthday_selects[0])
                    month_sel.select_by_visible_text(month_name)
                    time.sleep(0.5)
                    
                    # Day
                    print("   Selecting day...")
                    day_sel = Select(birthday_selects[1])
                    day_sel.select_by_visible_text(str(birth_day))
                    time.sleep(0.5)
                    
                    # Year
                    print("   Selecting year...")
                    year_sel = Select(birthday_selects[2])
                    year_sel.select_by_visible_text(str(birth_year))
                    time.sleep(0.5)
                    
                    birthday_filled = True
                    print("   Birthday filled via Select!")
                except Exception as e:
                    print(f"   Native Select method failed: {e}")
            
            # Method 2: Custom dropdown components (Instagram's newer UI)
            if not birthday_filled:
                print("   Trying custom dropdown method...")
                try:
                    # Look for clickable dropdown triggers by aria-label
                    month_dropdown = driver.find_elements(By.XPATH, "//*[contains(@aria-label, 'Month') or contains(@aria-label, 'month')]")
                    day_dropdown = driver.find_elements(By.XPATH, "//*[contains(@aria-label, 'Day') or contains(@aria-label, 'day')]")
                    year_dropdown = driver.find_elements(By.XPATH, "//*[contains(@aria-label, 'Year') or contains(@aria-label, 'year')]")
                    
                    print(f"   Found: Month={len(month_dropdown)}, Day={len(day_dropdown)}, Year={len(year_dropdown)}")
                    
                    if month_dropdown and day_dropdown and year_dropdown:
                        # Click month dropdown and select
                        print("   Clicking month dropdown...")
                        month_dropdown[0].click()
                        time.sleep(0.8)
                        month_option = WebDriverWait(driver, 5).until(
                            EC.element_to_be_clickable((By.XPATH, f"//*[text()='{month_name}']"))
                        )
                        month_option.click()
                        time.sleep(0.5)
                        print(f"   Selected month: {month_name}")
                        
                        # Click day dropdown and select
                        print("   Clicking day dropdown...")
                        day_dropdown[0].click()
                        time.sleep(0.8)
                        day_option = WebDriverWait(driver, 5).until(
                            EC.element_to_be_clickable((By.XPATH, f"//*[text()='{birth_day}']"))
                        )
                        day_option.click()
                        time.sleep(0.5)
                        print(f"   Selected day: {birth_day}")
                        
                        # Click year dropdown and select
                        print("   Clicking year dropdown...")
                        year_dropdown[0].click()
                        time.sleep(0.8)
                        year_option = WebDriverWait(driver, 5).until(
                            EC.element_to_be_clickable((By.XPATH, f"//*[text()='{birth_year}']"))
                        )
                        year_option.click()
                        time.sleep(0.5)
                        print(f"   Selected year: {birth_year}")
                        
                        birthday_filled = True
                        print("   Birthday filled via custom dropdown!")
                except Exception as e:
                    print(f"   Custom dropdown method failed: {e}")
            
            # Method 3: Find visible month text and click parent
            if not birthday_filled:
                print("   Trying text-based method...")
                try:
                    # Dump all spans for debugging
                    all_spans = driver.find_elements(By.TAG_NAME, 'span')
                    print(f"   Total spans on page: {len(all_spans)}")
                    
                    # Look for spans that might be displaying a month or number
                    month_text_found = []
                    for span in all_spans:
                        try:
                            text = span.text.strip()
                            if text in ['January', 'February', 'March', 'April', 'May', 'June', 
                                       'July', 'August', 'September', 'October', 'November', 'December',
                                       'Jan', 'Feb', 'Mar', 'Apr', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']:
                                month_text_found.append((span, text))
                                if len(month_text_found) <= 5:
                                    print(f"     Found month span: '{text}'")
                        except:
                            pass
                    
                    print(f"   Month text spans found: {len(month_text_found)}")
                    
                    if month_text_found:
                        # Try clicking on the found element or its parent
                        el, text = month_text_found[0]
                        if el.is_displayed():
                            try:
                                el.click()
                                time.sleep(0.5)
                                print(f"   Clicked on '{text}'")
                                driver.save_screenshot("d:\\fg\\screenshots\\after_month_click.png")
                                
                                # Look for the target month in dropdown
                                target = WebDriverWait(driver, 3).until(
                                    EC.element_to_be_clickable((By.XPATH, f"//*[text()='{month_name}']"))
                                )
                                target.click()
                                print(f"   Selected: {month_name}")
                                birthday_filled = True
                            except Exception as e:
                                print(f"   Click failed: {e}")
                                # Try parent
                                try:
                                    parent = el.find_element(By.XPATH, "..")
                                    parent.click()
                                    time.sleep(0.5)
                                    target = WebDriverWait(driver, 3).until(
                                        EC.element_to_be_clickable((By.XPATH, f"//*[text()='{month_name}']"))
                                    )
                                    target.click()
                                    birthday_filled = True
                                except Exception as e2:
                                    print(f"   Parent click also failed: {e2}")
                    else:
                        print("   No month text found in spans")
                        # Try looking at the page body text to understand structure
                        body = driver.find_element(By.TAG_NAME, 'body')
                        body_text = body.text
                        print(f"   Page text sample: {body_text[:500].replace(chr(10), ' | ')}")
                        
                except Exception as e:
                    print(f"   Text-based method failed: {e}")
            
            # Fallback: JavaScript method
            if not birthday_filled:
                print("   Trying JavaScript fallback...")
                try:
                    js_code = f"""
                        var selects = Array.from(document.querySelectorAll('select')).filter(s => 
                            !s.getAttribute('aria-label')?.toLowerCase().includes('language'));
                        console.log('Found selects:', selects.length);
                        if (selects.length >= 3) {{
                            // Month - try setting by value first, then index
                            selects[0].value = '{birth_month}';
                            selects[0].dispatchEvent(new Event('change', {{ bubbles: true }}));
                            
                            // Day
                            selects[1].value = '{birth_day}';
                            selects[1].dispatchEvent(new Event('change', {{ bubbles: true }}));
                            
                            // Year
                            selects[2].value = '{birth_year}';
                            selects[2].dispatchEvent(new Event('change', {{ bubbles: true }}));
                            
                            return 'success';
                        }} else {{
                            // Try finding by different criteria
                            var allSelects = document.querySelectorAll('select');
                            if (allSelects.length >= 3) {{
                                allSelects[0].value = '{birth_month}';
                                allSelects[0].dispatchEvent(new Event('change', {{ bubbles: true }}));
                                allSelects[1].value = '{birth_day}';
                                allSelects[1].dispatchEvent(new Event('change', {{ bubbles: true }}));
                                allSelects[2].value = '{birth_year}';
                                allSelects[2].dispatchEvent(new Event('change', {{ bubbles: true }}));
                                return 'success-all';
                            }}
                            return 'not-enough-selects:' + allSelects.length;
                        }}
                    """
                    result = driver.execute_script(js_code)
                    print(f"   JS result: {result}")
                    if 'success' in str(result):
                        birthday_filled = True
                except Exception as e:
                    print(f"   JS method failed: {e}")
            
            if birthday_filled:
                driver.save_screenshot("d:\\fg\\screenshots\\birthday_filled.png")
                print("   Saved: birthday_filled.png")
                
                # Click Next
                print("\n[11] Clicking Next button...")
                time.sleep(1)
                
                next_btn = None
                for selector in ["//button[contains(text(), 'Next')]", "//button[@type='button']"]:
                    try:
                        elements = driver.find_elements(By.XPATH, selector)
                        for elem in elements:
                            if elem.is_displayed() and ('next' in elem.text.lower() or elem.get_attribute('type') == 'button'):
                                next_btn = elem
                                break
                    except:
                        continue
                    if next_btn:
                        break
                
                if next_btn:
                    print(f"   Found Next button: {next_btn.text}")
                    next_btn.click()
                    print("   Clicked Next!")
                    time.sleep(5)
                else:
                    print("   No Next button found, trying to find any clickable button...")
                    buttons = driver.find_elements(By.TAG_NAME, 'button')
                    for btn in buttons:
                        print(f"     Button: {btn.text[:30] if btn.text else '(no text)'}")
                
                driver.save_screenshot("d:\\fg\\screenshots\\after_birthday.png")
                print("   Saved: after_birthday.png")
            else:
                print("   Could not fill birthday!")
        
        # Check for verification page
        elif 'confirmation code' in page_source or 'verify' in page_source:
            print("   *** VERIFICATION PAGE DETECTED ***")
            driver.save_screenshot("d:\\fg\\screenshots\\verification_page.png")
        
        # Check for error
        elif 'error' in page_source or 'try again' in page_source:
            print("   *** ERROR DETECTED ***")
            driver.save_screenshot("d:\\fg\\screenshots\\error_page.png")
        
        else:
            print("   Page state: Unknown")
            print(f"   Page snippet: {body_text[:500] if body_text else 'Empty'}")
        
        # Final state
        print("\n" + "=" * 60)
        print("TEST COMPLETE")
        print(f"Final URL: {driver.current_url}")
        print("=" * 60)
        
        # Keep browser open for 30 seconds for manual inspection
        print("\nBrowser will stay open for 30 seconds for inspection...")
        time.sleep(30)
        
    except Exception as e:
        print(f"\n*** ERROR: {e} ***")
        import traceback
        traceback.print_exc()
        if driver:
            driver.save_screenshot("d:\\fg\\screenshots\\error.png")
            print("   Saved error screenshot")
    
    finally:
        if driver:
            driver.quit()
            print("\nBrowser closed.")

if __name__ == "__main__":
    # Create screenshots directory
    import os
    os.makedirs("d:\\fg\\screenshots", exist_ok=True)
    main()
