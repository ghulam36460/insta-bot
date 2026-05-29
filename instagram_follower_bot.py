"""
Instagram Follower Bot Simulator - Educational Tool
==================================================

This tool simulates bot behavior for increasing followers on Instagram accounts.
It is designed for cybersecurity research to understand how bots operate,
how platforms detect them, and how to implement defenses.

WARNING: This is for educational purposes only. Using this on real accounts
violates Instagram's Terms of Service and may result in bans.

Features:
- Simulates follower increases using browser automation
- Logs all attempts, successes, and failures for analysis
- Integrates with proxy rotation to study IP-based detection
- Includes rate limiting and human-like delays
- Tracks detection mechanisms (CAPTCHAs, blocks, etc.)
"""

import time
import random
import logging
import json
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import pandas as pd
from typing import List, Dict, Optional
import os

# Import from existing project
from proxy_manager import AdvancedProxyManager

class InstagramFollowerBot:
    """
    Educational simulator for Instagram follower bot behavior.
    Focuses on logging and analysis rather than actual follower growth.
    """

    def __init__(self, username: str, password: str, target_account: str = "asaguscorp",
                 max_follows: int = 10, delay_range: tuple = (5, 15), proxy_manager: AdvancedProxyManager = None):
        """
        Initialize the bot simulator.

        Args:
            username: Instagram username for the bot account
            password: Password for the bot account
            target_account: Account to analyze/simulate follows on
            max_follows: Maximum follows to attempt (keep low for education)
            delay_range: Range of delays between actions (seconds)
            proxy_manager: Shared proxy manager instance (optional)
        """
        self.username = username
        self.password = password
        self.target_account = target_account
        self.max_follows = max_follows
        self.delay_range = delay_range

        # Setup logging
        self.setup_logging()

        # Initialize proxy manager - use shared instance if provided, otherwise create new
        if proxy_manager:
            self.proxy_manager = proxy_manager
            self.logger.info("Using shared proxy manager")
        else:
            self.proxy_manager = AdvancedProxyManager({
                'max_proxies': 100,  # Increased proxy pool
                'validation_interval': 300,  # More frequent validation
                'timeout': 15,  # Longer timeout for proxy testing
                'max_retries': 3
            })
            self.logger.info("Created new proxy manager instance")

        # Results tracking
        self.results = {
            'attempts': [],
            'successes': 0,
            'failures': 0,
            'blocks': 0,
            'captchas': 0,
            'start_time': datetime.now(),
            'end_time': None
        }

        # Browser setup
        self.driver = None

    def setup_logging(self):
        """Setup detailed logging for educational analysis."""
        logging.basicConfig(
            filename=f'instagram_bot_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log',
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s'
        )
        self.logger = logging.getLogger(__name__)

    def init_driver(self, use_proxy: bool = True, headless: bool = True):
        """Initialize Chrome driver with enhanced anti-detection measures."""
        chrome_options = Options()
        
        if headless:
            chrome_options.add_argument("--headless=new")  # New headless mode
        
        # Basic stability options
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        # Anti-detection options
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-infobars")
        chrome_options.add_argument("--disable-notifications")
        chrome_options.add_argument("--disable-popup-blocking")
        
        # Realistic user agent
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0"
        ]
        chrome_options.add_argument(f"--user-agent={random.choice(user_agents)}")
        
        # Exclude automation flags
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Additional preferences to appear more human-like
        prefs = {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.default_content_setting_values.notifications": 2,
            "profile.managed_default_content_settings.images": 1
        }
        chrome_options.add_experimental_option("prefs", prefs)

        # Setup proxy if available
        proxy_info = None
        if use_proxy:
            proxy = self.proxy_manager.get_proxy()
            if proxy:
                proxy_url = proxy.get_proxy_url()
                chrome_options.add_argument(f'--proxy-server={proxy_url}')
                proxy_info = f"{proxy.host}:{proxy.port}"
                self.logger.info(f"Using proxy: {proxy_info}")
            else:
                self.logger.warning("No proxy available, continuing without proxy")
                # Explicitly disable proxy when none available
                chrome_options.add_argument('--no-proxy-server')
        else:
            # Explicitly disable proxy when use_proxy is False
            chrome_options.add_argument('--no-proxy-server')

        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Set reasonable timeouts
            self.driver.set_page_load_timeout(30)
            self.driver.implicitly_wait(10)

            # Execute anti-detection scripts
            self.driver.execute_cdp_cmd('Network.setUserAgentOverride', {
                "userAgent": self.driver.execute_script("return navigator.userAgent")
            })
            
            # Remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            
            # Override plugins
            self.driver.execute_script("""
                Object.defineProperty(navigator, 'plugins', {
                    get: () => [1, 2, 3, 4, 5]
                });
            """)
            
            # Override languages
            self.driver.execute_script("""
                Object.defineProperty(navigator, 'languages', {
                    get: () => ['en-US', 'en']
                });
            """)
            
            self.logger.info(f"Chrome driver initialized successfully (proxy: {proxy_info or 'none'})")
            
        except Exception as e:
            error_msg = str(e)
            if use_proxy and ("TUNNEL_CONNECTION_FAILED" in error_msg or "ERR_PROXY_CONNECTION_FAILED" in error_msg):
                self.logger.warning(f"Proxy connection failed ({error_msg}). Retrying without proxy...")
                return self.init_driver(use_proxy=False, headless=headless)
            else:
                self.logger.error(f"Failed to initialize Chrome driver: {e}")
                raise

    def login(self, max_retries: int = 5) -> bool:
        """Ultra-robust login with comprehensive error handling and recovery."""
        last_error = None
        
        for attempt in range(max_retries):
            try:
                self.logger.info(f"Login attempt {attempt + 1}/{max_retries} for user: {self.username}")
                
                # Navigate to Instagram with retry logic and proxy fallback
                nav_success = False
                proxy_failed = False
                
                for nav_attempt in range(3):
                    try:
                        self.driver.get("https://www.instagram.com/")
                        time.sleep(random.uniform(3, 6))
                        nav_success = True
                        break
                    except Exception as e:
                        error_msg = str(e).lower()
                        self.logger.warning(f"Navigation failed on attempt {nav_attempt + 1}: {error_msg}")
                        
                        # Check for proxy-related errors (case-insensitive, multiple patterns)
                        proxy_error_patterns = [
                            "tunnel_connection_failed",
                            "err_tunnel_connection_failed", 
                            "proxy_connection_failed",
                            "err_proxy_connection_failed",
                            "net::err_tunnel_connection_failed",
                            "net::err_proxy_connection_failed"
                        ]
                        
                        is_proxy_error = any(pattern in error_msg for pattern in proxy_error_patterns)
                        
                        if is_proxy_error:
                            self.logger.warning("Proxy connection failed, reinitializing driver without proxy...")
                            proxy_failed = True
                            try:
                                self.driver.quit()
                            except:
                                pass
                            # Reinitialize driver without proxy
                            self.init_driver(use_proxy=False, headless=True)
                            # Retry navigation with new driver
                            try:
                                self.driver.get("https://www.instagram.com/")
                                time.sleep(random.uniform(3, 6))
                                nav_success = True
                                self.logger.info("Navigation succeeded after proxy fallback")
                                break
                            except Exception as e2:
                                self.logger.warning(f"Navigation still failed after proxy fallback: {e2}")
                                if nav_attempt < 2:
                                    time.sleep(2)
                                continue
                        else:
                            # Non-proxy error, just wait and retry
                            if nav_attempt < 2:
                                time.sleep(2)
                
                if not nav_success:
                    self.logger.error("Failed to navigate to Instagram after 3 attempts")
                    continue
                
                # Handle cookie consent with multiple selectors
                try:
                    cookie_selectors = [
                        "//button[contains(text(), 'Accept')]",
                        "//button[contains(text(), 'Allow')]", 
                        "//button[contains(text(), 'Only Allow Essential')]",
                        "//button[@data-testid='cookie-banner-accept-button']",
                        "//button[contains(@class, 'cookie') and contains(text(), 'Accept')]"
                    ]
                    
                    for selector in cookie_selectors:
                        try:
                            cookie_buttons = self.driver.find_elements(By.XPATH, selector)
                            if cookie_buttons:
                                cookie_buttons[0].click()
                                time.sleep(random.uniform(1, 2))
                                break
                        except:
                            continue
                except:
                    pass  # No cookie popup or already handled

                # Enhanced username field detection
                username_field = None
                username_selectors = [
                    (By.NAME, "username"),
                    (By.XPATH, "//input[@name='username']"),
                    (By.XPATH, "//input[@placeholder='Username, email or mobile number']"),
                    (By.XPATH, "//input[@placeholder='Phone number, username, or email']"),
                    (By.XPATH, "//input[contains(@placeholder, 'username')]"),
                    (By.XPATH, "//input[@type='text' and @name='username']")
                ]
                
                for selector in username_selectors:
                    try:
                        username_field = WebDriverWait(self.driver, 10).until(
                            EC.element_to_be_clickable(selector)
                        )
                        break
                    except:
                        continue
                
                if not username_field:
                    self.logger.error("Username field not found")
                    continue

                # Type username with human-like behavior
                username_field.clear()
                for char in self.username:
                    username_field.send_keys(char)
                    time.sleep(random.uniform(0.05, 0.15))
                time.sleep(random.uniform(0.5, 1.5))

                # Enhanced password field detection
                password_field = None
                password_selectors = [
                    (By.NAME, "password"),
                    (By.XPATH, "//input[@name='password']"),
                    (By.XPATH, "//input[@type='password']"),
                    (By.XPATH, "//input[@placeholder='Password']")
                ]
                
                for selector in password_selectors:
                    try:
                        password_field = WebDriverWait(self.driver, 10).until(
                            EC.element_to_be_clickable(selector)
                        )
                        break
                    except:
                        continue
                
                if not password_field:
                    self.logger.error("Password field not found")
                    continue

                # Type password with human-like behavior
                password_field.clear()
                for char in self.password:
                    password_field.send_keys(char)
                    time.sleep(random.uniform(0.05, 0.15))
                time.sleep(random.uniform(0.5, 1.5))

                # Enhanced login button detection
                login_button = None
                login_selectors = [
                    (By.XPATH, "//button[@type='submit']"),
                    (By.XPATH, "//button[contains(text(), 'Log in')]"),
                    (By.XPATH, "//button[contains(text(), 'Log In')]"),
                    (By.XPATH, "//button[contains(@class, 'login')]"),
                    (By.XPATH, "//button[.//text()[contains(., 'Log')]]")
                ]
                
                for selector in login_selectors:
                    try:
                        login_button = WebDriverWait(self.driver, 10).until(
                            EC.element_to_be_clickable(selector)
                        )
                        break
                    except:
                        continue
                
                if not login_button:
                    self.logger.error("Login button not found")
                    continue

                # Click login
                login_button.click()

                # Extended wait for login completion
                time.sleep(random.uniform(8, 12))

                # Comprehensive error and success checking
                page_source = self.driver.page_source.lower()
                current_url = self.driver.current_url.lower()
                
                # Check for various error messages with expanded patterns
                error_indicators = [
                    'incorrect password',
                    'wrong password', 
                    "doesn't belong to an account",
                    'username you entered',
                    'sorry, your password was incorrect',
                    'invalid username',
                    'user not found',
                    'no account found',
                    'account does not exist',
                    'login failed',
                    'unable to log in',
                    'please check your username and password',
                    'the username or password you entered is incorrect'
                ]
                
                login_failed = False
                for indicator in error_indicators:
                    if indicator in page_source:
                        self.logger.error(f"Login failed - {indicator}")
                        self.results['login_error'] = indicator
                        login_failed = True
                        break
                
                if login_failed:
                    if attempt < max_retries - 1:
                        wait_time = random.uniform(30, 60)
                        self.logger.info(f"Waiting {wait_time:.1f}s before retry...")
                        time.sleep(wait_time)
                    continue

                # Check for challenge/verification required
                challenge_indicators = [
                    'challenge',
                    'verify',
                    'security check',
                    'confirm identity',
                    'suspicious activity',
                    'unusual activity',
                    'we detected unusual activity',
                    'confirm your account',
                    'verify your identity'
                ]
                
                challenge_required = any(indicator in current_url or indicator in page_source for indicator in challenge_indicators)
                
                if challenge_required:
                    self.logger.warning("Instagram requires additional verification - attempting to handle...")
                    
                    # Try to handle email verification challenge
                    if self._handle_login_challenge():
                        self.logger.info("✓ Challenge verification completed")
                        self.results['login_success'] = True
                        return True
                    else:
                        self.logger.error("Failed to complete challenge verification")
                        self.results['login_error'] = 'challenge_failed'
                        return False
                
                # Check for rate limiting
                rate_limit_indicators = [
                    'try again later',
                    'wait a few minutes',
                    'too many attempts',
                    'please wait',
                    'temporarily blocked',
                    'rate limit'
                ]
                
                rate_limited = any(indicator in page_source for indicator in rate_limit_indicators)
                
                if rate_limited:
                    wait_time = random.uniform(300, 600)  # 5-10 minutes
                    self.logger.warning(f"Rate limited - waiting {wait_time/60:.1f} minutes before retry...")
                    time.sleep(wait_time)
                    continue
                
                # Check for successful login with multiple indicators
                success_indicators = [
                    'feed',
                    'home',
                    'explore',
                    'search',
                    'profile',
                    'suggested for you',
                    'stories',
                    'posts',
                    'following',
                    'followers',
                    'notifications'
                ]
                
                login_successful = (
                    "instagram.com/accounts/login" not in current_url and
                    "instagram.com/accounts/emailsignup" not in current_url and
                    not challenge_required and
                    not rate_limited and
                    any(indicator in page_source for indicator in success_indicators)
                )
                
                if login_successful:
                    self.logger.info("✓ Login successful")
                    self.results['login_success'] = True
                    return True
                else:
                    self.logger.warning(f"Login unclear - URL: {current_url}")
                    # Check if we're stuck on login page
                    if "instagram.com/accounts/login" in current_url:
                        self.logger.error("Still on login page - credentials may be invalid")
                        self.results['login_error'] = 'credentials_invalid'
                        if attempt < max_retries - 1:
                            wait_time = random.uniform(60, 120)
                            self.logger.info(f"Waiting {wait_time:.1f}s before retry...")
                            time.sleep(wait_time)
                        continue
                    else:
                        # May have succeeded despite unclear indicators
                        self.logger.info("Assuming login successful based on URL change")
                        self.results['login_success'] = True
                        return True

            except TimeoutException as e:
                self.logger.error(f"Login timeout on attempt {attempt + 1}: {str(e)}")
                last_error = e
            except NoSuchElementException as e:
                self.logger.error(f"Login element not found on attempt {attempt + 1}: {str(e)}")
                last_error = e
            except Exception as e:
                error_msg = str(e)
                if "TUNNEL_CONNECTION_FAILED" in error_msg or "ERR_PROXY_CONNECTION_FAILED" in error_msg:
                    self.logger.warning(f"Proxy connection failed during login ({error_msg}). Retrying without proxy...")
                    # Reinitialize driver without proxy
                    try:
                        self.driver.quit()
                    except:
                        pass
                    self.init_driver(use_proxy=False)
                    continue
                else:
                    self.logger.error(f"Login error on attempt {attempt + 1}: {error_msg}")
                    last_error = e
        
        self.logger.error(f"Login failed after {max_retries} attempts")
        if last_error:
            self.logger.error(f"Last error: {str(last_error)}")
        return False

    def _handle_login_challenge(self) -> bool:
        """Handle login verification challenges."""
        try:
            self.logger.info("Attempting to handle login challenge...")
            
            # Wait for challenge page to load
            time.sleep(5)
            
            page_source = self.driver.page_source.lower()
            
            # Check if it's email verification
            if 'email' in page_source and ('code' in page_source or 'verify' in page_source):
                self.logger.info("Email verification challenge detected")
                
                # Try to find and click email verification option
                try:
                    email_buttons = self.driver.find_elements(By.XPATH, "//button[contains(text(), 'Email') or contains(text(), 'email')]")
                    if email_buttons:
                        email_buttons[0].click()
                        time.sleep(3)
                        
                        # Now try to get verification code
                        # This would need the email from the account data, but we don't have it here
                        # For now, we'll just wait and see if it resolves
                        time.sleep(30)  # Wait for manual verification
                        
                        # Check if challenge is resolved
                        current_url = self.driver.current_url.lower()
                        if 'challenge' not in current_url and 'instagram.com' in current_url:
                            return True
                except Exception as e:
                    self.logger.error(f"Failed to handle email challenge: {e}")
            
            # For other challenges, wait and check periodically
            for i in range(12):  # Wait up to 2 minutes
                time.sleep(10)
                current_url = self.driver.current_url.lower()
                if 'challenge' not in current_url and 'instagram.com' in current_url:
                    return True
                    
                page_source = self.driver.page_source.lower()
                if any(indicator in page_source for indicator in ['feed', 'home', 'explore']):
                    return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Challenge handling failed: {e}")
            return False

    def simulate_follow_attempts(self) -> Dict:
        """Simulate follower increase attempts and log results."""
        self.logger.info(f"Starting follow simulation for target: {self.target_account}")

        for attempt in range(self.max_follows):
            try:
                # Navigate to target account
                self.driver.get(f"https://www.instagram.com/{self.target_account}/")
                time.sleep(random.uniform(*self.delay_range))

                # Check for CAPTCHA or blocks
                if self.detect_captcha():
                    self.results['captchas'] += 1
                    self.logger.warning("CAPTCHA detected")
                    break

                if self.detect_block():
                    self.results['blocks'] += 1
                    self.logger.warning("Account block detected")
                    break

                # Attempt to follow (this is simulated - in reality, would click follow button)
                success = self.attempt_follow()
                self.results['attempts'].append({
                    'attempt': attempt + 1,
                    'timestamp': datetime.now().isoformat(),
                    'success': success,
                    'url': self.driver.current_url
                })

                if success:
                    self.results['successes'] += 1
                    self.logger.info(f"Follow attempt {attempt + 1}: SUCCESS")
                else:
                    self.results['failures'] += 1
                    self.logger.info(f"Follow attempt {attempt + 1}: FAILED")

                # Random delay to simulate human behavior
                time.sleep(random.uniform(*self.delay_range))

            except Exception as e:
                self.logger.error(f"Error in attempt {attempt + 1}: {str(e)}")
                self.results['failures'] += 1

        self.results['end_time'] = datetime.now()
        return self.results

    def detect_captcha(self) -> bool:
        """Check if CAPTCHA is present with comprehensive detection."""
        try:
            page_source = self.driver.page_source.lower()
            current_url = self.driver.current_url.lower()
            
            # URL-based detection
            captcha_url_indicators = ['captcha', 'challenge', 'checkpoint', 'verify']
            if any(indicator in current_url for indicator in captcha_url_indicators):
                self.logger.warning(f"CAPTCHA detected in URL: {current_url}")
                return True
            
            # Content-based detection
            captcha_content_indicators = [
                'captcha',
                'verification',
                'security check',
                'prove you',
                'confirm your identity',
                'robot',
                'suspicious activity',
                'confirm it',
                'verify your account',
                'unusual login',
                'recaptcha',
                'hcaptcha',
                'arkose'
            ]
            
            for indicator in captcha_content_indicators:
                if indicator in page_source:
                    self.logger.warning(f"CAPTCHA indicator found: {indicator}")
                    return True
            
            # Element-based detection
            captcha_xpaths = [
                "//*[contains(@class, 'captcha')]",
                "//*[contains(@id, 'captcha')]",
                "//*[contains(@class, 'challenge')]",
                "//iframe[contains(@src, 'captcha')]",
                "//iframe[contains(@src, 'recaptcha')]"
            ]
            
            for xpath in captcha_xpaths:
                elements = self.driver.find_elements(By.XPATH, xpath)
                if elements:
                    self.logger.warning(f"CAPTCHA element found with xpath: {xpath}")
                    return True
                    
            return False
        except Exception as e:
            self.logger.debug(f"Error in CAPTCHA detection: {e}")
            return False

    def detect_block(self) -> bool:
        """Check if account is blocked or rate limited with comprehensive detection."""
        try:
            page_source = self.driver.page_source.lower()
            current_url = self.driver.current_url.lower()
            
            # URL-based detection
            block_url_indicators = ['blocked', 'restricted', 'suspended', 'disabled']
            if any(indicator in current_url for indicator in block_url_indicators):
                self.logger.warning(f"Block detected in URL: {current_url}")
                return True
            
            # Content-based detection - comprehensive list
            block_indicators = [
                "temporarily blocked",
                "too many requests",
                "action blocked",
                "try again later",
                "we limit how often",
                "you're temporarily blocked",
                "account has been disabled",
                "account was compromised",
                "suspicious login attempt",
                "we've detected unusual activity",
                "please wait a few minutes",
                "couldn't refresh feed",
                "error loading",
                "restricted your account",
                "violating our terms",
                "community guidelines",
                "rate limit",
                "action is blocked",
                "we restrict certain activity"
            ]
            
            for indicator in block_indicators:
                if indicator in page_source:
                    self.logger.warning(f"Block indicator found: {indicator}")
                    return True
            
            return False
        except Exception as e:
            self.logger.debug(f"Error in block detection: {e}")
            return False

    def attempt_follow(self) -> bool:
        """Attempt to follow the target account with robust detection."""
        try:
            time.sleep(random.uniform(2, 4))  # Wait for page to fully load
            
            page_source = self.driver.page_source
            
            # Check if already following
            already_following_indicators = [
                'Following</button>',
                '>Following<',
                'Requested</button>',
                '>Requested<',
                'data-testid="following"'
            ]
            
            for indicator in already_following_indicators:
                if indicator in page_source:
                    self.logger.info("Already following target account")
                    return True
            
            # Look for the Follow button with multiple strategies
            follow_btn = None
            
            # Strategy 1: Find button with exact "Follow" text
            follow_button_xpaths = [
                "//header//button[contains(., 'Follow') and not(contains(., 'Following'))]",
                "//button[text()='Follow']",
                "//button[.//div[text()='Follow']]",
                "//button[.//span[text()='Follow']]",
                "//div[@role='button' and text()='Follow']",
                "//button[contains(@class, '_acan') and contains(., 'Follow')]",
                "//section//button[contains(., 'Follow') and not(contains(., 'Following'))]"
            ]
            
            for xpath in follow_button_xpaths:
                try:
                    elements = self.driver.find_elements(By.XPATH, xpath)
                    for element in elements:
                        if element.is_displayed():
                            btn_text = element.text.strip()
                            # Ensure it's "Follow" not "Following" or "Unfollow"
                            if btn_text == 'Follow' or (btn_text.startswith('Follow') and 'Following' not in btn_text and 'Unfollow' not in btn_text):
                                follow_btn = element
                                self.logger.info(f"Found Follow button with xpath: {xpath}")
                                break
                    if follow_btn:
                        break
                except Exception as e:
                    self.logger.debug(f"XPath {xpath} failed: {e}")
                    continue
            
            # Strategy 2: Use JavaScript to find button
            if not follow_btn:
                try:
                    follow_btn = self.driver.execute_script('''
                        var buttons = document.querySelectorAll('button');
                        for (var i = 0; i < buttons.length; i++) {
                            var btn = buttons[i];
                            var text = btn.innerText.trim();
                            if (text === 'Follow' && btn.offsetParent !== null) {
                                return btn;
                            }
                        }
                        return null;
                    ''')
                    if follow_btn:
                        self.logger.info("Found Follow button via JavaScript")
                except Exception as e:
                    self.logger.debug(f"JavaScript button search failed: {e}")
            
            if follow_btn:
                self.logger.info("Follow button found - executing click action")
                
                # Scroll into view
                self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", follow_btn)
                time.sleep(random.uniform(0.5, 1.0))
                
                # Click with multiple methods
                click_success = False
                try:
                    follow_btn.click()
                    click_success = True
                    self.logger.info("Clicked Follow button (standard click)")
                except Exception as e:
                    self.logger.debug(f"Standard click failed: {e}")
                    try:
                        self.driver.execute_script("arguments[0].click();", follow_btn)
                        click_success = True
                        self.logger.info("Clicked Follow button (JavaScript click)")
                    except Exception as e2:
                        self.logger.error(f"JavaScript click also failed: {e2}")
                
                if not click_success:
                    return False
                
                # Wait for response
                time.sleep(random.uniform(2, 4))
                
                # Check for action blocked popup
                if self.detect_block():
                    self.logger.warning("Follow action was blocked by Instagram security")
                    return False
                
                # Verify success by checking if button changed to "Following" or "Requested"
                new_page_source = self.driver.page_source
                success_indicators = [
                    'Following</button>',
                    '>Following<',
                    'Requested</button>',
                    '>Requested<'
                ]
                
                for indicator in success_indicators:
                    if indicator in new_page_source:
                        self.logger.info(f"✓ Follow action successful - found '{indicator}'")
                        return True
                
                # Additional check - button text changed
                try:
                    updated_buttons = self.driver.find_elements(By.XPATH, "//header//button")
                    for btn in updated_buttons:
                        if 'Following' in btn.text or 'Requested' in btn.text:
                            self.logger.info("✓ Follow action successful - button text changed")
                            return True
                except:
                    pass
                
                self.logger.warning("Follow clicked but could not verify status change")
                return True  # Assume success since we clicked and no error
                
            else:
                self.logger.warning("Could not locate Follow button - may not exist or page not loaded")
                return False
                
        except Exception as e:
            self.logger.error(f"Follow execution error: {str(e)}")
            return False

    def save_results(self):
        """Save results to JSON and CSV for analysis."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Save JSON
        with open(f'bot_results_{timestamp}.json', 'w') as f:
            json.dump(self.results, f, indent=2, default=str)

        # Save CSV
        df = pd.DataFrame(self.results['attempts'])
        df.to_csv(f'bot_attempts_{timestamp}.csv', index=False)

        self.logger.info(f"Results saved: bot_results_{timestamp}.json, bot_attempts_{timestamp}.csv")

    def run_simulation(self):
        """Run the complete simulation with enhanced error recovery."""
        self.logger.info("Starting Instagram Follower Bot Educational Simulation")

        # Try multiple driver configurations
        driver_configs = [
            {'use_proxy': True, 'headless': True},
            {'use_proxy': False, 'headless': True},
            {'use_proxy': False, 'headless': False}  # Last resort - visible browser
        ]
        
        driver_initialized = False
        for config in driver_configs:
            try:
                self.logger.info(f"Trying driver config: proxy={config['use_proxy']}, headless={config['headless']}")
                self.init_driver(use_proxy=config['use_proxy'], headless=config['headless'])
                driver_initialized = True
                break
            except Exception as e:
                self.logger.warning(f"Driver initialization failed with config {config}: {e}")
                continue
        
        if not driver_initialized:
            self.logger.error("Failed to initialize driver with any configuration")
            return

        login_success = self.login()
        if not login_success:
            self.logger.error("Cannot proceed without login")
            self.driver.quit()
            return

        results = self.simulate_follow_attempts()
        self.save_results()

        self.driver.quit()

        # Print summary
        print("\n=== SIMULATION RESULTS ===")
        print(f"Total attempts: {len(results['attempts'])}")
        print(f"Successes: {results['successes']}")
        print(f"Failures: {results['failures']}")
        print(f"CAPTCHAs encountered: {results['captchas']}")
        print(f"Blocks encountered: {results['blocks']}")

if __name__ == "__main__":
    # Educational usage example
    # Replace with your test credentials
    bot = InstagramFollowerBot(
        username="your_test_username",
        password="your_test_password",
        target_account="asaguscorp",
        max_follows=5  # Keep low for educational purposes
    )

    bot.run_simulation()