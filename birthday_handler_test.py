"""
Instagram Birthday Handler - Uses JavaScript injection to handle the birthday form
This handles Instagram's custom styled birthday dropdowns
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
from webdriver_manager.chrome import ChromeDriverManager

def fill_birthday_via_js(driver, month, day, year):
    """
    Use JavaScript to find and fill the birthday form.
    Instagram uses styled select elements that may be difficult to interact with via Selenium.
    """
    
    # Method 1: Try to find hidden/styled select elements and set their values
    js_select_method = f"""
    (function() {{
        // Find all select elements (including hidden/styled ones)
        var selects = document.querySelectorAll('select');
        console.log('Total selects found:', selects.length);
        
        // Filter out language selector
        var birthdaySelects = Array.from(selects).filter(s => {{
            var aria = s.getAttribute('aria-label') || '';
            return !aria.toLowerCase().includes('language');
        }});
        
        console.log('Birthday selects:', birthdaySelects.length);
        
        if (birthdaySelects.length >= 3) {{
            // Month
            birthdaySelects[0].value = '{month}';
            birthdaySelects[0].dispatchEvent(new Event('change', {{bubbles: true}}));
            
            // Day  
            birthdaySelects[1].value = '{day}';
            birthdaySelects[1].dispatchEvent(new Event('change', {{bubbles: true}}));
            
            // Year
            birthdaySelects[2].value = '{year}';
            birthdaySelects[2].dispatchEvent(new Event('change', {{bubbles: true}}));
            
            return 'success-select';
        }}
        
        return 'no-selects:' + selects.length;
    }})();
    """
    
    # Method 2: Click on visible month/day/year containers
    js_click_method = f"""
    (function() {{
        var months = ['January', 'February', 'March', 'April', 'May', 'June', 
                      'July', 'August', 'September', 'October', 'November', 'December'];
        var targetMonth = months[{month - 1}];
        
        // Find all clickable elements
        var clickables = document.querySelectorAll('span, div, button');
        var monthFound = false;
        var dayFound = false;
        var yearFound = false;
        
        for (var el of clickables) {{
            var text = el.textContent || '';
            
            // Look for current month display
            if (!monthFound && months.includes(text.trim())) {{
                el.click();
                monthFound = true;
                console.log('Clicked month:', text);
            }}
            
            // Look for current day display (numbers 1-31)
            var dayNum = parseInt(text.trim());
            if (!dayFound && dayNum >= 1 && dayNum <= 31 && text.trim().length <= 2) {{
                // This might be a day
            }}
            
            // Look for year (2000-2025 range)
            var yearNum = parseInt(text.trim());
            if (!yearFound && yearNum >= 1950 && yearNum <= 2030) {{
                console.log('Found year element:', text);
            }}
        }}
        
        return 'click-method-complete';
    }})();
    """
    
    # Method 3: Find span elements with title attribute (Instagram uses this pattern)
    js_title_method = f"""
    (function() {{
        // Instagram often uses span elements with title attributes for birthday
        var spans = document.querySelectorAll('span[title], div[title]');
        console.log('Elements with title:', spans.length);
        
        for (var el of spans) {{
            var title = el.getAttribute('title');
            console.log('Title element:', title, el.textContent);
        }}
        
        // Try finding by aria-haspopup (dropdown triggers)
        var dropdowns = document.querySelectorAll('[aria-haspopup]');
        console.log('Dropdown triggers:', dropdowns.length);
        
        for (var dd of dropdowns) {{
            console.log('Dropdown:', dd.getAttribute('aria-label'), dd.textContent);
        }}
        
        return 'title-scan-complete';
    }})();
    """
    
    # Method 4: React state manipulation (Instagram is built with React)
    js_react_method = f"""
    (function() {{
        // Try to find React fiber and set values directly
        var root = document.querySelector('#react-root') || document.querySelector('[id*="root"]');
        if (root && root._reactRootContainer) {{
            console.log('Found React root');
        }}
        
        // Alternative: Dispatch synthetic events that React will handle
        var inputs = document.querySelectorAll('input');
        for (var inp of inputs) {{
            console.log('Input:', inp.type, inp.name, inp.placeholder, inp.value);
        }}
        
        return 'react-scan-complete';
    }})();
    """
    
    # Method 5: Simulate keyboard navigation
    js_keyboard_method = f"""
    (function() {{
        // Focus the body and try tab navigation
        document.body.focus();
        
        // Find anything that looks like a birthday field by checking nearby text
        var allText = document.body.innerText;
        var birthdayIdx = allText.toLowerCase().indexOf('birthday');
        
        return 'Found birthday at index: ' + birthdayIdx + ' | Text sample: ' + allText.substring(Math.max(0, birthdayIdx-50), Math.min(allText.length, birthdayIdx+200));
    }})();
    """
    
    results = []
    
    # Run all methods
    result1 = driver.execute_script(js_select_method)
    results.append(f"Select method: {result1}")
    
    if 'success' in str(result1):
        return True, results
    
    result5 = driver.execute_script(js_keyboard_method)
    results.append(f"Keyboard method: {result5}")
    
    result3 = driver.execute_script(js_title_method)
    results.append(f"Title method: {result3}")
    
    result4 = driver.execute_script(js_react_method)
    results.append(f"React method: {result4}")
    
    return False, results

def main():
    print("=" * 60)
    print("Instagram Birthday Handler Test")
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
        
        print("\n" + "=" * 60)
        print("MANUAL STEP:")
        print("1. Fill the signup form manually")
        print("2. Click Sign up to get to birthday page")
        print("3. Press Enter when on birthday page")
        print("=" * 60)
        input()
        
        print("\n[3] Attempting to fill birthday...")
        
        # Generate birthday
        current_year = dt.datetime.now().year
        birth_year = random.randint(current_year - 35, current_year - 18)
        birth_month = random.randint(1, 12)
        birth_day = random.randint(1, 28)
        
        print(f"   Target birthday: {birth_month}/{birth_day}/{birth_year}")
        
        # Save screenshot
        driver.save_screenshot("d:\\fg\\screenshots\\before_birthday_fill.png")
        
        # Try JavaScript methods
        success, results = fill_birthday_via_js(driver, birth_month, birth_day, birth_year)
        
        print("\n[4] Results:")
        for r in results:
            print(f"   {r}")
        
        if success:
            print("\n   *** SUCCESS! Birthday filled ***")
        else:
            print("\n   Birthday filling failed - need to analyze page structure")
            
            # Dump page HTML for analysis
            print("\n[5] Dumping page HTML...")
            with open("d:\\fg\\birthday_page.html", "w", encoding="utf-8") as f:
                f.write(driver.page_source)
            print("   Saved: birthday_page.html")
            
            # Dump console logs
            logs = driver.get_log('browser')
            print("\n[6] Browser console logs:")
            for log in logs[-20:]:
                print(f"   {log}")
        
        driver.save_screenshot("d:\\fg\\screenshots\\after_birthday_fill.png")
        
        print("\nBrowser staying open. Press Enter to close...")
        input()
        
    except Exception as e:
        print(f"\n*** ERROR: {e} ***")
        import traceback
        traceback.print_exc()
    
    finally:
        if driver:
            try:
                driver.quit()
            except:
                pass
            print("\nBrowser closed.")

if __name__ == "__main__":
    import os
    os.makedirs("d:\\fg\\screenshots", exist_ok=True)
    main()
