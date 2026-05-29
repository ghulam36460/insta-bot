"""
Advanced Instagram Multi-Bot System v3.0 - MAXIMUM PERFORMANCE
================================================================

This system combines multiple Instagram automation approaches to create a comprehensive
bot network for studying follower manipulation and detection mechanisms.

WARNING: This is for educational cybersecurity research only.
Using this inappropriately violates Instagram's Terms of Service.

NEW IN v3.0 - HIGH PERFORMANCE ENGINE:
- Phase 1: Multi-Browser Support (Playwright, Firefox, Edge, Chrome, Opera, WebKit)
- Phase 2: CPU Parallelism (Ray, Dask for distributed computing across all CPU cores)
- Phase 3: Intel GPU Acceleration (OpenVINO, OpenCL for image processing/AI)
- Phase 4: Async Everything (httpx, aiohttp, curl_cffi with HTTP/2)
- Phase 5: Memory Optimization (Object pooling, LRU caching, disk cache)
- Phase 6: High-Perf Libraries (orjson, selectolax, polars - Rust/C bindings)
- Phase 7: AI Integration (EasyOCR, YOLO for CAPTCHA solving and UI detection)

Features:
- Automated account creation (IG-Creator inspired)
- Multi-account management with DIFFERENT BROWSERS
- Follower bot network running in PARALLEL
- Comprehensive logging and analysis
- Proxy rotation and anti-detection
- Real-time monitoring dashboard
- GPU-ACCELERATED image processing
- DISTRIBUTED task execution

Components:
1. Account Generator - Creates bot accounts automatically
2. Bot Manager - Manages multiple bot instances across browsers
3. Follower Engine - Coordinates following actions IN PARALLEL
4. Analytics Engine - Tracks success/failure patterns
5. Dashboard - Real-time monitoring
6. HIGH-PERFORMANCE ENGINE - See high_performance_bot_engine.py

Usage with new engine:
    from high_performance_bot_engine import (
        HighPerformanceBotEngine, 
        quick_start,
        print_available_features
    )
    
    # Quick start
    engine = await quick_start(num_workers=10)
    results = await engine.run_bot_tasks(tasks)
    await engine.shutdown()
"""

import asyncio
import json
import logging
import random
import string
import threading
import time
import re
import io
import os
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait, Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import requests
from faker import Faker
from concurrent.futures import ThreadPoolExecutor, as_completed
import base64

# ============================================================
# HIGH-PERFORMANCE ENGINE INTEGRATION (v3.0)
# ============================================================
# Import the new high-performance engine for maximum resource utilization
try:
    from high_performance_bot_engine import (
        HighPerformanceBotEngine,
        BrowserFactory,
        BrowserType,
        BrowserConfig,
        WorkerOrchestrator,
        DistributedWorkerPool,
        GPUAccelerator,
        AsyncHTTPClient,
        AIInferencePool,
        SmartCache,
        ResourceMonitor,
        FastSerializer,
        FastHTMLParser,
        quick_start,
        print_available_features,
    )
    HAS_HIGH_PERF_ENGINE = True
    print("✓ High-Performance Engine v3.0 loaded - Maximum resource utilization enabled!")
except ImportError as e:
    HAS_HIGH_PERF_ENGINE = False
    print(f"⚠ High-Performance Engine not available: {e}")
    print("  Run: pip install playwright ray dask openvino httpx orjson selectolax")

# Advanced async and performance libraries
try:
    import aiohttp
    import httpx
    HAS_ASYNC_HTTP = True
except ImportError:
    HAS_ASYNC_HTTP = False
    print("Warning: aiohttp/httpx not available. Install with: pip install aiohttp httpx")

try:
    import uvloop
    HAS_UVLOOP = True
except ImportError:
    try:
        import winloop as uvloop
        HAS_UVLOOP = True
    except ImportError:
        HAS_UVLOOP = False
        print("Warning: uvloop/winloop not available. Install with: pip install winloop")

# Advanced libraries for better performance
try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False
    print("Warning: numpy not available. Install with: pip install numpy")

try:
    from scipy import stats
    HAS_SCIPY = True
except ImportError:
    HAS_SCIPY = False

# Initialize Faker globally
fake = Faker()

# Try to import undetected-chromedriver for better anti-detection
try:
    import undetected_chromedriver as uc
    HAS_UNDETECTED_CHROME = True
except ImportError:
    HAS_UNDETECTED_CHROME = False
# Allow forcing regular Chrome via environment for debugging
if os.environ.get('FORCE_REGULAR_CHROME') in ('1', 'true', 'True'):
    HAS_UNDETECTED_CHROME = False
    print("INFO: FORCE_REGULAR_CHROME set - using regular ChromeDriver for testing")
import hashlib
from cryptography.fernet import Fernet

# ML/AI libraries for CAPTCHA solving
HAS_OCR = False
HAS_TESSERACT = False
try:
    import pytesseract
    HAS_OCR = True
    # Try to locate tesseract executable: env vars, common install path, or system PATH
    try:
        import shutil
        tesseract_cmd = os.environ.get('TESSERACT_CMD') or os.environ.get('TESSERACT_PATH')
        if tesseract_cmd and os.path.exists(tesseract_cmd):
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
            HAS_TESSERACT = True
        else:
            # Common Windows install location
            common_win = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
            if os.path.exists(common_win):
                pytesseract.pytesseract.tesseract_cmd = common_win
                HAS_TESSERACT = True
            else:
                # Fallback to PATH lookup
                path = shutil.which('tesseract')
                if path:
                    pytesseract.pytesseract.tesseract_cmd = path
                    HAS_TESSERACT = True
    except Exception:
        HAS_TESSERACT = False
    # Final check
    if not HAS_TESSERACT:
        print("Warning: Tesseract OCR engine not found. Please install Tesseract from https://github.com/UB-Mannheim/tesseract/wiki or set TESSERACT_CMD env var to the tesseract executable path")
except ImportError:
    HAS_OCR = False
    HAS_TESSERACT = False
    print("Warning: pytesseract not available. CAPTCHA OCR disabled. Install with: pip install pytesseract")

# Import existing components
from proxy_manager import AdvancedProxyManager
from instagram_follower_bot import InstagramFollowerBot


# ============================================================
# ADVANCED HUMAN-LIKE BEHAVIOR UTILITIES
# ============================================================

def human_delay(min_sec: float = 0.05, max_sec: float = 0.15, style: str = 'normal') -> float:
    """
    Generate human-like delays using statistical distributions.
    Uses NumPy for better randomization if available.
    
    style: 'normal' - bell curve (most common)
           'uniform' - equal probability
           'exponential' - occasional long pauses
           'typing' - mimics human typing patterns
    """
    if HAS_NUMPY:
        if style == 'normal':
            # Bell curve - most delays near middle
            delay = np.random.normal((min_sec + max_sec) / 2, (max_sec - min_sec) / 4)
            delay = np.clip(delay, min_sec, max_sec)
        elif style == 'exponential':
            # Occasional long pauses (thinking)
            delay = np.random.exponential((min_sec + max_sec) / 2)
            delay = np.clip(delay, min_sec, max_sec * 2)
        elif style == 'typing':
            # Typing pattern: fast bursts with occasional pauses
            if np.random.random() < 0.1:  # 10% chance of pause
                delay = np.random.uniform(0.3, 0.8)
            else:
                delay = np.random.normal(0.08, 0.03)
                delay = np.clip(delay, 0.04, 0.2)
        else:  # uniform
            delay = np.random.uniform(min_sec, max_sec)
    else:
        delay = random.uniform(min_sec, max_sec)
    
    time.sleep(delay)
    return delay


def human_type(element, text: str, speed: str = 'medium') -> None:
    """
    Type text with human-like patterns.
    Includes typos simulation and variable speed.
    """
    speeds = {
        'slow': (0.15, 0.35),
        'medium': (0.08, 0.18),
        'fast': (0.04, 0.10)
    }
    min_d, max_d = speeds.get(speed, speeds['medium'])
    
    for i, char in enumerate(text):
        element.send_keys(char)
        
        # Vary delay based on character type
        if char in ' .,!?':
            human_delay(min_d * 1.5, max_d * 2, 'normal')
        elif char.isupper():
            human_delay(min_d * 1.2, max_d * 1.5, 'normal')
        else:
            human_delay(min_d, max_d, 'typing')


def smart_wait(base_time: float, variance: float = 0.3) -> float:
    """
    Intelligent waiting with variance to avoid detection patterns.
    """
    if HAS_NUMPY:
        actual = np.random.normal(base_time, base_time * variance)
        actual = max(base_time * 0.5, actual)  # Minimum 50% of base
    else:
        actual = base_time * random.uniform(1 - variance, 1 + variance)
    
    time.sleep(actual)
    return actual


# ============================================================
# VERIFICATION & LAYOUT DETECTION HELPER FUNCTIONS
# ============================================================

def detect_instagram_layout(driver) -> str:
    """
    Detect which Instagram signup layout is currently displayed.
    
    Returns:
        'new' - New Instagram layout (2023+)
        'old' - Legacy Instagram layout (pre-2023)
        'unknown' - Could not determine layout
    """
    logger = logging.getLogger(__name__)
    
    try:
        page_source = driver.page_source.lower()
        
        # NEW LAYOUT indicators - modern React-based structure
        new_layout_indicators = [
            'aria-label="mobile number or email"',
            'aria-label="full name"',
            'aria-label="username"',
            'aria-label="password"',
            'name="emailorphone"',
            'x1i10hfl',  # Common React class prefix in new layout
            '_aacl _aaco _aacw _aad6 _aade',  # Button classes in new layout
        ]
        
        # OLD LAYOUT indicators - traditional HTML structure
        old_layout_indicators = [
            'name="emailorphone"',
            'name="fullname"',
            'name="username"',
            'name="password"',
            'placeholder="mobile number or email address"',
            'placeholder="full name"',
            'class="form-input"',  # Old form class
            'class="_ev5dj"',  # Old input wrapper class
        ]
        
        # Count matches for each layout
        new_matches = sum(1 for indicator in new_layout_indicators if indicator in page_source)
        old_matches = sum(1 for indicator in old_layout_indicators if indicator in page_source)
        
        # Also check specific structural elements
        try:
            # New layout tends to use more ARIA labels and data attributes
            aria_inputs = driver.find_elements(By.CSS_SELECTOR, "input[aria-label]")
            data_inputs = driver.find_elements(By.CSS_SELECTOR, "input[data-testid]")
            
            # Old layout uses more traditional name attributes
            name_inputs = driver.find_elements(By.CSS_SELECTOR, "input[name]")
            
            if len(aria_inputs) > 3 or len(data_inputs) > 2:
                new_matches += 2
            if len(name_inputs) > 3 and len(aria_inputs) < 2:
                old_matches += 2
        except Exception:
            pass
        
        # Determine layout based on matches
        if new_matches > old_matches and new_matches >= 2:
            layout = 'new'
        elif old_matches > new_matches and old_matches >= 2:
            layout = 'old'
        else:
            # Fallback: check URL or specific elements
            current_url = driver.current_url.lower()
            if 'accounts/emailsignup' in current_url:
                layout = 'new'
            else:
                layout = 'unknown'
        
        logger.info(f"[LAYOUT DETECTION] Detected layout: {layout} (new:{new_matches}, old:{old_matches})")
        return layout
        
    except Exception as e:
        logger.warning(f"[LAYOUT DETECTION] Error detecting layout: {e}")
        return 'unknown'


def get_verification_code_input_selectors(layout: str = 'new') -> list:
    """
    Get selector list for verification code input based on layout.
    
    Returns list of (By, selector) tuples to try in order.
    """
    if layout == 'old':
        # Old layout selectors
        return [
            (By.NAME, "email_confirmation_code"),
            (By.NAME, "sms_code"),
            (By.NAME, "confirmationCode"),
            (By.CSS_SELECTOR, "input[type='text'][autocomplete='one-time-code']"),
            (By.CSS_SELECTOR, "input[type='number'][autocomplete='one-time-code']"),
            (By.XPATH, "//input[@type='text' and contains(@name, 'code')]"),
            (By.XPATH, "//input[@type='number' and contains(@name, 'code')]"),
            (By.XPATH, "//input[@type='text' and @maxlength='6']"),
            (By.XPATH, "//input[@type='text' and not(@name='username') and not(@name='password')]"),
            (By.CSS_SELECTOR, "input[placeholder*='code']"),
            (By.CSS_SELECTOR, "input[placeholder*='confirmation']"),
        ]
    else:
        # New layout selectors
        return [
            (By.NAME, "email_confirmation_code"),
            (By.NAME, "sms_code"),
            (By.NAME, "confirmationCode"),
            (By.CSS_SELECTOR, "input[aria-label*='confirmation']"),
            (By.CSS_SELECTOR, "input[aria-label*='code']"),
            (By.CSS_SELECTOR, "input[type='text'][autocomplete='one-time-code']"),
            (By.CSS_SELECTOR, "input[type='number'][autocomplete='one-time-code']"),
            (By.XPATH, "//input[@type='text' and @maxlength='6']"),
            (By.XPATH, "//input[@type='number' and @maxlength='6']"),
            (By.XPATH, "//input[@type='text' and contains(@name, 'code')]"),
            (By.XPATH, "//input[@type='text' and not(@name='username') and not(@name='password') and not(@name='email')]"),
            (By.CSS_SELECTOR, "input[placeholder*='code' i]"),
            (By.CSS_SELECTOR, "input[placeholder*='confirmation' i]"),
        ]


def detect_verification_error(driver, use_ocr: bool = False) -> Tuple[bool, Optional[str]]:  # OCR disabled for SPEED
    """
    Detect if verification code entry failed with error.
    
    Returns:
        (has_error, error_message)
    """
    logger = logging.getLogger(__name__)
    
    try:
        page_source = driver.page_source.lower()
        
        # Common Instagram error phrases
        error_phrases = [
            "wrong code",
            "incorrect code",
            "didn't match",
            "does not match",
            "doesn't match",
            "invalid code",
            "try again",
            "please try again",
            "code is incorrect",
            "code you entered",
            "rate limit",
            "too many attempts",
            "wait a few minutes",
            "unusual activity",
            "suspicious activity",
        ]
        
        # Check page source for error text
        for phrase in error_phrases:
            if phrase in page_source:
                logger.warning(f"[VERIFICATION ERROR] Detected error phrase in page: '{phrase}'")
                return (True, phrase)
        
        # Check for visible error elements
        error_selectors = [
            (By.CSS_SELECTOR, "div[role='alert']"),
            (By.CSS_SELECTOR, ".error-message"),
            (By.CSS_SELECTOR, "[class*='error']"),
            (By.CSS_SELECTOR, "p[class*='error']"),
            (By.CSS_SELECTOR, "span[class*='error']"),
            (By.XPATH, "//div[contains(@style, 'color: rgb(237, 73, 86)')]"),  # Instagram red error color
            (By.XPATH, "//div[contains(@style, 'color: #ed4956')]"),
            (By.XPATH, "//p[contains(text(), 'try again') or contains(text(), 'wrong') or contains(text(), 'incorrect')]"),
        ]
        
        for by, selector in error_selectors:
            try:
                error_elem = driver.find_element(by, selector)
                if error_elem.is_displayed():
                    error_text = error_elem.text.lower()
                    if any(phrase in error_text for phrase in ["wrong", "incorrect", "try again", "didn't match"]):
                        logger.warning(f"[VERIFICATION ERROR] Found error element: {error_text}")
                        return (True, error_text)
            except (NoSuchElementException, Exception):
                continue
        
        # Use OCR if available and enabled (for detecting red error text in screenshots)
        if use_ocr and HAS_TESSERACT:
            try:
                # Take screenshot and look for red error text
                screenshot = driver.get_screenshot_as_png()
                image = Image.open(io.BytesIO(screenshot))
                
                # OCR the image
                ocr_text = pytesseract.image_to_string(image).lower()
                
                # Check for error phrases in OCR text
                for phrase in error_phrases[:5]:  # Check top 5 most common
                    if phrase in ocr_text:
                        logger.warning(f"[VERIFICATION ERROR] OCR detected error: '{phrase}'")
                        return (True, f"OCR: {phrase}")
            except Exception as e:
                logger.debug(f"[VERIFICATION ERROR] OCR check failed: {e}")
        
        return (False, None)
        
    except Exception as e:
        logger.debug(f"[VERIFICATION ERROR] Error detection failed: {e}")
        return (False, None)


def check_verification_success(driver, timeout: int = 3) -> bool:  # Reduced from 10s for SPEED
    """
    Check if verification was successful by looking for success indicators.
    
    Returns:
        True if verification succeeded, False otherwise
    """
    logger = logging.getLogger(__name__)
    
    try:
        # Wait for either success or stay on verification page
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            current_url = driver.current_url.lower()
            
            # Success indicators - moved to next page
            success_urls = [
                '/',
                '/accounts/onetap',
                '/accounts/growth',
                '/explore',
                '/accounts/add_birthday',
                '/accounts/age',
            ]
            
            # Check if URL changed to success page
            for success_url in success_urls:
                if success_url in current_url and 'confirm' not in current_url:
                    logger.info(f"[VERIFICATION SUCCESS] URL changed to: {current_url}")
                    return True
            
            # Check if verification code input disappeared (moved to next step)
            try:
                # Try to find code input - if not found, likely moved on
                code_input_selectors = get_verification_code_input_selectors()
                code_input_found = False
                for by, selector in code_input_selectors[:3]:  # Check first 3
                    try:
                        driver.find_element(by, selector)
                        code_input_found = True
                        break
                    except NoSuchElementException:
                        continue
                
                # If code input not found and not on confirmation page, likely success
                if not code_input_found and 'confirm' not in current_url:
                    logger.info("[VERIFICATION SUCCESS] Code input no longer present")
                    return True
            except Exception:
                pass
            
            time.sleep(0.2)  # Reduced from 0.5s for SPEED
        
        logger.debug("[VERIFICATION SUCCESS] Timeout waiting for success indicators")
        return False
        
    except Exception as e:
        logger.debug(f"[VERIFICATION SUCCESS] Error checking success: {e}")
        return False


def find_resend_code_button(driver) -> Optional:
    """
    Find the 'Resend code' button with multiple selectors.
    
    Returns:
        Button element or None
    """
    logger = logging.getLogger(__name__)
    
    resend_selectors = [
        (By.XPATH, "//button[contains(text(), 'Resend')]"),
        (By.XPATH, "//button[contains(text(), 'resend')]"),
        (By.XPATH, "//a[contains(text(), 'Resend')]"),
        (By.XPATH, "//a[contains(text(), 'resend')]"),
        (By.CSS_SELECTOR, "button[type='button']"),  # Sometimes it's a generic button near code input
        (By.XPATH, "//button[contains(text(), 'Send again')]"),
        (By.XPATH, "//a[contains(text(), 'Send again')]"),
        (By.XPATH, "//button[contains(., 'new code')]"),
        (By.XPATH, "//a[contains(., 'new code')]"),
    ]
    
    for by, selector in resend_selectors:
        try:
            button = driver.find_element(by, selector)
            if button.is_displayed() and button.is_enabled():
                logger.info(f"[RESEND BUTTON] Found resend button with selector: {selector}")
                return button
        except (NoSuchElementException, Exception):
            continue
    
    logger.warning("[RESEND BUTTON] Could not find resend code button")
    return None


