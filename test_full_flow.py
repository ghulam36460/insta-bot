"""
Full Flow Test - Account Creation with all fixes
Tests: Submit button, Birthday handling, Verification code
"""

import time
import random
import datetime as dt
import hashlib
import sys
import re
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
import requests

fake = Faker()

def log(msg):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}")
    sys.stdout.flush()

def generate_username():
    base = random.choice(['photo', 'art', 'digital', 'creative', 'focus', 'lens', 'pixel', 'snap', 'capture'])
    md5_hash = hashlib.md5(str(time.time()).encode()).hexdigest()[:6]
    username = f"{base}.{fake.first_name().lower()}{md5_hash}"
    return username[:30]

class GuerrillaMailClient:
    def __init__(self):
        self.session = requests.Session()
        self.sid_token = None
        self.email = None
        
    def get_email(self):
        try:
            resp = self.session.get('https://api.guerrillamail.com/ajax.php?f=get_email_address', timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                self.email = data.get('email_addr')
                self.sid_token = data.get('sid_token')
                return self.email
        except Exception as e:
            log(f"Email error: {e}")
        return None
    
    def check_inbox(self):
        if not self.sid_token:
            return None
        try:
            url = f'https://api.guerrillamail.com/ajax.php?f=check_email&seq=1&sid_token={self.sid_token}'
            resp = self.session.get(url, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                for msg in data.get('list', []):
                    full_text = f"{msg.get('mail_subject', '')} {msg.get('mail_body', '')}"
                    for pattern in [r'\b(\d{6})\b', r'code[:\s]+(\d{6})', r'(\d{6})\s+is your']:
                        match = re.search(pattern, full_text, re.IGNORECASE)
                        if match:
                            return match.group(1)
        except:
            pass
        return None

def main():
    log("=" * 60)
    log("FULL FLOW TEST - Submit, Birthday, Verification")
    log("=" * 60)
    
    driver = None
    email_client = GuerrillaMailClient()
    
    try:
        log("\n[1] Setting up Chrome...")
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        log("Chrome ready!")
        
        log("\n[2] Generating credentials...")
        email = email_client.get_email() or f"test{int(time.time())}@guerrillamailblock.com"
        username = generate_username()
        password = f"Pass{random.randint(1000,9999)}!Xyz"
        full_name = fake.name()
        
        log(f"  Email: {email}")
        log(f"  Username: {username}")
        
        log("\n[3] Navigating to Instagram...")
        driver.get("https://www.instagram.com/accounts/emailsignup/")
        time.sleep(4)
        
        try:
            btns = driver.find_elements(By.XPATH, "//button[contains(text(), 'Accept') or contains(text(), 'Allow')]")
            if btns: btns[0].click()
        except: pass
        
        log("\n[4] Filling signup form...")
        email_field = WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.NAME, "emailOrPhone")))
        for char in email:
            email_field.send_keys(char)
            time.sleep(0.05)
        
        time.sleep(0.5)
        for char in full_name:
            driver.find_element(By.NAME, "fullName").send_keys(char)
            time.sleep(0.05)
        
        time.sleep(0.5)
        for char in username:
            driver.find_element(By.NAME, "username").send_keys(char)
            time.sleep(0.05)
        
        time.sleep(0.5)
        for char in password:
            driver.find_element(By.NAME, "password").send_keys(char)
            time.sleep(0.05)
        
        log("  Form filled!")
        time.sleep(1)
        
        log("\n[5] Submitting form...")
        submit_button = None
        for selector in ["//button[@type='submit']", "//button[contains(text(), 'Sign up')]"]:
            try:
                elements = driver.find_elements(By.XPATH, selector)
                for el in elements:
                    if el.is_displayed() and el.is_enabled():
                        submit_button = el
                        break
                if submit_button: break
            except: continue
        
        if submit_button:
            try:
                WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']")))
            except: pass
            driver.execute_script('arguments[0].scrollIntoView({block: "center"});', submit_button)
            time.sleep(0.5)
            ActionChains(driver).move_to_element(submit_button).pause(0.5).click().perform()
            log("  Submitted!")
        else:
            log("  ERROR: No submit button!")
            return
        
        time.sleep(6)
        
        log("\n[6] Checking for birthday page...")
        if 'birthday' in driver.page_source.lower():
            log("  Birthday page detected!")
            birth_year = random.randint(1990, 2005)
            birth_month = random.randint(1, 12)
            birth_day = random.randint(1, 28)
            month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                          'July', 'August', 'September', 'October', 'November', 'December']
            month_name = month_names[birth_month - 1]
            log(f"  Target: {month_name} {birth_day}, {birth_year}")
            
            time.sleep(2)
            selects = driver.find_elements(By.TAG_NAME, 'select')
            birthday_selects = [s for s in selects if 'language' not in (s.get_attribute('aria-label') or '').lower()]
            
            if len(birthday_selects) >= 3:
                try:
                    Select(birthday_selects[0]).select_by_visible_text(month_name)
                    time.sleep(0.3)
                    Select(birthday_selects[1]).select_by_visible_text(str(birth_day))
                    time.sleep(0.3)
                    Select(birthday_selects[2]).select_by_visible_text(str(birth_year))
                    log("  Birthday filled!")
                except Exception as e:
                    log(f"  Select failed: {e}")
            else:
                log("  Using keyboard method...")
                body = driver.find_element(By.TAG_NAME, 'body')
                for _ in range(3):
                    body.send_keys(Keys.TAB)
                    time.sleep(0.2)
                ActionChains(driver).send_keys(month_name[:3]).send_keys(Keys.TAB).send_keys(str(birth_day)).send_keys(Keys.TAB).send_keys(str(birth_year)).perform()
            
            time.sleep(1)
            log("  Looking for Next button...")
            next_btn = None
            for selector in ["//button[normalize-space(text())='Next']", "//div[@role='button' and normalize-space(text())='Next']"]:
                try:
                    for el in driver.find_elements(By.XPATH, selector):
                        if el.is_displayed() and 'facebook' not in el.text.lower():
                            next_btn = el
                            break
                    if next_btn: break
                except: continue
            
            if next_btn:
                ActionChains(driver).move_to_element(next_btn).pause(0.3).click().perform()
                log("  Clicked Next!")
            else:
                log("  Using Tab+Enter...")
                active = driver.switch_to.active_element
                for _ in range(3): active.send_keys(Keys.TAB); time.sleep(0.2)
                active.send_keys(Keys.ENTER)
            time.sleep(5)
        
        log("\n[7] Checking for verification...")
        time.sleep(3)
        page_source = driver.page_source.lower()
        
        if 'facebook.com' in driver.current_url:
            log("  WARNING: Facebook redirect!")
            driver.get("https://www.instagram.com/accounts/emailsignup/")
            time.sleep(3)
        elif any(x in page_source for x in ["confirm your email", "confirmation code", "verification code", "enter code"]):
            log("  Verification page detected!")
            
            verify_input = None
            try:
                verify_input = WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.NAME, "email_confirmation_code")))
            except:
                try:
                    verify_input = driver.find_element(By.XPATH, "//input[contains(@placeholder, 'code') or contains(@aria-label, 'code')]")
                except: pass
            
            if verify_input:
                log("  Waiting for code (will retry up to 5 times)...")
                code = None
                max_resend = 5
                
                for resend in range(max_resend):
                    log(f"  === Attempt {resend + 1}/{max_resend} ===")
                    
                    # Wait 60-90 seconds per attempt
                    wait_time = random.randint(60, 90)
                    start = time.time()
                    
                    while time.time() - start < wait_time:
                        elapsed = int(time.time() - start)
                        log(f"  Checking inbox... [{elapsed}s / {wait_time}s]")
                        code = email_client.check_inbox()
                        if code:
                            log(f"  CODE: {code}")
                            break
                        time.sleep(5)
                    
                    if code:
                        break
                    
                    # Try to resend
                    if resend < max_resend - 1:
                        log("  No code, trying to resend...")
                        resend_clicked = False
                        for sel in ["//button[contains(text(), 'Resend')]", "//a[contains(text(), 'Resend')]", "//*[contains(text(), 'Send again')]"]:
                            try:
                                for btn in driver.find_elements(By.XPATH, sel):
                                    if btn.is_displayed():
                                        btn.click()
                                        resend_clicked = True
                                        log(f"  Clicked resend: {btn.text}")
                                        time.sleep(3)
                                        break
                                if resend_clicked: break
                            except: continue
                        if not resend_clicked:
                            log("  No resend button found, waiting...")
                            time.sleep(10)
                
                if code:
                    verify_input.click()
                    verify_input.clear()
                    for digit in code:
                        verify_input.send_keys(digit)
                        time.sleep(0.2)
                    log("  Code entered!")
                    time.sleep(1)
                    
                    clicked = False
                    for sel in ["//button[normalize-space(text())='Confirm']", "//button[normalize-space(text())='Next']", "//button[@type='submit']"]:
                        try:
                            for btn in driver.find_elements(By.XPATH, sel):
                                if btn.is_displayed() and 'facebook' not in btn.text.lower():
                                    btn.click()
                                    clicked = True
                                    break
                            if clicked: break
                        except: continue
                    
                    if not clicked:
                        verify_input.send_keys(Keys.RETURN)
                    time.sleep(5)
        
        log("\n" + "=" * 60)
        log("TEST COMPLETE")
        log(f"Final URL: {driver.current_url}")
        log("=" * 60)
        log("\nBrowser open 60 seconds...")
        time.sleep(60)
        
    except Exception as e:
        log(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if driver: driver.quit()

if __name__ == "__main__":
    main()
