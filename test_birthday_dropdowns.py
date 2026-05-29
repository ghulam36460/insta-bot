"""
Instagram Birthday Dropdown Test - Direct JavaScript approach
Tests different methods to interact with Instagram's custom birthday dropdowns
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
from webdriver_manager.chrome import ChromeDriverManager

def test_birthday_dropdowns(driver, month, day, year):
    """
    Test different JavaScript approaches to fill Instagram's custom birthday dropdowns
    """

    month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                   'July', 'August', 'September', 'October', 'November', 'December']
    target_month = month_names[month - 1]

    # Method 1: Find clickable spans/divs with Month/Day/Year text and click them
    js_method_1 = f"""
    (function() {{
        var results = {{found: 0, clicked: 0, errors: []}};

        try {{
            // Find all clickable elements
            var elements = document.querySelectorAll('span, div, button');

            for (var el of elements) {{
                var text = el.textContent || '';
                text = text.trim();

                // Look for Month/Day/Year labels
                if (text === 'Month' || text === 'Day' || text === 'Year') {{
                    results.found++;
                    console.log('Found label:', text);

                    // Try to click the element
                    try {{
                        el.click();
                        results.clicked++;
                        console.log('Clicked:', text);
                    }} catch (e) {{
                        results.errors.push('Click failed for ' + text + ': ' + e.message);
                    }}
                }}
            }}

        }} catch (e) {{
            results.errors.push('Method 1 error: ' + e.message);
        }}

        return results;
    }})();
    """

    # Method 2: Find elements with specific classes/attributes that indicate dropdowns
    js_method_2 = f"""
    (function() {{
        var results = {{dropdowns: [], options: []}};

        try {{
            // Look for elements with aria-haspopup or role attributes
            var dropdowns = document.querySelectorAll('[aria-haspopup], [role="combobox"], [role="listbox"]');
            results.dropdowns = Array.from(dropdowns).map(d => ({{
                tag: d.tagName,
                role: d.getAttribute('role'),
                label: d.getAttribute('aria-label'),
                text: d.textContent.substring(0, 50)
            }}));

            // Look for option-like elements
            var options = document.querySelectorAll('[role="option"], [data-value]');
            results.options = Array.from(options).map(o => ({{
                tag: o.tagName,
                role: o.getAttribute('role'),
                value: o.getAttribute('data-value'),
                text: o.textContent.trim()
            }}));

        }} catch (e) {{
            results.error = e.message;
        }}

        return results;
    }})();
    """

    # Method 3: Direct interaction with React-like components
    js_method_3 = f"""
    (function() {{
        var results = {{reactElements: [], inputs: []}};

        try {{
            // Find input elements that might be hidden
            var inputs = document.querySelectorAll('input[type="hidden"], input[aria-hidden]');
            results.inputs = Array.from(inputs).map(i => ({{
                name: i.name,
                value: i.value,
                type: i.type,
                aria: i.getAttribute('aria-label')
            }}));

            // Try to find React internal props
            var allElements = document.querySelectorAll('*');
            var reactElements = [];

            for (var el of allElements) {{
                if (el._reactInternalInstance || el._reactInternals) {{
                    reactElements.push({{
                        tag: el.tagName,
                        class: el.className,
                        text: el.textContent.substring(0, 30)
                    }});
                }}
            }}

            results.reactElements = reactElements.slice(0, 10); // Limit results

        }} catch (e) {{
            results.error = e.message;
        }}

        return results;
    }})();
    """

    # Method 4: Simulate user interaction sequence
    js_method_4 = f"""
    (function() {{
        var results = {{sequence: [], success: false}};

        try {{
            // Step 1: Find the Month dropdown trigger
            var monthTrigger = null;
            var elements = document.querySelectorAll('span, div, button');

            for (var el of elements) {{
                if (el.textContent && el.textContent.trim() === 'Month') {{
                    monthTrigger = el;
                    break;
                }}
            }}

            if (monthTrigger) {{
                results.sequence.push('Found month trigger');
                monthTrigger.click();
                results.sequence.push('Clicked month trigger');

                // Wait a bit and look for options
                setTimeout(function() {{
                    var options = document.querySelectorAll('[role="option"], span, div');
                    var targetOption = null;

                    for (var opt of options) {{
                        if (opt.textContent && opt.textContent.trim() === '{target_month}') {{
                            targetOption = opt;
                            break;
                        }}
                    }}

                    if (targetOption) {{
                        results.sequence.push('Found target month option');
                        targetOption.click();
                        results.sequence.push('Clicked target month');
                        results.success = true;
                    }} else {{
                        results.sequence.push('Target month option not found');
                    }}
                }}, 1000);
            }} else {{
                results.sequence.push('Month trigger not found');
            }}

        }} catch (e) {{
            results.error = e.message;
        }}

        return results;
    }})();
    """

    print("\n=== Testing Birthday Dropdown Methods ===")

    # Run Method 1
    print("\n[1] Method 1: Click Month/Day/Year labels")
    try:
        result1 = driver.execute_script(js_method_1)
        print(f"   Found: {result1['found']}, Clicked: {result1['clicked']}")
        if result1['errors']:
            print(f"   Errors: {result1['errors']}")
    except Exception as e:
        print(f"   Error: {e}")

    time.sleep(2)

    # Run Method 2
    print("\n[2] Method 2: Find dropdown elements")
    try:
        result2 = driver.execute_script(js_method_2)
        print(f"   Dropdowns found: {len(result2['dropdowns'])}")
        for i, dd in enumerate(result2['dropdowns'][:3]):
            print(f"     {i+1}. {dd['tag']} {dd['role']} - {dd['text'][:30]}...")
        print(f"   Options found: {len(result2['options'])}")
        for i, opt in enumerate(result2['options'][:5]):
            print(f"     {i+1}. {opt['text']}")
    except Exception as e:
        print(f"   Error: {e}")

    # Run Method 3
    print("\n[3] Method 3: React elements and hidden inputs")
    try:
        result3 = driver.execute_script(js_method_3)
        print(f"   Hidden inputs: {len(result3['inputs'])}")
        for inp in result3['inputs']:
            if 'birth' in (inp['name'] or '').lower() or 'date' in (inp['name'] or '').lower():
                print(f"     Birthday input: {inp}")
        print(f"   React elements: {len(result3['reactElements'])}")
    except Exception as e:
        print(f"   Error: {e}")

    # Run Method 4
    print("\n[4] Method 4: Sequential interaction")
    try:
        result4 = driver.execute_script(js_method_4)
        print(f"   Sequence: {result4['sequence']}")
        print(f"   Success: {result4['success']}")
    except Exception as e:
        print(f"   Error: {e}")

    time.sleep(3)

def main():
    print("=" * 60)
    print("Instagram Birthday Dropdown Test")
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

        print("\n" + "=" * 60)
        print("MANUAL STEP:")
        print("1. Fill the signup form manually (email, fullname, username, password)")
        print("2. STOP before clicking Sign up - let the birthday fields appear")
        print("3. Press Enter when birthday fields are visible")
        print("=" * 60)
        input()

        print("\n[3] Testing birthday dropdown interactions...")

        # Generate birthday
        current_year = dt.datetime.now().year
        birth_year = random.randint(current_year - 35, current_year - 18)
        birth_month = random.randint(1, 12)
        birth_day = random.randint(1, 28)

        print(f"   Target birthday: {birth_month}/{birth_day}/{birth_year}")

        # Save screenshot before
        driver.save_screenshot("d:\\fg\\screenshots\\before_birthday_test.png")

        # Test the dropdown methods
        test_birthday_dropdowns(driver, birth_month, birth_day, birth_year)

        # Save screenshot after
        driver.save_screenshot("d:\\fg\\screenshots\\after_birthday_test.png")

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