def handle_verification_code_entry(driver, email_manager, email_data: Dict, max_retries: int = 3) -> bool:
    """
    Complete verification code handling with error detection and retry logic.
    
    This function:
    - Detects Instagram layout
    - Finds code input with fallback selectors
    - Enters verification code
    - Waits for success/error
    - Handles errors by requesting new code and retrying
    - Uses OCR for error detection if available
    
    Args:
        driver: Selenium WebDriver instance
        email_manager: EmailManager instance
        email_data: Email account data dict
        max_retries: Maximum retry attempts (default 3)
    
    Returns:
        True if verification succeeded, False otherwise
    """
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("[VERIFICATION] Starting verification code entry process")
        
        # Detect layout
        layout = detect_instagram_layout(driver)
        logger.info(f"[VERIFICATION] Using layout: {layout}")
        
        retry_count = 0
        
        while retry_count <= max_retries:
            if retry_count > 0:
                logger.info(f"[VERIFICATION] Retry attempt {retry_count}/{max_retries}")
            
            # Step 1: Get verification code from email
            logger.info("[VERIFICATION] Fetching verification code from email...")
            code = email_manager.get_verification_code(email_data, retries=40, wait_between_checks=2)
            
            if not code:
                logger.error("[VERIFICATION] Could not retrieve verification code from email")
                if retry_count < max_retries:
                    retry_count += 1
                    time.sleep(1)  # SPEED optimized
                    continue
                return False
            
            logger.info(f"[VERIFICATION] Retrieved code: {code}")
            
            # Step 2: Find code input with fallback selectors
            code_input = None
            selectors = get_verification_code_input_selectors(layout)
            
            for by, selector in selectors:
                try:
                    wait = WebDriverWait(driver, 1)  # Reduced from 3s for SPEED
                    code_input = wait.until(EC.presence_of_element_located((by, selector)))
                    if code_input.is_displayed():
                        logger.info(f"[VERIFICATION] Found code input with: {selector}")
                        break
                except (TimeoutException, NoSuchElementException):
                    continue
            
            if not code_input:
                logger.error("[VERIFICATION] Could not find code input field")
                return False
            
            # Step 3: Clear and enter code
            logger.info("[VERIFICATION] Entering verification code...")
            try:
                code_input.clear()
                time.sleep(0.1)  # SPEED optimized
                
                # Enter code digit by digit with FAST delays
                for digit in code:
                    code_input.send_keys(digit)
                    time.sleep(random.uniform(0.02, 0.05))  # SPEED optimized
                
                logger.info("[VERIFICATION] Code entered successfully")
            except Exception as e:
                logger.error(f"[VERIFICATION] Error entering code: {e}")
                if retry_count < max_retries:
                    retry_count += 1
                    continue
                return False
            
            # Step 4: Click Continue/Confirm button
            try:
                # Find and click submit button
                submit_selectors = [
                    (By.XPATH, "//button[contains(text(), 'Next')]"),
                    (By.XPATH, "//button[contains(text(), 'Confirm')]"),
                    (By.XPATH, "//button[contains(text(), 'Continue')]"),
                    (By.CSS_SELECTOR, "button[type='submit']"),
                    (By.CSS_SELECTOR, "button[type='button']"),
                ]
                
                submit_button = None
                for by, selector in submit_selectors:
                    try:
                        submit_button = driver.find_element(by, selector)
                        if submit_button.is_displayed() and submit_button.is_enabled():
                            logger.info(f"[VERIFICATION] Found submit button: {selector}")
                            break
                    except:
                        continue
                
                if submit_button:
                    submit_button.click()
                    logger.info("[VERIFICATION] Clicked submit button")
                else:
                    # Try submitting with Enter key
                    code_input.send_keys(Keys.RETURN)
                    logger.info("[VERIFICATION] Submitted with Enter key")
                
                time.sleep(0.3)  # SPEED optimized
            except Exception as e:
                logger.warning(f"[VERIFICATION] Error clicking submit: {e}")
                # Continue anyway, code might auto-submit
            
            # Step 5: Wait and check for success or error
            logger.info("[VERIFICATION] Waiting for response...")
            time.sleep(0.5)  # Reduced from 2s for SPEED
            
            # Check for success
            if check_verification_success(driver, timeout=3):  # SPEED optimized
                logger.info("✓ [VERIFICATION] Verification successful!")
                return True
            
            # Check for error
            has_error, error_msg = detect_verification_error(driver, use_ocr=False)  # OCR OFF for SPEED
            
            if has_error:
                logger.warning(f"✗ [VERIFICATION] Error detected: {error_msg}")
                
                if retry_count < max_retries:
                    # Try to resend code
                    logger.info("[VERIFICATION] Attempting to request new code...")
                    resend_button = find_resend_code_button(driver)
                    
                    if resend_button:
                        try:
                            resend_button.click()
                            logger.info("[VERIFICATION] Clicked resend button")
                            time.sleep(1)  # SPEED optimized - wait for new code
                        except Exception as e:
                            logger.warning(f"[VERIFICATION] Error clicking resend: {e}")
                    
                    retry_count += 1
                    time.sleep(0.5)  # SPEED optimized
                    continue
                else:
                    logger.error("[VERIFICATION] Max retries reached")
                    return False
            else:
                # No clear error, but also no success - might be rate limited or stuck
                logger.warning("[VERIFICATION] No success or error detected, checking state...")
                
                # Double-check if we're still on verification page
                current_url = driver.current_url.lower()
                if 'confirm' not in current_url and 'verify' not in current_url:
                    logger.info("[VERIFICATION] Appears to have moved on despite no clear success")
                    return True
                
                if retry_count < max_retries:
                    retry_count += 1
                    time.sleep(0.5)  # SPEED optimized
                    continue
                else:
                    logger.error("[VERIFICATION] Verification failed - unclear state")
                    return False
        
        logger.error("[VERIFICATION] Verification failed after all retries")
        return False
        
    except Exception as e:
        logger.error(f"[VERIFICATION] Unexpected error: {e}", exc_info=True)
        return False


def get_signup_field_selectors(layout: str = 'new') -> Dict:
    """
    Get selectors for signup form fields based on detected layout.
    
    Returns dict with field_name -> list of (By, selector) tuples
    """
    if layout == 'old':
        return {
            'email': [
                (By.NAME, 'emailOrPhone'),
                (By.NAME, 'email'),
                (By.XPATH, "//input[@type='text' and contains(@placeholder, 'email')]"),
                (By.CSS_SELECTOR, "input[placeholder*='Mobile Number or Email']"),
            ],
            'fullname': [
                (By.NAME, 'fullName'),
                (By.NAME, 'fullname'),
                (By.XPATH, "//input[@type='text' and contains(@placeholder, 'Full Name')]"),
                (By.CSS_SELECTOR, "input[placeholder*='Full Name']"),
            ],
            'username': [
                (By.NAME, 'username'),
                (By.XPATH, "//input[@type='text' and contains(@placeholder, 'Username')]"),
                (By.CSS_SELECTOR, "input[placeholder*='Username']"),
            ],
            'password': [
                (By.NAME, 'password'),
                (By.XPATH, "//input[@type='password']"),
                (By.CSS_SELECTOR, "input[type='password']"),
            ],
        }
    else:  # new layout
        return {
            'email': [
                (By.CSS_SELECTOR, "input[aria-label='Mobile Number or Email']"),
                (By.CSS_SELECTOR, "input[aria-label*='email' i]"),
                (By.NAME, 'emailOrPhone'),
                (By.NAME, 'email'),
                (By.XPATH, "//input[@type='text' and @aria-label]"),
            ],
            'fullname': [
                (By.CSS_SELECTOR, "input[aria-label='Full Name']"),
                (By.CSS_SELECTOR, "input[aria-label*='name' i]"),
                (By.NAME, 'fullName'),
                (By.NAME, 'fullname'),
            ],
            'username': [
                (By.CSS_SELECTOR, "input[aria-label='Username']"),
                (By.CSS_SELECTOR, "input[aria-label*='username' i]"),
                (By.NAME, 'username'),
            ],
            'password': [
                (By.CSS_SELECTOR, "input[aria-label='Password']"),
                (By.CSS_SELECTOR, "input[aria-label*='password' i]"),
                (By.NAME, 'password'),
                (By.XPATH, "//input[@type='password']"),
            ],
        }


logger = logging.getLogger(__name__)
logger.info("Verification and layout detection helper functions loaded")

