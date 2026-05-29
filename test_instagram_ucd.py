#!/usr/bin/env python3
"""
Simple test using undetected-chromedriver to see if Instagram serves the full signup form.
Run: pip install undetected-chromedriver selenium
"""
import time
import logging
try:
    import undetected_chromedriver as uc
    from selenium.webdriver.common.by import By
except Exception as e:
    print("Missing dependency:", e)
    raise

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

URL = "https://www.instagram.com/accounts/emailsignup/"

def run_test():
    options = uc.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--no-sandbox")
    # Keep things conservative to avoid over-optimization
    # Do not disable CSS/JS
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    logger.info("Starting undetected-chromedriver...")
    driver = uc.Chrome(options=options)
    try:
        logger.info(f"Navigating to {URL}")
        driver.get(URL)

        # Give the page time to initialize JS
        time.sleep(8)

        # Optionally interact to trigger lazy loads
        try:
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight/6);")
            time.sleep(1)
        except Exception:
            pass

        inputs = driver.find_elements(By.TAG_NAME, 'input')
        logger.info(f"Found {len(inputs)} inputs")
        for i, inp in enumerate(inputs):
            name = inp.get_attribute('name')
            aria = inp.get_attribute('aria-label')
            typ = inp.get_attribute('type')
            logger.info(f"Input {i+1}: name={name}, aria={aria}, type={typ}")

        # Save screenshot
        driver.save_screenshot('ucd_signup_debug.png')
        logger.info('Screenshot saved as ucd_signup_debug.png')

        # Determine success heuristics
        names = [inp.get_attribute('name') for inp in inputs]
        if 'emailOrPhone' in names:
            logger.info('✓ Form loaded correctly under undetected-chromedriver')
            return True
        else:
            logger.warning('✗ Form did NOT load fully under undetected-chromedriver')
            return False

    finally:
        time.sleep(2)
        driver.quit()

if __name__ == '__main__':
    try:
        ok = run_test()
        if ok:
            print('\n✓ UCD Test PASSED')
        else:
            print('\n✗ UCD Test FAILED')
    except Exception as exc:
        print('ERROR running test:', exc)
        raise
