"""
Instagram Birthday Custom Dropdown Handler
Instagram uses custom dropdown components, not standard <select> elements
"""

import time
import random
import datetime as dt
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager

def main():
    print("=" * 60)
    print("Instagram Birthday Dropdown Debugger")
    print("=" * 60)
    
    driver = None
    try:
        # Setup Chrome
        print("\n[1] Setting up Chrome browser...")
        chrome_options = Options()
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        driver.set_page_load_timeout(60)
        driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        print("   Chrome launched!")
        
        # Navigate to signup
        print("\n[2] Navigating to Instagram signup...")
        driver.get("https://www.instagram.com/accounts/emailsignup/")
        time.sleep(5)
        
        print("\n[3] Manually fill the form and submit to get to birthday page")
        print("    Press Enter when you're on the birthday page...")
        input()
        
        print("\n[4] Analyzing birthday page structure...")
        
        # Save screenshot
        driver.save_screenshot("d:\\fg\\screenshots\\birthday_analysis.png")
        
        # Check what clickable elements exist
        print("\n--- Clickable Elements with 'Month', 'Day', 'Year' in aria-label ---")
        for keyword in ['month', 'day', 'year']:
            elements = driver.find_elements(By.XPATH, f"//*[contains(translate(@aria-label, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{keyword}')]")
            print(f"\n{keyword.upper()}:")
            for i, el in enumerate(elements[:5]):
                tag = el.tag_name
                aria = el.get_attribute('aria-label') or ''
                role = el.get_attribute('role') or ''
                text = el.text[:50] if el.text else ''
                print(f"  [{i}] <{tag}> aria='{aria}', role='{role}', text='{text}'")
        
        # Check for any combobox or listbox
        print("\n--- Combobox/Listbox Elements ---")
        for role in ['combobox', 'listbox', 'spinbutton', 'button']:
            elements = driver.find_elements(By.XPATH, f"//*[@role='{role}']")
            if elements:
                print(f"\nRole={role}: Found {len(elements)}")
                for i, el in enumerate(elements[:5]):
                    tag = el.tag_name
                    aria = el.get_attribute('aria-label') or ''
                    text = el.text[:30] if el.text else ''
                    print(f"  [{i}] <{tag}> aria='{aria}', text='{text}'")
        
        # Check for input elements (could be date inputs)
        print("\n--- Input Elements ---")
        inputs = driver.find_elements(By.TAG_NAME, 'input')
        for i, inp in enumerate(inputs):
            type_ = inp.get_attribute('type') or ''
            name = inp.get_attribute('name') or ''
            aria = inp.get_attribute('aria-label') or ''
            placeholder = inp.get_attribute('placeholder') or ''
            print(f"  [{i}] type={type_}, name={name}, aria='{aria}', placeholder='{placeholder}'")
        
        # Check for divs with specific attributes
        print("\n--- Clickable div/span with text January-December or 1-31 ---")
        # Look for month names
        for month in ['January', 'February', 'March']:
            elements = driver.find_elements(By.XPATH, f"//*[text()='{month}' or contains(text(), '{month}')]")
            if elements:
                print(f"  Found '{month}': {len(elements)} elements")
                el = elements[0]
                parent = el.find_element(By.XPATH, "..")
                grandparent = parent.find_element(By.XPATH, "..")
                print(f"    Element: <{el.tag_name}> text='{el.text[:30]}'")
                print(f"    Parent: <{parent.tag_name}> role='{parent.get_attribute('role')}'")
                print(f"    Grandparent: <{grandparent.tag_name}> role='{grandparent.get_attribute('role')}'")
        
        # Use JavaScript to find all interactive birthday elements
        print("\n--- JavaScript Analysis ---")
        js_result = driver.execute_script("""
            var results = [];
            
            // Find elements with role=button that might be dropdowns
            var buttons = document.querySelectorAll('[role="button"]');
            results.push('Role=button elements: ' + buttons.length);
            
            // Look for elements containing "Month" in aria-label
            var monthElements = document.querySelectorAll('[aria-label*="Month"], [aria-label*="month"]');
            results.push('Month aria-label elements: ' + monthElements.length);
            for (var i = 0; i < monthElements.length; i++) {
                results.push('  Month[' + i + ']: tag=' + monthElements[i].tagName + 
                    ', aria=' + monthElements[i].getAttribute('aria-label') +
                    ', role=' + monthElements[i].getAttribute('role') +
                    ', text=' + (monthElements[i].textContent || '').substring(0, 30));
            }
            
            // Look for span/div that contains month names and are clickable
            var allSpans = document.querySelectorAll('span');
            var clickableMonths = [];
            allSpans.forEach(function(span) {
                var text = (span.textContent || '').trim();
                if (['January', 'February', 'March', 'April', 'May', 'June', 
                     'July', 'August', 'September', 'October', 'November', 'December'].includes(text)) {
                    clickableMonths.push({tag: span.tagName, text: text, parent: span.parentElement.tagName, 
                        parentRole: span.parentElement.getAttribute('role')});
                }
            });
            results.push('Month text spans: ' + JSON.stringify(clickableMonths));
            
            return results.join('\\n');
        """)
        print(js_result)
        
        # Check the actual visible page text
        print("\n--- Visible Text on Page ---")
        body = driver.find_element(By.TAG_NAME, 'body')
        print(body.text[:1500])
        
        # Try to find the birthday form container
        print("\n--- Looking for Birthday Form Container ---")
        containers = driver.find_elements(By.XPATH, "//div[contains(., 'Birthday') or contains(., 'birthday')]")
        print(f"Found {len(containers)} containers with 'Birthday'")
        
        # Look for any element containing month text that's clickable
        print("\n--- Try clicking on January to see dropdown ---")
        jan_elements = driver.find_elements(By.XPATH, "//*[text()='January' or normalize-space()='January']")
        print(f"Found {len(jan_elements)} elements with text 'January'")
        
        for i, el in enumerate(jan_elements[:3]):
            print(f"  [{i}] <{el.tag_name}> clickable={el.is_displayed() and el.is_enabled()}")
            if i == 0 and el.is_displayed():
                # Try clicking
                try:
                    print("    Attempting click...")
                    el.click()
                    time.sleep(1)
                    driver.save_screenshot(f"d:\\fg\\screenshots\\after_jan_click.png")
                    print("    Clicked! Screenshot saved.")
                except Exception as e:
                    print(f"    Click failed: {e}")
        
        print("\nBrowser staying open for inspection. Press Enter to close...")
        input()
        
    except Exception as e:
        print(f"\n*** ERROR: {e} ***")
        import traceback
        traceback.print_exc()
    
    finally:
        if driver:
            driver.quit()
            print("\nBrowser closed.")

if __name__ == "__main__":
    import os
    os.makedirs("d:\\fg\\screenshots", exist_ok=True)
    main()
