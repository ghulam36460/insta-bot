#!/usr/bin/env python3
"""
Simple Instagram signup test - minimal version that should work
Uses the same approach as our successful debug script
"""

import asyncio
import random
from playwright.async_api import async_playwright
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_instagram_signup():
    """Test Instagram signup with minimal anti-detection"""
    async with async_playwright() as p:
        # Launch with NO arguments (like the working debug script)
        browser = await p.chromium.launch(headless=False)
        
        context = await browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        
        # NO anti-detection script - it might be triggering detection!
        page = await context.new_page()
        
        try:
            logger.info("Navigating to Instagram signup...")
            await page.goto("https://www.instagram.com/accounts/emailsignup/", 
                          wait_until='domcontentloaded',  # Use same as working version
                          timeout=60000)
            
            logger.info("Waiting for form to load...")
            await page.wait_for_timeout(15000)  # Wait much longer
            
            # Try clicking on the page first to trigger any lazy loading
            try:
                await page.mouse.move(500, 500)
                await page.mouse.click(500, 500)
                await page.wait_for_timeout(2000)
            except:
                pass
            
            # Check what we got
            title = await page.title()
            url = page.url
            logger.info(f"Page: {title}")
            logger.info(f"URL: {url}")
            
            # Try to find the email input
            try:
                await page.wait_for_selector('input[name="emailOrPhone"]', timeout=10000)
                logger.info("\u2713 SUCCESS: Found email input with name attribute!")
                
                # Get all inputs to see the form
                inputs = await page.query_selector_all('input')
                logger.info(f"Found {len(inputs)} inputs total")
                
                for i, inp in enumerate(inputs):
                    name = await inp.get_attribute('name')
                    aria = await inp.get_attribute('aria-label')
                    logger.info(f"  Input {i+1}: name={name}, aria-label={aria}")
                
                # Take screenshot
                await page.screenshot(path="test_success.png")
                logger.info("Screenshot saved as test_success.png")
                
                return True
                
            except Exception as e:
                logger.error(f"\u2717 FAILED: Could not find form - {e}")
                await page.screenshot(path="test_failed.png")
                logger.info("Screenshot saved as test_failed.png")
                
                # Show what we did find
                inputs = await page.query_selector_all('input')
                logger.info(f"Found {len(inputs)} inputs")
                for i, inp in enumerate(inputs):
                    name = await inp.get_attribute('name')
                    logger.info(f"  Input {i+1}: name={name}")
                
                return False
                
        finally:
            await page.wait_for_timeout(5000)  # Keep browser open to see
            await browser.close()

if __name__ == "__main__":
    result = asyncio.run(test_instagram_signup())
    if result:
        print("\n✓ Test PASSED - Form loaded correctly")
    else:
        print("\n✗ Test FAILED - Form did not load")