class EmailManager:
    """Advanced email management system with multiple providers"""

    def __init__(self):
        self.providers = {
            'guerrillamail': {
                'generate_url': 'https://api.guerrillamail.com/ajax.php?f=get_email_address',
                'messages_url': 'https://api.guerrillamail.com/ajax.php?f=check_email&seq=1&sid_token={sid}',
                'domains': ['guerrillamail.com', 'guerrillamailblock.com', 'guerrillamail.net']
            },
            'mail_tm': {
                'generate_url': 'https://api.mail.tm/accounts',
                'messages_url': 'https://api.mail.tm/messages',
                'domains_url': 'https://api.mail.tm/domains',
                'domains': ['mail.tm']
            },
            'dropmail': {
                'generate_url': 'https://dropmail.me/api/graphql/web-test-20230403a/',
                'domains': ['dropmail.me']
            },
            'tempmail_lol': {
                'generate_url': 'https://api.tempmail.lol/generate',
                'messages_url': 'https://api.tempmail.lol/auth/{token}',
                'domains': ['tempmail.lol']
            },
            'dispostable': {
                'generate_url': 'https://www.dispostable.com/api/v1/get',
                'domains': ['dispostable.com']
            },
            # NEW HIGH-SPEED EMAIL PROVIDERS
            'mailinator': {
                'generate_url': 'https://www.mailinator.com/api/v1/inbox/{login}',
                'domains': ['mailinator.com']
            },
            'temp_mail_org': {
                'generate_url': 'https://temp-mail.org/en/api',
                'domains': ['temp-mail.org']
            },
            '10minutemail': {
                'generate_url': 'https://10minutemail.com/10MinuteMail/api',
                'domains': ['10minutemail.com']
            },
            'throwaway_email': {
                'generate_url': 'https://www.throwaway.email/api/v1/get',
                'domains': ['throwaway.email']
            },
            'maildrop': {
                'generate_url': 'https://maildrop.cc/api/inbox/{login}',
                'domains': ['maildrop.cc']
            },
            'yopmail': {
                'generate_url': 'https://yopmail.com/api/v1/mailbox/{login}',
                'domains': ['yopmail.com']
            },
            'mohmal': {
                'generate_url': 'https://www.mohmal.com/api/v1/create',
                'domains': ['mohmal.com']
            },
            'tempail': {
                'generate_url': 'https://tempail.com/api/v1/mailbox',
                'domains': ['tempail.com']
            }
        }
        self.logger = logging.getLogger(__name__)
        # Provider rotation - track which provider to try next
        self._provider_index = 0
        self._provider_order = ['guerrillamail', 'mail_tm', 'dropmail', 'tempmail_lol', 'dispostable',
                               'mailinator', 'temp_mail_org', '10minutemail', 'throwaway_email',
                               'maildrop', 'yopmail', 'mohmal', 'tempail']
        self._failed_providers = set()  # Track temporarily failed providers
        self._last_reset_time = time.time()
        self._provider_fail_counts = {}  # Track consecutive fails per provider

    def generate_email(self, preferred_provider: str = None) -> Dict[str, str]:
        """Generate email from multiple providers with rotation for diversity"""
        # Reset failed providers every 5 minutes to retry them
        if time.time() - self._last_reset_time > 300:
            self._failed_providers.clear()
            self._provider_fail_counts.clear()
            self._last_reset_time = time.time()
            self.logger.info("Reset failed providers list")
            
        if preferred_provider:
            providers_to_try = [preferred_provider]
        else:
            # Rotate through providers for diversity
            # Start from current index and wrap around
            providers_to_try = []
            for i in range(len(self._provider_order)):
                idx = (self._provider_index + i) % len(self._provider_order)
                provider = self._provider_order[idx]
                # Skip providers that recently failed (but still include as fallback)
                if provider not in self._failed_providers:
                    providers_to_try.append(provider)
            # Add failed providers as last resort
            for p in self._failed_providers:
                if p not in providers_to_try:
                    providers_to_try.append(p)
            # Advance index for next call (round-robin)
            self._provider_index = (self._provider_index + 1) % len(self._provider_order)

        self.logger.debug(f"Email providers to try: {providers_to_try}")

        for provider in providers_to_try:
            try:
                result = self._generate_from_provider(provider)
                if result:
                    self._failed_providers.discard(provider)
                    self._provider_fail_counts[provider] = 0
                    self.logger.info(f"Generated email from {provider}: {result['email']}")
                    return result
            except Exception as e:
                self.logger.warning(f"Failed to generate email from {provider}: {e}")
                self._provider_fail_counts[provider] = self._provider_fail_counts.get(provider, 0) + 1
                if self._provider_fail_counts[provider] >= 3:
                    self._failed_providers.add(provider)
                continue

        # Ultimate fallback - generate local random email with guerrillamail format
        login = ''.join(random.choices(string.ascii_lowercase, k=8))
        email = f"{login}@guerrillamailblock.com"
        self.logger.warning(f"All providers failed, using fallback email: {email}")
        return {
            'email': email,
            'provider': 'fallback',
            'login': login,
            'domain': 'guerrillamailblock.com'
        }

    def _generate_from_provider(self, provider: str) -> Optional[Dict[str, str]]:
        """Generate email from a specific provider"""
        if provider == 'guerrillamail':
            response = requests.get(self.providers[provider]['generate_url'], timeout=10)
            if response.status_code == 200:
                data = response.json()
                email = data.get('email_addr')
                sid = data.get('sid_token')
                if email and sid:
                    return {
                        'email': email,
                        'provider': provider,
                        'sid_token': sid,
                        'login': email.split('@')[0],
                        'domain': email.split('@')[1]
                    }
        
        elif provider == 'mail_tm':
            # First get available domains
            domains_resp = requests.get(self.providers[provider]['domains_url'], timeout=10)
            if domains_resp.status_code == 200:
                domains = domains_resp.json().get('hydra:member', [])
                if domains:
                    domain = domains[0]['domain']
                    login = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
                    email = f"{login}@{domain}"
                    password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
                    
                    # Create account
                    create_resp = requests.post(
                        self.providers[provider]['generate_url'],
                        json={'address': email, 'password': password},
                        timeout=10
                    )
                    if create_resp.status_code == 201:
                        data = create_resp.json()
                        return {
                            'email': email,
                            'provider': provider,
                            'login': login,
                            'domain': domain,
                            'mail_tm_id': data.get('id'),
                            'mail_tm_password': password
                        }
        
        elif provider == 'dropmail':
            # GraphQL query for dropmail
            query = '''
            {
                introduceSession {
                    id
                    addresses {
                        address
                    }
                }
            }
            '''
            response = requests.post(
                self.providers[provider]['generate_url'],
                json={'query': query},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                session = data.get('data', {}).get('introduceSession', {})
                addresses = session.get('addresses', [])
                if addresses:
                    email = addresses[0]['address']
                    return {
                        'email': email,
                        'provider': provider,
                        'session_id': session.get('id'),
                        'login': email.split('@')[0],
                        'domain': email.split('@')[1]
                    }
        
        elif provider == 'tempmail_lol':
            response = requests.get(self.providers[provider]['generate_url'], timeout=10)
            if response.status_code == 200:
                data = response.json()
                email = data.get('address')
                token = data.get('token')
                if email and token:
                    return {
                        'email': email,
                        'provider': provider,
                        'token': token,
                        'login': email.split('@')[0],
                        'domain': email.split('@')[1]
                    }
        
        elif provider == 'dispostable':
            login = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
            email = f"{login}@dispostable.com"
            return {
                'email': email,
                'provider': provider,
                'login': login,
                'domain': 'dispostable.com'
            }
        
        elif provider == 'mailinator':
            login = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
            email = f"{login}@mailinator.com"
            return {
                'email': email,
                'provider': provider,
                'login': login,
                'domain': 'mailinator.com'
            }
        
        elif provider == 'temp_mail_org':
            response = requests.get(self.providers[provider]['generate_url'], timeout=10)
            if response.status_code == 200:
                data = response.json()
                email = data.get('email')
                token = data.get('token')
                if email and token:
                    return {
                        'email': email,
                        'provider': provider,
                        'token': token,
                        'login': email.split('@')[0],
                        'domain': email.split('@')[1]
                    }
        
        elif provider == '10minutemail':
            response = requests.get(self.providers[provider]['generate_url'], timeout=10)
            if response.status_code == 200:
                data = response.json()
                email = data.get('mail_get_mail')
                if email:
                    return {
                        'email': email,
                        'provider': provider,
                        'login': email.split('@')[0],
                        'domain': email.split('@')[1]
                    }
        
        elif provider == 'throwaway_email':
            response = requests.get(self.providers[provider]['generate_url'], timeout=10)
            if response.status_code == 200:
                data = response.json()
                email = data.get('email')
                if email:
                    return {
                        'email': email,
                        'provider': provider,
                        'login': email.split('@')[0],
                        'domain': email.split('@')[1]
                    }
        
        elif provider == 'maildrop':
            login = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
            email = f"{login}@maildrop.cc"
            return {
                'email': email,
                'provider': provider,
                'login': login,
                'domain': 'maildrop.cc'
            }
        
        elif provider == 'yopmail':
            login = ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))
            email = f"{login}@yopmail.com"
            return {
                'email': email,
                'provider': provider,
                'login': login,
                'domain': 'yopmail.com'
            }
        
        elif provider == 'mohmal':
            response = requests.post(
                self.providers[provider]['generate_url'],
                json={'count': 1},
                timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                if data and len(data) > 0:
                    email_data = data[0]
                    email = email_data.get('email')
                    if email:
                        return {
                            'email': email,
                            'provider': provider,
                            'login': email.split('@')[0],
                            'domain': email.split('@')[1]
                        }
        
        elif provider == 'tempail':
            response = requests.post(self.providers[provider]['generate_url'], timeout=10)
            if response.status_code == 200:
                data = response.json()
                email = data.get('email')
                if email:
                    return {
                        'email': email,
                        'provider': provider,
                        'login': email.split('@')[0],
                        'domain': email.split('@')[1]
                    }
        
        return None

    def get_verification_code(self, email_data: Dict[str, str], retries: int = 60, wait_between_checks: int = 3) -> Optional[str]:
        """Fetch verification code from email with provider-specific handling - IMPROVED TIMING"""
        provider = email_data.get('provider', 'guerrillamail')
        email = email_data.get('email')

        self.logger.info(f"[TIMING] Starting email check for {email} (provider: {provider})")
        start_time = time.time()

        for i in range(retries):
            try:
                elapsed = time.time() - start_time
                self.logger.debug(f"[TIMING] Check attempt {i+1}/{retries} at {elapsed:.1f}s")
                
                code = self._check_messages_for_provider(email_data, provider)
                if code:
                    self.logger.info(f"✓ Found verification code: {code} (after {elapsed:.1f}s, {i+1} attempts)")
                    return code

            except requests.RequestException as e:
                self.logger.debug(f"Network error during email check: {e}")

            if i < retries - 1:  # Don't sleep on last attempt
                time.sleep(wait_between_checks)  # Configurable wait time

        elapsed = time.time() - start_time
        self.logger.warning(f"✗ No verification code found after {retries} attempts ({elapsed:.1f}s total)")
        return None

    async def get_verification_code_async(self, email_data: Dict[str, str], retries: int = 60, wait_between_checks: int = 1) -> Optional[str]:
        """ASYNC VERSION: Fetch verification code from email with parallel provider checking - MUCH FASTER"""
        if not HAS_ASYNC_HTTP:
            return self.get_verification_code(email_data, retries, wait_between_checks)
            
        provider = email_data.get('provider', 'guerrillamail')
        email = email_data.get('email')

        self.logger.info(f"[ASYNC] Starting parallel email check for {email} (provider: {provider})")
        start_time = time.time()

        # Try multiple providers in parallel for the first few attempts
        parallel_providers = [provider]  # Start with the main provider
        
        # Add backup providers for parallel checking (limit to 2 total for efficiency)
        backup_providers = ['guerrillamail', 'mail_tm', 'dispostable', 'mailinator']
        for backup in backup_providers:
            if backup != provider and backup not in self._failed_providers:
                parallel_providers.append(backup)
                if len(parallel_providers) >= 2:  # Limit to 2 parallel checks for speed
                    break

        for i in range(retries):
            try:
                elapsed = time.time() - start_time
                self.logger.debug(f"[ASYNC] Check attempt {i+1}/{retries} at {elapsed:.1f}s")
                
                # Check all providers in parallel
                tasks = []
                for prov in parallel_providers:
                    test_email_data = email_data.copy()
                    test_email_data['provider'] = prov
                    tasks.append(self._check_messages_async(test_email_data, prov))
                
                if HAS_UVLOOP:
                    async with aiohttp.ClientSession() as session:
                        results = await asyncio.gather(*tasks, return_exceptions=True)
                else:
                    results = await asyncio.gather(*tasks, return_exceptions=True)
                
                for result in results:
                    if isinstance(result, Exception):
                        continue
                    if result:
                        self.logger.info(f"✓ Found verification code: {result} (after {elapsed:.1f}s, {i+1} attempts)")
                        return result

            except Exception as e:
                self.logger.debug(f"Error during async email check: {e}")

            if i < retries - 1:  # Don't sleep on last attempt
                await asyncio.sleep(wait_between_checks)  # Faster async sleep

        elapsed = time.time() - start_time
        self.logger.warning(f"✗ No verification code found after {retries} attempts ({elapsed:.1f}s total)")
        return None

    def _check_messages_for_provider(self, email_data: Dict[str, str], provider: str) -> Optional[str]:
        """Check messages for a specific provider - SUBJECT LINE FIRST"""
        # General helper to persist raw provider responses for debugging
        def _dump_response_for_debug(name: str, resp_text: str):
            try:
                os.makedirs('logs', exist_ok=True)
                stamp = int(time.time())
                fn = f"logs/email_{provider}_{name}_{stamp}.json"
                with open(fn, 'w', encoding='utf-8') as f:
                    f.write(resp_text)
                self.logger.debug(f"Wrote raw email response to {fn}")
            except Exception:
                pass

        if provider == 'guerrillamail':
            sid = email_data.get('sid_token')
            if not sid:
                return None
            url = self.providers[provider]['messages_url'].format(sid=sid)
            response = requests.get(url, timeout=8)

            if response.status_code == 200:
                # Persist raw response to logs to diagnose missed messages
                _dump_response_for_debug(email_data.get('login', sid), response.text)
                data = response.json()
                messages = data.get('list', []) or data.get('messages', [])
                if messages:
                    # Check most recent messages first (up to 10)
                    for message in messages[:10]:
                        subject = (message.get('mail_subject') or message.get('subject') or '')
                        sender = (message.get('mail_from') or message.get('from') or '')

                        # Allow broad check for Instagram in sender or subject/body
                        if 'instagram' not in sender.lower() and 'instagram' not in subject.lower():
                            # still try body for safety
                            pass

                        # Check subject FIRST
                        self.logger.debug(f"Checking Guerrillamail message - Subject: {subject}")
                        code = self._extract_verification_code(subject)
                        if code:
                            self.logger.info(f"Found code in SUBJECT line: {code}")
                            return code

                        # Fallback to body variants
                        content = (message.get('mail_body') or message.get('mail_text') or message.get('body') or '')
                        code = self._extract_verification_code(content)
                        if code:
                            self.logger.info(f"Found code in body: {code}")
                            return code

        elif provider == 'mail_tm':
            mail_tm_id = email_data.get('mail_tm_id')
            mail_tm_password = email_data.get('mail_tm_password')
            if not mail_tm_id or not mail_tm_password:
                return None
            
            # Get JWT token first
            token_resp = requests.post(
                'https://api.mail.tm/token',
                json={'address': email_data['email'], 'password': mail_tm_password},
                timeout=5
            )
            if token_resp.status_code == 200:
                token = token_resp.json().get('token')
                if token:
                    # Get messages
                    msg_resp = requests.get(
                        self.providers[provider]['messages_url'],
                        headers={'Authorization': f'Bearer {token}'},
                        timeout=5
                    )
                    if msg_resp.status_code == 200:
                        resp_text = msg_resp.text
                        _dump_response_for_debug(email_data.get('login', mail_tm_id), resp_text)
                        messages = msg_resp.json().get('hydra:member', [])
                        if messages:
                            # Try up to 5 recent messages
                            for m in messages[:5]:
                                msg_id = m.get('id')
                                try:
                                    full_msg = requests.get(
                                        f'https://api.mail.tm/messages/{msg_id}',
                                        headers={'Authorization': f'Bearer {token}'},
                                        timeout=8
                                    )
                                except Exception:
                                    continue
                                if full_msg.status_code == 200:
                                    msg_data = full_msg.json()
                                    content = msg_data.get('text', '') or msg_data.get('html', '') or msg_data.get('body', '')
                                    subject = msg_data.get('subject', '')
                                    full_text = f"{subject} {content}"
                                    code = self._extract_verification_code(full_text)
                                    if code:
                                        return code

        elif provider == 'dropmail':
            session_id = email_data.get('session_id')
            if not session_id:
                return None
            
            query = '''
            {
                session(id: "%s") {
                    mails {
                        rawSize
                        fromAddr
                        toAddr
                        downloadUrl
                        text
                        headerSubject
                    }
                }
            }
            ''' % session_id
            response = requests.post(
                self.providers[provider]['generate_url'],
                json={'query': query},
                timeout=5
            )
            if response.status_code == 200:
                data = response.json()
                mails = data.get('data', {}).get('session', {}).get('mails', [])
                if mails:
                    mail = mails[0]
                    content = mail.get('text', '')
                    subject = mail.get('headerSubject', '')
                    full_text = f"{subject} {content}"
                    return self._extract_verification_code(full_text)

        elif provider == 'tempmail_lol':
            token = email_data.get('token')
            if not token:
                return None
            url = self.providers[provider]['messages_url'].format(token=token)
            response = requests.get(url, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                emails = data.get('email', [])
                if emails:
                    email_msg = emails[0]
                    content = email_msg.get('body', '')
                    subject = email_msg.get('subject', '')
                    full_text = f"{subject} {content}"
                    return self._extract_verification_code(full_text)

        elif provider == 'dispostable':
            login = email_data.get('login')
            if not login:
                return None
            url = f"https://www.dispostable.com/api/v1/inbox/{login}"
            response = requests.get(url, timeout=8)
            if response.status_code == 200:
                _dump_response_for_debug(login, response.text)
                data = response.json()
                messages = data.get('messages') or data.get('items') or []
                if messages:
                    # Check latest up to 10 messages
                    for msg in messages[:10]:
                        # dispostable may include different keys
                        content = msg.get('body') or msg.get('text') or msg.get('content') or ''
                        subject = msg.get('subject') or msg.get('header') or ''
                        full_text = f"{subject} {content}"
                        code = self._extract_verification_code(full_text)
                        if code:
                            return code

        elif provider == 'mailinator':
            login = email_data.get('login')
            if not login:
                return None
            url = self.providers[provider]['generate_url'].format(login=login)
            response = requests.get(url, timeout=8)
            if response.status_code == 200:
                data = response.json()
                messages = data.get('messages', [])
                if messages:
                    for msg in messages[:5]:
                        subject = msg.get('subject', '')
                        from_field = msg.get('from', '')
                        # Check if from Instagram
                        if 'instagram' in from_field.lower() or 'instagram' in subject.lower():
                            # Get full message
                            msg_id = msg.get('id')
                            if msg_id:
                                msg_url = f"https://www.mailinator.com/api/v1/message/{msg_id}"
                                msg_response = requests.get(msg_url, timeout=5)
                                if msg_response.status_code == 200:
                                    msg_data = msg_response.json()
                                    content = msg_data.get('data', {}).get('parts', [{}])[0].get('body', '')
                                    full_text = f"{subject} {content}"
                                    code = self._extract_verification_code(full_text)
                                    if code:
                                        return code

        elif provider == 'temp_mail_org':
            token = email_data.get('token')
            if not token:
                return None
            headers = {'Authorization': f'Bearer {token}'}
            response = requests.get('https://temp-mail.org/en/api/messages', headers=headers, timeout=5)
            if response.status_code == 200:
                messages = response.json()
                if messages:
                    for msg in messages[:5]:
                        msg_id = msg.get('id')
                        if msg_id:
                            msg_response = requests.get(f'https://temp-mail.org/en/api/messages/{msg_id}', headers=headers, timeout=5)
                            if msg_response.status_code == 200:
                                msg_data = msg_response.json()
                                content = msg_data.get('body', '')
                                subject = msg_data.get('subject', '')
                                full_text = f"{subject} {content}"
                                code = self._extract_verification_code(full_text)
                                if code:
                                    return code

        elif provider == '10minutemail':
            # 10minutemail has limited API, try direct mailbox check
            login = email_data.get('login')
            domain = email_data.get('domain')
            if login and domain:
                # Try to check mailbox directly
                mailbox_url = f"https://10minutemail.com/10MinuteMail/api/messages"
                response = requests.get(mailbox_url, timeout=5)
                if response.status_code == 200:
                    messages = response.json()
                    if messages:
                        for msg in messages[:5]:
                            subject = msg.get('subject', '')
                            content = msg.get('body', '')
                            full_text = f"{subject} {content}"
                            code = self._extract_verification_code(full_text)
                            if code:
                                return code

        elif provider == 'throwaway_email':
            login = email_data.get('login')
            if not login:
                return None
            url = f"https://www.throwaway.email/api/v1/inbox/{login}"
            response = requests.get(url, timeout=8)
            if response.status_code == 200:
                messages = response.json()
                if messages:
                    for msg in messages[:5]:
                        content = msg.get('body', '')
                        subject = msg.get('subject', '')
                        full_text = f"{subject} {content}"
                        code = self._extract_verification_code(full_text)
                        if code:
                            return code

        elif provider == 'maildrop':
            login = email_data.get('login')
            if not login:
                return None
            url = self.providers[provider]['generate_url'].format(login=login)
            response = requests.get(url, timeout=8)
            if response.status_code == 200:
                messages = response.json()
                if messages:
                    for msg in messages[:5]:
                        content = msg.get('text', '')
                        subject = msg.get('subject', '')
                        full_text = f"{subject} {content}"
                        code = self._extract_verification_code(full_text)
                        if code:
                            return code

        elif provider == 'yopmail':
            login = email_data.get('login')
            if not login:
                return None
            url = self.providers[provider]['generate_url'].format(login=login)
            response = requests.get(url, timeout=8)
            if response.status_code == 200:
                messages = response.json()
                if messages:
                    for msg in messages[:5]:
                        msg_id = msg.get('id')
                        if msg_id:
                            msg_url = f"https://yopmail.com/api/v1/mail/{login}/{msg_id}"
                            msg_response = requests.get(msg_url, timeout=5)
                            if msg_response.status_code == 200:
                                msg_data = msg_response.json()
                                content = msg_data.get('content', '')
                                subject = msg_data.get('subject', '')
                                full_text = f"{subject} {content}"
                                code = self._extract_verification_code(full_text)
                                if code:
                                    return code

        elif provider == 'mohmal':
            # Mohmal has limited API, try direct check
            login = email_data.get('login')
            if not login:
                return None
            url = f"https://www.mohmal.com/api/v1/messages/{login}"
            response = requests.get(url, timeout=8)
            if response.status_code == 200:
                messages = response.json()
                if messages:
                    for msg in messages[:5]:
                        content = msg.get('body', '')
                        subject = msg.get('subject', '')
                        full_text = f"{subject} {content}"
                        code = self._extract_verification_code(full_text)
                        if code:
                            return code

        elif provider == 'tempail':
            login = email_data.get('login')
            if not login:
                return None
            url = f"https://tempail.com/api/v1/messages/{login}"
            response = requests.get(url, timeout=8)
            if response.status_code == 200:
                messages = response.json()
                if messages:
                    for msg in messages[:5]:
                        content = msg.get('body', '')
                        subject = msg.get('subject', '')
                        full_text = f"{subject} {content}"
                        code = self._extract_verification_code(full_text)
                        if code:
                            return code

        return None

    async def _check_messages_async(self, email_data: Dict[str, str], provider: str) -> Optional[str]:
        """ASYNC VERSION: Check messages for a specific provider - MUCH FASTER"""
        if not HAS_ASYNC_HTTP:
            # Fallback to sync version
            return self._check_messages_for_provider(email_data, provider)
            
        try:
            async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=10)) as session:
                return await self._check_provider_async(session, email_data, provider)
        except Exception:
            # Fallback to sync on error
            return self._check_messages_for_provider(email_data, provider)

    async def _check_provider_async(self, session: aiohttp.ClientSession, email_data: Dict[str, str], provider: str) -> Optional[str]:
        """Async provider-specific message checking"""
        if provider == 'guerrillamail':
            sid = email_data.get('sid_token')
            if not sid:
                return None
            url = self.providers[provider]['messages_url'].format(sid=sid)
            
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    messages = data.get('list', []) or data.get('messages', [])
                    if messages:
                        for message in messages[:10]:
                            subject = (message.get('mail_subject') or message.get('subject') or '')
                            sender = (message.get('mail_from') or message.get('from') or '')
                            
                            if 'instagram' not in sender.lower() and 'instagram' not in subject.lower():
                                continue
                            
                            code = self._extract_verification_code(subject)
                            if code:
                                return code
                            
                            content = (message.get('mail_body') or message.get('mail_text') or message.get('body') or '')
                            code = self._extract_verification_code(content)
                            if code:
                                return code

        elif provider == 'mail_tm':
            mail_tm_id = email_data.get('mail_tm_id')
            mail_tm_password = email_data.get('mail_tm_password')
            if not mail_tm_id or not mail_tm_password:
                return None
            
            # Get JWT token first
            token_url = 'https://api.mail.tm/token'
            async with session.post(token_url, json={'address': email_data['email'], 'password': mail_tm_password}) as token_resp:
                if token_resp.status == 200:
                    token_data = await token_resp.json()
                    token = token_data.get('token')
                    if token:
                        headers = {'Authorization': f'Bearer {token}'}
                        async with session.get(self.providers[provider]['messages_url'], headers=headers) as msg_resp:
                            if msg_resp.status == 200:
                                messages = await msg_resp.json()
                                messages = messages.get('hydra:member', [])
                                if messages:
                                    for m in messages[:5]:
                                        msg_id = m.get('id')
                                        msg_url = f'https://api.mail.tm/messages/{msg_id}'
                                        async with session.get(msg_url, headers=headers) as full_msg:
                                            if full_msg.status == 200:
                                                msg_data = await full_msg.json()
                                                content = msg_data.get('text', '') or msg_data.get('html', '') or msg_data.get('body', '')
                                                subject = msg_data.get('subject', '')
                                                full_text = f"{subject} {content}"
                                                code = self._extract_verification_code(full_text)
                                                if code:
                                                    return code

        elif provider == 'dispostable':
            login = email_data.get('login')
            if not login:
                return None
            url = f"https://www.dispostable.com/api/v1/inbox/{login}"
            
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    messages = data.get('messages') or data.get('items') or []
                    if messages:
                        for msg in messages[:10]:
                            content = msg.get('body') or msg.get('text') or msg.get('content') or ''
                            subject = msg.get('subject') or msg.get('header') or ''
                            full_text = f"{subject} {content}"
                            code = self._extract_verification_code(full_text)
                            if code:
                                return code

        elif provider == 'mailinator':
            login = email_data.get('login')
            if not login:
                return None
            url = self.providers[provider]['generate_url'].format(login=login)
            
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    messages = data.get('messages', [])
                    if messages:
                        for msg in messages[:5]:
                            subject = msg.get('subject', '')
                            from_field = msg.get('from', '')
                            if 'instagram' in from_field.lower() or 'instagram' in subject.lower():
                                msg_id = msg.get('id')
                                if msg_id:
                                    msg_url = f"https://www.mailinator.com/api/v1/message/{msg_id}"
                                    async with session.get(msg_url) as msg_response:
                                        if msg_response.status == 200:
                                            msg_data = await msg_response.json()
                                            content = msg_data.get('data', {}).get('parts', [{}])[0].get('body', '')
                                            full_text = f"{subject} {content}"
                                            code = self._extract_verification_code(full_text)
                                            if code:
                                                return code

        # Add more async providers as needed...
        
        return None

    def _extract_verification_code(self, text: str) -> Optional[str]:
            
        # Try multiple patterns (Instagram typically uses: "182390 is your Instagram code")
        patterns = [
            r'(\d{6})\s+is your',  # "182390 is your" - MOST COMMON IN SUBJECT
            r'\b(\d{6})\b',  # 6 digits alone
            r'code[:\s]+(\d{6})',  # code: 123456
            r'verification[:\s]+(\d{6})',  # verification: 123456
            r'confirm[:\s]+(\d{6})',  # confirm: 123456
            r'enter[:\s]+(\d{6})',  # enter: 123456
            r'instagram.*?(\d{6})',  # instagram...123456
        ]

        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                code = match.group(1) if match.groups() else match.group(0)
                return code.strip()

        return None

