"""
Manual Page Inspector for Instagram Birthday Page
Opens the browser and lets you manually navigate to birthday page, then dumps all elements
"""

import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager

def dump_page_elements(driver, output_file="d:\\fg\\page_dump.txt"):
    """Dump all relevant elements from the page"""
    
    results = []
    results.append("=" * 80)
    results.append("PAGE ELEMENT DUMP")
    results.append(f"URL: {driver.current_url}")
    results.append("=" * 80)
    
    # 1. All elements with tabindex
    results.append("\n--- ELEMENTS WITH TABINDEX ---")
    tabindex_elems = driver.find_elements(By.XPATH, "//*[@tabindex]")
    for i, el in enumerate(tabindex_elems[:30]):
        try:
            tag = el.tag_name
            tabindex = el.get_attribute('tabindex')
            role = el.get_attribute('role') or ''
            aria = el.get_attribute('aria-label') or ''
            text = el.text[:40].replace('\n', ' ') if el.text else ''
            results.append(f"  [{i}] <{tag}> tabindex={tabindex}, role='{role}', aria='{aria}', text='{text}'")
        except:
            pass
    
    # 2. All title elements (Instagram uses these for birthday)
    results.append("\n--- ELEMENTS WITH TITLE ATTRIBUTE ---")
    title_elems = driver.find_elements(By.XPATH, "//*[@title]")
    for i, el in enumerate(title_elems[:20]):
        try:
            tag = el.tag_name
            title = el.get_attribute('title') or ''
            text = el.text[:30].replace('\n', ' ') if el.text else ''
            results.append(f"  [{i}] <{tag}> title='{title}', text='{text}'")
        except:
            pass
    
    # 3. All spans with specific text
    results.append("\n--- SPANS CONTAINING MONTH/DAY/YEAR TEXT ---")
    for search in ['January', 'February', 'Month', 'Day', 'Year', '2025', '2024', '2023', '21', '22']:
        elements = driver.find_elements(By.XPATH, f"//*[contains(text(), '{search}')]")
        if elements:
            results.append(f"\n  Contains '{search}': {len(elements)} elements")
            for i, el in enumerate(elements[:5]):
                try:
                    tag = el.tag_name
                    text = el.text[:50].replace('\n', ' ') if el.text else ''
                    parent_tag = el.find_element(By.XPATH, "..").tag_name
                    parent_role = el.find_element(By.XPATH, "..").get_attribute('role') or ''
                    results.append(f"    [{i}] <{tag}> text='{text}' | parent: <{parent_tag}> role='{parent_role}'")
                except:
                    pass
    
    # 4. All div/span with role=button
    results.append("\n--- DIV/SPAN WITH ROLE=BUTTON ---")
    btn_elems = driver.find_elements(By.XPATH, "//div[@role='button'] | //span[@role='button']")
    for i, el in enumerate(btn_elems[:20]):
        try:
            tag = el.tag_name
            aria = el.get_attribute('aria-label') or ''
            text = el.text[:40].replace('\n', ' ') if el.text else ''
            results.append(f"  [{i}] <{tag}> aria='{aria}', text='{text}'")
        except:
            pass
    
    # 5. All aria-haspopup elements (dropdowns)
    results.append("\n--- ELEMENTS WITH aria-haspopup ---")
    popup_elems = driver.find_elements(By.XPATH, "//*[@aria-haspopup]")
    for i, el in enumerate(popup_elems[:15]):
        try:
            tag = el.tag_name
            haspopup = el.get_attribute('aria-haspopup') or ''
            aria = el.get_attribute('aria-label') or ''
            text = el.text[:30].replace('\n', ' ') if el.text else ''
            results.append(f"  [{i}] <{tag}> haspopup='{haspopup}', aria='{aria}', text='{text}'")
        except:
            pass
    
    # 6. All form/input elements
    results.append("\n--- FORM AND INPUT ELEMENTS ---")
    forms = driver.find_elements(By.TAG_NAME, 'form')
    results.append(f"  Forms found: {len(forms)}")
    inputs = driver.find_elements(By.TAG_NAME, 'input')
    for i, inp in enumerate(inputs[:15]):
        try:
            type_ = inp.get_attribute('type') or ''
            name = inp.get_attribute('name') or ''
            aria = inp.get_attribute('aria-label') or ''
            results.append(f"  [{i}] <input> type={type_}, name={name}, aria='{aria}'")
        except:
            pass
    
    # 7. Check for specific Instagram birthday element patterns
    results.append("\n--- INSTAGRAM BIRTHDAY PATTERNS ---")
    # Pattern 1: spans in div with specific classes
    birthday_divs = driver.find_elements(By.XPATH, "//div[contains(@class, 'x1lliihq')]//span")
    results.append(f"  Spans in x1lliihq divs: {len(birthday_divs)}")
    
    # Pattern 2: Look for elements that might be dropdowns by their structure
    results.append("\n--- POTENTIAL DROPDOWN TRIGGERS (clickable with nested text) ---")
    clickables = driver.find_elements(By.XPATH, "//span[@role='button'] | //div[contains(@class, 'x')]//span[text()]")
    for i, el in enumerate(clickables[:30]):
        try:
            tag = el.tag_name
            text = el.text[:30].replace('\n', ' ') if el.text else ''
            clickable = el.is_enabled() and el.is_displayed()
            if text and clickable:
                results.append(f"  [{i}] <{tag}> text='{text}'")
        except:
            pass
    
    # Save to file
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(results))
    
    print(f"\nDump saved to: {output_file}")
    print("\nFirst 100 lines of dump:")
    print('\n'.join(results[:100]))

def main():
    print("=" * 60)
    print("Instagram Page Inspector")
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
        time.sleep(3)
        print(f"   Current URL: {driver.current_url}")
        
        print("\n" + "=" * 60)
        print("MANUAL STEP REQUIRED:")
        print("1. Fill in the signup form manually (email, name, username, password)")
        print("2. Click 'Sign up' / 'Next' to get to the birthday page")
        print("3. Once on birthday page, come back here and press Enter")
        print("=" * 60)
        input("\nPress Enter when you're on the BIRTHDAY page...")
        
        print("\n[3] Dumping page elements...")
        dump_page_elements(driver)
        
        # Take screenshot
        driver.save_screenshot("d:\\fg\\screenshots\\inspector_birthday.png")
        print("\n[4] Screenshot saved: inspector_birthday.png")
        
        # Get raw HTML
        print("\n[5] Saving page HTML...")
        with open("d:\\fg\\birthday_page.html", 'w', encoding='utf-8') as f:
            f.write(driver.page_source)
        print("   Saved: birthday_page.html")
        
        print("\n" + "=" * 60)
        print("INSPECTION COMPLETE")
        print("Check: d:\\fg\\page_dump.txt for element analysis")
        print("Check: d:\\fg\\birthday_page.html for raw HTML")
        print("=" * 60)
        
        print("\nBrowser staying open. Press Enter to close...")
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
