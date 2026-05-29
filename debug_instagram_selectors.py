#!/usr/bin/env python3
"""
Debug script to inspect Instagram's signup form elements
"""

import asyncio
from playwright.async_api import async_playwright
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def inspect_instagram_signup():
    """Inspect Instagram's signup form to find current selectors"""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # Set to False to see what's happening
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        try:
            logger.info("Navigating to Instagram signup page...")
            await page.goto("https://www.instagram.com/accounts/emailsignup/", wait_until='domcontentloaded')
            await page.wait_for_timeout(5000)  # Wait for dynamic content
            
            # Take screenshot
            await page.screenshot(path="instagram_signup_debug.png", full_page=True)
            logger.info("Screenshot saved as instagram_signup_debug.png")
            
            # Get page title
            title = await page.title()
            logger.info(f"Page title: {title}")
            
            # Log page URL
            url = page.url
            logger.info(f"Current URL: {url}")
            
            # Find all input elements
            inputs = await page.query_selector_all('input')
            logger.info(f"Found {len(inputs)} input elements:")
            
            for i, inp in enumerate(inputs):
                name = await inp.get_attribute('name') or ''
                placeholder = await inp.get_attribute('placeholder') or ''
                type_attr = await inp.get_attribute('type') or ''
                aria_label = await inp.get_attribute('aria-label') or ''
                class_attr = await inp.get_attribute('class') or ''
                id_attr = await inp.get_attribute('id') or ''
                
                logger.info(f"Input {i+1}:")
                logger.info(f"  name='{name}'")
                logger.info(f"  placeholder='{placeholder}'")
                logger.info(f"  type='{type_attr}'")
                logger.info(f"  aria-label='{aria_label}'")
                logger.info(f"  class='{class_attr}'")
                logger.info(f"  id='{id_attr}'")
                logger.info("  ---")
            
            # Find all buttons
            buttons = await page.query_selector_all('button')
            logger.info(f"Found {len(buttons)} button elements:")
            
            for i, btn in enumerate(buttons):
                text = await btn.inner_text()
                type_attr = await btn.get_attribute('type') or ''
                class_attr = await btn.get_attribute('class') or ''
                
                logger.info(f"Button {i+1}:")
                logger.info(f"  text='{text}'")
                logger.info(f"  type='{type_attr}'")
                logger.info(f"  class='{class_attr}'")
                logger.info("  ---")
            
            # Try to get the page source to analyze structure
            content = await page.content()
            
            # Save HTML content for inspection
            with open("instagram_signup_source.html", "w", encoding="utf-8") as f:
                f.write(content)
            logger.info("Page source saved as instagram_signup_source.html")
            
            # Test different selector strategies
            logger.info("Testing different selector strategies...")
            
            # Strategy 1: By name attribute
            selectors_to_test = [
                'input[name="emailOrPhone"]',
                'input[name="email"]',
                'input[name="phoneNumber"]',
                'input[name="username"]',
                'input[name="password"]',
                'input[name="fullName"]',
            ]
            
            for selector in selectors_to_test:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        logger.info(f"✓ Found element with selector: {selector}")
                    else:
                        logger.info(f"✗ No element found with selector: {selector}")
                except Exception as e:
                    logger.info(f"✗ Error with selector {selector}: {e}")
            
            # Strategy 2: By placeholder text
            placeholder_selectors = [
                'input[placeholder*="Mobile"]',
                'input[placeholder*="mobile"]',
                'input[placeholder*="Email"]',
                'input[placeholder*="email"]',
                'input[placeholder*="Username"]',
                'input[placeholder*="username"]',
                'input[placeholder*="Password"]',
                'input[placeholder*="password"]',
                'input[placeholder*="Full"]',
                'input[placeholder*="Name"]',
                'input[placeholder*="name"]'
            ]
            
            for selector in placeholder_selectors:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        logger.info(f"✓ Found element with placeholder selector: {selector}")
                    else:
                        logger.info(f"✗ No element found with placeholder selector: {selector}")
                except Exception as e:
                    logger.info(f"✗ Error with placeholder selector {selector}: {e}")
            
            # Strategy 3: By aria-label
            aria_selectors = [
                'input[aria-label*="Mobile"]',
                'input[aria-label*="Email"]', 
                'input[aria-label*="Username"]',
                'input[aria-label*="Password"]',
                'input[aria-label*="Full"]'
            ]
            
            for selector in aria_selectors:
                try:
                    element = await page.query_selector(selector)
                    if element:
                        logger.info(f"✓ Found element with aria-label selector: {selector}")
                    else:
                        logger.info(f"✗ No element found with aria-label selector: {selector}")
                except Exception as e:
                    logger.info(f"✗ Error with aria-label selector {selector}: {e}")
            
            # Wait a bit to see the page if running non-headless
            await page.wait_for_timeout(10000)
            
        except Exception as e:
            logger.error(f"Error during inspection: {e}")
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(inspect_instagram_signup())