class AccountGenerator:
    """Automated Instagram account creation inspired by IG-Creator"""

    def __init__(self, proxy_manager: AdvancedProxyManager):
        self.proxy_manager = proxy_manager
        self.fake = Faker()
        self.created_accounts = []
        self.logger = logging.getLogger(__name__)

        # Initialize email manager
        self.email_manager = EmailManager()

        # Initialize encryption key
        self.encryption_key = self._get_or_create_key()
        self.cipher = Fernet(self.encryption_key)

        # Don't block on proxy initialization - will be done lazily when needed
        self._proxies_initialized = False

    def _ensure_proxies_initialized(self):
        """Ensure proxy manager has working proxies (lazy initialization)"""
        if self._proxies_initialized:
            return
            
        try:
            # Check if proxies are already available
            proxy = self.proxy_manager.get_proxy()
            if proxy is not None:
                self._proxies_initialized = True
                self.logger.info(f"Proxies already available")
                return
                
            self.logger.info("No proxies available, will proceed without proxy initialization")
            # Mark as initialized to avoid repeated attempts
            self._proxies_initialized = True
            
        except Exception as e:
            self.logger.warning(f"Could not check proxies: {e}. Will continue without proxies.")
            self._proxies_initialized = True

    def _get_or_create_key(self) -> bytes:
        """Get or create encryption key for passwords"""
        key_file = ".bot_key"
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            # Generate a new key
            key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(key)
            # Add to .gitignore if it exists
            self._update_gitignore()
            return key

    def _update_gitignore(self):
        """Add sensitive files to .gitignore"""
        gitignore_files = [".bot_key", "bot_accounts_*.json", "final_summary_*.json"]
        
        if os.path.exists(".gitignore"):
            with open(".gitignore", "r") as f:
                existing = f.read()
        else:
            existing = ""
        
        needs_update = False
        for file_pattern in gitignore_files:
            if file_pattern not in existing:
                existing += f"\n{file_pattern}"
                needs_update = True
        
        if needs_update:
            with open(".gitignore", "w") as f:
                f.write(existing.strip())

    def _ensure_verification_sent(self, driver) -> None:
        """Try to trigger/send the verification email on the page by clicking likely buttons.
        This helps when the UI requires an explicit 'Send code' or similar action."""
        try:
            send_selectors = [
                "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'send code')]",
                "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'send')]",
                "//a[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'send')]",
                "//button[contains(@aria-label, 'Send') or contains(@aria-label, 'send')]",
                "//*[contains(text(), 'Send code') or contains(text(), 'Send') or contains(text(), 'Send again')]",
            ]
            for sel in send_selectors:
                try:
                    elems = driver.find_elements(By.XPATH, sel)
                    for e in elems:
                        if e.is_displayed() and e.is_enabled():
                            try:
                                e.click()
                                self.logger.info(f"Clicked potential send/resend element: '{e.text or e.get_attribute('aria-label')}'")
                                time.sleep(1)
                            except Exception:
                                # fallback to JS click
                                driver.execute_script('arguments[0].click();', e)
                                time.sleep(1)
                except Exception:
                    continue
        except Exception as ex:
            self.logger.debug(f"_ensure_verification_sent exception: {ex}")

    def _start_email_poller(self, email_data: Dict[str, str], result_container: Dict[str, Optional[str]], stop_event: threading.Event, interval: int = 3) -> threading.Thread:
        """Start a background thread that polls the email provider for a verification code.
        Writes found code into result_container['code'] and sets stop_event when done.
        Returns the Thread object so caller can join if needed.
        """
        def poller():
            self.logger.debug("Email poller thread started")
            # keep trying until stopped or code found
            while not stop_event.is_set():
                try:
                    code = self.email_manager.get_verification_code(email_data, retries=1, wait_between_checks=1)
                    if code:
                        result_container['code'] = code
                        self.logger.info(f"[Email Poller] Found verification code: {code}")
                        stop_event.set()
                        break
                except Exception as e:
                    self.logger.debug(f"Email poller error: {e}")
                # Wait interval seconds or break early if stopped
                for _ in range(max(1, interval)):
                    if stop_event.is_set():
                        break
                    time.sleep(1)
            self.logger.debug("Email poller thread exiting")

        t = threading.Thread(target=poller, daemon=True)
        t.start()
        return t

    def encrypt_password(self, password: str) -> str:
        """Encrypt password for secure storage"""
        return self.cipher.encrypt(password.encode()).decode()

    def decrypt_password(self, encrypted_password: str) -> str:
        """Decrypt password for use"""
        return self.cipher.decrypt(encrypted_password.encode()).decode()

    def generate_username(self, base_username: str = None) -> str:
        """Generate realistic Instagram username with minimum 12 characters and uniqueness"""
        import re
        import hashlib
        
        # Helper to clean words - remove spaces and special characters
        def clean_word(word):
            # Remove spaces, keep only alphanumeric and underscores
            cleaned = re.sub(r'[^a-z0-9]', '', word.lower())
            return cleaned if cleaned else None
        
        # Generate unique timestamp-based suffix
        unique_suffix = hashlib.md5(f"{time.time()}{random.random()}".encode()).hexdigest()[:6]
        
        if base_username:
            # If we have a base username, modify it to make it unique
            base = clean_word(base_username) or 'user'
            # Ensure base is at least 4 chars
            while len(base) < 4:
                base += random.choice(string.ascii_lowercase)
            
            # Add random elements for uniqueness
            suffix_parts = [
                str(random.randint(100, 9999)),
                unique_suffix,
                ''.join(random.choices(string.ascii_lowercase, k=3))
            ]
            suffix = random.choice(suffix_parts)
            username = f"{base}{suffix}"
        else:
            # Generate candidate words and clean them
            raw_words = [
                self.fake.first_name(),
                self.fake.last_name(),
                self.fake.word(),
            ]
            
            # Clean all words and filter out empty ones
            words = [w for w in (clean_word(word) for word in raw_words) if w and len(w) >= 3]
            
            # Ensure we have at least 2 words
            while len(words) < 2:
                extra = clean_word(self.fake.word())
                if extra and len(extra) >= 3:
                    words.append(extra)
            
            # Select 2 words for longer username
            selected_words = random.sample(words, min(2, len(words)))

            # Add separators
            separators = ['.', '_', '']
            separator = random.choice(separators)
            username = separator.join(selected_words)
            
            # Add unique numeric/alphanumeric suffix
            suffix_type = random.choice(['numbers', 'mixed', 'timestamp'])
            if suffix_type == 'numbers':
                suffix = str(random.randint(1000, 99999))
            elif suffix_type == 'mixed':
                suffix = ''.join(random.choices(string.ascii_lowercase + string.digits, k=4))
            else:
                suffix = unique_suffix
            
            username = f"{username}{suffix}"
        
        # Final cleanup - ensure no invalid characters
        username = re.sub(r'[^a-z0-9._]', '', username.lower())
        
        # Ensure username starts with a letter (Instagram requirement)
        if username and not username[0].isalpha():
            username = random.choice('abcdefghijklmnopqrstuvwxyz') + username
        
        # ENSURE MINIMUM 12 CHARACTERS - this is critical
        while len(username) < 12:
            # Add more characters to reach minimum length
            if random.random() < 0.5:
                username += str(random.randint(0, 9))
            else:
                username += random.choice(string.ascii_lowercase)
        
        # Instagram username limit is 30 characters
        username = username[:30]
        
        self.logger.debug(f"Generated username: {username} (length: {len(username)})")
        return username

        return username[:30]  # Instagram limit

    def generate_password(self) -> str:
        """Generate strong password"""
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(random.choice(chars) for _ in range(12))

    def generate_email(self) -> Dict[str, str]:
        """Generate functional temporary email using multiple providers"""
        return self.email_manager.generate_email()

    def get_verification_code(self, email_data: Dict[str, str], retries: int = 60) -> Optional[str]:
        """Fetch verification code from email using EmailManager"""
        return self.email_manager.get_verification_code(email_data, retries)
    
    def detect_captcha(self, driver) -> bool:
        """Detect if CAPTCHA page is shown"""
        try:
            page_source = driver.page_source.lower()
            page_text = driver.find_element(By.TAG_NAME, 'body').text.lower()
            
            captcha_indicators = [
                'confirm you\'re human',
                'confirm youre human',
                'enter the code from the image',
                'can\'t read this text',
                'hear this code',
                'get a new code',
                'security check',
                'verify you\'re human',
            ]
            
            for indicator in captcha_indicators:
                if indicator in page_source or indicator in page_text:
                    self.logger.warning(f"CAPTCHA detected: '{indicator}'")
                    return True
            
            # Check for distorted text image (common CAPTCHA element)
            try:
                captcha_images = driver.find_elements(By.XPATH, "//img[contains(@alt, 'captcha') or contains(@src, 'captcha')]")
                if captcha_images:
                    self.logger.warning("CAPTCHA image element detected")
                    return True
            except:
                pass
                
            return False
        except Exception as e:
            self.logger.debug(f"Error detecting CAPTCHA: {e}")
            return False
    
    def handle_captcha(self, driver, screenshot_path: str = None) -> bool:
        """Handle CAPTCHA page using ML techniques if available"""
        return self.handle_captcha_with_ml(driver, screenshot_path)

    def handle_captcha_with_ml(self, driver, screenshot_path: str = None) -> bool:
        """Handle CAPTCHA using OCR and ML techniques"""
        if not HAS_OCR or not HAS_TESSERACT:
            self.logger.warning("OCR libraries not available. Falling back to manual CAPTCHA handling.")
            return self.handle_captcha_fallback(driver, screenshot_path)
        
        self.logger.info("Attempting OCR-powered CAPTCHA solving...")
        
        try:
            # Find CAPTCHA image
            captcha_img = None
            try:
                # Try common CAPTCHA image selectors
                selectors = [
                    "img[alt*='captcha']",
                    "img[src*='captcha']",
                    ".captcha img",
                    "#captcha img",
                    "img.captcha-image"
                ]
                
                for selector in selectors:
                    try:
                        captcha_img = driver.find_element(By.CSS_SELECTOR, selector)
                        if captcha_img.is_displayed():
                            break
                    except:
                        continue
                
                if not captcha_img:
                    # Try XPath for distorted text images
                    captcha_img = driver.find_element(By.XPATH, "//img[contains(@alt, 'text') or contains(@alt, 'code')]")
                    
            except Exception as e:
                self.logger.warning(f"Could not find CAPTCHA image element: {e}")
                # Fallback: take full screenshot and try to extract
                if screenshot_path:
                    driver.save_screenshot(screenshot_path)
                    self.logger.info(f"Full screenshot saved for manual analysis: {screenshot_path}")
                return self.handle_captcha_fallback(driver, screenshot_path)
            
            # Get image data
            img_src = captcha_img.get_attribute('src')
            if img_src and img_src.startswith('data:image'):
                # Base64 encoded image
                img_data = img_src.split(',')[1]
                img = Image.open(io.BytesIO(base64.b64decode(img_data)))
            elif img_src:
                # URL image
                response = requests.get(img_src)
                img = Image.open(io.BytesIO(response.content))
            else:
                # Screenshot the element
                location = captcha_img.location
                size = captcha_img.size
                driver.save_screenshot('/tmp/full_screenshot.png')
                full_img = Image.open('/tmp/full_screenshot.png')
                img = full_img.crop((location['x'], location['y'], location['x'] + size['width'], location['y'] + size['height']))
            
            # Preprocess image for OCR
            img = img.convert('RGB')
            
            # Convert to grayscale for better OCR
            img_gray = img.convert('L')
            
            # Enhance contrast
            from PIL import ImageEnhance
            enhancer = ImageEnhance.Contrast(img_gray)
            img_enhanced = enhancer.enhance(2.0)
            
            # Apply threshold to get binary image
            img_binary = img_enhanced.point(lambda x: 0 if x < 128 else 255, '1')
            
            # Use pytesseract to extract text
            try:
                captcha_text = pytesseract.image_to_string(img_binary, config='--psm 8 --oem 3 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ')
                captcha_text = captcha_text.strip().upper()
            except Exception as e:
                self.logger.warning(f"Tesseract OCR failed: {e}. Trying alternative method.")
                captcha_text = self._simple_ocr(img_binary)
            
            self.logger.info(f"OCR extracted CAPTCHA text: '{captcha_text}'")
            
            if not captcha_text or len(captcha_text) < 3:
                # Try alternative OCR method
                captcha_text = self._simple_ocr(img_binary)
                if not captcha_text or len(captcha_text) < 3:
                    self.logger.warning("OCR failed to extract meaningful text. Falling back to manual handling.")
                    return self.handle_captcha_fallback(driver, screenshot_path)
            
            # Find CAPTCHA input field
            captcha_input = None
            try:
                input_selectors = [
                    "input[name*='captcha']",
                    "input[id*='captcha']",
                    "input[placeholder*='code']",
                    "input[placeholder*='text']",
                    ".captcha input",
                    "#captcha input"
                ]
                
                for selector in input_selectors:
                    try:
                        captcha_input = driver.find_element(By.CSS_SELECTOR, selector)
                        if captcha_input.is_displayed():
                            break
                    except:
                        continue
                
                if not captcha_input:
                    # Try by proximity to image
                    captcha_input = driver.find_element(By.XPATH, "//input[@type='text' and preceding::img[contains(@alt, 'captcha')]]")
                    
            except Exception as e:
                self.logger.error(f"Could not find CAPTCHA input field: {e}")
                return self.handle_captcha_fallback(driver, screenshot_path)
            
            # Clear and enter the text
            captcha_input.clear()
            self.human_type(captcha_input, captcha_text)
            self.logger.info(f"Entered CAPTCHA text: {captcha_text}")
            
            # Wait a moment
            time.sleep(random.uniform(1, 3))
            
            # Try to submit CAPTCHA
            try:
                submit_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Submit') or contains(text(), 'Verify') or contains(text(), 'Continue')]")
                if submit_buttons:
                    submit_buttons[0].click()
                    self.logger.info("Clicked CAPTCHA submit button")
                else:
                    # Try pressing Enter
                    captcha_input.send_keys(Keys.RETURN)
                    self.logger.info("Pressed Enter to submit CAPTCHA")
            except Exception as e:
                self.logger.warning(f"Could not submit CAPTCHA: {e}")
            
            # Wait for result
            time.sleep(random.uniform(2, 5))
            
            # Check if CAPTCHA still present
            if self.detect_captcha(driver):
                self.logger.warning("CAPTCHA solving may have failed. Falling back to manual handling.")
                return self.handle_captcha_fallback(driver, screenshot_path)
            else:
                self.logger.info("CAPTCHA solved successfully with OCR!")
                return True
                
        except Exception as e:
            self.logger.error(f"Error in OCR CAPTCHA solving: {e}")
            return self.handle_captcha_fallback(driver, screenshot_path)

    def _simple_ocr(self, img) -> str:
        """Simple OCR using basic image processing techniques"""
        try:
            import numpy as np
            from PIL import Image
            
            # Convert to numpy array
            img_array = np.array(img)
            
            # Ensure binary image
            if len(img_array.shape) == 3:
                img_array = np.mean(img_array, axis=2)
            img_array = (img_array < 128).astype(np.uint8) * 255
            
            # Find contours or connected components
            # Simple approach: split into character regions
            height, width = img_array.shape
            
            # Find vertical projections
            vertical_proj = np.sum(img_array, axis=0) / 255
            
            # Find character boundaries (simple threshold)
            char_starts = []
            in_char = False
            for i in range(width):
                if vertical_proj[i] > height * 0.1:  # At least 10% of height has pixels
                    if not in_char:
                        char_starts.append(i)
                        in_char = True
                else:
                    in_char = False
            
            # Extract characters (simplified)
            chars = []
            for start in char_starts[:6]:  # Max 6 characters
                # Find end of character
                end = start + 20  # Assume fixed width
                if end > width:
                    end = width
                
                char_img = img_array[:, start:end]
                
                # Simple feature extraction (pixel density in quadrants)
                h, w = char_img.shape
                if h > 0 and w > 0:
                    q1 = np.sum(char_img[:h//2, :w//2]) / ((h*w)/4) if h >= 2 and w >= 2 else 0
                    q2 = np.sum(char_img[:h//2, w//2:]) / ((h*w)/4) if h >= 2 and w >= 2 else 0
                    q3 = np.sum(char_img[h//2:, :w//2]) / ((h*w)/4) if h >= 2 and w >= 2 else 0
                    q4 = np.sum(char_img[h//2:, w//2:]) / ((h*w)/4) if h >= 2 and w >= 2 else 0
                    
                    # Simple character recognition based on patterns
                    features = [q1, q2, q3, q4]
                    
                    # Very basic recognition (this is just an example)
                    if q1 > 100 and q3 > 100 and q2 < 50 and q4 < 50:
                        chars.append('1')
                    elif q1 > 100 and q2 > 100 and q3 < 50 and q4 < 50:
                        chars.append('7')
                    elif q1 < 50 and q2 < 50 and q3 > 100 and q4 > 100:
                        chars.append('2')
                    elif q1 > 100 and q2 < 50 and q3 > 100 and q4 < 50:
                        chars.append('4')
                    else:
                        chars.append('?')  # Unknown
                else:
                    chars.append('?')
            
            result = ''.join(chars)
            self.logger.info(f"Simple OCR result: '{result}'")
            return result
            
        except Exception as e:
            self.logger.error(f"Simple OCR failed: {e}")
            return ""

    def handle_captcha_fallback(self, driver, screenshot_path: str = None) -> bool:
        """Fallback CAPTCHA handling when ML is not available or fails"""
        self.logger.error("===== CAPTCHA DETECTED =====\nInstagram is showing a CAPTCHA verification page.\nThis requires manual intervention or a CAPTCHA solving service.\n\nWaiting 30 seconds for potential manual solving...")
        
        # Take screenshot for debugging
        if screenshot_path:
            try:
                driver.save_screenshot(screenshot_path)
                self.logger.info(f"CAPTCHA screenshot saved: {screenshot_path}")
            except:
                pass
        
        time.sleep(30)
        
        # Check if CAPTCHA still present
        if self.detect_captcha(driver):
            self.logger.error("CAPTCHA still present after wait. Account creation failed.")
            return False
        else:
            self.logger.info("CAPTCHA may have been solved. Continuing...")
            return True

    def create_account(self, use_proxy: bool = True, browser: str = 'chrome', mobile_emulation: bool = False) -> Optional[Dict]:
        """Create a single Instagram account with enhanced anti-detection and proxy fallback"""
        driver = None
        username = None
        email = None
        
        # Try with proxy first, then fallback to direct
        proxy_configs = [(True,), (False,)] if use_proxy else [(False,)]
        
        for use_proxy_config in proxy_configs:
            try:
                # Setup browser with enhanced anti-detection
                chrome_options = Options()
                # chrome_options.add_argument("--headless=new")  # Commented out for testing
                chrome_options.add_argument("--no-sandbox")
                chrome_options.add_argument("--disable-dev-shm-usage")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--window-size=1920,1080")
                chrome_options.add_argument("--disable-blink-features=AutomationControlled")
                chrome_options.add_argument("--disable-extensions")
                chrome_options.add_argument("--disable-infobars")
                chrome_options.add_argument("--remote-debugging-port=9222")
            
                # Realistic user agent
                user_agents = [
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                ]
                chrome_options.add_argument(f"--user-agent={random.choice(user_agents)}")
                chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
                chrome_options.add_experimental_option('useAutomationExtension', False)

                # Get proxy
                proxy = None
                if use_proxy_config[0]:  # Use the config from the loop
                    proxy = self.proxy_manager.get_proxy()
                    if proxy:
                        chrome_options.add_argument(f'--proxy-server={proxy.get_proxy_url()}')
                        self.logger.info(f"Using proxy: {proxy.host}:{proxy.port}")

                # Support multiple browsers: chrome (default) or firefox
                if browser.lower() == 'firefox':
                    from selenium.webdriver.firefox.service import Service as FFService
                    from webdriver_manager.firefox import GeckoDriverManager
                    firefox_options = None
                    try:
                        from selenium.webdriver.firefox.options import Options as FirefoxOptions
                        firefox_options = FirefoxOptions()
                        # Set headless only if originally requested in options
                        # Keep realistic UA via profile if possible
                    except:
                        firefox_options = None

                    service = FFService(GeckoDriverManager().install())
                    if firefox_options:
                        driver = webdriver.Firefox(service=service, options=firefox_options)
                    else:
                        driver = webdriver.Firefox(service=service)
                else:
                    # Chrome (default)
                    # Mobile emulation support
                    if mobile_emulation:
                        mobile_profiles = [
                            {"deviceName": "iPhone X"},
                            {"deviceName": "Pixel 2"}
                        ]
                        chrome_options.add_experimental_option("mobileEmulation", random.choice(mobile_profiles))

                    service = Service(ChromeDriverManager().install())
                    driver = webdriver.Chrome(service=service, options=chrome_options)
                driver.set_page_load_timeout(90)  # Increased timeout
                driver.implicitly_wait(15)  # Add implicit wait for element detection
            
                # Anti-detection scripts
                driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

                # Generate account details
                username = self.generate_username()
                password = self.generate_password()
                
                # For testing birthday functionality, use a test email
                # email_data = self.generate_email()
                # email = email_data['email']
                email = "testbirthday123@gmail.com"  # Use a real email for testing
                email_data = {'email': email, 'provider': 'test'}
                
                full_name = self.fake.name()

                self.logger.info(f"Attempting to create account: {username} with email: {email} (provider: {email_data.get('provider', 'unknown')})")

                # Navigate to signup
                driver.get("https://www.instagram.com/accounts/emailsignup/")
                
                time.sleep(random.uniform(3, 6))
                
                # Handle cookie consent if present
                try:
                    cookie_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Accept') or contains(text(), 'Allow') or contains(text(), 'Only Allow Essential')]")
                    if cookie_buttons:
                        cookie_buttons[0].click()
                        time.sleep(random.uniform(1, 2))
                except:
                    pass

                # Fill form with robust selectors and JS fallback (handles new Instagram layout)
                def find_input_by_multiple(driver, locators, timeout=12):
                    found = None
                    for loc in locators:
                        try:
                            found = WebDriverWait(driver, timeout).until(
                                EC.presence_of_element_located(loc)
                            )
                            if found:
                                return found
                        except Exception:
                            continue
                    return None

                # Candidate locators for each field (cover old and new layouts)
                email_locators = [
                    (By.NAME, 'emailOrPhone'),
                    (By.XPATH, "//input[contains(@placeholder, 'Mobile') or contains(@placeholder,'email')]") ,
                    (By.XPATH, "//input[contains(@aria-label, 'Mobile') or contains(@aria-label,'email')]")
                ]
                password_locators = [
                    (By.NAME, 'password'),
                    (By.XPATH, "//input[@type='password' and (contains(@placeholder,'Password') or contains(@aria-label,'Password'))]")
                ]
                fullname_locators = [
                    (By.NAME, 'fullName'),
                    (By.XPATH, "//input[contains(@placeholder,'Full name') or contains(@aria-label,'Full name')]")
                ]
                username_locators = [
                    (By.NAME, 'username'),
                    (By.XPATH, "//input[contains(@placeholder,'Username') or contains(@aria-label,'Username')]")
                ]

                email_field = find_input_by_multiple(driver, email_locators)
                password_field = find_input_by_multiple(driver, password_locators)
                fullname_field = find_input_by_multiple(driver, fullname_locators)
                username_field = find_input_by_multiple(driver, username_locators)

                # JS fallback to set values if inputs not found or not interactable
                def js_set_value(el, value):
                    driver.execute_script("arguments[0].focus(); arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('input', {bubbles:true})); arguments[0].dispatchEvent(new Event('change', {bubbles:true}));", el, value)

                if email_field:
                    try:
                        for ch in email:
                            email_field.send_keys(ch)
                            time.sleep(random.uniform(0.03, 0.12))
                    except Exception:
                        js_set_value(email_field, email)
                else:
                    # Try JS to find and set by placeholder text
                    try:
                        driver.execute_script(
                            "(function(email){var el=document.querySelector('input[placeholder*=\"Mobile\"]')||document.querySelector('input[placeholder*=\"email\"]'); if(el){el.focus(); el.value=email; el.dispatchEvent(new Event('input',{bubbles:true})); el.dispatchEvent(new Event('change',{bubbles:true})); return true;} return false;})(arguments[0]);",
                            email,
                        )
                    except Exception:
                        pass

                if fullname_field:
                    try:
                        for ch in full_name:
                            fullname_field.send_keys(ch)
                            time.sleep(random.uniform(0.03, 0.12))
                    except Exception:
                        js_set_value(fullname_field, full_name)

                if username_field:
                    try:
                        for ch in username:
                            username_field.send_keys(ch)
                            time.sleep(random.uniform(0.03, 0.12))
                    except Exception:
                        js_set_value(username_field, username)

                if password_field:
                    try:
                        for ch in password:
                            password_field.send_keys(ch)
                            time.sleep(random.uniform(0.03, 0.12))
                    except Exception:
                        js_set_value(password_field, password)
                else:
                    # fallback: try any password-like input
                    try:
                        p = driver.find_element(By.XPATH, "//input[@type='password']")
                        js_set_value(p, password)
                        password_field = p
                    except Exception:
                        pass

                # Fill Birthday Fields (part of the signup form, not a separate page)
                self.logger.info("Filling birthday information...")
                try:
                    # Generate random adult birthday (18-35 years old)
                    import datetime as dt
                    current_year = dt.datetime.now().year
                    birth_year = random.randint(current_year - 35, current_year - 18)  # 1991-2008
                    birth_month = random.randint(1, 12)
                    birth_day = random.randint(1, 28)  # Safe day range
                    
                    # Month names for select by visible text
                    month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                                  'July', 'August', 'September', 'October', 'November', 'December']
                    month_name = month_names[birth_month - 1]
                    
                    self.logger.info(f"Setting birthday to: {month_name} {birth_day}, {birth_year}")
                    
                    # Method 1: Try native select elements for birthday
                    birthday_selects = []
                    try:
                        all_selects = driver.find_elements(By.TAG_NAME, 'select')
                        # Filter out language selector
                        for sel in all_selects:
                            aria_label = (sel.get_attribute('aria-label') or '').lower()
                            if 'language' not in aria_label:
                                birthday_selects.append(sel)
                    except Exception as e:
                        self.logger.debug(f"Error finding birthday selects: {e}")
                    
                    if len(birthday_selects) >= 3:
                        try:
                            # Month (first select)
                            month_sel = Select(birthday_selects[0])
                            try:
                                month_sel.select_by_visible_text(month_name)
                            except:
                                month_sel.select_by_index(birth_month - 1)
                            time.sleep(0.5)
                            
                            # Day (second select)
                            day_sel = Select(birthday_selects[1])
                            try:
                                day_sel.select_by_visible_text(str(birth_day))
                            except:
                                day_sel.select_by_index(birth_day - 1)
                            time.sleep(0.5)
                            
                            # Year (third select)
                            year_sel = Select(birthday_selects[2])
                            try:
                                year_sel.select_by_visible_text(str(birth_year))
                            except:
                                year_sel.select_by_value(str(birth_year))
                            time.sleep(0.5)
                            
                            self.logger.info(f"Birthday filled via native SELECT: {month_name} {birth_day}, {birth_year}")
                        except Exception as e:
                            self.logger.debug(f"Native select method failed: {e}")
                            # Fall through to JavaScript method
                    
                    # Method 2: JavaScript injection for custom dropdowns
                    js_birthday_code = f"""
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
                        
                        return "Birthday filling completed";
                    """
                    
                    try:
                        result = driver.execute_script(js_birthday_code)
                        time.sleep(3)  # Wait for JS execution
                        if result:
                            self.logger.info(f"JavaScript birthday filling completed: {result}")
                        else:
                            self.logger.debug(f"JavaScript birthday filling returned: {result}")
                    except Exception as e:
                        self.logger.debug(f"JavaScript birthday method failed: {e}")
                        
                except Exception as e:
                    self.logger.warning(f"Could not fill birthday during signup: {e}")

                # Check for username availability error before submitting
                page_source = driver.page_source.lower()
                username_attempts = 0
                max_username_attempts = 3
                
                while username_attempts < max_username_attempts:
                    username_conflict = False
                    for indicator in ["username isn't available", "username is taken", "username not available", "this username is taken"]:
                        if indicator in page_source:
                            username_conflict = True
                            break
                    
                    if username_conflict:
                        username_attempts += 1
                        self.logger.warning(f"Username {username} not available (attempt {username_attempts}/{max_username_attempts}), regenerating...")
                        username = self.generate_username(base_username=username.split('.')[0].split('_')[0])  # Use first part as base
                        username_field.clear()
                        time.sleep(0.5)
                        for char in username:
                            username_field.send_keys(char)
                            time.sleep(random.uniform(0.05, 0.15))
                        time.sleep(random.uniform(1, 2))
                        
                        # Re-check after entering new username
                        page_source = driver.page_source.lower()
                    else:
                        break
                
                if username_attempts >= max_username_attempts:
                    self.logger.error(f"Failed to find available username after {max_username_attempts} attempts")
                    return None

                # For testing - stop here to check if birthday filling works
                self.logger.info("Birthday filling test completed - checking form state...")
                time.sleep(5)
                
                # Check if birthday fields are filled
                try:
                    page_source = driver.page_source
                    if 'January' in page_source or 'February' in page_source or str(birth_year) in page_source:
                        self.logger.info("SUCCESS: Birthday fields appear to be filled in the page source")
                    else:
                        self.logger.warning("WARNING: Birthday values not found in page source")
                        
                    # Take screenshot for manual verification
                    screenshot_path = f"birthday_test_{username}.png"
                    driver.save_screenshot(screenshot_path)
                    self.logger.info(f"Screenshot saved to {screenshot_path}")
                    
                except Exception as e:
                    self.logger.error(f"Error checking birthday fields: {e}")
                
                # Don't submit for testing
                self.logger.info("Test completed - not submitting form")
                return None
                
                # Try multiple selectors for submit button
                submit_selectors = [
                    "//button[@type='submit']",
                    "//button[contains(text(), 'Sign up')]",
                    "//button[contains(text(), 'sign up')]",
                    "//div[@role='button' and contains(text(), 'Sign up')]",
                    "//button[contains(@class, 'submit')]",
                ]
                
                for selector in submit_selectors:
                    try:
                        elements = driver.find_elements(By.XPATH, selector)
                        for el in elements:
                            if el.is_displayed() and el.is_enabled():
                                submit_button = el
                                self.logger.info(f"Found submit button with text: '{el.text}'")
                                break
                        if submit_button:
                            break
                    except:
                        continue
                
                if not submit_button:
                    self.logger.error("Could not find submit button!")
                    return None
                
                # Wait for button to be clickable (not disabled)
                try:
                    WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, "//button[@type='submit']"))
                    )
                except:
                    self.logger.warning("Button may not be fully enabled yet, trying anyway...")
                
                # Scroll button into view
                driver.execute_script('arguments[0].scrollIntoView({behavior: "smooth", block: "center"});', submit_button)
                time.sleep(random.uniform(0.8, 1.5))
                
                # Click using ActionChains for more human-like interaction
                ActionChains(driver).move_to_element(submit_button).pause(random.uniform(0.3, 0.7)).click().perform()
                
                self.logger.info("Form submitted, waiting for response...")
                time.sleep(random.uniform(5, 8))

                # Check for username conflicts AFTER submission
                page_source = driver.page_source.lower()
                current_url = driver.current_url.lower()
                
                # Check for post-submission username errors
                post_submit_username_errors = [
                    "username isn't available",
                    "username is taken", 
                    "username not available",
                    "this username is taken",
                    "change your username",
                    "username already exists"
                ]
                
                username_error_after_submit = False
                for error in post_submit_username_errors:
                    if error in page_source:
                        username_error_after_submit = True
                        self.logger.warning(f"Username conflict detected after submission: {error}")
                        break
                
                if username_error_after_submit:
                    self.logger.info("Username conflict after submission - this account creation failed, will retry with new account")
                    return None  # Return None to trigger retry with completely new account

                # Birthday is now handled during initial form filling (not on separate page)
                # Handle Email Verification - Ultra robust detection and handling
                verification_attempted = False
                verification_success = False
                
                # Multiple checks for verification requirement
                time.sleep(8)  # Longer wait for page transitions
                
                page_source = driver.page_source.lower()
                current_url = driver.current_url.lower()
                
                # Comprehensive verification indicators
                verification_indicators = [
                    "confirm your email",
                    "enter confirmation code", 
                    "enter the confirmation code",
                    "verification code",
                    "check your email",
                    "email_confirmation_code",
                    "confirmation code",
                    "verify your account",
                    "confirm your account",
                    "code has been sent",
                    "we sent you a code",
                    "enter code",
                    "6-digit code",
                    "security code"
                ]
                
                # Check URL patterns
                verification_urls = [
                    "challenge",
                    "confirm",
                    "verify",
                    "code"
                ]
                
                needs_verification = (
                    any(indicator in page_source for indicator in verification_indicators) or
                    any(url_part in current_url for url_part in verification_urls) or
                    "email_confirmation_code" in driver.page_source
                )
                
                if needs_verification:
                    self.logger.info("Instagram requires email verification. Using NEW verification handler...")
                    
                    # Use new comprehensive verification handler with error detection and retry
                    verification_success = handle_verification_code_entry(
                        driver=driver,
                        email_manager=self.email_manager,
                        email_data=email_data,
                        max_retries=3
                    )
                    
                    if not verification_success:
                        self.logger.error("Verification failed after retries")
                        return None
                    
                    self.logger.info("✓ Verification completed successfully")
                    time.sleep(2)
                    
                # SKIP OLD VERIFICATION CODE BELOW
                if False:  # Disabled - using new handler above
                    # === OLD PROXY FIX: Disable proxy for verification to avoid detection ===
                    if proxy:
                        self.logger.info("Disabling proxy for verification step to avoid detection...")
                        current_url = driver.current_url
                        
                        # Close current driver
                        try:
                            driver.quit()
                        except Exception as e:
                            self.logger.debug(f"Error closing driver: {e}")
                        
                        # Create new driver WITHOUT proxy
                        self.logger.info("Creating new driver without proxy for verification...")
                        chrome_options_no_proxy = Options()
                        chrome_options_no_proxy.add_argument("--no-sandbox")
                        chrome_options_no_proxy.add_argument("--disable-dev-shm-usage")
                        chrome_options_no_proxy.add_argument("--disable-gpu")
                        chrome_options_no_proxy.add_argument("--window-size=1920,1080")
                        chrome_options_no_proxy.add_argument("--disable-blink-features=AutomationControlled")
                        chrome_options_no_proxy.add_argument("--disable-extensions")
                        chrome_options_no_proxy.add_argument("--disable-infobars")
                        chrome_options_no_proxy.add_argument("--remote-debugging-port=9222")
                        
                        # Same user agent but NO proxy
                        user_agents = [
                            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                        ]
                        chrome_options_no_proxy.add_argument(f"--user-agent={random.choice(user_agents)}")
                        chrome_options_no_proxy.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
                        chrome_options_no_proxy.add_experimental_option('useAutomationExtension', False)
                        
                        # NO PROXY HERE - this is the key fix
                        
                        try:
                            service = Service(ChromeDriverManager().install())
                            driver = webdriver.Chrome(service=service, options=chrome_options_no_proxy)
                            driver.set_page_load_timeout(90)
                            driver.implicitly_wait(15)
                            
                            # Anti-detection scripts
                            driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                            
                            # Navigate back to the verification page
                            self.logger.info("Re-navigating to verification page without proxy...")
                            driver.get(current_url)
                            time.sleep(5)
                            
                            # Wait for verification page to load
                            WebDriverWait(driver, 30).until(
                                lambda d: any(indicator in d.page_source.lower() for indicator in verification_indicators)
                            )
                            self.logger.info("✓ Verification page loaded without proxy - ready for code entry")
                            
                        except Exception as e:
                            self.logger.error(f"Failed to create proxy-free driver for verification: {e}")
                            # Continue with original driver if proxy-free creation fails
                            self.logger.warning("Continuing with original driver (may still have proxy issues)")
                            # Re-create the original driver setup
                            # This is a fallback - ideally we'd have the original driver still
                            raise e  # Re-raise to trigger fallback logic
                        
                        proxy = None  # Clear proxy reference since we're now proxy-free
                    
                    # Try multiple methods to find and fill verification input
                    verify_input = None
                    max_attempts = 3
                    
                    for attempt in range(max_attempts):
                        try:
                            # Method 1: Standard name attribute
                            verify_input = WebDriverWait(driver, 20).until(
                                EC.presence_of_element_located((By.NAME, "email_confirmation_code"))
                            )
                            self.logger.info("Found verification input by NAME attribute")
                            break
                        except TimeoutException:
                            try:
                                # Method 2: Various placeholder texts
                                placeholders = [
                                    "Confirmation code",
                                    "Enter code", 
                                    "Verification code",
                                    "Security code",
                                    "6-digit code"
                                ]
                                for placeholder in placeholders:
                                    try:
                                        verify_input = driver.find_element(By.XPATH, f"//input[@placeholder='{placeholder}']")
                                        self.logger.info(f"Found verification input by placeholder: {placeholder}")
                                        break
                                    except:
                                        continue
                                if verify_input:
                                    break
                            except:
                                pass
                            
                            try:
                                # Method 3: Generic input in verification context
                                verify_input = driver.find_element(By.XPATH, "//input[@type='text' and (contains(@aria-label, 'code') or contains(@placeholder, 'code') or contains(@name, 'code'))]")
                                self.logger.info("Found verification input by generic code selector")
                                break
                            except:
                                pass
                            
                            if attempt < max_attempts - 1:
                                self.logger.info(f"Verification input not found on attempt {attempt + 1}, waiting longer...")
                                time.sleep(5)
                    
                    if verify_input:
                        # Ensure the page has triggered any 'send code' actions
                        try:
                            self._ensure_verification_sent(driver)
                        except Exception as e_vs:
                            self.logger.debug(f"_ensure_verification_sent failed: {e_vs}")

                        # === CRITICAL TIMING FIX ===
                        # Instagram sometimes requires an explicit send/resend click; check immediately
                        self.logger.info("[TIMING FIX] Checking for verification code that may have arrived earlier...")
                        code = None
                        # Start background email poller so we can check inbox concurrently
                        poll_result = {'code': None}
                        poll_stop = threading.Event()
                        poll_thread = self._start_email_poller(email_data, poll_result, poll_stop, interval=3)
                        max_resend_attempts = 5
                        
                        # PHASE 1: Quick check (poll background thread for up to ~60s)
                        self.logger.info("[PHASE 1] Quick check (polling background thread for ~60s)")
                        for _ in range(20):
                            if poll_result.get('code'):
                                code = poll_result['code']
                                break
                            time.sleep(3)
                        
                        if code:
                            self.logger.info(f"*** FOUND EXISTING CODE: {code} ***")
                        else:
                            self.logger.warning("[PHASE 1] No code found. Starting resend loop...")
                        
                        # PHASE 2: Resend attempts (only if no code found)
                        for resend_attempt in range(max_resend_attempts):
                            if code:  # Skip if already found
                                break
                                
                            self.logger.info(f"=== [PHASE 2] Resend attempt {resend_attempt + 1}/{max_resend_attempts} ===")
                            
                            # Wait 60-90 seconds for code to arrive
                            wait_time = random.randint(60, 90)
                            start_time = time.time()
                            check_count = 0
                            
                            while time.time() - start_time < wait_time:
                                # Prefer background poller result if available
                                if poll_result.get('code'):
                                    code = poll_result['code']
                                    self.logger.info(f"✓ Verification code received from poller: {code}")
                                    break
                                check_count += 1
                                self.logger.info(f"Checking inbox ({check_count})... [{int(time.time() - start_time)}s / {wait_time}s]")
                                # Do a quick single attempt check as well
                                code = self.get_verification_code(email_data, retries=1)
                                if code:
                                    self.logger.info(f"✓ Verification code received: {code}")
                                    break
                                time.sleep(5)  # Check every 5 seconds
                            
                            if code:
                                break  # Got code, exit resend loop
                            
                            # Code not received, try to resend
                            if resend_attempt < max_resend_attempts - 1:
                                self.logger.warning(f"No code received after {wait_time}s, attempting to resend...")
                                
                                # Try to click resend button
                                resend_clicked = False
                                resend_selectors = [
                                    "//button[contains(text(), 'Resend')]",
                                    "//a[contains(text(), 'Resend')]",
                                    "//span[contains(text(), 'Resend')]",
                                    "//button[contains(text(), 'resend')]",
                                    "//a[contains(text(), 'resend')]",
                                    "//div[contains(text(), 'Resend')]",
                                    "//*[contains(text(), 'Send again')]",
                                    "//*[contains(text(), 'send again')]",
                                    "//button[contains(text(), 'Request')]",
                                    "//*[contains(text(), 'new code')]",
                                ]
                                
                                for sel in resend_selectors:
                                    try:
                                        resend_btns = driver.find_elements(By.XPATH, sel)
                                        for btn in resend_btns:
                                            if btn.is_displayed() and btn.is_enabled():
                                                self.logger.info(f"Clicking resend: '{btn.text}'")
                                                btn.click()
                                                resend_clicked = True
                                                time.sleep(3)
                                                break
                                        if resend_clicked:
                                            break
                                    except:
                                        continue
                                
                                if not resend_clicked:
                                    self.logger.warning("Could not find resend button, waiting anyway...")
                                    # Just wait and check again - Instagram might auto-resend
                                    time.sleep(10)
                            else:
                                self.logger.error(f"No code received after {max_resend_attempts} attempts")
                        
                        if code:
                            self.logger.info(f"Entering verification code: {code}")
                        # Stop background poller (if still running)
                        try:
                            poll_stop.set()
                            poll_thread.join(timeout=2)
                        except Exception:
                            pass
                            
                            # Click on input first to ensure focus
                            try:
                                verify_input.click()
                                time.sleep(0.3)
                            except:
                                pass
                            
                            # Clear any existing content
                            verify_input.clear()
                            time.sleep(0.3)
                            
                            # Type code digit by digit like human
                            for digit in code:
                                verify_input.send_keys(digit)
                                time.sleep(random.uniform(0.15, 0.35))
                            
                            self.logger.info(f"Code entered: {code}")
                            time.sleep(1.5)
                            
                            # Try multiple submit methods
                            submit_success = False
                            
                            # Method 1: Find specific submit/confirm button
                            try:
                                confirm_selectors = [
                                    "//button[normalize-space(text())='Confirm']",
                                    "//button[normalize-space(text())='Next']",
                                    "//button[normalize-space(text())='Verify']",
                                    "//button[@type='submit']",
                                    "//div[@role='button' and (contains(text(), 'Confirm') or contains(text(), 'Next'))]"
                                ]
                                for sel in confirm_selectors:
                                    try:
                                        btns = driver.find_elements(By.XPATH, sel)
                                        for btn in btns:
                                            if btn.is_displayed() and btn.is_enabled():
                                                btn_text = btn.text.lower()
                                                # Skip Facebook buttons
                                                if 'facebook' not in btn_text:
                                                    self.logger.info(f"Clicking confirm button: {btn.text}")
                                                    btn.click()
                                                    submit_success = True
                                                    break
                                        if submit_success:
                                            break
                                    except:
                                        continue
                            except Exception as e:
                                self.logger.warning(f"Submit button click failed: {e}")
                            
                            # Method 2: Press Enter if button click failed
                            if not submit_success:
                                try:
                                    verify_input.send_keys(Keys.RETURN)
                                    submit_success = True
                                    self.logger.info("Pressed Enter to submit")
                                except Exception as e:
                                    self.logger.warning(f"Enter key submit failed: {e}")
                            
                            # Method 3: Try Tab + Enter
                            if not submit_success:
                                try:
                                    verify_input.send_keys(Keys.TAB)
                                    time.sleep(0.2)
                                    driver.switch_to.active_element.send_keys(Keys.ENTER)
                                    submit_success = True
                                    self.logger.info("Used Tab + Enter to submit")
                                except Exception as e:
                                    self.logger.warning(f"Tab+Enter submit failed: {e}")
                            
                            if submit_success:
                                # Wait for verification processing
                                time.sleep(random.uniform(10, 15))
                                
                                # === CHECK FOR CAPTCHA AFTER VERIFICATION ===
                                if self.detect_captcha(driver):
                                    captcha_solved = self.handle_captcha(driver, f"logs/worker_{worker_id}_captcha.png")
                                    if not captcha_solved:
                                        self.logger.error("CAPTCHA not solved - account creation failed")
                                        return None
                                    else:
                                        self.logger.info("CAPTCHA potentially solved - continuing...")
                                        time.sleep(5)  # Wait after CAPTCHA
                                
                                # Check if verification succeeded - IMPROVED LOGIC
                                new_page_source = driver.page_source.lower()
                                new_url = driver.current_url.lower()
                                
                                # More comprehensive success indicators for verification
                                verification_success_indicators = [
                                    "welcome",
                                    "welcome to instagram", 
                                    "feed",
                                    "home",
                                    "explore",
                                    "suggested for you",
                                    "discover people",
                                    "find people to follow",
                                    "complete your profile",
                                    "add a profile picture",
                                    "write a bio",
                                    "add your website",
                                    "switch to professional account",
                                    "notifications",
                                    "messages",
                                    "search",
                                    "your story",
                                    "create post",
                                    "igtv",
                                    "reels",
                                    "instagram.com/",  # Main Instagram page
                                    "instagram.com/accounts/login",  # May redirect to login
                                    "profile",  # Profile page
                                    "edit profile",  # Edit profile page
                                    "settings",  # Settings page
                                    "account created",  # Explicit success message
                                    "success",  # General success
                                    "thank you",  # Thank you message
                                    "congratulations",  # Congratulations message
                                    "you're all set",  # All set message
                                    "let's get started",  # Get started message
                                ]
                                
                                # Check if we're no longer on verification pages
                                verification_page_indicators = [
                                    "confirm your email",
                                    "enter confirmation code",
                                    "verification code",
                                    "check your email",
                                    "confirmation code",
                                    "verify your account",
                                    "confirm your account",
                                    "code has been sent",
                                    "we sent you a code",
                                    "enter code",
                                    "6-digit code",
                                    "security code",
                                    "challenge",
                                    "confirm",
                                    "verify"
                                ]
                                
                                # Success if we're not on verification pages AND we see success indicators
                                on_verification_page = any(indicator in new_page_source for indicator in verification_page_indicators)
                                has_success_indicators = any(indicator in new_page_source for indicator in verification_success_indicators)
                                
                                if not on_verification_page and has_success_indicators:
                                    verification_success = True
                                    self.logger.info("✓ Email verification completed successfully - account created!")
                                elif not on_verification_page:
                                    # Even if no explicit success indicators, if we're off verification page, consider it success
                                    verification_success = True
                                    self.logger.info("✓ Verification completed - moved away from verification page")
                                else:
                                    self.logger.warning("Verification may not have succeeded - still on verification page or no success indicators found")
                            else:
                                self.logger.error("Failed to submit verification code")
                        else:
                            self.logger.error("Failed to retrieve verification code within timeout")
                            try:
                                poll_stop.set()
                                poll_thread.join(timeout=2)
                            except Exception:
                                pass
                    else:
                        self.logger.error("Verification input field not found after multiple attempts")
                else:
                    self.logger.info("No email verification required")
                    
                # Check for various success/failure conditions - Ultra comprehensive
                current_url = driver.current_url.lower()
                page_source = driver.page_source.lower()
                
                # Check for errors with expanded patterns
                error_indicators = [
                    "something went wrong",
                    "error",
                    "couldn't sign you up",
                    "suspicious",
                    "try again",
                    "too many attempts",
                    "blocked",
                    "verification failed",
                    "unable to create account",
                    "account creation failed",
                    "sign up failed",
                    "registration failed",
                    "please try again",
                    "there was a problem",
                    "we couldn't create your account"
                ]
                
                account_failed = False
                for indicator in error_indicators:
                    if indicator in page_source:
                        self.logger.warning(f"Account creation may have failed: found '{indicator}'")
                        account_failed = True
                
                # Check for verification still pending
                if not account_failed and verification_attempted and not verification_success:
                    verification_pending_indicators = [
                        "confirmation code",
                        "verify your email",
                        "check your email",
                        "enter code",
                        "verification required"
                    ]
                    if any(indicator in page_source for indicator in verification_pending_indicators):
                        self.logger.warning("Verification still pending - account creation incomplete")
                        account_failed = True
                
                # Check for success - comprehensive indicators
                success_indicators = [
                    "welcome",
                    "welcome to instagram",
                    "feed",
                    "home",
                    "explore",
                    "suggested for you",
                    "discover people",
                    "find people to follow",
                    "complete your profile",
                    "add a profile picture",
                    "write a bio",
                    "add your website",
                    "switch to professional account",
                    "notifications",
                    "messages",
                    "search",
                    "your story",
                    "create post",
                    "igtv",
                    "reels"
                ]
                
                # URL-based success detection
                success_urls = [
                    "instagram.com/",
                    "instagram.com/accounts/login",  # May redirect to login after signup
                    "instagram.com/challenge",  # May require additional verification
                ]
                
                is_success = (
                    not account_failed and
                    ("accounts/login" not in current_url or any(url in current_url for url in success_urls)) and
                    ("accounts/emailsignup" not in current_url) and
                    (any(indicator in page_source for indicator in success_indicators) or verification_success)
                )
                
                if is_success:
                    # Capture the actual username from Instagram (may be different from generated)
                    actual_username = username
                    try:
                        # Try to get username from profile URL or page content
                        current_url = driver.current_url
                        if 'instagram.com/' in current_url and '/accounts/' not in current_url:
                            # Extract username from URL
                            url_parts = current_url.split('instagram.com/')[1].split('/')[0]
                            if url_parts and url_parts != 'accounts':
                                actual_username = url_parts
                                self.logger.info(f"Captured actual username from URL: {actual_username}")
                        
                        # Also check for username in page source
                        profile_indicators = [
                            'data-username="',
                            '"username":"',
                            'profile-username'
                        ]
                        for indicator in profile_indicators:
                            if indicator in page_source:
                                start = page_source.find(indicator) + len(indicator)
                                end = page_source.find('"', start)
                                if end > start:
                                    found_username = page_source[start:end]
                                    if found_username and len(found_username) > 2:
                                        actual_username = found_username
                                        self.logger.info(f"Captured actual username from page: {actual_username}")
                                        break
                    except Exception as e:
                        self.logger.debug(f"Could not capture actual username: {e}")
                    
                    # Prevent auto-following during account creation
                    try:
                        # Check for and dismiss any follow suggestions
                        dismiss_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Not Now') or contains(text(), 'Skip') or contains(text(), 'Later')]")
                        for button in dismiss_buttons:
                            try:
                                button.click()
                                time.sleep(1)
                                self.logger.info("Dismissed follow suggestion during account creation")
                            except:
                                continue
                        
                        # Check for target account follow prompts and skip them
                        if self.target_account.lower() in page_source.lower():
                            skip_buttons = driver.find_elements(By.XPATH, "//button[contains(text(), 'Skip') or contains(text(), 'Not Now') or contains(text(), 'Maybe Later')]")
                            for button in skip_buttons:
                                try:
                                    button.click()
                                    time.sleep(1)
                                    self.logger.info("Skipped auto-follow prompt for target account")
                                except:
                                    continue
                    except Exception as e:
                        self.logger.debug(f"Could not prevent auto-following: {e}")

                    status = 'verified' if verification_success else 'created'
                    account_data = {
                        'username': actual_username,
                        'password_encrypted': self.encrypt_password(password),
                        'email': email,
                        'email_data': email_data,  # Save full email data for future verification
                        'full_name': full_name,
                        'created_at': datetime.now().isoformat(),
                        'proxy': proxy.host if proxy else 'Direct',
                        'status': status
                    }

                    self.created_accounts.append(account_data)
                    self.logger.info(f"✓ Successfully created account: {actual_username}")

                    return account_data
                else:
                    self.logger.warning(f"Account creation unclear for {username} - final URL: {current_url}")
                    # Still save the attempt for research purposes
                    account_data = {
                        'username': username,
                        'password_encrypted': self.encrypt_password(password),
                        'email': email,
                        'full_name': full_name,
                        'created_at': datetime.now().isoformat(),
                        'proxy': proxy.host if proxy else 'Direct',
                        'status': 'unverified' if verification_attempted else 'failed'
                    }
                    self.created_accounts.append(account_data)
                    return account_data

            except TimeoutException as e:
                self.logger.error(f"Account creation timeout for {username}: {str(e)}")
            except NoSuchElementException as e:
                self.logger.error(f"Element not found during account creation for {username}: {str(e)}")
            except Exception as e:
                if use_proxy_config[0] and ("TUNNEL_CONNECTION_FAILED" in str(e) or "ERR_PROXY_CONNECTION_FAILED" in str(e)):
                    self.logger.warning("Proxy failed, retrying without proxy...")
                    if driver: 
                        try: driver.quit()
                        except: pass
                    continue  # Continue to next proxy config (direct connection)
                self.logger.error(f"Account creation failed for {username}: {str(e)}")

            finally:
                if driver:
                    try:
                        driver.quit()
                    except:
                        pass

        return None

    def create_account_with_data(self, account_data: Dict, account_num: int, total: int, mobile_emulation: bool = False) -> Optional[Dict]:
        """Create account with pre-generated data (for parallel execution)"""
        driver = None
        username = account_data['username']
        email_data = account_data['email_data']
        password = account_data['password']
        
        # Get proxy for this account creation attempt
        proxy = self.proxy_manager.get_proxy() if self.proxy_manager else None
        
        self.logger.info(f"[Worker {account_num}/{total}] Starting account creation: {username}")
        
        try:
            # Use undetected-chromedriver if available (better anti-detection)
            if HAS_UNDETECTED_CHROME:
                self.logger.info(f"[Worker {account_num}] Using undetected-chromedriver for stealth")
                # Prepare chrome options for uc if mobile emulation requested
                try:
                    chrome_options = Options()
                    chrome_options.add_argument("--no-sandbox")
                    chrome_options.add_argument("--disable-dev-shm-usage")
                    chrome_options.add_argument("--disable-gpu")
                    chrome_options.add_argument("--window-size=1920,1080")
                    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
                    chrome_options.add_argument("--disable-extensions")
                    chrome_options.add_argument("--disable-infobars")
                    chrome_options.add_argument("--remote-debugging-port=9222")
                    
                    # Realistic user agent
                    user_agents = [
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    ]
                    chrome_options.add_argument(f"--user-agent={random.choice(user_agents)}")
                    # Note: undetected-chromedriver handles anti-detection automatically
                    # Don't use excludeSwitches with uc as it may cause issues
                    
                    # Add proxy if needed
                    if proxy:
                        chrome_options.add_argument(f'--proxy-server={proxy.get_proxy_url()}')
                        self.logger.info(f"Using proxy with undetected-chrome: {proxy.host}:{proxy.port}")
                    
                    if mobile_emulation:
                        mobile_profiles = [
                            {"deviceName": "iPhone X"},
                            {"deviceName": "Pixel 2"}
                        ]
                        chrome_options.add_experimental_option("mobileEmulation", random.choice(mobile_profiles))
                    
                    driver = uc.Chrome(
                        options=chrome_options,
                        use_subprocess=False,
                        version_main=None  # Auto-detect
                    )
                    self.logger.info("✓ Undetected-chromedriver initialized successfully")

                    # Quick sanity check: ensure driver responds to simple script
                    try:
                        driver.execute_script('return 1')
                    except Exception as drv_err:
                        self.logger.warning(f"Driver responded poorly after init: {drv_err}. Retrying with regular Chrome.")
                        try:
                            driver.quit()
                        except Exception:
                            pass
                        raise drv_err
                except Exception as uc_error:
                    self.logger.warning(f"Undetected-chromedriver failed: {uc_error}, falling back to regular Chrome")
                    driver = None  # Ensure driver is None so fallback code runs
            else:
                self.logger.info(f"[Worker {account_num}] Using regular ChromeDriverManager")
                
            # Fallback to regular Chrome if undetected failed or not available
            if not HAS_UNDETECTED_CHROME or 'driver' not in locals():
                # Performance-optimized Chrome options
                chrome_options = Options()
                chrome_options.add_argument("--no-sandbox")
                chrome_options.add_argument("--disable-dev-shm-usage")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--disable-web-security")
                chrome_options.add_argument("--disable-features=VizDisplayCompositor")
                chrome_options.add_argument("--disable-ipc-flooding-protection")
                chrome_options.add_argument("--disable-background-timer-throttling")
                chrome_options.add_argument("--disable-renderer-backgrounding")
                chrome_options.add_argument("--disable-backgrounding-occluded-windows")
                chrome_options.add_argument("--window-size=1920,1080")
                chrome_options.add_argument("--disable-blink-features=AutomationControlled")
                chrome_options.add_argument("--disable-extensions")
                chrome_options.add_argument("--disable-infobars")
                chrome_options.add_argument("--disable-plugins")
                chrome_options.add_argument("--disable-images")  # Speed up loading
                # chrome_options.add_argument("--disable-javascript")  # DON'T disable JS - needed for Instagram
                chrome_options.add_argument("--remote-debugging-port=9222")
                chrome_options.add_argument("--disable-hang-monitor")
                chrome_options.add_argument("--disable-prompt-on-repost")
                chrome_options.add_argument("--force-fieldtrials=SiteIsolationExtensions/Control")
                chrome_options.add_argument("--disable-component-extensions-with-background-pages")
                
                # Realistic user agent
                user_agents = [
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                ]
                chrome_options.add_argument(f"--user-agent={random.choice(user_agents)}")
                chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
                chrome_options.add_experimental_option('useAutomationExtension', False)

                # Add proxy if needed
                if proxy:
                    chrome_options.add_argument(f'--proxy-server={proxy.get_proxy_url()}')
                    self.logger.info(f"Using proxy: {proxy.host}:{proxy.port}")

                if mobile_emulation:
                    mobile_profiles = [
                        {"deviceName": "iPhone X"},
                        {"deviceName": "Pixel 2"}
                    ]
                    chrome_options.add_experimental_option("mobileEmulation", random.choice(mobile_profiles))

                service = Service(ChromeDriverManager().install())
                driver = webdriver.Chrome(service=service, options=chrome_options)
                self.logger.info("✓ Regular ChromeDriver initialized successfully")

                # sanity check
                try:
                    driver.execute_script('return 1')
                except Exception as drv_err:
                    self.logger.warning(f"Regular Chrome responded poorly after init: {drv_err}")
                    try:
                        driver.quit()
                    except Exception:
                        pass
                    raise drv_err
                
                chrome_options.add_experimental_option('useAutomationExtension', False)

                service = Service(ChromeDriverManager().install())
                driver = webdriver.Chrome(service=service, options=chrome_options)
            
            driver.set_page_load_timeout(90)
            driver.implicitly_wait(15)

            # Navigate to Instagram signup
            driver.get("https://www.instagram.com/accounts/emailsignup/")
            smart_wait(5, 0.3)  # Human-like wait

            # Check if redirected to phone signup, switch to email if needed
            if 'phone' in driver.current_url:
                try:
                    email_link = WebDriverWait(driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, "//a[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'email')]"))
                    )
                    email_link.click()
                    smart_wait(2)
                except:
                    self.logger.warning(f"[Worker {account_num}] Could not find email signup link, continuing with current page")

            # Accept cookies if present
            try:
                cookie_button = WebDriverWait(driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Allow')]"))
                )
                cookie_button.click()
                smart_wait(1)
            except:
                pass

            # Fill form - robust multi-locator + JS fallback
            email = email_data.get('email') or email_data.get('address')
            self.logger.info(f"[Worker {account_num}] Using email: {email}")

            def js_set_value(el, val):
                try:
                    driver.execute_script("arguments[0].value = arguments[1]; arguments[0].dispatchEvent(new Event('input', { bubbles: true })); arguments[0].dispatchEvent(new Event('change', { bubbles: true }));", el, val)
                    return True
                except Exception:
                    return False

            def find_input(possible):
                """Try multiple locator strategies. `possible` is a list of (By, selector) tuples or plain keywords."""
                # Try direct By locators first
                for by, sel in possible:
                    try:
                        elems = driver.find_elements(by, sel)
                        for e in elems:
                            try:
                                if e.is_displayed():
                                    return e
                            except:
                                continue
                    except Exception:
                        continue

                # Try xpath placeholder/text matches
                text_keywords = ["mobile", "email", "password", "full name", "username"]
                for kw in text_keywords:
                    try:
                        elems = driver.find_elements(By.XPATH, f"//input[contains(translate(@placeholder, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{kw}')]")
                        for e in elems:
                            try:
                                if e.is_displayed():
                                    return e
                            except:
                                continue
                    except Exception:
                        pass

                # Last resort: any visible input
                try:
                    for e in driver.find_elements(By.TAG_NAME, 'input'):
                        try:
                            if e.is_displayed():
                                return e
                        except:
                            continue
                except Exception:
                    pass

                return None

            # Email field
            email_field = find_input([
                (By.NAME, 'emailOrPhone'),
                (By.XPATH, "//input[@name='emailOrPhone']"),
                (By.XPATH, "//input[@type='text' and (contains(@placeholder, 'Mobile') or contains(@placeholder, 'email'))]"),
                (By.CSS_SELECTOR, "input[placeholder*='Mobile'], input[placeholder*='mobile'], input[placeholder*='email'], input[placeholder*='Email']")
            ])

            if email_field:
                try:
                    human_type(email_field, email, 'medium')
                except Exception:
                    js_set_value(email_field, email)
                smart_wait(0.5)
            else:
                self.logger.warning(f"[Worker {account_num}] Email field not found - aborting")
                try:
                    driver.save_screenshot(f"logs/worker_{account_num}_no_email.png")
                except:
                    pass
                return None

            # Full name
            full_name = fake.name()
            name_field = find_input([
                (By.NAME, 'fullName'),
                (By.XPATH, "//input[@name='fullName']"),
                (By.XPATH, "//input[contains(@placeholder, 'Full') or contains(@aria-label, 'Full')]")
            ])
            if name_field:
                try:
                    human_type(name_field, full_name, 'medium')
                except Exception:
                    js_set_value(name_field, full_name)
                smart_wait(0.5)

            # Username
            username_field = find_input([
                (By.NAME, 'username'),
                (By.XPATH, "//input[@name='username']"),
                (By.XPATH, "//input[contains(@placeholder, 'Username') or contains(@aria-label, 'Username')]")
            ])
            if username_field:
                try:
                    human_type(username_field, username, 'medium')
                except Exception:
                    js_set_value(username_field, username)
                smart_wait(0.5)

            # Password
            password_field = find_input([
                (By.NAME, 'password'),
                (By.XPATH, "//input[@name='password']"),
                (By.XPATH, "//input[@type='password']"),
                (By.CSS_SELECTOR, "input[type='password']")
            ])
            if password_field:
                try:
                    human_type(password_field, password, 'slow')
                except Exception:
                    js_set_value(password_field, password)
                smart_wait(1)
            else:
                self.logger.warning(f"[Worker {account_num}] Password field not found - aborting")
                try:
                    driver.save_screenshot(f"logs/worker_{account_num}_no_password.png")
                except:
                    pass
                return None

            # Submit form - COMPREHENSIVE button detection
            from selenium.webdriver.common.action_chains import ActionChains
            
            self.logger.info(f"[Worker {account_num}] Looking for submit button...")
            submit_btn = None
            
            # Try multiple methods to find the submit button
            submit_strategies = [
                # Strategy 1: By text content
                ("TEXT: 'Sign up'", "//button[contains(text(), 'Sign up')]"),
                ("TEXT: 'sign up'", "//button[contains(translate(text(), 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'sign up')]"),
                ("TEXT: 'Next'", "//button[contains(text(), 'Next')]"),
                
                # Strategy 2: By type attribute
                ("TYPE: submit", "//button[@type='submit']"),
                
                # Strategy 3: By role and text
                ("ROLE: button + text", "//div[@role='button' and contains(., 'Sign up')]"),
                ("ROLE: button + text", "//div[@role='button' and contains(., 'Next')]"),
                
                # Strategy 4: By CSS selector
                ("CSS: button", "button[type='submit']"),
                
                # Strategy 5: Any button in the form
                ("FORM: any button", "//form//button"),
            ]
            
            for strategy_name, selector in submit_strategies:
                try:
                    if selector.startswith("//") or selector.startswith("("):
                        # XPath
                        btns = driver.find_elements(By.XPATH, selector)
                    else:
                        # CSS
                        btns = driver.find_elements(By.CSS_SELECTOR, selector)
                    
                    for btn in btns:
                        try:
                            if btn.is_displayed() and btn.is_enabled():
                                # Check it's not a "Log in with Facebook" button
                                btn_text = btn.text.lower() if btn.text else ''
                                if 'facebook' not in btn_text and 'log in' not in btn_text:
                                    submit_btn = btn
                                    self.logger.info(f"[Worker {account_num}] Found button via {strategy_name}: '{btn.text}'")
                                    break
                        except:
                            continue
                    
                    if submit_btn:
                        break
                except Exception as e:
                    continue

            if submit_btn:
                # Multiple click strategies
                click_success = False
                
                # Try 1: ActionChains click
                try:
                    driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", submit_btn)
                    smart_wait(0.5)
                    ActionChains(driver).move_to_element(submit_btn).pause(0.3).click().perform()
                    self.logger.info(f"[Worker {account_num}] Clicked via ActionChains")
                    click_success = True
                except Exception as e:
                    self.logger.warning(f"[Worker {account_num}] ActionChains click failed: {e}")
                
                # Try 2: JavaScript click
                if not click_success:
                    try:
                        driver.execute_script("arguments[0].click();", submit_btn)
                        self.logger.info(f"[Worker {account_num}] Clicked via JavaScript")
                        click_success = True
                    except Exception as e:
                        self.logger.warning(f"[Worker {account_num}] JS click failed: {e}")
                
                # Try 3: Direct click
                if not click_success:
                    try:
                        submit_btn.click()
                        self.logger.info(f"[Worker {account_num}] Clicked via direct click")
                        click_success = True
                    except Exception as e:
                        self.logger.warning(f"[Worker {account_num}] Direct click failed: {e}")
                
                if click_success:
                    self.logger.info(f"[Worker {account_num}] ✓ Form submitted")
                    smart_wait(6, 0.3)
                else:
                    self.logger.error(f"[Worker {account_num}] All click methods failed")
                    # Take screenshot
                    try:
                        driver.save_screenshot(f"logs/worker_{account_num}_click_failed.png")
                    except:
                        pass
                    return None
            else:
                self.logger.error(f"[Worker {account_num}] Submit button not found with any strategy")
                # Take screenshot
                try:
                    driver.save_screenshot(f"logs/worker_{account_num}_no_button.png")
                except:
                    pass
                return None

            # Handle birthday (improved element selection)
            try:
                page_source = driver.page_source.lower()
                if 'birthday' in page_source or 'birth' in page_source or 'age' in page_source:
                    self.logger.info(f"[Worker {account_num}] Handling birthday page...")
                    
                    # Generate random adult birthday (18-35 years old)
                    import datetime as dt
                    current_year = dt.datetime.now().year
                    birth_year = random.randint(current_year - 35, current_year - 18)  # 1991-2008
                    birth_month = random.randint(1, 12)
                    birth_day = random.randint(1, 28)  # Safe day range
                    
                    # Month names for select by visible text
                    month_names = ['January', 'February', 'March', 'April', 'May', 'June',
                                  'July', 'August', 'September', 'October', 'November', 'December']
                    month_name = month_names[birth_month - 1]
                    
                    self.logger.info(f"[Worker {account_num}] Setting birthday to: {month_name} {birth_day}, {birth_year}")
                    
                    # Wait for birthday elements to load
                    WebDriverWait(driver, 10).until(
                        lambda d: 'birthday' in d.page_source.lower() or 'birth' in d.page_source.lower()
                    )
                    
                    # Method 1: Try native select elements for birthday
                    birthday_selects = []
                    try:
                        all_selects = driver.find_elements(By.TAG_NAME, 'select')
                        # Filter out language selector
                        for sel in all_selects:
                            aria_label = (sel.get_attribute('aria-label') or '').lower()
                            if 'language' not in aria_label:
                                birthday_selects.append(sel)
                    except Exception as e:
                        self.logger.debug(f"[Worker {account_num}] Error finding birthday selects: {e}")
                    
                    if len(birthday_selects) >= 3:
                        try:
                            from selenium.webdriver.support.ui import Select
                            # Month (first select)
                            month_sel = Select(birthday_selects[0])
                            try:
                                month_sel.select_by_visible_text(month_name)
                            except:
                                month_sel.select_by_index(birth_month - 1)
                            smart_wait(0.5)
                            
                            # Day (second select)
                            day_sel = Select(birthday_selects[1])
                            try:
                                day_sel.select_by_visible_text(str(birth_day))
                            except:
                                day_sel.select_by_index(birth_day - 1)
                            smart_wait(0.5)
                            
                            # Year (third select)
                            year_sel = Select(birthday_selects[2])
                            try:
                                year_sel.select_by_visible_text(str(birth_year))
                            except:
                                year_sel.select_by_value(str(birth_year))
                            smart_wait(0.5)
                            
                            self.logger.info(f"[Worker {account_num}] Birthday filled via native SELECT: {month_name} {birth_day}, {birth_year}")
                        except Exception as e:
                            self.logger.debug(f"[Worker {account_num}] Native select method failed: {e}")
                            # Fall through to JavaScript method
                    
                    # Method 2: JavaScript injection for custom dropdowns
                    js_birthday_code = f"""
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
                        }}, 1500);
                        
                        return "Birthday filling completed";
                    """
                    
                    try:
                        result = driver.execute_script(js_birthday_code)
                        self.logger.info(f"[Worker {account_num}] JavaScript birthday filling executed: {result}")
                        smart_wait(2)  # Wait for dropdown interactions to complete
                    except Exception as e:
                        self.logger.warning(f"[Worker {account_num}] JavaScript birthday filling failed: {e}")
                    
                    # Find and click next/submit button
                    next_button = None
                    try:
                        next_button = WebDriverWait(driver, 5).until(
                            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Next') or contains(text(), 'Continue') or contains(text(), 'Submit')]"))
                        )
                    except:
                        # Try div with role button
                        try:
                            next_button = WebDriverWait(driver, 5).until(
                                EC.element_to_be_clickable((By.XPATH, "//div[@role='button' and (contains(text(), 'Next') or contains(text(), 'Continue'))]"))
                            )
                        except:
                            # Try any button
                            buttons = driver.find_elements(By.TAG_NAME, 'button')
                            for btn in buttons:
                                if 'next' in btn.text.lower() or 'continue' in btn.text.lower() or 'submit' in btn.text.lower():
                                    next_button = btn
                                    break
                    
                    if next_button:
                        next_button.click()
                        self.logger.info(f"[Worker {account_num}] Clicked birthday next button")
                        smart_wait(2)
                        
                        # Wait for page to change from birthday
                        for _ in range(10):
                            smart_wait(1)
                            if 'birthday' not in driver.page_source.lower() and 'birth' not in driver.page_source.lower() and 'age' not in driver.page_source.lower():
                                self.logger.info(f"[Worker {account_num}] Birthday page submitted successfully")
                                break
                        else:
                            self.logger.warning(f"[Worker {account_num}] Still on birthday page after submit - may have failed")
                    else:
                        self.logger.warning(f"[Worker {account_num}] Could not find birthday next button")
                        
            except Exception as e:
                self.logger.warning(f"[Worker {account_num}] Birthday handling failed: {e}")

            # Check for verification code
            smart_wait(5)
            
            # Take screenshot to see actual state
            screenshot_path = f"logs/worker_{account_num}_verification.png"
            try:
                driver.save_screenshot(screenshot_path)
                self.logger.info(f"[Worker {account_num}] Screenshot saved: {screenshot_path}")
            except:
                pass
            
            page_source = driver.page_source.lower()
            current_url = driver.current_url.lower()
            
            # Check if account was blocked/suspended
            blocked_indicators = [
                'suspicious activity',
                'try again later',
                'couldn\'t create',
                'something went wrong',
                'unusual activity',
                'automated',
                'violated',
                'suspended'
            ]
            
            for indicator in blocked_indicators:
                if indicator in page_source:
                    self.logger.error(f"[Worker {account_num}] 🚫 BLOCKED: '{indicator}' found in page")
                    return None
            
            # Check if on verification page
            if 'confirmation code' in page_source or 'verify' in page_source:
                self.logger.info(f"[Worker {account_num}] Using NEW verification handler...")
                
                # Use new comprehensive verification handler
                verification_success = handle_verification_code_entry(
                    driver=driver,
                    email_manager=self.email_manager,
                    email_data=email_data,
                    max_retries=3
                )
                
                if not verification_success:
                    self.logger.error(f"[Worker {account_num}] Verification failed")
                    return None
                    
                self.logger.info(f"[Worker {account_num}] ✓ Verification completed successfully")
                
            # SKIP OLD VERIFICATION CODE BELOW
            if False:  # Disabled - using new handler above
                self.logger.info(f"[Worker {account_num}] OLD CODE DISABLED")
                
                # Wait for code (60-90 seconds per attempt, up to 3 attempts)
                code = None
                for attempt in range(3):
                    wait_time = random.randint(60, 90)
                    start = time.time()
                    
                    while time.time() - start < wait_time:
                        # Use async email checking for faster results
                        if HAS_ASYNC_HTTP:
                            import asyncio
                            try:
                                loop = asyncio.new_event_loop()
                                asyncio.set_event_loop(loop)
                                code = loop.run_until_complete(self.email_manager.get_verification_code_async(email_data, retries=1, wait_between_checks=1))
                                loop.close()
                            except Exception as e:
                                self.logger.debug(f"Async email check failed, falling back to sync: {e}")
                                code = self.get_verification_code(email_data, retries=1)
                        else:
                            code = self.get_verification_code(email_data, retries=1)
                        if code:
                            self.logger.info(f"[Worker {account_num}] Got code: {code}")
                            break
                        time.sleep(5)
                    
                    if code:
                        break
                    
                    # Try resend
                    try:
                        resend = driver.find_element(By.XPATH, "//*[contains(text(), 'Resend')]")
                        resend.click()
                        time.sleep(3)
                    except:
                        pass
                
                if code:
                    # Enter code
                    try:
                        code_input = None
                        # Try multiple selectors for confirmation code input
                        selectors = [
                            (By.NAME, "email_confirmation_code"),
                            (By.NAME, "confirmationCode"),
                            (By.NAME, "code"),
                            (By.XPATH, "//input[contains(@placeholder, 'confirmation') or contains(@placeholder, 'code')]"),
                            (By.XPATH, "//input[@type='text' and contains(@aria-label, 'code')]")
                        ]
                        
                        for by, value in selectors:
                            try:
                                code_input = WebDriverWait(driver, 3).until(
                                    EC.presence_of_element_located((by, value))
                                )
                                break
                            except:
                                continue
                        
                        if code_input:
                            code_input.clear()
                            human_type(code_input, code, 'slow')
                            smart_wait(1)
                            
                            # Submit
                            code_input.send_keys(Keys.RETURN)
                            self.logger.info(f"[Worker {account_num}] Entered verification code")
                            smart_wait(5)
                        else:
                            self.logger.warning(f"[Worker {account_num}] Could not find confirmation code input")
                    except Exception as e:
                        self.logger.warning(f"[Worker {account_num}] Code entry error: {e}")

            # Check success
            time.sleep(3)
            current_url = driver.current_url.lower()
            
            if 'signup' not in current_url and 'challenge' not in current_url:
                self.logger.info(f"[Worker {account_num}] ✓ Account created: {username}")
                return {
                    'username': username,
                    'password': password,
                    'email': email,
                    'created_at': datetime.now().isoformat()
                }
            else:
                self.logger.warning(f"[Worker {account_num}] Account creation may have failed")
                return None

        except Exception as e:
            self.logger.error(f"[Worker {account_num}] Error: {e}")
            return None
        finally:
            if driver:
                try:
                    driver.quit()
                except:
                    pass

    def create_multiple_accounts(self, count: int) -> List[Dict]:
        """Create multiple accounts SEQUENTIALLY for stability (undetected-chrome doesn't support parallel)"""
        accounts = []
        
        # PHASE 1: Pre-generate ALL account data (fast, no conflicts)
        self.logger.info(f"")
        self.logger.info(f"=" * 60)
        self.logger.info(f"PHASE 1: Pre-generating {count} account credentials...")
        self.logger.info(f"=" * 60)
        
        account_data_list = []
        for i in range(count):
            self.logger.info(f"Generating data for account {i + 1}/{count}...")
            
            email_data = self.generate_email()
            if not email_data:
                self.logger.warning(f"Failed to generate email {i + 1}, skipping...")
                continue
                
            username = self.generate_username()
            password = self.generate_password()
            
            account_data_list.append({
                'username': username,
                'password': password,
                'email_data': email_data
            })
            
            email = email_data.get('email') or email_data.get('address')
            self.logger.info(f"  → {username} | {email}")
            
            # Small delay between email generations to avoid API limits
            time.sleep(2)
        
        self.logger.info(f"")
        self.logger.info(f"✓ Generated {len(account_data_list)} account credentials")
        
        # PHASE 2: Create accounts SEQUENTIALLY (undetected-chrome can't run in parallel!)
        self.logger.info(f"")
        self.logger.info(f"=" * 60)
        self.logger.info(f"PHASE 2: Creating accounts one-by-one (SEQUENTIAL)...")
        self.logger.info(f"⚠️  Using sequential mode - undetected-chrome doesn't support parallel")
        self.logger.info(f"=" * 60)
        
        for i, data in enumerate(account_data_list):
            self.logger.info(f"")
            self.logger.info(f">>> ACCOUNT {i + 1}/{len(account_data_list)} <<<")
            
            try:
                account = self.create_account_with_data(data, i + 1, len(account_data_list), mobile_emulation=False)
                
                if account:
                    accounts.append(account)
                    self.logger.info(f"✓ SUCCESS: {account['username']}")
                else:
                    self.logger.warning(f"✗ FAILED: {data['username']}")
                    
                # Wait between attempts to avoid rate limiting
                if i < len(account_data_list) - 1:
                    wait_time = random.randint(30, 60)
                    self.logger.info(f"⏳ Waiting {wait_time}s before next account...")
                    time.sleep(wait_time)
                    
            except Exception as e:
                self.logger.error(f"Error creating account {i + 1}: {e}")
                time.sleep(10)
        
        # PHASE 3: Summary
        self.logger.info(f"")
        self.logger.info(f"=" * 60)
        self.logger.info(f"COMPLETE: {len(accounts)}/{count} accounts created successfully")
        self.logger.info(f"=" * 60)
        
        if accounts:
            for acc in accounts:
                self.logger.info(f"  → {acc['username']} | {acc['email']}")
        else:
            self.logger.error(f"❌ NO ACCOUNTS CREATED")
            self.logger.info(f"Check logs/worker_*_verification.png screenshots")
        
        return accounts

class BotManager:
    """Manages multiple bot instances"""

    def __init__(self, accounts: List[Dict], target_account: str, account_generator: AccountGenerator = None, proxy_manager: AdvancedProxyManager = None):
        self.accounts = accounts
        self.target_account = target_account
        self.account_generator = account_generator
        self.proxy_manager = proxy_manager
        self.active_bots = {}
        self.logger = logging.getLogger(__name__)

    def start_bot(self, account: Dict) -> bool:
        """Start a single bot instance"""
        try:
            # Decrypt password if encrypted
            password = account.get('password')
            if not password and 'password_encrypted' in account:
                if self.account_generator:
                    password = self.account_generator.decrypt_password(account['password_encrypted'])
                else:
                    self.logger.error("No account generator available for password decryption")
                    return False

            bot = InstagramFollowerBot(
                username=account['username'],
                password=password,
                target_account=self.target_account,
                max_follows=1,  # Single follow per bot
                proxy_manager=self.proxy_manager
            )

            # Run in thread
            thread = threading.Thread(
                target=self._run_bot_thread,
                args=(account['username'], bot),
                daemon=True
            )
            thread.start()

            self.active_bots[account['username']] = {
                'bot': bot,
                'thread': thread,
                'account': account,
                'start_time': datetime.now()
            }

            return True

        except Exception as e:
            self.logger.error(f"Failed to start bot for {account['username']}: {str(e)}")
            return False

    def _run_bot_thread(self, username: str, bot: InstagramFollowerBot):
        """Run bot in separate thread"""
        try:
            bot.run_simulation()
        except Exception as e:
            self.logger.error(f"Bot {username} failed: {str(e)}")

    def start_all_bots(self) -> int:
        """Start all bot instances"""
        started = 0
        for account in self.accounts:
            if self.start_bot(account):
                started += 1
                time.sleep(random.uniform(5, 15))  # Stagger starts

        return started

    def get_status(self) -> Dict:
        """Get status of all bots"""
        status = {
            'total_accounts': len(self.accounts),
            'active_bots': len(self.active_bots),
            'completed_bots': 0,
            'failed_bots': 0
        }

        for username, bot_info in self.active_bots.items():
            if not bot_info['thread'].is_alive():
                status['completed_bots'] += 1

        status['failed_bots'] = status['total_accounts'] - status['active_bots'] - status['completed_bots']

        return status

class AnalyticsEngine:
    """Analyzes bot performance and detection patterns"""

    def __init__(self):
        self.results = []
        self.logger = logging.getLogger(__name__)

    def collect_results(self, bot_results: Dict):
        """Collect results from completed bots"""
        self.results.append({
            'timestamp': datetime.now().isoformat(),
            'results': bot_results
        })

    def generate_report(self) -> Dict:
        """Generate comprehensive analytics report"""
        if not self.results:
            return {}

        # Aggregate data
        total_attempts = sum(r['results']['attempts'] for r in self.results)
        total_successes = sum(r['results']['successes'] for r in self.results)
        total_failures = sum(r['results']['failures'] for r in self.results)
        total_captchas = sum(r['results']['captchas'] for r in self.results)
        total_blocks = sum(r['results']['blocks'] for r in self.results)

        success_rate = (total_successes / total_attempts * 100) if total_attempts > 0 else 0

        report = {
            'summary': {
                'total_bots': len(self.results),
                'total_attempts': total_attempts,
                'total_successes': total_successes,
                'total_failures': total_failures,
                'success_rate': round(success_rate, 2),
                'total_captchas': total_captchas,
                'total_blocks': total_blocks
            },
            'detection_analysis': {
                'captcha_rate': round(total_captchas / len(self.results) * 100, 2) if self.results else 0,
                'block_rate': round(total_blocks / len(self.results) * 100, 2) if self.results else 0,
                'failure_patterns': self._analyze_failure_patterns()
            },
            'timeline': self.results
        }

        return report

    def _analyze_failure_patterns(self) -> Dict:
        """Analyze patterns in failures"""
        patterns = {
            'time_based': {},
            'account_based': {},
            'proxy_based': {}
        }

        # Simple pattern analysis
        for result in self.results:
            timestamp = datetime.fromisoformat(result['timestamp'])
            hour = timestamp.hour

            if hour not in patterns['time_based']:
                patterns['time_based'][hour] = 0
            patterns['time_based'][hour] += result['results']['failures']

        return patterns

    def save_report(self, filename: str = None):
        """Save analytics report to file"""
        if not filename:
            filename = f"bot_analytics_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        report = self.generate_report()

        with open(filename, 'w') as f:
            json.dump(report, f, indent=2, default=str)

        self.logger.info(f"Analytics report saved: {filename}")

class InstagramMultiBotSystem:
    """Main system coordinating all components"""

    def __init__(self, target_account: str = "asaguscorp"):
        self.target_account = target_account
        self.setup_logging()

        # Initialize components
        self.proxy_manager = AdvancedProxyManager({
            'max_proxies': 100,
            'validation_interval': 300
        })

        self.account_generator = AccountGenerator(self.proxy_manager)
        self.analytics = AnalyticsEngine()

        self.accounts = []
        self.bot_manager = None

        self.logger.info("Instagram Multi-Bot System initialized")

    def setup_logging(self):
        """Setup comprehensive logging"""
        log_filename = f"multibot_system_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        logging.basicConfig(
            filename=log_filename,
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

        # Also log to console
        console = logging.StreamHandler()
        console.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        console.setFormatter(formatter)
        logging.getLogger('').addHandler(console)

        self.logger = logging.getLogger(__name__)

    def generate_accounts(self, count: int) -> List[Dict]:
        """Generate bot accounts"""
        self.logger.info(f"Generating {count} bot accounts...")
        self.accounts = self.account_generator.create_multiple_accounts(count)
        self.logger.info(f"Generated {len(self.accounts)} accounts successfully")
        return self.accounts

    def save_accounts(self, filename: str = None):
        """Save generated accounts to file with encrypted passwords"""
        if not filename:
            filename = f"bot_accounts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        # Create a copy without decrypted passwords for security
        secure_accounts = []
        for account in self.accounts:
            secure_account = account.copy()
            # Remove any plain text passwords (shouldn't exist, but safety check)
            if 'password' in secure_account:
                del secure_account['password']
            secure_accounts.append(secure_account)

        with open(filename, 'w') as f:
            json.dump(secure_accounts, f, indent=2, default=str)

        self.logger.info(f"Accounts saved securely: {filename}")
        self.logger.warning("⚠️  Passwords are encrypted. Use load_accounts() to decrypt for bot operations.")

    def export_accounts_for_research(self, filename: str = None):
        """Export account information for research purposes (without passwords)"""
        if not filename:
            filename = f"research_accounts_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        research_data = []
        for account in self.accounts:
            research_account = {
                'username': account['username'],
                'email': account['email'],
                'email_provider': account.get('email_data', {}).get('provider', 'unknown'),
                'full_name': account['full_name'],
                'created_at': account['created_at'],
                'proxy': account.get('proxy'),
                'status': account.get('status', 'unknown'),
                'password_length': len(self.account_generator.decrypt_password(account['password_encrypted'])) if 'password_encrypted' in account else 0
            }
            research_data.append(research_account)

        with open(filename, 'w') as f:
            json.dump(research_data, f, indent=2, default=str)

        self.logger.info(f"Research data exported: {filename}")
        self.logger.info("📊 This file contains account metadata but NO passwords for research analysis.")

    def load_accounts(self, filename: str) -> List[Dict]:
        """Load accounts from file"""
        try:
            with open(filename, 'r') as f:
                self.accounts = json.load(f)
            self.logger.info(f"Loaded {len(self.accounts)} accounts from {filename}")
            return self.accounts
        except FileNotFoundError:
            self.logger.error(f"Account file not found: {filename}")
            return []

    def start_bot_network(self) -> int:
        """Start the bot network"""
        if not self.accounts:
            self.logger.error("No accounts available. Generate or load accounts first.")
            return 0

        # Ensure proxy manager has working proxies before starting bots
        self.logger.info("Ensuring proxy manager has working proxies...")
        try:
            # Check if proxies are available
            if not hasattr(self.proxy_manager, 'working_proxies') or len(self.proxy_manager.working_proxies) == 0:
                self.logger.info("Refreshing proxy list for bot network...")
                # Try synchronous refresh
                try:
                    self.proxy_manager.initialize_sync()
                except AttributeError:
                    # Fallback to async
                    import asyncio
                    try:
                        loop = asyncio.get_event_loop()
                        if loop.is_running():
                            asyncio.ensure_future(self.proxy_manager.initialize())
                        else:
                            loop.run_until_complete(self.proxy_manager.initialize())
                    except RuntimeError:
                        asyncio.run(self.proxy_manager.initialize())
                
                working_count = len(self.proxy_manager.working_proxies) if hasattr(self.proxy_manager, 'working_proxies') else 0
                self.logger.info(f"Proxy manager ready with {working_count} working proxies")
        except Exception as e:
            self.logger.warning(f"Could not refresh proxies for bot network: {e}. Bots will attempt direct connections.")

        self.bot_manager = BotManager(self.accounts, self.target_account, self.account_generator, self.proxy_manager)

        self.logger.info(f"Starting bot network with {len(self.accounts)} accounts...")
        started = self.bot_manager.start_all_bots()
        self.logger.info(f"Started {started} bots")

        return started

    def monitor_progress(self):
        """Monitor bot network progress"""
        if not self.bot_manager:
            self.logger.error("Bot manager not initialized")
            return

        while True:
            status = self.bot_manager.get_status()
            self.logger.info(f"Status: {status}")

            if status['completed_bots'] + status['failed_bots'] >= status['total_accounts']:
                break

            time.sleep(30)  # Check every 30 seconds

    def generate_final_report(self):
        """Generate final comprehensive report"""
        self.logger.info("Generating final analytics report...")
        self.analytics.save_report()

        # Save account summary (without passwords for security)
        research_accounts = []
        for account in self.accounts:
            research_account = {
                'username': account['username'],
                'email': account['email'],
                'full_name': account['full_name'],
                'created_at': account['created_at'],
                'proxy': account.get('proxy'),
                'password_encrypted': True  # Indicate password is encrypted
            }
            research_accounts.append(research_account)

        summary = {
            'target_account': self.target_account,
            'total_accounts_created': len(self.accounts),
            'accounts_research_data': research_accounts,
            'generated_at': datetime.now().isoformat(),
            'security_note': 'Passwords are encrypted and not included in this summary for security reasons'
        }

        with open(f"final_summary_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json", 'w') as f:
            json.dump(summary, f, indent=2, default=str)

        # Also export research data separately
        self.export_accounts_for_research()

    def run_full_simulation(self, account_count: int = 10):
        """Run complete simulation: generate accounts -> start bots -> monitor -> report"""
        self.logger.info("=== STARTING FULL INSTAGRAM BOT SIMULATION ===")
        self.logger.info(f"Target Account: {self.target_account}")
        self.logger.info(f"Bot Accounts to Create: {account_count}")

        # Phase 1: Generate accounts
        self.logger.info("Phase 1: Generating bot accounts...")
        self.generate_accounts(account_count)
        self.save_accounts()

        if not self.accounts:
            self.logger.error("Failed to generate any accounts. Aborting.")
            return

        # Phase 2: Start bot network
        self.logger.info("Phase 2: Starting bot network...")
        started = self.start_bot_network()

        if started == 0:
            self.logger.error("Failed to start any bots. Aborting.")
            return

        # Phase 3: Monitor progress
        self.logger.info("Phase 3: Monitoring progress...")
        self.monitor_progress()

        # Phase 4: Generate reports
        self.logger.info("Phase 4: Generating final reports...")
        self.generate_final_report()

        self.logger.info("=== SIMULATION COMPLETED ===")

def main():
    """Main entry point"""
    # Educational disclaimer
    print("=" * 60)
    print("INSTAGRAM MULTI-BOT SYSTEM - EDUCATIONAL RESEARCH TOOL")
    print("=" * 60)
    print("WARNING: This tool is for cybersecurity research only!")
    print("Using this inappropriately violates Instagram's Terms of Service")
    print("and may result in account bans or legal consequences.")
    print("=" * 60)

    # Get user input
    target_account = input("Enter target Instagram account (default: asaguscorp): ").strip()
    if not target_account:
        target_account = "asaguscorp"

    account_count = input("Enter number of bot accounts to create (default: 5): ").strip()
    try:
        account_count = int(account_count) if account_count else 5
        account_count = min(account_count, 20)  # Safety limit
    except ValueError:
        account_count = 5

    # Confirm educational use
    confirm = input("Confirm this is for educational cybersecurity research only (yes/no): ").strip().lower()
    if confirm != 'yes':
        print("Simulation cancelled.")
        return

    # Run simulation
    system = InstagramMultiBotSystem(target_account)
    system.run_full_simulation(account_count)

async def main_high_performance():
    """
    High-Performance main function using the new engine
    Utilizes ALL system resources: CPU cores, Intel GPU, Memory, Network
    """
    print("\n" + "=" * 70)
    print("INSTAGRAM MULTI-BOT SYSTEM v3.0 - MAXIMUM PERFORMANCE MODE")
    print("=" * 70)
    
    if not HAS_HIGH_PERF_ENGINE:
        print("\n⚠ High-Performance Engine not available!")
        print("Falling back to standard mode...")
        main()
        return
    
    # Print available features
    print_available_features()
    
    # Get user input
    print("\n[CONFIGURATION]")
    target_account = input("Enter target Instagram account (default: asaguscorp): ").strip()
    if not target_account:
        target_account = "asaguscorp"
    
    worker_count = input("Enter number of parallel browser workers (default: auto): ").strip()
    try:
        worker_count = int(worker_count) if worker_count else None
    except ValueError:
        worker_count = None
    
    account_count = input("Enter number of bot accounts to create (default: 5): ").strip()
    try:
        account_count = int(account_count) if account_count else 5
        account_count = min(account_count, 50)  # Higher limit with new engine
    except ValueError:
        account_count = 5
    
    use_mixed = input("Use mixed browsers for diversity? (yes/no, default: yes): ").strip().lower()
    use_mixed = use_mixed != 'no'
    
    # Confirm educational use
    confirm = input("\nConfirm this is for educational cybersecurity research only (yes/no): ").strip().lower()
    if confirm != 'yes':
        print("Simulation cancelled.")
        return
    
    print("\n" + "=" * 70)
    print("INITIALIZING HIGH-PERFORMANCE ENGINE")
    print("=" * 70)
    
    # Initialize high-performance engine
    engine = HighPerformanceBotEngine()
    
    try:
        # Initialize with all optimizations
        success = await engine.initialize(
            num_browser_workers=worker_count,
            use_mixed_browsers=use_mixed,
            use_ray=True,  # Distributed computing
            use_gpu=True,  # GPU acceleration
            use_ai=True,   # AI for CAPTCHA
        )
        
        if not success:
            print("⚠ Engine initialization failed, falling back to standard mode")
            main()
            return
        
        print("\n" + "=" * 70)
        print(f"CREATING {account_count} BOT ACCOUNTS FOR @{target_account}")
        print("=" * 70)
        
        # Create accounts using high-performance engine
        results = []
        for i in range(account_count):
            print(f"\n[{i+1}/{account_count}] Creating account...")
            result = await engine.create_instagram_account()
            results.append(result)
            
            if result['success']:
                print(f"  ✓ Created: {result['username']}")
            else:
                print(f"  ✗ Failed: {result.get('error', 'Unknown error')}")
        
        # Summary
        successful = sum(1 for r in results if r['success'])
        print("\n" + "=" * 70)
        print("RESULTS SUMMARY")
        print("=" * 70)
        print(f"Total Accounts: {account_count}")
        print(f"Successful: {successful}")
        print(f"Failed: {account_count - successful}")
        print(f"Success Rate: {successful/account_count*100:.1f}%")
        
        # Print engine stats
        engine.print_stats()
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Cleanup
        print("\nShutting down engine...")
        await engine.shutdown()
        print("Done!")


def main_wrapper():
    """Wrapper to choose between standard and high-performance mode"""
    print("\n" + "=" * 70)
    print("INSTAGRAM MULTI-BOT SYSTEM v3.0")
    print("=" * 70)
    print("\nSelect mode:")
    print("  1. HIGH-PERFORMANCE MODE (Recommended)")
    print("     - Multi-browser (Chrome, Firefox, Edge, WebKit)")
    print("     - All CPU cores utilized (Ray/Dask)")
    print("     - Intel GPU acceleration")
    print("     - AI-powered CAPTCHA solving")
    print("     - 10x faster throughput")
    print("")
    print("  2. STANDARD MODE (Legacy)")
    print("     - Chrome only")
    print("     - Basic threading")
    print("")
    
    choice = input("Enter choice (1 or 2, default: 1): ").strip()
    
    if choice == '2':
        print("\nStarting in STANDARD MODE...")
        main()
    else:
        print("\nStarting in HIGH-PERFORMANCE MODE...")
        # Use uvloop/winloop if available for better async performance
        # NOTE: winloop is incompatible with Playwright on Windows due to 
        # lack of startupinfo support in subprocess_exec. Only install uvloop
        # on non-Windows platforms or when Playwright is not being used.
        import sys
        is_windows = sys.platform == 'win32'
        playwright_available = HAS_HIGH_PERF_ENGINE and HAS_PLAYWRIGHT if 'HAS_PLAYWRIGHT' in dir() else False
        try:
            from high_performance_bot_engine import HAS_PLAYWRIGHT
            playwright_available = HAS_PLAYWRIGHT
        except ImportError:
            playwright_available = False
        
        if HAS_UVLOOP and not (is_windows and playwright_available):
            uvloop.install()
            print("✓ Using uvloop/winloop for enhanced async performance")
        elif HAS_UVLOOP and is_windows and playwright_available:
            print("⚠ Skipping winloop (incompatible with Playwright on Windows)")
            print("  Using default asyncio event loop instead")
        
        asyncio.run(main_high_performance())


if __name__ == "__main__":
    main_wrapper()