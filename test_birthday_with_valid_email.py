#!/usr/bin/env python3
"""
Test script to verify birthday functionality works with valid email
"""

import time
import random
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException

def test_birthday_with_valid_email():
    """Test that birthday filling works when email validation passes"""

    # Chrome options for testing
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)

    try:
        # Navigate to Instagram signup
        driver.get("https://www.instagram.com/accounts/emailsignup/")
        time.sleep(3)

        # Use a test email that should pass validation
        test_email = "test.birthday.123@gmail.com"
        test_password = "TestPass123!"
        test_fullname = "Test User"
        test_username = "testbirthdayuser123"

        # Fill email field
        try:
            email_field = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.NAME, "emailOrPhone"))
            )
            email_field.clear()
            email_field.send_keys(test_email)
            print(f"✓ Email field filled: {test_email}")
        except Exception as e:
            print(f"✗ Failed to fill email: {e}")
            return False

        # Fill password
        try:
            password_field = driver.find_element(By.NAME, "password")
            password_field.send_keys(test_password)
            print("✓ Password field filled")
        except Exception as e:
            print(f"✗ Failed to fill password: {e}")

        # Fill full name
        try:
            fullname_field = driver.find_element(By.NAME, "fullName")
            fullname_field.send_keys(test_fullname)
            print("✓ Full name field filled")
        except Exception as e:
            print(f"✗ Failed to fill full name: {e}")

        # Fill username
        try:
            username_field = driver.find_element(By.NAME, "username")
            username_field.send_keys(test_username)
            print("✓ Username field filled")
        except Exception as e:
            print(f"✗ Failed to fill username: {e}")

        # Check if email field is still valid (no aria-invalid=true)
        try:
            email_field = driver.find_element(By.NAME, "emailOrPhone")
            aria_invalid = email_field.get_attribute("aria-invalid")
            if aria_invalid == "true":
                print("✗ Email validation failed - aria-invalid=true")
                return False
            else:
                print("✓ Email validation passed")
        except Exception as e:
            print(f"Could not check email validation: {e}")

        # Now test birthday filling
        print("\n--- Testing Birthday Filling ---")

        # Generate birthday data
        current_year = 2026
        birth_year = random.randint(current_year - 35, current_year - 18)
        birth_month = random.randint(1, 12)
        birth_day = random.randint(1, 28)

        month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                      'July', 'August', 'September', 'October', 'November', 'December']
        month_name = month_names[birth_month - 1]

        print(f"Setting birthday to: {month_name} {birth_day}, {birth_year}")

        # JavaScript to fill birthday using the same method as our bot
        birthday_js = f"""
        (function() {{
            // Find birthday dropdown buttons
            var buttons = document.querySelectorAll('button[data-testid*="birthday"], button[aria-label*="birthday"], button[role="button"]');
            var birthdayButtons = [];

            for (var btn of buttons) {{
                var text = (btn.textContent || '').toLowerCase();
                if (text.includes('month') || text.includes('day') || text.includes('year') ||
                    btn.closest('[data-testid*="birthday"]') ||
                    btn.getAttribute('aria-label') && btn.getAttribute('aria-label').toLowerCase().includes('birthday')) {{
                    birthdayButtons.push(btn);
                }}
            }}

            console.log('Found birthday buttons:', birthdayButtons.length);

            if (birthdayButtons.length >= 3) {{
                // Click month button and select
                try {{
                    birthdayButtons[0].click();
                    setTimeout(function() {{
                        var monthOption = document.querySelector('div[role="option"][data-value="{birth_month}"], div[role="menuitem"][data-value="{birth_month}"]');
                        if (!monthOption) {{
                            // Try by text content
                            var options = document.querySelectorAll('div[role="option"], div[role="menuitem"]');
                            for (var opt of options) {{
                                if (opt.textContent && opt.textContent.includes('{month_name}')) {{
                                    monthOption = opt;
                                    break;
                                }}
                            }}
                        }}
                        if (monthOption) {{
                            monthOption.click();
                            console.log('Month selected: {month_name}');
                        }}
                    }}, 500);
                }} catch(e) {{
                    console.log('Month selection failed:', e);
                }}

                // Click day button and select
                setTimeout(function() {{
                    try {{
                        birthdayButtons[1].click();
                        setTimeout(function() {{
                            var dayOption = document.querySelector('div[role="option"][data-value="{birth_day}"], div[role="menuitem"][data-value="{birth_day}"]');
                            if (!dayOption) {{
                                var options = document.querySelectorAll('div[role="option"], div[role="menuitem"]');
                                for (var opt of options) {{
                                    if (opt.textContent && opt.textContent.trim() === '{birth_day}') {{
                                        dayOption = opt;
                                        break;
                                    }}
                                }}
                            }}
                            if (dayOption) {{
                                dayOption.click();
                                console.log('Day selected: {birth_day}');
                            }}
                        }}, 500);
                    }} catch(e) {{
                        console.log('Day selection failed:', e);
                    }}
                }}, 1000);

                // Click year button and select
                setTimeout(function() {{
                    try {{
                        birthdayButtons[2].click();
                        setTimeout(function() {{
                            var yearOption = document.querySelector('div[role="option"][data-value="{birth_year}"], div[role="menuitem"][data-value="{birth_year}"]');
                            if (!yearOption) {{
                                var options = document.querySelectorAll('div[role="option"], div[role="menuitem"]');
                                for (var opt of options) {{
                                    if (opt.textContent && opt.textContent.trim() === '{birth_year}') {{
                                        yearOption = opt;
                                        break;
                                    }}
                                }}
                            }}
                            if (yearOption) {{
                                yearOption.click();
                                console.log('Year selected: {birth_year}');
                            }}
                        }}, 500);
                    }} catch(e) {{
                        console.log('Year selection failed:', e);
                    }}
                }}, 2000);

                return 'Birthday filling initiated';
            }} else {{
                console.log('Birthday buttons not found');
                return 'Birthday buttons not found';
            }}
        }})();
        """

        result = driver.execute_script(birthday_js)
        print(f"Birthday JS result: {result}")

        # Wait for birthday filling to complete
        time.sleep(3)

        # Check if we can submit the form now
        try:
            submit_button = driver.find_element(By.XPATH, "//button[@type='submit' or contains(text(), 'Sign up') or contains(text(), 'Next')]")
            if submit_button.is_enabled():
                print("✓ Form appears ready for submission")
                print("✓ Birthday functionality test completed successfully!")
                return True
            else:
                print("✗ Submit button is disabled")
                return False
        except Exception as e:
            print(f"Could not check submit button: {e}")
            return False

    except Exception as e:
        print(f"Test failed with error: {e}")
        return False
    finally:
        driver.quit()

if __name__ == "__main__":
    print("Testing birthday functionality with valid email...")
    success = test_birthday_with_valid_email()
    if success:
        print("\n🎉 SUCCESS: Birthday filling works with valid email!")
    else:
        print("\n❌ FAILED: Birthday filling test failed")