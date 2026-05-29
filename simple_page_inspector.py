"""
Simple Instagram Page Inspector - Just dump the page structure
"""

import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

def inspect_page(driver):
    """Dump basic page information"""

    print("\n=== Page Inspection ===")

    # Get page title and URL
    print(f"Title: {driver.title}")
    print(f"URL: {driver.current_url}")

    # Get page source length
    source = driver.page_source
    print(f"Page source length: {len(source)} characters")

    # Check for birthday-related text
    birthday_text = []
    if 'birthday' in source.lower():
        birthday_text.append('birthday')
    if 'month' in source.lower():
        birthday_text.append('month')
    if 'day' in source.lower():
        birthday_text.append('day')
    if 'year' in source.lower():
        birthday_text.append('year')

    print(f"Birthday-related text found: {birthday_text}")

    # Simple JavaScript to check if page is loaded
    try:
        ready_state = driver.execute_script("return document.readyState;")
        print(f"Document ready state: {ready_state}")
    except Exception as e:
        print(f"JavaScript error: {e}")

    # Save page source for analysis
    with open("d:\\fg\\page_inspection.html", "w", encoding="utf-8") as f:
        f.write(source)
    print("Page source saved to: page_inspection.html")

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
        time.sleep(5)

        print("\n" + "=" * 60)
        print("MANUAL STEP:")
        print("1. Fill the signup form manually (email, fullname, username, password)")
        print("2. STOP before clicking Sign up - let the birthday fields appear")
        print("3. Press Enter when birthday fields are visible")
        print("=" * 60)
        input()

        # Inspect the page
        inspect_page(driver)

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
    main()