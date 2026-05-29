from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from webdriver_manager.chrome import ChromeDriverManager
import time
import random

print('Testing updated birthday filling JavaScript...')

try:
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)

    driver.get('https://www.instagram.com/accounts/emailsignup/')
    time.sleep(5)

    # Generate test birthday
    import datetime as dt
    current_year = dt.datetime.now().year
    birth_year = random.randint(current_year - 35, current_year - 18)
    birth_month = random.randint(1, 12)
    birth_day = random.randint(1, 28)

    month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                  'July', 'August', 'September', 'October', 'November', 'December']
    month_name = month_names[birth_month - 1]

    print(f'Testing birthday: {month_name} {birth_day}, {birth_year}')

# Check if page loaded properly
    print(f'Page title: {driver.title}')
    print(f'Current URL: {driver.current_url}')

    # Check for basic page elements
    try:
        body = driver.find_element(By.TAG_NAME, 'body')
        print(f'Body text length: {len(body.text)}')
        print(f'Page contains "Birthday": {"Birthday" in body.text}')
    except Exception as e:
        print(f'Error checking page: {e}')

    # Try very simple JavaScript
    try:
        simple_result = driver.execute_script('return "test";')
        print(f'Simple return test: {simple_result}')
    except Exception as e:
        print(f'JavaScript execution error: {e}')

    # Check browser logs
    try:
        logs = driver.get_log('browser')
        if logs:
            print('Browser logs:')
            for log in logs[-5:]:  # Last 5 logs
                print(f'  {log}')
    except Exception as e:
        print(f'Could not get browser logs: {e}')

    # Now test actual birthday filling
    js_birthday_code = f'''
        var allElements = document.querySelectorAll('div, span, button');
        var monthDiv = null, dayDiv = null, yearDiv = null;

        for (var el of allElements) {{
            var text = (el.textContent || '').trim();
            var ariaExpanded = el.getAttribute('aria-expanded');

            if (text === 'Month' && ariaExpanded === 'false') {{
                monthDiv = el;
            }} else if (text === 'Day' && ariaExpanded === 'false') {{
                dayDiv = el;
            }} else if (text === 'Year' && ariaExpanded === 'false') {{
                yearDiv = el;
            }}
        }}

        if (monthDiv) {{
            monthDiv.click();
            setTimeout(function() {{
                var options = document.querySelectorAll('[role="option"], div, span, li');
                for (var opt of options) {{
                    if ((opt.textContent || '').trim() === '{month_name}') {{
                        opt.click();
                        break;
                    }}
                }}
            }}, 500);
        }}

        setTimeout(function() {{
            if (dayDiv) {{
                dayDiv.click();
                setTimeout(function() {{
                    var options = document.querySelectorAll('[role="option"], div, span, li');
                    for (var opt of options) {{
                        if ((opt.textContent || '').trim() === '{birth_day}') {{
                            opt.click();
                            break;
                        }}
                    }}
                }}, 500);
            }}
        }}, 1000);

        setTimeout(function() {{
            if (yearDiv) {{
                yearDiv.click();
                setTimeout(function() {{
                    var options = document.querySelectorAll('[role="option"], div, span, li');
                    for (var opt of options) {{
                        if ((opt.textContent || '').trim() === '{birth_year}') {{
                            opt.click();
                            break;
                        }}
                    }}
                }}, 500);
            }}
        }}, 2000);

        return "Birthday filling initiated";
    '''

    result = driver.execute_script(js_birthday_code)
    time.sleep(4)  # Wait for filling to complete

    print(f'JavaScript result: {result}')

    # Check final state of birthday fields
    time.sleep(1)
    birthday_divs = driver.find_elements(By.XPATH, '//*[@aria-expanded]')
    filled_count = 0
    selected_values = []

    for div in birthday_divs:
        text = (div.text or '').strip()
        aria_expanded = div.get_attribute('aria-expanded')
        if text in ['Month', 'Day', 'Year']:
            print(f'{text} dropdown: aria-expanded={aria_expanded}')
            if aria_expanded == 'true':
                filled_count += 1
                print(f'  {text} dropdown was opened')
            else:
                print(f'  {text} dropdown still closed')
        elif text and text not in ['Month', 'Day', 'Year', 'Submit']:
            # This might be a selected value
            selected_values.append(text)
            print(f'Selected value found: {text}')

    print(f'Selected values: {selected_values}')
    print(f'Birthday filling test completed. Result: {result}')

    # Check if the birthday values are now displayed
    try:
        page_text = driver.find_element(By.TAG_NAME, 'body').text
        if str(birth_year) in page_text:
            print(f'Year {birth_year} found in page text')
        if month_name in page_text:
            print(f'Month {month_name} found in page text')
        if str(birth_day) in page_text:
            print(f'Day {birth_day} found in page text')
    except Exception as e:
        print(f'Error checking page text: {e}')
    driver.quit()

except Exception as e:
    print(f'Error during birthday filling test: {e}')