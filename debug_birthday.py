"""
Debug Instagram Birthday Page Structure
"""

import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

def main():
    print("=" * 60)
    print("Instagram Page Structure Debugger")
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
        
        # Wait for birthday form  - use JS to analyze the page
        print("\n[3] Waiting - please manually navigate to the birthday page...")
        print("    (Fill the form manually and click Sign up)")
        print("    Press Enter when on the birthday page...")
        input()
        
        print("\n[4] Analyzing page structure...")
        
        # Get page HTML
        page_html = driver.page_source
        
        # Find all input elements
        print("\n--- INPUT ELEMENTS ---")
        inputs = driver.find_elements(By.TAG_NAME, 'input')
        for i, inp in enumerate(inputs):
            name = inp.get_attribute('name') or ''
            type_ = inp.get_attribute('type') or ''
            placeholder = inp.get_attribute('placeholder') or ''
            aria_label = inp.get_attribute('aria-label') or ''
            print(f"  [{i}] name={name}, type={type_}, placeholder={placeholder}, aria={aria_label}")
        
        # Find all select elements
        print("\n--- SELECT ELEMENTS ---")
        selects = driver.find_elements(By.TAG_NAME, 'select')
        for i, sel in enumerate(selects):
            name = sel.get_attribute('name') or ''
            aria_label = sel.get_attribute('aria-label') or ''
            title = sel.get_attribute('title') or ''
            options_count = len(sel.find_elements(By.TAG_NAME, 'option'))
            print(f"  [{i}] name={name}, aria={aria_label}, title={title}, options={options_count}")
            
            # Show first few options
            options = sel.find_elements(By.TAG_NAME, 'option')[:5]
            for opt in options:
                print(f"      - {opt.text} (value={opt.get_attribute('value')})")
        
        # Find all buttons
        print("\n--- BUTTON ELEMENTS ---")
        buttons = driver.find_elements(By.TAG_NAME, 'button')
        for i, btn in enumerate(buttons):
            text = btn.text[:30] if btn.text else ''
            type_ = btn.get_attribute('type') or ''
            disabled = btn.get_attribute('disabled')
            print(f"  [{i}] text={text}, type={type_}, disabled={disabled}")
        
        # Find div with role=button
        print("\n--- DIV role=button ---")
        div_buttons = driver.find_elements(By.XPATH, "//div[@role='button']")
        for i, div in enumerate(div_buttons):
            text = div.text[:30] if div.text else ''
            print(f"  [{i}] text={text}")
        
        # Find spans that might be dropdowns
        print("\n--- SPANS (potential custom dropdowns) ---")
        spans = driver.find_elements(By.XPATH, "//span[@role='button'] | //span[contains(@class, 'select')] | //span[@tabindex]")
        for i, span in enumerate(spans[:10]):
            text = span.text[:30] if span.text else ''
            role = span.get_attribute('role') or ''
            tabindex = span.get_attribute('tabindex') or ''
            print(f"  [{i}] text={text}, role={role}, tabindex={tabindex}")
        
        # Check for date picker
        print("\n--- DATE PICKER ELEMENTS ---")
        date_elements = driver.find_elements(By.XPATH, "//*[contains(@class, 'date') or contains(@class, 'picker') or contains(@class, 'calendar')]")
        for i, elem in enumerate(date_elements[:10]):
            tag = elem.tag_name
            classes = elem.get_attribute('class') or ''
            text = elem.text[:30] if elem.text else ''
            print(f"  [{i}] <{tag}> class={classes[:50]}, text={text}")
        
        # Check page body text for clues
        print("\n--- PAGE TEXT SNIPPET ---")
        body_text = driver.find_element(By.TAG_NAME, 'body').text
        print(body_text[:1000])
        
        # Save screenshot
        driver.save_screenshot("d:\\fg\\screenshots\\debug_birthday.png")
        print("\n[5] Screenshot saved: debug_birthday.png")
        
        # Keep browser open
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
