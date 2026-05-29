"""
High-Performance Multi-Bot Engine v3.0
======================================
Maximum resource utilization: ALL CPUs, Intel iGPU, Memory, Network
Multi-browser, distributed, GPU-accelerated bot system

Features:
- Phase 1: Multi-Browser (Playwright, Firefox, Edge, Chrome, Opera)
- Phase 2: CPU Parallelism (Ray, Dask, ProcessPool)
- Phase 3: Intel GPU Acceleration (OpenVINO, OpenCL)
- Phase 4: Async Everything (aiohttp, httpx, uvloop/winloop)
- Phase 5: Memory Optimization (pooling, caching)
- Phase 6: High-Perf Libraries (Rust/C bindings)
- Phase 7: AI Workers (parallel inference)

Author: Advanced Bot System
"""

import asyncio
import os
import sys
import time
import random
import string
import logging
import threading
import multiprocessing
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Callable, Union, Tuple
from enum import Enum, auto
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, as_completed
from contextlib import asynccontextmanager
import queue
import json

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================
# FEATURE FLAGS - Check available libraries
# ============================================================

# Phase 1: Multi-Browser
HAS_PLAYWRIGHT = False
HAS_PYPPETEER = False
HAS_NODRIVER = False
HAS_SELENIUM_WIRE = False
HAS_DRISSIONPAGE = False

try:
    # Playwright may fail to import due to websockets version conflicts with nodriver
    # nodriver requires websockets>=14, but Playwright's metadata says <12
    # However, Playwright doesn't actually use websockets at runtime, so we can work around this
    import importlib.util
    playwright_spec = importlib.util.find_spec("playwright")
    if playwright_spec is None:
        raise ImportError("Playwright not installed")
    
    # Try direct import first
    try:
        from playwright.async_api import async_playwright, Browser, Page, BrowserContext
        from playwright.sync_api import sync_playwright
    except Exception as e:
        # If import fails due to dependency issues, try importing with suppressed warnings
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            from playwright.async_api import async_playwright, Browser, Page, BrowserContext
            from playwright.sync_api import sync_playwright
    
    HAS_PLAYWRIGHT = True
    logger.info("✓ Playwright available")
except ImportError as e:
    logger.warning(f"✗ Playwright not available. Install: pip install playwright && playwright install")
except Exception as e:
    logger.warning(f"✗ Playwright import error: {e}. Try: pip install --force-reinstall playwright")

try:
    import pyppeteer
    from pyppeteer import launch as pyppeteer_launch
    HAS_PYPPETEER = True
    logger.info("✓ Pyppeteer available")
except ImportError:
    logger.warning("✗ Pyppeteer not available. Install: pip install pyppeteer")

try:
    import nodriver as nd
    HAS_NODRIVER = True
    logger.info("✓ Nodriver available")
except ImportError:
    logger.warning("✗ Nodriver not available. Install: pip install nodriver")

try:
    from seleniumwire import webdriver as wire_webdriver
    HAS_SELENIUM_WIRE = True
    logger.info("✓ Selenium-Wire available")
except ImportError:
    logger.warning("✗ Selenium-Wire not available. Install: pip install selenium-wire")

try:
    from DrissionPage import ChromiumPage, ChromiumOptions
    HAS_DRISSIONPAGE = True
    logger.info("✓ DrissionPage available")
except ImportError:
    logger.warning("✗ DrissionPage not available. Install: pip install DrissionPage")

# Standard Selenium (fallback)
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options as ChromeOptions
    from selenium.webdriver.firefox.options import Options as FirefoxOptions
    from selenium.webdriver.edge.options import Options as EdgeOptions
    from selenium.webdriver.chrome.service import Service as ChromeService
    from selenium.webdriver.firefox.service import Service as FirefoxService
    from selenium.webdriver.edge.service import Service as EdgeService
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, WebDriverException
    HAS_SELENIUM = True
    logger.info("✓ Selenium available")
except ImportError:
    HAS_SELENIUM = False
    logger.warning("✗ Selenium not available")

try:
    import undetected_chromedriver as uc
    HAS_UNDETECTED = True
    logger.info("✓ Undetected-chromedriver available")
except ImportError:
    HAS_UNDETECTED = False
    logger.warning("✗ Undetected-chromedriver not available")

# Phase 2: CPU Parallelism
HAS_RAY = False
HAS_DASK = False

try:
    import ray
    HAS_RAY = True
    logger.info("✓ Ray available")
except ImportError:
    logger.warning("✗ Ray not available. Install: pip install ray[default]")

try:
    import dask
    from dask import delayed
    from dask.distributed import Client, LocalCluster
    HAS_DASK = True
    logger.info("✓ Dask available")
except ImportError:
    logger.warning("✗ Dask not available. Install: pip install dask[complete]")

# Phase 3: GPU Acceleration
HAS_OPENVINO = False
HAS_OPENCL = False

try:
    from openvino.runtime import Core as OVCore
    HAS_OPENVINO = True
    logger.info("✓ OpenVINO available")
except ImportError:
    logger.warning("✗ OpenVINO not available. Install: pip install openvino")

try:
    import pyopencl as cl
    HAS_OPENCL = True
    logger.info("✓ PyOpenCL available")
except ImportError:
    logger.warning("✗ PyOpenCL not available. Install: pip install pyopencl")

# Phase 4: Async Optimization
HAS_UVLOOP = False
HAS_HTTPX = False
HAS_AIOHTTP = False
HAS_CURL_CFFI = False

try:
    import uvloop
    HAS_UVLOOP = True
    logger.info("✓ uvloop available")
except ImportError:
    try:
        import winloop as uvloop
        HAS_UVLOOP = True
        logger.info("✓ winloop available (Windows uvloop alternative)")
    except ImportError:
        logger.warning("✗ uvloop/winloop not available")

try:
    import httpx
    HAS_HTTPX = True
    logger.info("✓ httpx available")
except ImportError:
    logger.warning("✗ httpx not available")

try:
    import aiohttp
    HAS_AIOHTTP = True
    logger.info("✓ aiohttp available")
except ImportError:
    logger.warning("✗ aiohttp not available")

try:
    from curl_cffi import requests as curl_requests
    from curl_cffi.requests import AsyncSession as CurlAsyncSession
    HAS_CURL_CFFI = True
    logger.info("✓ curl_cffi available")
except ImportError:
    logger.warning("✗ curl_cffi not available")

# Phase 5: Memory Optimization
HAS_DISKCACHE = False
HAS_LRU_DICT = False

try:
    import diskcache
    HAS_DISKCACHE = True
    logger.info("✓ diskcache available")
except ImportError:
    logger.warning("✗ diskcache not available")

try:
    from lru import LRU
    HAS_LRU_DICT = True
    logger.info("✓ lru-dict available")
except ImportError:
    logger.warning("✗ lru-dict not available")

# Phase 6: High-Performance Libraries
HAS_ORJSON = False
HAS_SELECTOLAX = False
HAS_POLARS = False

try:
    import orjson
    HAS_ORJSON = True
    logger.info("✓ orjson available (10x faster JSON)")
except ImportError:
    logger.warning("✗ orjson not available")

try:
    from selectolax.parser import HTMLParser
    HAS_SELECTOLAX = True
    logger.info("✓ selectolax available (25x faster HTML parsing)")
except ImportError:
    logger.warning("✗ selectolax not available")

try:
    import polars as pl
    HAS_POLARS = True
    logger.info("✓ polars available (10-100x faster than pandas)")
except ImportError:
    logger.warning("✗ polars not available")

# Phase 7: AI/ML - Extended with more CAPTCHA solving models
HAS_EASYOCR = False
HAS_ULTRALYTICS = False
HAS_PADDLEOCR = False
HAS_TESSERACT = False
HAS_TRANSFORMERS = False
HAS_TORCH = False
HAS_ONNXRUNTIME = False
HAS_KERAS_OCR = False
HAS_DDDDOCR = False

try:
    import easyocr
    HAS_EASYOCR = True
    logger.info("✓ EasyOCR available")
except ImportError:
    logger.warning("✗ EasyOCR not available")

try:
    from ultralytics import YOLO
    HAS_ULTRALYTICS = True
    logger.info("✓ Ultralytics YOLO available")
except ImportError:
    logger.warning("✗ Ultralytics not available")

try:
    from paddleocr import PaddleOCR
    HAS_PADDLEOCR = True
    logger.info("✓ PaddleOCR available")
except ImportError:
    logger.warning("✗ PaddleOCR not available")

try:
    import pytesseract
    HAS_TESSERACT = True
    logger.info("✓ Tesseract available")
except ImportError:
    logger.warning("✗ Tesseract not available")

try:
    from transformers import TrOCRProcessor, VisionEncoderDecoderModel
    from transformers import pipeline
    HAS_TRANSFORMERS = True
    logger.info("✓ Transformers (TrOCR) available")
except ImportError:
    logger.warning("✗ Transformers not available")

try:
    import torch
    HAS_TORCH = True
    logger.info("✓ PyTorch available")
except ImportError:
    logger.warning("✗ PyTorch not available")

try:
    import onnxruntime as ort
    HAS_ONNXRUNTIME = True
    logger.info("✓ ONNX Runtime available")
except ImportError:
    logger.warning("✗ ONNX Runtime not available")

try:
    import keras_ocr
    HAS_KERAS_OCR = True
    logger.info("✓ Keras-OCR available")
except ImportError:
    logger.warning("✗ Keras-OCR not available")

try:
    import ddddocr
    HAS_DDDDOCR = True
    logger.info("✓ ddddocr available (Chinese CAPTCHA specialist)")
except ImportError:
    logger.warning("✗ ddddocr not available")

# System monitoring
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

try:
    import GPUtil
    HAS_GPUTIL = True
except ImportError:
    HAS_GPUTIL = False

# Additional utilities
try:
    from faker import Faker
    fake = Faker()
    HAS_FAKER = True
except ImportError:
    fake = None
    HAS_FAKER = False

try:
    import numpy as np
    HAS_NUMPY = True
except ImportError:
    HAS_NUMPY = False
    np = None


# ============================================================
# PHASE 1: MULTI-BROWSER SUPPORT
# ============================================================

class BrowserType(Enum):
    """Supported browser types - Extended with Opera and Brave"""
    # Standard browsers
    CHROME = auto()
    FIREFOX = auto()
    EDGE = auto()
    WEBKIT = auto()  # Safari-like via Playwright
    OPERA = auto()
    BRAVE = auto()  # NEW: Brave browser (Chromium-based, privacy-focused)
    CHROMIUM = auto()
    VIVALDI = auto()  # NEW: Vivaldi browser (Chromium-based)
    
    # Special types
    UNDETECTED_CHROME = auto()
    PLAYWRIGHT_CHROMIUM = auto()
    PLAYWRIGHT_FIREFOX = auto()
    PLAYWRIGHT_WEBKIT = auto()
    PYPPETEER = auto()
    NODRIVER = auto()
    DRISSIONPAGE = auto()
    SELENIUM_WIRE = auto()
    
    # NEW: Opera variants
    OPERA_GX = auto()  # Opera GX (gaming browser)
    
    # NEW: Brave variants
    BRAVE_TOR = auto()  # Brave with Tor


@dataclass
class BrowserConfig:
    """Configuration for browser instances"""
    browser_type: BrowserType = BrowserType.CHROME
    headless: bool = True
    proxy: Optional[str] = None
    user_agent: Optional[str] = None
    viewport_width: int = 1920
    viewport_height: int = 1080
    timeout: int = 30000  # milliseconds
    
    # Anti-detection
    disable_webrtc: bool = True
    disable_automation_flags: bool = True
    random_fingerprint: bool = True
    
    # Performance
    disable_images: bool = False
    disable_javascript: bool = False
    disable_css: bool = False
    
    # GPU acceleration
    use_gpu: bool = True
    
    # Extra arguments
    extra_args: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'browser_type': self.browser_type.name,
            'headless': self.headless,
            'proxy': self.proxy,
            'user_agent': self.user_agent,
            'viewport': f"{self.viewport_width}x{self.viewport_height}",
        }


class BaseBrowserWorker(ABC):
    """Abstract base class for all browser workers"""
    
    def __init__(self, config: BrowserConfig, worker_id: int = 0):
        self.config = config
        self.worker_id = worker_id
        self.browser = None
        self.page = None
        self.context = None
        self.is_running = False
        self.logger = logging.getLogger(f"{self.__class__.__name__}_{worker_id}")
        
    @abstractmethod
    async def start(self) -> bool:
        """Start the browser"""
        pass
    
    @abstractmethod
    async def stop(self) -> None:
        """Stop the browser"""
        pass
    
    @abstractmethod
    async def navigate(self, url: str) -> bool:
        """Navigate to URL"""
        pass
    
    @abstractmethod
    async def get_page_source(self) -> str:
        """Get page HTML source"""
        pass
    
    @abstractmethod
    async def find_element(self, selector: str, by: str = "css") -> Optional[Any]:
        """Find element on page"""
        pass
    
    @abstractmethod
    async def click(self, selector: str, by: str = "css") -> bool:
        """Click element"""
        pass
    
    @abstractmethod
    async def type_text(self, selector: str, text: str, by: str = "css", delay: int = 50) -> bool:
        """Type text into element"""
        pass
    
    @abstractmethod
    async def screenshot(self, path: str) -> bool:
        """Take screenshot"""
        pass
    
    @abstractmethod
    async def execute_script(self, script: str) -> Any:
        """Execute JavaScript"""
        pass
    
    async def wait(self, ms: int) -> None:
        """Wait for specified milliseconds"""
        await asyncio.sleep(ms / 1000)
    
    def get_random_delay(self, min_ms: int = 50, max_ms: int = 150) -> int:
        """Get random delay for human-like behavior"""
        if HAS_NUMPY:
            return int(np.random.normal((min_ms + max_ms) / 2, (max_ms - min_ms) / 4))
        return random.randint(min_ms, max_ms)


class PlaywrightWorker(BaseBrowserWorker):
    """
    Playwright-based browser worker - FASTEST and most reliable
    Supports: Chromium, Firefox, WebKit (Safari)
    """
    
    def __init__(self, config: BrowserConfig, worker_id: int = 0):
        super().__init__(config, worker_id)
        self.playwright = None
        
    async def start(self) -> bool:
        if not HAS_PLAYWRIGHT:
            self.logger.error("Playwright not available")
            return False
            
        try:
            self.playwright = await async_playwright().start()
            
            # Select browser type
            browser_launcher = {
                BrowserType.PLAYWRIGHT_CHROMIUM: self.playwright.chromium,
                BrowserType.PLAYWRIGHT_FIREFOX: self.playwright.firefox,
                BrowserType.PLAYWRIGHT_WEBKIT: self.playwright.webkit,
                BrowserType.CHROME: self.playwright.chromium,
                BrowserType.CHROMIUM: self.playwright.chromium,
                BrowserType.FIREFOX: self.playwright.firefox,
                BrowserType.WEBKIT: self.playwright.webkit,
            }.get(self.config.browser_type, self.playwright.chromium)
            
            # Build launch arguments
            launch_args = []
            if self.config.disable_webrtc:
                launch_args.append('--disable-webrtc')
            if self.config.use_gpu:
                launch_args.extend(['--enable-gpu-rasterization', '--enable-accelerated-2d-canvas'])
            else:
                launch_args.append('--disable-gpu')
            if self.config.disable_automation_flags:
                launch_args.extend([
                    '--disable-blink-features=AutomationControlled',
                    '--disable-infobars',
                    '--disable-dev-shm-usage',
                ])
            launch_args.extend(self.config.extra_args)
            
            # Launch browser
            self.browser = await browser_launcher.launch(
                headless=self.config.headless,
                args=launch_args,
                proxy={'server': self.config.proxy} if self.config.proxy else None,
            )
            
            # Create context with viewport and user agent
            context_options = {
                'viewport': {
                    'width': self.config.viewport_width,
                    'height': self.config.viewport_height
                },
                'ignore_https_errors': True,
            }
            if self.config.user_agent:
                context_options['user_agent'] = self.config.user_agent
            
            self.context = await self.browser.new_context(**context_options)
            self.page = await self.context.new_page()
            
            # Set default timeout
            self.page.set_default_timeout(self.config.timeout)
            
            self.is_running = True
            self.logger.info(f"Playwright {self.config.browser_type.name} started successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start Playwright: {e}")
            return False
    
    async def stop(self) -> None:
        try:
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            self.is_running = False
            self.logger.info("Playwright stopped")
        except Exception as e:
            self.logger.error(f"Error stopping Playwright: {e}")
    
    async def navigate(self, url: str) -> bool:
        try:
            await self.page.goto(url, wait_until='domcontentloaded')
            return True
        except Exception as e:
            self.logger.error(f"Navigation failed: {e}")
            return False
    
    async def get_page_source(self) -> str:
        try:
            return await self.page.content()
        except Exception as e:
            self.logger.error(f"Failed to get page source: {e}")
            return ""
    
    async def find_element(self, selector: str, by: str = "css") -> Optional[Any]:
        try:
            if by == "xpath":
                return await self.page.query_selector(f"xpath={selector}")
            return await self.page.query_selector(selector)
        except Exception as e:
            self.logger.debug(f"Element not found: {selector}")
            return None
    
    async def click(self, selector: str, by: str = "css") -> bool:
        try:
            if by == "xpath":
                await self.page.click(f"xpath={selector}")
            else:
                await self.page.click(selector)
            return True
        except Exception as e:
            self.logger.error(f"Click failed: {e}")
            return False
    
    async def type_text(self, selector: str, text: str, by: str = "css", delay: int = 50) -> bool:
        try:
            if by == "xpath":
                await self.page.fill(f"xpath={selector}", text)
            else:
                await self.page.type(selector, text, delay=delay)
            return True
        except Exception as e:
            self.logger.error(f"Type failed: {e}")
            return False
    
    async def screenshot(self, path: str) -> bool:
        try:
            await self.page.screenshot(path=path, full_page=True)
            return True
        except Exception as e:
            self.logger.error(f"Screenshot failed: {e}")
            return False
    
    async def execute_script(self, script: str) -> Any:
        try:
            return await self.page.evaluate(script)
        except Exception as e:
            self.logger.error(f"Script execution failed: {e}")
            return None


class PyppeteerWorker(BaseBrowserWorker):
    """
    Pyppeteer-based browser worker - Async Puppeteer for Python
    Great for headless Chrome automation
    """
    
    async def start(self) -> bool:
        if not HAS_PYPPETEER:
            self.logger.error("Pyppeteer not available")
            return False
            
        try:
            launch_options = {
                'headless': self.config.headless,
                'args': [
                    f'--window-size={self.config.viewport_width},{self.config.viewport_height}',
                    '--no-sandbox',
                    '--disable-setuid-sandbox',
                    '--disable-dev-shm-usage',
                ]
            }
            
            if self.config.disable_automation_flags:
                launch_options['args'].extend([
                    '--disable-blink-features=AutomationControlled',
                ])
            
            if self.config.use_gpu:
                launch_options['args'].extend([
                    '--enable-gpu-rasterization',
                    '--enable-accelerated-2d-canvas',
                ])
            
            if self.config.proxy:
                launch_options['args'].append(f'--proxy-server={self.config.proxy}')
            
            launch_options['args'].extend(self.config.extra_args)
            
            self.browser = await pyppeteer_launch(**launch_options)
            self.page = await self.browser.newPage()
            
            await self.page.setViewport({
                'width': self.config.viewport_width,
                'height': self.config.viewport_height
            })
            
            if self.config.user_agent:
                await self.page.setUserAgent(self.config.user_agent)
            
            # Anti-detection
            if self.config.disable_automation_flags:
                await self.page.evaluateOnNewDocument('''() => {
                    Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
                    Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
                }''')
            
            self.is_running = True
            self.logger.info("Pyppeteer started successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start Pyppeteer: {e}")
            return False
    
    async def stop(self) -> None:
        try:
            if self.browser:
                await self.browser.close()
            self.is_running = False
            self.logger.info("Pyppeteer stopped")
        except Exception as e:
            self.logger.error(f"Error stopping Pyppeteer: {e}")
    
    async def navigate(self, url: str) -> bool:
        try:
            await self.page.goto(url, {'waitUntil': 'domcontentloaded'})
            return True
        except Exception as e:
            self.logger.error(f"Navigation failed: {e}")
            return False
    
    async def get_page_source(self) -> str:
        try:
            return await self.page.content()
        except:
            return ""
    
    async def find_element(self, selector: str, by: str = "css") -> Optional[Any]:
        try:
            if by == "xpath":
                elements = await self.page.xpath(selector)
                return elements[0] if elements else None
            return await self.page.querySelector(selector)
        except:
            return None
    
    async def click(self, selector: str, by: str = "css") -> bool:
        try:
            if by == "xpath":
                elements = await self.page.xpath(selector)
                if elements:
                    await elements[0].click()
                    return True
                return False
            await self.page.click(selector)
            return True
        except Exception as e:
            self.logger.error(f"Click failed: {e}")
            return False
    
    async def type_text(self, selector: str, text: str, by: str = "css", delay: int = 50) -> bool:
        try:
            if by == "xpath":
                elements = await self.page.xpath(selector)
                if elements:
                    await elements[0].type(text, {'delay': delay})
                    return True
                return False
            await self.page.type(selector, text, {'delay': delay})
            return True
        except Exception as e:
            self.logger.error(f"Type failed: {e}")
            return False
    
    async def screenshot(self, path: str) -> bool:
        try:
            await self.page.screenshot({'path': path, 'fullPage': True})
            return True
        except:
            return False
    
    async def execute_script(self, script: str) -> Any:
        try:
            return await self.page.evaluate(script)
        except:
            return None


class SeleniumWorker(BaseBrowserWorker):
    """
    Selenium-based browser worker - Supports Chrome, Firefox, Edge
    Most compatible, works with all browsers
    """
    
    def __init__(self, config: BrowserConfig, worker_id: int = 0):
        super().__init__(config, worker_id)
        self.driver = None
    
    async def start(self) -> bool:
        if not HAS_SELENIUM:
            self.logger.error("Selenium not available")
            return False
        
        try:
            # Run in executor to not block async loop
            loop = asyncio.get_event_loop()
            self.driver = await loop.run_in_executor(None, self._create_driver)
            
            if self.driver:
                self.is_running = True
                self.logger.info(f"Selenium {self.config.browser_type.name} started successfully")
                return True
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to start Selenium: {e}")
            return False
    
    def _create_driver(self):
        """Create WebDriver instance (runs in thread)"""
        browser_type = self.config.browser_type
        
        if browser_type in [BrowserType.CHROME, BrowserType.CHROMIUM]:
            return self._create_chrome_driver()
        elif browser_type == BrowserType.FIREFOX:
            return self._create_firefox_driver()
        elif browser_type == BrowserType.EDGE:
            return self._create_edge_driver()
        elif browser_type in [BrowserType.OPERA, BrowserType.OPERA_GX]:
            return self._create_opera_driver()
        elif browser_type in [BrowserType.BRAVE, BrowserType.BRAVE_TOR]:
            return self._create_brave_driver()
        elif browser_type == BrowserType.VIVALDI:
            return self._create_vivaldi_driver()
        elif browser_type == BrowserType.UNDETECTED_CHROME:
            return self._create_undetected_driver()
        else:
            return self._create_chrome_driver()
    
    def _create_chrome_driver(self):
        options = ChromeOptions()
        if self.config.headless:
            options.add_argument('--headless=new')
        options.add_argument(f'--window-size={self.config.viewport_width},{self.config.viewport_height}')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        if self.config.disable_automation_flags:
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option('excludeSwitches', ['enable-automation'])
            options.add_experimental_option('useAutomationExtension', False)
        
        if self.config.use_gpu:
            options.add_argument('--enable-gpu-rasterization')
            options.add_argument('--enable-accelerated-2d-canvas')
        else:
            options.add_argument('--disable-gpu')
        
        if self.config.proxy:
            options.add_argument(f'--proxy-server={self.config.proxy}')
        
        if self.config.user_agent:
            options.add_argument(f'--user-agent={self.config.user_agent}')
        
        for arg in self.config.extra_args:
            options.add_argument(arg)
        
        return webdriver.Chrome(options=options)
    
    def _create_firefox_driver(self):
        options = FirefoxOptions()
        if self.config.headless:
            options.add_argument('--headless')
        options.add_argument(f'--width={self.config.viewport_width}')
        options.add_argument(f'--height={self.config.viewport_height}')
        
        if self.config.proxy:
            options.set_preference('network.proxy.type', 1)
            # Parse proxy
            proxy_parts = self.config.proxy.replace('http://', '').replace('https://', '').split(':')
            if len(proxy_parts) >= 2:
                options.set_preference('network.proxy.http', proxy_parts[0])
                options.set_preference('network.proxy.http_port', int(proxy_parts[1]))
        
        if self.config.user_agent:
            options.set_preference('general.useragent.override', self.config.user_agent)
        
        return webdriver.Firefox(options=options)
    
    def _create_edge_driver(self):
        options = EdgeOptions()
        if self.config.headless:
            options.add_argument('--headless=new')
        options.add_argument(f'--window-size={self.config.viewport_width},{self.config.viewport_height}')
        options.add_argument('--no-sandbox')
        
        if self.config.disable_automation_flags:
            options.add_argument('--disable-blink-features=AutomationControlled')
        
        if self.config.proxy:
            options.add_argument(f'--proxy-server={self.config.proxy}')
        
        if self.config.user_agent:
            options.add_argument(f'--user-agent={self.config.user_agent}')
        
        return webdriver.Edge(options=options)
    
    def _create_opera_driver(self):
        """Create Opera browser driver (Chromium-based)"""
        options = ChromeOptions()
        
        # Try to find Opera binary
        opera_paths = [
            r"C:\Program Files\Opera\launcher.exe",
            r"C:\Program Files (x86)\Opera\launcher.exe",
            r"C:\Users\%USERNAME%\AppData\Local\Programs\Opera\launcher.exe",
            "/usr/bin/opera",
            "/snap/bin/opera",
            "/Applications/Opera.app/Contents/MacOS/Opera",
        ]
        
        opera_binary = None
        for path in opera_paths:
            expanded_path = os.path.expandvars(path)
            if os.path.exists(expanded_path):
                opera_binary = expanded_path
                break
        
        if opera_binary:
            options.binary_location = opera_binary
        else:
            self.logger.warning("Opera binary not found, using Chrome as fallback")
            return self._create_chrome_driver()
        
        if self.config.headless:
            options.add_argument('--headless=new')
        options.add_argument(f'--window-size={self.config.viewport_width},{self.config.viewport_height}')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        if self.config.disable_automation_flags:
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option('excludeSwitches', ['enable-automation'])
        
        if self.config.use_gpu:
            options.add_argument('--enable-gpu-rasterization')
            options.add_argument('--enable-accelerated-2d-canvas')
        
        if self.config.proxy:
            options.add_argument(f'--proxy-server={self.config.proxy}')
        
        if self.config.user_agent:
            options.add_argument(f'--user-agent={self.config.user_agent}')
        
        for arg in self.config.extra_args:
            options.add_argument(arg)
        
        self.logger.info("Creating Opera browser instance")
        return webdriver.Chrome(options=options)
    
    def _create_brave_driver(self):
        """Create Brave browser driver (Chromium-based, privacy-focused)"""
        options = ChromeOptions()
        
        # Try to find Brave binary
        brave_paths = [
            r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
            r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
            r"C:\Users\%USERNAME%\AppData\Local\BraveSoftware\Brave-Browser\Application\brave.exe",
            "/usr/bin/brave-browser",
            "/usr/bin/brave",
            "/snap/bin/brave",
            "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        ]
        
        brave_binary = None
        for path in brave_paths:
            expanded_path = os.path.expandvars(path)
            if os.path.exists(expanded_path):
                brave_binary = expanded_path
                break
        
        if brave_binary:
            options.binary_location = brave_binary
        else:
            self.logger.warning("Brave binary not found, using Chrome as fallback")
            return self._create_chrome_driver()
        
        if self.config.headless:
            options.add_argument('--headless=new')
        options.add_argument(f'--window-size={self.config.viewport_width},{self.config.viewport_height}')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        # Brave-specific settings
        options.add_argument('--disable-brave-extension')
        options.add_argument('--disable-brave-rewards-extension')
        
        # Enable Tor if requested
        if self.config.browser_type == BrowserType.BRAVE_TOR:
            options.add_argument('--tor')
            self.logger.info("Brave Tor mode enabled")
        
        if self.config.disable_automation_flags:
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option('excludeSwitches', ['enable-automation'])
        
        if self.config.use_gpu:
            options.add_argument('--enable-gpu-rasterization')
            options.add_argument('--enable-accelerated-2d-canvas')
        
        if self.config.proxy:
            options.add_argument(f'--proxy-server={self.config.proxy}')
        
        if self.config.user_agent:
            options.add_argument(f'--user-agent={self.config.user_agent}')
        
        for arg in self.config.extra_args:
            options.add_argument(arg)
        
        self.logger.info("Creating Brave browser instance")
        return webdriver.Chrome(options=options)
    
    def _create_vivaldi_driver(self):
        """Create Vivaldi browser driver (Chromium-based)"""
        options = ChromeOptions()
        
        # Try to find Vivaldi binary
        vivaldi_paths = [
            r"C:\Program Files\Vivaldi\Application\vivaldi.exe",
            r"C:\Program Files (x86)\Vivaldi\Application\vivaldi.exe",
            r"C:\Users\%USERNAME%\AppData\Local\Vivaldi\Application\vivaldi.exe",
            "/usr/bin/vivaldi",
            "/usr/bin/vivaldi-stable",
            "/snap/bin/vivaldi",
            "/Applications/Vivaldi.app/Contents/MacOS/Vivaldi",
        ]
        
        vivaldi_binary = None
        for path in vivaldi_paths:
            expanded_path = os.path.expandvars(path)
            if os.path.exists(expanded_path):
                vivaldi_binary = expanded_path
                break
        
        if vivaldi_binary:
            options.binary_location = vivaldi_binary
        else:
            self.logger.warning("Vivaldi binary not found, using Chrome as fallback")
            return self._create_chrome_driver()
        
        if self.config.headless:
            options.add_argument('--headless=new')
        options.add_argument(f'--window-size={self.config.viewport_width},{self.config.viewport_height}')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        
        if self.config.disable_automation_flags:
            options.add_argument('--disable-blink-features=AutomationControlled')
            options.add_experimental_option('excludeSwitches', ['enable-automation'])
        
        if self.config.use_gpu:
            options.add_argument('--enable-gpu-rasterization')
            options.add_argument('--enable-accelerated-2d-canvas')
        
        if self.config.proxy:
            options.add_argument(f'--proxy-server={self.config.proxy}')
        
        if self.config.user_agent:
            options.add_argument(f'--user-agent={self.config.user_agent}')
        
        for arg in self.config.extra_args:
            options.add_argument(arg)
        
        self.logger.info("Creating Vivaldi browser instance")
        return webdriver.Chrome(options=options)
    
    def _create_undetected_driver(self):
        if not HAS_UNDETECTED:
            self.logger.warning("Undetected Chrome not available, falling back to regular Chrome")
            return self._create_chrome_driver()
        
        options = uc.ChromeOptions()
        if self.config.headless:
            options.add_argument('--headless=new')
        options.add_argument(f'--window-size={self.config.viewport_width},{self.config.viewport_height}')
        
        if self.config.proxy:
            options.add_argument(f'--proxy-server={self.config.proxy}')
        
        return uc.Chrome(options=options)
    
    async def stop(self) -> None:
        try:
            if self.driver:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, self.driver.quit)
            self.is_running = False
            self.logger.info("Selenium stopped")
        except Exception as e:
            self.logger.error(f"Error stopping Selenium: {e}")
    
    async def navigate(self, url: str) -> bool:
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.driver.get, url)
            return True
        except Exception as e:
            self.logger.error(f"Navigation failed: {e}")
            return False
    
    async def get_page_source(self) -> str:
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, lambda: self.driver.page_source)
        except:
            return ""
    
    async def find_element(self, selector: str, by: str = "css") -> Optional[Any]:
        try:
            loop = asyncio.get_event_loop()
            by_type = By.XPATH if by == "xpath" else By.CSS_SELECTOR
            return await loop.run_in_executor(
                None, 
                lambda: self.driver.find_element(by_type, selector)
            )
        except:
            return None
    
    async def click(self, selector: str, by: str = "css") -> bool:
        try:
            element = await self.find_element(selector, by)
            if element:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, element.click)
                return True
            return False
        except Exception as e:
            self.logger.error(f"Click failed: {e}")
            return False
    
    async def type_text(self, selector: str, text: str, by: str = "css", delay: int = 50) -> bool:
        try:
            element = await self.find_element(selector, by)
            if element:
                # Type with delay for human-like behavior
                for char in text:
                    loop = asyncio.get_event_loop()
                    await loop.run_in_executor(None, element.send_keys, char)
                    await asyncio.sleep(delay / 1000)
                return True
            return False
        except Exception as e:
            self.logger.error(f"Type failed: {e}")
            return False
    
    async def screenshot(self, path: str) -> bool:
        try:
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.driver.save_screenshot, path)
            return True
        except:
            return False
    
    async def execute_script(self, script: str) -> Any:
        try:
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(
                None,
                self.driver.execute_script,
                script
            )
        except:
            return None


class NodriverWorker(BaseBrowserWorker):
    """
    Nodriver-based browser worker - Undetected async Chrome automation
    Good for bypassing bot detection
    
    NOTE: nodriver can be problematic in some async contexts.
    It creates its own event loop which can conflict with existing loops.
    """
    
    def __init__(self, config: BrowserConfig, worker_id: int = 0):
        super().__init__(config, worker_id)
        self.browser = None
        self.tab = None
        
    async def start(self) -> bool:
        if not HAS_NODRIVER:
            self.logger.error("Nodriver not available")
            return False
            
        try:
            # nodriver.start() returns a Browser object
            # It may create its own event loop, so we need to be careful
            self.logger.info("Starting Nodriver browser...")
            
            # Use nodriver's async start
            self.browser = await nd.start(
                headless=self.config.headless,
                browser_args=[
                    f'--window-size={self.config.viewport_width},{self.config.viewport_height}',
                ] if hasattr(nd, 'start') else None
            )
            
            # Get a new tab
            self.tab = await self.browser.get("about:blank")
            
            self.is_running = True
            self.logger.info("Nodriver started successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to start Nodriver: {e}")
            import traceback
            self.logger.debug(traceback.format_exc())
            return False
    
    async def stop(self) -> None:
        try:
            if self.browser:
                try:
                    self.browser.stop()
                except:
                    pass
            self.is_running = False
            self.logger.info("Nodriver stopped")
        except Exception as e:
            self.logger.error(f"Error stopping Nodriver: {e}")
    
    async def navigate(self, url: str) -> bool:
        try:
            await self.tab.get(url)
            return True
        except Exception as e:
            self.logger.error(f"Navigation failed: {e}")
            return False
    
    async def get_page_source(self) -> str:
        try:
            return await self.tab.get_content()
        except:
            return ""
    
    async def find_element(self, selector: str, by: str = "css") -> Optional[Any]:
        try:
            if by == "xpath":
                return await self.tab.find(selector, best_match=True)
            return await self.tab.select(selector)
        except:
            return None
    
    async def click(self, selector: str, by: str = "css") -> bool:
        try:
            element = await self.find_element(selector, by)
            if element:
                await element.click()
                return True
            return False
        except Exception as e:
            self.logger.error(f"Click failed: {e}")
            return False
    
    async def type_text(self, selector: str, text: str, by: str = "css", delay: int = 50) -> bool:
        try:
            element = await self.find_element(selector, by)
            if element:
                await element.send_keys(text)
                return True
            return False
        except Exception as e:
            self.logger.error(f"Type failed: {e}")
            return False
    
    async def screenshot(self, path: str) -> bool:
        try:
            await self.tab.save_screenshot(path)
            return True
        except:
            return False
    
    async def execute_script(self, script: str) -> Any:
        try:
            return await self.tab.evaluate(script)
        except:
            return None


class BrowserFactory:
    """
    Factory for creating browser workers of different types
    Automatically selects the best available browser engine
    """
    
    @staticmethod
    def create_worker(config: BrowserConfig, worker_id: int = 0) -> BaseBrowserWorker:
        """Create a browser worker based on config and availability"""
        browser_type = config.browser_type
        
        # Playwright-based browsers (preferred - fastest)
        if browser_type in [BrowserType.PLAYWRIGHT_CHROMIUM, BrowserType.PLAYWRIGHT_FIREFOX, 
                           BrowserType.PLAYWRIGHT_WEBKIT]:
            if HAS_PLAYWRIGHT:
                return PlaywrightWorker(config, worker_id)
            logger.warning(f"Playwright not available for {browser_type}, falling back")
        
        # Pyppeteer
        if browser_type == BrowserType.PYPPETEER:
            if HAS_PYPPETEER:
                return PyppeteerWorker(config, worker_id)
            logger.warning("Pyppeteer not available, falling back")
        
        # For standard browser types, try Playwright first, then Selenium
        if browser_type in [BrowserType.CHROME, BrowserType.CHROMIUM, BrowserType.FIREFOX, 
                           BrowserType.EDGE, BrowserType.WEBKIT]:
            if HAS_PLAYWRIGHT:
                return PlaywrightWorker(config, worker_id)
            if HAS_SELENIUM:
                return SeleniumWorker(config, worker_id)
        
        # Undetected Chrome
        if browser_type == BrowserType.UNDETECTED_CHROME:
            if HAS_UNDETECTED and HAS_SELENIUM:
                return SeleniumWorker(config, worker_id)
            if HAS_NODRIVER:
                # Nodriver is also undetected
                config.browser_type = BrowserType.NODRIVER
                return NodriverWorker(config, worker_id) if HAS_NODRIVER else None
        
        # Default fallback
        if HAS_PLAYWRIGHT:
            return PlaywrightWorker(config, worker_id)
        if HAS_SELENIUM:
            return SeleniumWorker(config, worker_id)
        
        raise RuntimeError("No browser automation library available!")
    
    @staticmethod
    def get_available_browsers() -> List[BrowserType]:
        """Get list of available browser types"""
        available = []
        
        if HAS_PLAYWRIGHT:
            available.extend([
                BrowserType.PLAYWRIGHT_CHROMIUM,
                BrowserType.PLAYWRIGHT_FIREFOX,
                BrowserType.PLAYWRIGHT_WEBKIT,
            ])
        
        if HAS_PYPPETEER:
            available.append(BrowserType.PYPPETEER)
        
        if HAS_SELENIUM:
            available.extend([
                BrowserType.CHROME,
                BrowserType.FIREFOX,
                BrowserType.EDGE,
            ])
            
            # Check for Opera
            opera_paths = [
                r"C:\Program Files\Opera\launcher.exe",
                r"C:\Program Files (x86)\Opera\launcher.exe",
                "/usr/bin/opera",
                "/Applications/Opera.app/Contents/MacOS/Opera",
            ]
            for path in opera_paths:
                if os.path.exists(os.path.expandvars(path)):
                    available.append(BrowserType.OPERA)
                    break
            
            # Check for Brave
            brave_paths = [
                r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
                r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
                "/usr/bin/brave-browser",
                "/usr/bin/brave",
                "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
            ]
            for path in brave_paths:
                if os.path.exists(os.path.expandvars(path)):
                    available.append(BrowserType.BRAVE)
                    break
            
            # Check for Vivaldi
            vivaldi_paths = [
                r"C:\Program Files\Vivaldi\Application\vivaldi.exe",
                r"C:\Program Files (x86)\Vivaldi\Application\vivaldi.exe",
                "/usr/bin/vivaldi",
                "/Applications/Vivaldi.app/Contents/MacOS/Vivaldi",
            ]
            for path in vivaldi_paths:
                if os.path.exists(os.path.expandvars(path)):
                    available.append(BrowserType.VIVALDI)
                    break
        
        if HAS_UNDETECTED:
            available.append(BrowserType.UNDETECTED_CHROME)
        
        if HAS_NODRIVER:
            available.append(BrowserType.NODRIVER)
        
        return available
    
    @staticmethod
    def create_mixed_workers(count: int, headless: bool = True, 
                            proxies: List[str] = None) -> List[BaseBrowserWorker]:
        """
        Create a mix of different browser workers for diversity
        This helps avoid detection by using different browser fingerprints
        """
        # Exclude problematic browser types that can cause hangs
        # NODRIVER, DRISSIONPAGE, PYPPETEER have event loop conflicts
        problematic = {BrowserType.NODRIVER, BrowserType.DRISSIONPAGE, BrowserType.PYPPETEER}
        available = [bt for bt in BrowserFactory.get_available_browsers() if bt not in problematic]
        if not available:
            raise RuntimeError("No browsers available!")
        
        workers = []
        proxies = proxies or [None] * count
        
        for i in range(count):
            # Rotate through available browser types
            browser_type = available[i % len(available)]
            proxy = proxies[i % len(proxies)] if proxies else None
            
            config = BrowserConfig(
                browser_type=browser_type,
                headless=headless,
                proxy=proxy,
                random_fingerprint=True,
            )
            
            worker = BrowserFactory.create_worker(config, i)
            workers.append(worker)
        
        return workers


# ============================================================
# PHASE 2: CPU PARALLELISM (Ray, Dask, ProcessPool)
# ============================================================

@dataclass
class SystemResources:
    """System resource information"""
    cpu_count: int = 0
    cpu_percent: float = 0.0
    memory_total: int = 0
    memory_available: int = 0
    memory_percent: float = 0.0
    gpu_available: bool = False
    gpu_memory_total: int = 0
    gpu_memory_used: int = 0
    network_bytes_sent: int = 0
    network_bytes_recv: int = 0


class ResourceMonitor:
    """Monitor and report system resource usage"""
    
    def __init__(self):
        self.logger = logging.getLogger("ResourceMonitor")
        self._last_net_io = None
        self._last_check_time = None
    
    def get_resources(self) -> SystemResources:
        """Get current system resource usage"""
        resources = SystemResources()
        
        if HAS_PSUTIL:
            resources.cpu_count = psutil.cpu_count()
            resources.cpu_percent = psutil.cpu_percent(interval=0.1)
            
            mem = psutil.virtual_memory()
            resources.memory_total = mem.total
            resources.memory_available = mem.available
            resources.memory_percent = mem.percent
            
            net_io = psutil.net_io_counters()
            resources.network_bytes_sent = net_io.bytes_sent
            resources.network_bytes_recv = net_io.bytes_recv
        
        if HAS_GPUTIL:
            try:
                gpus = GPUtil.getGPUs()
                if gpus:
                    resources.gpu_available = True
                    resources.gpu_memory_total = int(gpus[0].memoryTotal)
                    resources.gpu_memory_used = int(gpus[0].memoryUsed)
            except:
                pass
        
        return resources
    
    def get_optimal_worker_count(self) -> int:
        """Calculate optimal number of workers based on resources"""
        resources = self.get_resources()
        
        # Base on CPU count, leave 1-2 cores for system
        cpu_workers = max(1, resources.cpu_count - 2)
        
        # Adjust based on memory (each browser uses ~200-500MB)
        memory_gb = resources.memory_available / (1024**3)
        memory_workers = int(memory_gb / 0.5)  # 500MB per worker
        
        # Take the minimum to avoid overload
        optimal = min(cpu_workers, memory_workers, 20)  # Cap at 20
        
        self.logger.info(f"Optimal workers: {optimal} (CPU: {cpu_workers}, Memory: {memory_workers})")
        return optimal
    
    def print_status(self) -> None:
        """Print current resource status"""
        r = self.get_resources()
        print(f"\n{'='*50}")
        print(f"SYSTEM RESOURCES")
        print(f"{'='*50}")
        print(f"CPU: {r.cpu_count} cores @ {r.cpu_percent:.1f}%")
        print(f"Memory: {r.memory_available/(1024**3):.1f}GB free / {r.memory_total/(1024**3):.1f}GB total ({r.memory_percent:.1f}%)")
        if r.gpu_available:
            print(f"GPU: {r.gpu_memory_used}MB / {r.gpu_memory_total}MB")
        print(f"Network: ↑{r.network_bytes_sent/(1024**2):.1f}MB ↓{r.network_bytes_recv/(1024**2):.1f}MB")
        print(f"{'='*50}\n")


class DistributedWorkerPool:
    """
    Distributed worker pool using Ray or Dask for true parallelism
    Bypasses Python GIL by using separate processes
    """
    
    def __init__(self, use_ray: bool = True, use_dask: bool = False):
        self.logger = logging.getLogger("DistributedWorkerPool")
        self.use_ray = use_ray and HAS_RAY
        self.use_dask = use_dask and HAS_DASK
        self.ray_initialized = False
        self.dask_client = None
        self.resource_monitor = ResourceMonitor()
        
    def initialize(self, num_cpus: int = None) -> bool:
        """Initialize the distributed computing backend"""
        
        if self.use_ray:
            return self._init_ray(num_cpus)
        elif self.use_dask:
            return self._init_dask(num_cpus)
        else:
            self.logger.warning("No distributed backend available, using ThreadPool")
            return True
    
    def _init_ray(self, num_cpus: int = None) -> bool:
        """Initialize Ray cluster"""
        if not HAS_RAY:
            return False
        
        try:
            if not ray.is_initialized():
                ray.init(
                    num_cpus=num_cpus or self.resource_monitor.get_optimal_worker_count(),
                    ignore_reinit_error=True,
                    logging_level=logging.WARNING,
                )
            self.ray_initialized = True
            self.logger.info(f"Ray initialized with {ray.cluster_resources().get('CPU', 0)} CPUs")
            return True
        except Exception as e:
            self.logger.error(f"Failed to initialize Ray: {e}")
            return False
    
    def _init_dask(self, num_cpus: int = None) -> bool:
        """Initialize Dask cluster"""
        if not HAS_DASK:
            return False
        
        try:
            n_workers = num_cpus or self.resource_monitor.get_optimal_worker_count()
            cluster = LocalCluster(n_workers=n_workers, threads_per_worker=1)
            self.dask_client = Client(cluster)
            self.logger.info(f"Dask initialized with {n_workers} workers")
            return True
        except Exception as e:
            self.logger.error(f"Failed to initialize Dask: {e}")
            return False
    
    def shutdown(self) -> None:
        """Shutdown distributed backend"""
        if self.ray_initialized and HAS_RAY:
            try:
                ray.shutdown()
                self.ray_initialized = False
                self.logger.info("Ray shutdown complete")
            except:
                pass
        
        if self.dask_client:
            try:
                self.dask_client.close()
                self.dask_client = None
                self.logger.info("Dask shutdown complete")
            except:
                pass
    
    async def map_async(self, func: Callable, items: List[Any], 
                       num_workers: int = None) -> List[Any]:
        """
        Map function over items using distributed workers
        """
        if not items:
            return []
        
        num_workers = num_workers or self.resource_monitor.get_optimal_worker_count()
        
        if self.use_ray and self.ray_initialized:
            return await self._ray_map(func, items)
        elif self.use_dask and self.dask_client:
            return await self._dask_map(func, items)
        else:
            return await self._thread_map(func, items, num_workers)
    
    async def _ray_map(self, func: Callable, items: List[Any]) -> List[Any]:
        """Map using Ray"""
        @ray.remote
        def ray_wrapper(f, item):
            return f(item)
        
        futures = [ray_wrapper.remote(func, item) for item in items]
        results = ray.get(futures)
        return results
    
    async def _dask_map(self, func: Callable, items: List[Any]) -> List[Any]:
        """Map using Dask"""
        delayed_tasks = [delayed(func)(item) for item in items]
        futures = self.dask_client.compute(delayed_tasks)
        results = self.dask_client.gather(futures)
        return results
    
    async def _thread_map(self, func: Callable, items: List[Any], 
                         num_workers: int) -> List[Any]:
        """Fallback to ThreadPoolExecutor"""
        loop = asyncio.get_event_loop()
        
        with ThreadPoolExecutor(max_workers=num_workers) as executor:
            futures = [loop.run_in_executor(executor, func, item) for item in items]
            results = await asyncio.gather(*futures, return_exceptions=True)
        
        return results
    
    def submit(self, func: Callable, *args, **kwargs) -> Any:
        """Submit a single task"""
        if self.use_ray and self.ray_initialized:
            @ray.remote
            def ray_task(f, *a, **kw):
                return f(*a, **kw)
            return ray_task.remote(func, *args, **kwargs)
        elif self.use_dask and self.dask_client:
            return self.dask_client.submit(func, *args, **kwargs)
        else:
            # Synchronous fallback
            return func(*args, **kwargs)


class WorkerOrchestrator:
    """
    Orchestrates multiple browser workers across CPU cores
    Implements work stealing and load balancing
    """
    
    def __init__(self, max_workers: int = None):
        self.logger = logging.getLogger("WorkerOrchestrator")
        self.resource_monitor = ResourceMonitor()
        self.max_workers = max_workers or self.resource_monitor.get_optimal_worker_count()
        
        self.workers: List[BaseBrowserWorker] = []
        self.task_queue: asyncio.Queue = None
        self.result_queue: asyncio.Queue = None
        self.running = False
        
        # Statistics
        self.tasks_completed = 0
        self.tasks_failed = 0
        self.start_time = None
    
    async def initialize(self, browser_configs: List[BrowserConfig] = None,
                        use_mixed_browsers: bool = True,
                        proxies: List[str] = None) -> bool:
        """Initialize worker pool"""
        try:
            self.task_queue = asyncio.Queue()
            self.result_queue = asyncio.Queue()
            
            if browser_configs:
                # Use provided configs
                for i, config in enumerate(browser_configs[:self.max_workers]):
                    worker = BrowserFactory.create_worker(config, i)
                    self.workers.append(worker)
            elif use_mixed_browsers:
                # Create mixed browser workers
                self.workers = BrowserFactory.create_mixed_workers(
                    self.max_workers, 
                    headless=True,
                    proxies=proxies
                )
            else:
                # Default to Playwright Chromium
                for i in range(self.max_workers):
                    config = BrowserConfig(
                        browser_type=BrowserType.PLAYWRIGHT_CHROMIUM,
                        headless=True,
                        proxy=proxies[i] if proxies and i < len(proxies) else None
                    )
                    worker = BrowserFactory.create_worker(config, i)
                    self.workers.append(worker)
            
            # Start all workers with timeout to prevent hanging
            start_tasks = []
            for worker in self.workers:
                # Wrap each worker.start() with a timeout
                async def start_with_timeout(w, timeout=60):
                    try:
                        return await asyncio.wait_for(w.start(), timeout=timeout)
                    except asyncio.TimeoutError:
                        self.logger.warning(f"Worker {w.worker_id} ({w.config.browser_type.name}) timed out during start")
                        return False
                    except Exception as e:
                        self.logger.error(f"Worker {w.worker_id} failed to start: {e}")
                        return False
                start_tasks.append(start_with_timeout(worker))
            
            results = await asyncio.gather(*start_tasks, return_exceptions=True)
            
            # Count successful starts
            successful = sum(1 for r in results if r is True)
            self.logger.info(f"Initialized {successful}/{len(self.workers)} workers")
            
            return successful > 0
            
        except Exception as e:
            self.logger.error(f"Failed to initialize workers: {e}")
            return False
    
    async def shutdown(self) -> None:
        """Shutdown all workers"""
        self.running = False
        
        stop_tasks = [worker.stop() for worker in self.workers]
        await asyncio.gather(*stop_tasks, return_exceptions=True)
        
        self.workers.clear()
        self.logger.info("All workers shutdown")
    
    async def execute_task(self, worker: BaseBrowserWorker, 
                          task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a single task on a worker"""
        task_type = task.get('type', 'unknown')
        result = {'task': task, 'success': False, 'error': None, 'data': None}
        
        try:
            if task_type == 'navigate':
                success = await worker.navigate(task['url'])
                result['success'] = success
                
            elif task_type == 'click':
                success = await worker.click(task['selector'], task.get('by', 'css'))
                result['success'] = success
                
            elif task_type == 'type':
                success = await worker.type_text(
                    task['selector'], 
                    task['text'],
                    task.get('by', 'css'),
                    task.get('delay', 50)
                )
                result['success'] = success
                
            elif task_type == 'screenshot':
                success = await worker.screenshot(task['path'])
                result['success'] = success
                
            elif task_type == 'get_source':
                source = await worker.get_page_source()
                result['success'] = bool(source)
                result['data'] = source
                
            elif task_type == 'execute_script':
                data = await worker.execute_script(task['script'])
                result['success'] = True
                result['data'] = data
                
            elif task_type == 'custom':
                # Custom task with callback
                callback = task.get('callback')
                if callback:
                    data = await callback(worker, task.get('params', {}))
                    result['success'] = True
                    result['data'] = data
            
            self.tasks_completed += 1
            
        except Exception as e:
            result['error'] = str(e)
            self.tasks_failed += 1
            self.logger.error(f"Task failed: {e}")
        
        return result
    
    async def run_tasks(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Run multiple tasks distributed across workers
        Uses work stealing for optimal load balancing
        """
        if not self.workers:
            self.logger.error("No workers available")
            return []
        
        self.start_time = time.time()
        results = []
        
        # Create task chunks for each worker
        worker_count = len(self.workers)
        
        async def worker_runner(worker: BaseBrowserWorker, 
                               worker_tasks: List[Dict]) -> List[Dict]:
            worker_results = []
            for task in worker_tasks:
                result = await self.execute_task(worker, task)
                worker_results.append(result)
            return worker_results
        
        # Distribute tasks round-robin
        task_distribution = [[] for _ in range(worker_count)]
        for i, task in enumerate(tasks):
            task_distribution[i % worker_count].append(task)
        
        # Run all workers concurrently
        runner_tasks = [
            worker_runner(self.workers[i], task_distribution[i])
            for i in range(worker_count)
        ]
        
        all_results = await asyncio.gather(*runner_tasks, return_exceptions=True)
        
        # Flatten results
        for worker_results in all_results:
            if isinstance(worker_results, list):
                results.extend(worker_results)
        
        elapsed = time.time() - self.start_time
        self.logger.info(f"Completed {len(results)} tasks in {elapsed:.2f}s "
                        f"({len(results)/elapsed:.1f} tasks/sec)")
        
        return results
    
    def get_stats(self) -> Dict[str, Any]:
        """Get orchestrator statistics"""
        elapsed = time.time() - self.start_time if self.start_time else 0
        return {
            'workers': len(self.workers),
            'tasks_completed': self.tasks_completed,
            'tasks_failed': self.tasks_failed,
            'elapsed_seconds': elapsed,
            'tasks_per_second': self.tasks_completed / elapsed if elapsed > 0 else 0,
        }


# ============================================================
# PHASE 3: INTEL GPU ACCELERATION (OpenVINO, OpenCL)
# ============================================================

class GPUAccelerator:
    """
    GPU acceleration for image processing and ML inference
    Supports Intel iGPU via OpenVINO and OpenCL
    """
    
    def __init__(self):
        self.logger = logging.getLogger("GPUAccelerator")
        self.openvino_core = None
        self.opencl_context = None
        self.opencl_queue = None
        self.device = "CPU"  # Default fallback
        
        self._init_backends()
    
    def _init_backends(self) -> None:
        """Initialize available GPU backends"""
        # Try OpenVINO first (best for Intel)
        if HAS_OPENVINO:
            try:
                self.openvino_core = OVCore()
                available_devices = self.openvino_core.available_devices
                self.logger.info(f"OpenVINO devices: {available_devices}")
                
                # Prefer GPU, fall back to CPU
                if "GPU" in available_devices:
                    self.device = "GPU"
                elif "GPU.0" in available_devices:
                    self.device = "GPU.0"
                else:
                    self.device = "CPU"
                
                self.logger.info(f"OpenVINO initialized, using device: {self.device}")
            except Exception as e:
                self.logger.warning(f"OpenVINO init failed: {e}")
        
        # Try OpenCL
        if HAS_OPENCL:
            try:
                platforms = cl.get_platforms()
                for platform in platforms:
                    devices = platform.get_devices(device_type=cl.device_type.GPU)
                    if devices:
                        self.opencl_context = cl.Context(devices)
                        self.opencl_queue = cl.CommandQueue(self.opencl_context)
                        self.logger.info(f"OpenCL initialized on: {devices[0].name}")
                        break
            except Exception as e:
                self.logger.warning(f"OpenCL init failed: {e}")
    
    def is_gpu_available(self) -> bool:
        """Check if GPU acceleration is available"""
        return self.device != "CPU" or self.opencl_context is not None
    
    def get_device_info(self) -> Dict[str, Any]:
        """Get GPU device information"""
        info = {
            'openvino_device': self.device,
            'opencl_available': self.opencl_context is not None,
            'gpu_available': self.is_gpu_available(),
        }
        
        if HAS_GPUTIL:
            try:
                gpus = GPUtil.getGPUs()
                if gpus:
                    gpu = gpus[0]
                    info['gpu_name'] = gpu.name
                    info['gpu_memory_total'] = gpu.memoryTotal
                    info['gpu_memory_used'] = gpu.memoryUsed
                    info['gpu_load'] = gpu.load
            except:
                pass
        
        return info
    
    def process_image_gpu(self, image_data: bytes, operation: str = "preprocess") -> bytes:
        """
        Process image using GPU acceleration
        Operations: preprocess, resize, enhance, threshold
        """
        try:
            # Import here to avoid startup delay
            import cv2
            import numpy as np
            
            # Decode image
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            if img is None:
                return image_data
            
            # Use OpenCL-accelerated operations if available
            if self.opencl_context and cv2.ocl.haveOpenCL():
                cv2.ocl.setUseOpenCL(True)
                # Convert to UMat for GPU processing
                gpu_img = cv2.UMat(img)
                
                if operation == "preprocess":
                    # Grayscale + threshold for OCR
                    gray = cv2.cvtColor(gpu_img, cv2.COLOR_BGR2GRAY)
                    _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                    result = thresh.get()
                elif operation == "resize":
                    result = cv2.resize(gpu_img, (800, 600)).get()
                elif operation == "enhance":
                    # CLAHE for contrast enhancement
                    gray = cv2.cvtColor(gpu_img, cv2.COLOR_BGR2GRAY)
                    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                    result = clahe.apply(gray.get())
                else:
                    result = img
            else:
                # CPU fallback
                if operation == "preprocess":
                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    _, result = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                elif operation == "resize":
                    result = cv2.resize(img, (800, 600))
                elif operation == "enhance":
                    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
                    result = clahe.apply(gray)
                else:
                    result = img
            
            # Encode back to bytes
            _, encoded = cv2.imencode('.png', result)
            return encoded.tobytes()
            
        except Exception as e:
            self.logger.error(f"GPU image processing failed: {e}")
            return image_data
    
    def load_openvino_model(self, model_path: str) -> Optional[Any]:
        """Load a model for OpenVINO inference"""
        if not HAS_OPENVINO or not self.openvino_core:
            return None
        
        try:
            model = self.openvino_core.read_model(model_path)
            compiled_model = self.openvino_core.compile_model(model, self.device)
            self.logger.info(f"Loaded OpenVINO model on {self.device}")
            return compiled_model
        except Exception as e:
            self.logger.error(f"Failed to load OpenVINO model: {e}")
            return None


# ============================================================
# PHASE 4: ASYNC HTTP & NETWORK OPTIMIZATION
# ============================================================

class AsyncHTTPClient:
    """
    High-performance async HTTP client with connection pooling
    Supports: httpx, aiohttp, curl_cffi (with browser TLS fingerprint)
    """
    
    def __init__(self, max_connections: int = 100, timeout: float = 30.0):
        self.logger = logging.getLogger("AsyncHTTPClient")
        self.max_connections = max_connections
        self.timeout = timeout
        
        self._httpx_client = None
        self._aiohttp_session = None
        self._curl_session = None
    
    async def __aenter__(self):
        await self.start()
        return self
    
    async def __aexit__(self, *args):
        await self.close()
    
    async def start(self) -> None:
        """Initialize HTTP clients"""
        if HAS_HTTPX:
            self._httpx_client = httpx.AsyncClient(
                timeout=self.timeout,
                limits=httpx.Limits(
                    max_connections=self.max_connections,
                    max_keepalive_connections=self.max_connections // 2
                ),
                http2=True,  # Enable HTTP/2
            )
        
        if HAS_AIOHTTP:
            connector = aiohttp.TCPConnector(
                limit=self.max_connections,
                limit_per_host=self.max_connections // 4,
                ttl_dns_cache=300,
                use_dns_cache=True,
            )
            timeout_obj = aiohttp.ClientTimeout(total=self.timeout)
            self._aiohttp_session = aiohttp.ClientSession(
                connector=connector,
                timeout=timeout_obj,
            )
        
        if HAS_CURL_CFFI:
            self._curl_session = CurlAsyncSession()
    
    async def close(self) -> None:
        """Close all HTTP clients"""
        if self._httpx_client:
            await self._httpx_client.aclose()
        if self._aiohttp_session:
            await self._aiohttp_session.close()
        if self._curl_session:
            await self._curl_session.close()
    
    async def get(self, url: str, headers: Dict = None, 
                 use_browser_fingerprint: bool = False) -> Optional[bytes]:
        """Perform async GET request"""
        try:
            if use_browser_fingerprint and HAS_CURL_CFFI and self._curl_session:
                # Use curl_cffi with browser impersonation
                response = await self._curl_session.get(
                    url, 
                    headers=headers,
                    impersonate="chrome110"
                )
                return response.content
            
            if HAS_HTTPX and self._httpx_client:
                response = await self._httpx_client.get(url, headers=headers)
                return response.content
            
            if HAS_AIOHTTP and self._aiohttp_session:
                async with self._aiohttp_session.get(url, headers=headers) as response:
                    return await response.read()
            
            # Synchronous fallback
            import requests
            response = requests.get(url, headers=headers, timeout=self.timeout)
            return response.content
            
        except Exception as e:
            self.logger.error(f"GET request failed: {e}")
            return None
    
    async def post(self, url: str, data: Any = None, json_data: Dict = None,
                  headers: Dict = None, use_browser_fingerprint: bool = False) -> Optional[bytes]:
        """Perform async POST request"""
        try:
            if use_browser_fingerprint and HAS_CURL_CFFI and self._curl_session:
                response = await self._curl_session.post(
                    url,
                    data=data,
                    json=json_data,
                    headers=headers,
                    impersonate="chrome110"
                )
                return response.content
            
            if HAS_HTTPX and self._httpx_client:
                response = await self._httpx_client.post(
                    url, data=data, json=json_data, headers=headers
                )
                return response.content
            
            if HAS_AIOHTTP and self._aiohttp_session:
                async with self._aiohttp_session.post(
                    url, data=data, json=json_data, headers=headers
                ) as response:
                    return await response.read()
            
            # Synchronous fallback
            import requests
            response = requests.post(
                url, data=data, json=json_data, headers=headers, timeout=self.timeout
            )
            return response.content
            
        except Exception as e:
            self.logger.error(f"POST request failed: {e}")
            return None
    
    async def batch_get(self, urls: List[str], headers: Dict = None,
                       max_concurrent: int = 50) -> List[Optional[bytes]]:
        """Perform multiple GET requests concurrently"""
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def limited_get(url):
            async with semaphore:
                return await self.get(url, headers)
        
        tasks = [limited_get(url) for url in urls]
        return await asyncio.gather(*tasks, return_exceptions=True)


# ============================================================
# PHASE 5: MEMORY OPTIMIZATION (Pooling, Caching)
# ============================================================

class ObjectPool:
    """
    Generic object pool for reusing expensive objects
    Reduces GC pressure and allocation overhead
    """
    
    def __init__(self, factory: Callable, max_size: int = 10, 
                 validator: Callable = None):
        self.factory = factory
        self.max_size = max_size
        self.validator = validator or (lambda x: True)
        self._pool: queue.Queue = queue.Queue(maxsize=max_size)
        self._created = 0
        self._lock = threading.Lock()
        self.logger = logging.getLogger("ObjectPool")
    
    def acquire(self) -> Any:
        """Get an object from pool or create new one"""
        try:
            obj = self._pool.get_nowait()
            if self.validator(obj):
                return obj
            # Invalid object, create new
        except queue.Empty:
            pass
        
        with self._lock:
            self._created += 1
        return self.factory()
    
    def release(self, obj: Any) -> None:
        """Return object to pool"""
        if not self.validator(obj):
            return
        
        try:
            self._pool.put_nowait(obj)
        except queue.Full:
            # Pool full, discard object
            pass
    
    @asynccontextmanager
    async def acquire_async(self):
        """Async context manager for pool usage"""
        obj = self.acquire()
        try:
            yield obj
        finally:
            self.release(obj)
    
    def stats(self) -> Dict[str, int]:
        return {
            'pool_size': self._pool.qsize(),
            'max_size': self.max_size,
            'total_created': self._created,
        }


class SmartCache:
    """
    Multi-tier caching system with LRU eviction
    Supports: memory (fast), disk (persistent)
    """
    
    def __init__(self, memory_size: int = 1000, disk_path: str = None):
        self.logger = logging.getLogger("SmartCache")
        self.memory_size = memory_size
        
        # Memory cache (LRU)
        if HAS_LRU_DICT:
            self._memory_cache = LRU(memory_size)
        else:
            from collections import OrderedDict
            self._memory_cache = OrderedDict()
        
        # Disk cache
        self._disk_cache = None
        if disk_path and HAS_DISKCACHE:
            self._disk_cache = diskcache.Cache(disk_path)
        
        self._hits = 0
        self._misses = 0
    
    def get(self, key: str) -> Optional[Any]:
        """Get value from cache"""
        # Try memory first
        if key in self._memory_cache:
            self._hits += 1
            return self._memory_cache[key]
        
        # Try disk
        if self._disk_cache and key in self._disk_cache:
            value = self._disk_cache[key]
            # Promote to memory
            self._memory_cache[key] = value
            self._hits += 1
            return value
        
        self._misses += 1
        return None
    
    def set(self, key: str, value: Any, persist: bool = False) -> None:
        """Set value in cache"""
        # Always set in memory
        if not HAS_LRU_DICT and len(self._memory_cache) >= self.memory_size:
            # Manual LRU eviction for OrderedDict
            self._memory_cache.popitem(last=False)
        self._memory_cache[key] = value
        
        # Optionally persist to disk
        if persist and self._disk_cache:
            self._disk_cache[key] = value
    
    def delete(self, key: str) -> None:
        """Delete from cache"""
        if key in self._memory_cache:
            del self._memory_cache[key]
        if self._disk_cache and key in self._disk_cache:
            del self._disk_cache[key]
    
    def clear(self) -> None:
        """Clear all caches"""
        self._memory_cache.clear()
        if self._disk_cache:
            self._disk_cache.clear()
    
    def stats(self) -> Dict[str, Any]:
        total = self._hits + self._misses
        return {
            'hits': self._hits,
            'misses': self._misses,
            'hit_rate': self._hits / total if total > 0 else 0,
            'memory_size': len(self._memory_cache),
            'disk_available': self._disk_cache is not None,
        }


# ============================================================
# PHASE 6: HIGH-PERFORMANCE LIBRARIES (Rust/C bindings)
# ============================================================

class FastSerializer:
    """
    Fast serialization using orjson (Rust) or msgpack (C)
    10x faster than standard json
    """
    
    @staticmethod
    def dumps(obj: Any) -> bytes:
        """Serialize object to bytes"""
        if HAS_ORJSON:
            return orjson.dumps(obj)
        else:
            return json.dumps(obj).encode('utf-8')
    
    @staticmethod
    def loads(data: bytes) -> Any:
        """Deserialize bytes to object"""
        if HAS_ORJSON:
            return orjson.loads(data)
        else:
            return json.loads(data.decode('utf-8'))
    
    @staticmethod
    def dumps_str(obj: Any) -> str:
        """Serialize to string"""
        if HAS_ORJSON:
            return orjson.dumps(obj).decode('utf-8')
        else:
            return json.dumps(obj)


class FastHTMLParser:
    """
    Fast HTML parsing using selectolax (Rust/Modest)
    25x faster than BeautifulSoup
    """
    
    def __init__(self, html: str):
        self.html = html
        self._tree = None
        
        if HAS_SELECTOLAX:
            self._tree = HTMLParser(html)
        else:
            # Fallback to lxml or bs4
            try:
                from lxml import etree
                self._tree = etree.HTML(html)
                self._use_lxml = True
            except ImportError:
                from bs4 import BeautifulSoup
                self._tree = BeautifulSoup(html, 'html.parser')
                self._use_lxml = False
    
    def css(self, selector: str) -> List[Any]:
        """Query by CSS selector"""
        if HAS_SELECTOLAX:
            return self._tree.css(selector)
        elif hasattr(self, '_use_lxml') and self._use_lxml:
            from lxml import cssselect
            sel = cssselect.CSSSelector(selector)
            return sel(self._tree)
        else:
            return self._tree.select(selector)
    
    def css_first(self, selector: str) -> Optional[Any]:
        """Get first match"""
        if HAS_SELECTOLAX:
            return self._tree.css_first(selector)
        else:
            results = self.css(selector)
            return results[0] if results else None
    
    def text(self, selector: str = None) -> str:
        """Get text content"""
        if selector:
            elem = self.css_first(selector)
            if elem:
                if HAS_SELECTOLAX:
                    return elem.text() or ""
                else:
                    return elem.get_text() if hasattr(elem, 'get_text') else str(elem)
            return ""
        
        if HAS_SELECTOLAX:
            return self._tree.text() or ""
        return self._tree.get_text() if hasattr(self._tree, 'get_text') else str(self._tree)
    
    def attrs(self, selector: str, attr: str) -> Optional[str]:
        """Get attribute value"""
        elem = self.css_first(selector)
        if elem:
            if HAS_SELECTOLAX:
                return elem.attributes.get(attr)
            elif hasattr(elem, 'get'):
                return elem.get(attr)
        return None


# ============================================================
# PHASE 7: AI INTEGRATION (Parallel Inference Pool)
# ============================================================

class CAPTCHASolverType(Enum):
    """Available CAPTCHA solver types"""
    EASYOCR = auto()
    PADDLEOCR = auto()
    TESSERACT = auto()
    TROCR = auto()  # Transformer-based OCR
    KERAS_OCR = auto()
    DDDDOCR = auto()  # Specialized for CAPTCHAs
    ONNX = auto()  # ONNX Runtime models
    ENSEMBLE = auto()  # Combine multiple solvers


class AIWorker:
    """
    AI worker for CAPTCHA solving, OCR, and image analysis
    Uses GPU acceleration when available
    
    Supports multiple OCR/CAPTCHA backends:
    - EasyOCR (GPU-accelerated, good accuracy)
    - PaddleOCR (Fast, good for Asian languages)
    - Tesseract (Classic, widely available)
    - TrOCR (Transformer-based, highest accuracy)
    - Keras-OCR (Deep learning based)
    - ddddocr (Specialized for CAPTCHAs)
    - ONNX Runtime (Custom models)
    - Ensemble (Combine multiple for best results)
    """
    
    def __init__(self, gpu_accelerator: GPUAccelerator = None, 
                 preferred_solver: CAPTCHASolverType = None):
        self.logger = logging.getLogger("AIWorker")
        self.gpu = gpu_accelerator or GPUAccelerator()
        self.preferred_solver = preferred_solver
        
        # OCR engines
        self._easyocr_reader = None
        self._paddleocr_reader = None
        self._trocr_processor = None
        self._trocr_model = None
        self._keras_pipeline = None
        self._ddddocr_reader = None
        self._onnx_session = None
        
        # Detection models
        self._yolo_model = None
        
        # Determine best available solver
        self._available_solvers = self._detect_available_solvers()
        if not preferred_solver:
            self.preferred_solver = self._select_best_solver()
        
        self.logger.info(f"AIWorker initialized. Available solvers: {[s.name for s in self._available_solvers]}")
        self.logger.info(f"Preferred solver: {self.preferred_solver.name if self.preferred_solver else 'None'}")
    
    def _detect_available_solvers(self) -> List[CAPTCHASolverType]:
        """Detect which CAPTCHA solvers are available"""
        available = []
        if HAS_DDDDOCR:
            available.append(CAPTCHASolverType.DDDDOCR)  # Best for CAPTCHAs
        if HAS_EASYOCR:
            available.append(CAPTCHASolverType.EASYOCR)
        if HAS_PADDLEOCR:
            available.append(CAPTCHASolverType.PADDLEOCR)
        if HAS_TRANSFORMERS and HAS_TORCH:
            available.append(CAPTCHASolverType.TROCR)
        if HAS_KERAS_OCR:
            available.append(CAPTCHASolverType.KERAS_OCR)
        if HAS_TESSERACT:
            available.append(CAPTCHASolverType.TESSERACT)
        if HAS_ONNXRUNTIME:
            available.append(CAPTCHASolverType.ONNX)
        if len(available) >= 2:
            available.append(CAPTCHASolverType.ENSEMBLE)
        return available
    
    def _select_best_solver(self) -> Optional[CAPTCHASolverType]:
        """Select the best available solver (priority order)"""
        priority = [
            CAPTCHASolverType.DDDDOCR,    # Best for CAPTCHAs specifically
            CAPTCHASolverType.TROCR,      # Highest accuracy transformer
            CAPTCHASolverType.EASYOCR,    # Good balance
            CAPTCHASolverType.PADDLEOCR,  # Fast
            CAPTCHASolverType.KERAS_OCR,  # Deep learning
            CAPTCHASolverType.TESSERACT,  # Fallback
        ]
        for solver in priority:
            if solver in self._available_solvers:
                return solver
        return None
    
    def _init_easyocr(self) -> None:
        """Initialize EasyOCR reader"""
        if self._easyocr_reader is None and HAS_EASYOCR:
            try:
                gpu = self.gpu.is_gpu_available()
                self._easyocr_reader = easyocr.Reader(['en'], gpu=gpu)
                self.logger.info(f"EasyOCR initialized (GPU: {gpu})")
            except Exception as e:
                self.logger.error(f"EasyOCR init failed: {e}")
    
    def _init_paddleocr(self) -> None:
        """Initialize PaddleOCR reader"""
        if self._paddleocr_reader is None and HAS_PADDLEOCR:
            try:
                use_gpu = self.gpu.is_gpu_available()
                self._paddleocr_reader = PaddleOCR(
                    use_angle_cls=True, 
                    lang='en',
                    use_gpu=use_gpu,
                    show_log=False
                )
                self.logger.info(f"PaddleOCR initialized (GPU: {use_gpu})")
            except Exception as e:
                self.logger.error(f"PaddleOCR init failed: {e}")
    
    def _init_trocr(self) -> None:
        """Initialize TrOCR (Transformer OCR) - highest accuracy"""
        if self._trocr_model is None and HAS_TRANSFORMERS and HAS_TORCH:
            try:
                self._trocr_processor = TrOCRProcessor.from_pretrained(
                    'microsoft/trocr-base-printed'
                )
                self._trocr_model = VisionEncoderDecoderModel.from_pretrained(
                    'microsoft/trocr-base-printed'
                )
                # Move to GPU if available
                if HAS_TORCH and torch.cuda.is_available():
                    self._trocr_model = self._trocr_model.cuda()
                self.logger.info("TrOCR initialized")
            except Exception as e:
                self.logger.error(f"TrOCR init failed: {e}")
    
    def _init_keras_ocr(self) -> None:
        """Initialize Keras-OCR"""
        if self._keras_pipeline is None and HAS_KERAS_OCR:
            try:
                self._keras_pipeline = keras_ocr.pipeline.Pipeline()
                self.logger.info("Keras-OCR initialized")
            except Exception as e:
                self.logger.error(f"Keras-OCR init failed: {e}")
    
    def _init_ddddocr(self) -> None:
        """Initialize ddddocr - specialized for CAPTCHAs"""
        if self._ddddocr_reader is None and HAS_DDDDOCR:
            try:
                self._ddddocr_reader = ddddocr.DdddOcr(show_ad=False)
                self.logger.info("ddddocr initialized")
            except Exception as e:
                self.logger.error(f"ddddocr init failed: {e}")
    
    def _init_yolo(self) -> None:
        """Initialize YOLO model for UI detection"""
        if self._yolo_model is None and HAS_ULTRALYTICS:
            try:
                self._yolo_model = YOLO('yolov8n.pt')  # Nano model for speed
                self.logger.info("YOLO initialized")
            except Exception as e:
                self.logger.error(f"YOLO init failed: {e}")
    
    def ocr_image(self, image_data: bytes, 
                  solver: CAPTCHASolverType = None) -> List[str]:
        """
        Perform OCR on image using specified or best available solver
        Returns list of detected text strings
        """
        solver = solver or self.preferred_solver
        
        try:
            # Preprocess image with GPU if available
            processed = self.gpu.process_image_gpu(image_data, "enhance")
            
            if solver == CAPTCHASolverType.DDDDOCR:
                return self._ocr_ddddocr(processed)
            elif solver == CAPTCHASolverType.EASYOCR:
                return self._ocr_easyocr(processed)
            elif solver == CAPTCHASolverType.PADDLEOCR:
                return self._ocr_paddleocr(processed)
            elif solver == CAPTCHASolverType.TROCR:
                return self._ocr_trocr(processed)
            elif solver == CAPTCHASolverType.KERAS_OCR:
                return self._ocr_keras(processed)
            elif solver == CAPTCHASolverType.TESSERACT:
                return self._ocr_tesseract(processed)
            elif solver == CAPTCHASolverType.ENSEMBLE:
                return self._ocr_ensemble(processed)
            else:
                # Try any available
                return self._ocr_fallback(processed)
                
        except Exception as e:
            self.logger.error(f"OCR failed: {e}")
            return []
    
    def _ocr_ddddocr(self, image_data: bytes) -> List[str]:
        """OCR using ddddocr - best for CAPTCHAs"""
        self._init_ddddocr()
        if not self._ddddocr_reader:
            return []
        try:
            result = self._ddddocr_reader.classification(image_data)
            return [result] if result else []
        except Exception as e:
            self.logger.error(f"ddddocr failed: {e}")
            return []
    
    def _ocr_easyocr(self, image_data: bytes) -> List[str]:
        """OCR using EasyOCR"""
        self._init_easyocr()
        if not self._easyocr_reader:
            return []
        try:
            import numpy as np
            import cv2
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            results = self._easyocr_reader.readtext(img)
            return [r[1] for r in results if r[2] > 0.3]
        except Exception as e:
            self.logger.error(f"EasyOCR failed: {e}")
            return []
    
    def _ocr_paddleocr(self, image_data: bytes) -> List[str]:
        """OCR using PaddleOCR"""
        self._init_paddleocr()
        if not self._paddleocr_reader:
            return []
        try:
            import numpy as np
            import cv2
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            results = self._paddleocr_reader.ocr(img, cls=True)
            texts = []
            if results and results[0]:
                for line in results[0]:
                    if line[1][1] > 0.3:  # Confidence threshold
                        texts.append(line[1][0])
            return texts
        except Exception as e:
            self.logger.error(f"PaddleOCR failed: {e}")
            return []
    
    def _ocr_trocr(self, image_data: bytes) -> List[str]:
        """OCR using TrOCR (Transformer) - highest accuracy"""
        self._init_trocr()
        if not self._trocr_model or not self._trocr_processor:
            return []
        try:
            from PIL import Image
            import io
            
            img = Image.open(io.BytesIO(image_data)).convert("RGB")
            pixel_values = self._trocr_processor(img, return_tensors="pt").pixel_values
            
            if HAS_TORCH and torch.cuda.is_available():
                pixel_values = pixel_values.cuda()
            
            generated_ids = self._trocr_model.generate(pixel_values)
            text = self._trocr_processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
            return [text] if text else []
        except Exception as e:
            self.logger.error(f"TrOCR failed: {e}")
            return []
    
    def _ocr_keras(self, image_data: bytes) -> List[str]:
        """OCR using Keras-OCR"""
        self._init_keras_ocr()
        if not self._keras_pipeline:
            return []
        try:
            import numpy as np
            import cv2
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
            
            predictions = self._keras_pipeline.recognize([img_rgb])
            texts = [text for text, box in predictions[0]]
            return texts
        except Exception as e:
            self.logger.error(f"Keras-OCR failed: {e}")
            return []
    
    def _ocr_tesseract(self, image_data: bytes) -> List[str]:
        """OCR using Tesseract"""
        if not HAS_TESSERACT:
            return []
        try:
            import pytesseract
            from PIL import Image
            import io
            
            img = Image.open(io.BytesIO(image_data))
            # Tesseract config for CAPTCHA-like text
            config = '--psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
            text = pytesseract.image_to_string(img, config=config)
            return [text.strip()] if text.strip() else []
        except Exception as e:
            self.logger.error(f"Tesseract failed: {e}")
            return []
    
    def _ocr_ensemble(self, image_data: bytes) -> List[str]:
        """
        Ensemble OCR - combine multiple solvers for best accuracy
        Uses voting mechanism to determine most likely text
        """
        results = {}
        
        # Try each available solver
        solvers_to_try = [s for s in self._available_solvers 
                        if s != CAPTCHASolverType.ENSEMBLE]
        
        for solver in solvers_to_try[:3]:  # Limit to 3 for speed
            try:
                texts = self.ocr_image(image_data, solver)
                for text in texts:
                    cleaned = ''.join(c for c in text if c.isalnum()).lower()
                    if cleaned:
                        results[cleaned] = results.get(cleaned, 0) + 1
            except:
                continue
        
        if not results:
            return []
        
        # Return most common result
        sorted_results = sorted(results.items(), key=lambda x: x[1], reverse=True)
        return [sorted_results[0][0]]
    
    def _ocr_fallback(self, image_data: bytes) -> List[str]:
        """Try any available OCR method"""
        for solver in self._available_solvers:
            if solver == CAPTCHASolverType.ENSEMBLE:
                continue
            try:
                result = self.ocr_image(image_data, solver)
                if result:
                    return result
            except:
                continue
        return []
    
    def extract_captcha_text(self, image_data: bytes, 
                            use_ensemble: bool = True) -> Optional[str]:
        """
        Extract CAPTCHA text from image
        Specialized for Instagram-style CAPTCHAs
        
        Args:
            image_data: Raw image bytes
            use_ensemble: Use ensemble method for better accuracy
        """
        # Choose solver
        if use_ensemble and CAPTCHASolverType.ENSEMBLE in self._available_solvers:
            solver = CAPTCHASolverType.ENSEMBLE
        elif CAPTCHASolverType.DDDDOCR in self._available_solvers:
            solver = CAPTCHASolverType.DDDDOCR  # Best for CAPTCHAs
        else:
            solver = self.preferred_solver
        
        texts = self.ocr_image(image_data, solver)
        
        if not texts:
            return None
        
        # Filter and clean results
        # CAPTCHAs are usually 4-8 alphanumeric characters
        for text in texts:
            cleaned = ''.join(c for c in text if c.isalnum())
            if 4 <= len(cleaned) <= 8:
                return cleaned.upper()  # CAPTCHAs often uppercase
        
        # Try combining all text
        all_text = ''.join(texts)
        cleaned = ''.join(c for c in all_text if c.isalnum())
        
        if 4 <= len(cleaned) <= 8:
            return cleaned.upper()
        
        # Return whatever we got
        return cleaned if cleaned else None
    
    def solve_slider_captcha(self, background_img: bytes, 
                            slider_img: bytes) -> Optional[int]:
        """
        Solve slider CAPTCHA by finding the position to drag
        Returns X offset in pixels
        """
        try:
            import cv2
            import numpy as np
            
            # Decode images
            bg = cv2.imdecode(np.frombuffer(background_img, np.uint8), cv2.IMREAD_COLOR)
            slider = cv2.imdecode(np.frombuffer(slider_img, np.uint8), cv2.IMREAD_COLOR)
            
            if bg is None or slider is None:
                return None
            
            # Convert to grayscale
            bg_gray = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY)
            slider_gray = cv2.cvtColor(slider, cv2.COLOR_BGR2GRAY)
            
            # Template matching
            result = cv2.matchTemplate(bg_gray, slider_gray, cv2.TM_CCOEFF_NORMED)
            _, _, _, max_loc = cv2.minMaxLoc(result)
            
            return max_loc[0]  # X coordinate
            
        except Exception as e:
            self.logger.error(f"Slider CAPTCHA solving failed: {e}")
            return None
    
    def solve_image_captcha(self, images: List[bytes], 
                           prompt: str) -> List[int]:
        """
        Solve image selection CAPTCHA (e.g., "select all traffic lights")
        Returns indices of images matching the prompt
        
        Uses YOLO or other object detection
        """
        self._init_yolo()
        
        if not self._yolo_model:
            self.logger.warning("YOLO not available for image CAPTCHA")
            return []
        
        # Map common CAPTCHA prompts to YOLO classes
        prompt_lower = prompt.lower()
        target_classes = []
        
        if 'traffic light' in prompt_lower:
            target_classes = ['traffic light']
        elif 'car' in prompt_lower or 'vehicle' in prompt_lower:
            target_classes = ['car', 'truck', 'bus']
        elif 'bicycle' in prompt_lower or 'bike' in prompt_lower:
            target_classes = ['bicycle', 'motorcycle']
        elif 'bus' in prompt_lower:
            target_classes = ['bus']
        elif 'crosswalk' in prompt_lower or 'crossing' in prompt_lower:
            target_classes = ['person']  # People at crosswalks
        elif 'hydrant' in prompt_lower:
            target_classes = ['fire hydrant']
        elif 'boat' in prompt_lower or 'ship' in prompt_lower:
            target_classes = ['boat']
        elif 'airplane' in prompt_lower or 'plane' in prompt_lower:
            target_classes = ['airplane']
        
        matching_indices = []
        
        try:
            import cv2
            import numpy as np
            
            for idx, img_data in enumerate(images):
                img = cv2.imdecode(np.frombuffer(img_data, np.uint8), cv2.IMREAD_COLOR)
                if img is None:
                    continue
                
                results = self._yolo_model(img, verbose=False)
                
                for r in results:
                    for box in r.boxes:
                        class_name = r.names[int(box.cls)]
                        confidence = float(box.conf)
                        
                        if class_name in target_classes and confidence > 0.3:
                            matching_indices.append(idx)
                            break
                    
        except Exception as e:
            self.logger.error(f"Image CAPTCHA solving failed: {e}")
        
        return list(set(matching_indices))  # Remove duplicates
    
    def detect_ui_elements(self, image_data: bytes) -> List[Dict[str, Any]]:
        """
        Detect UI elements (buttons, inputs) in screenshot
        Uses YOLO for object detection
        """
        self._init_yolo()
        
        if not self._yolo_model:
            return []
        
        try:
            import numpy as np
            import cv2
            
            nparr = np.frombuffer(image_data, np.uint8)
            img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            
            results = self._yolo_model(img)
            
            elements = []
            for r in results:
                boxes = r.boxes
                for box in boxes:
                    elements.append({
                        'class': r.names[int(box.cls)],
                        'confidence': float(box.conf),
                        'bbox': box.xyxy.tolist()[0],
                    })
            
            return elements
            
        except Exception as e:
            self.logger.error(f"UI detection failed: {e}")
            return []


class AIInferencePool:
    """
    Pool of AI workers for parallel inference
    Distributes work across available GPU/CPU resources
    """
    
    def __init__(self, num_workers: int = 2):
        self.logger = logging.getLogger("AIInferencePool")
        self.num_workers = num_workers
        self.gpu = GPUAccelerator()
        
        self.workers: List[AIWorker] = []
        self._task_queue: asyncio.Queue = None
        self._executor = ThreadPoolExecutor(max_workers=num_workers)
    
    async def initialize(self) -> bool:
        """Initialize AI workers"""
        try:
            self._task_queue = asyncio.Queue()
            
            for i in range(self.num_workers):
                worker = AIWorker(self.gpu)
                self.workers.append(worker)
            
            self.logger.info(f"Initialized {len(self.workers)} AI workers")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize AI pool: {e}")
            return False
    
    async def ocr_batch(self, images: List[bytes]) -> List[List[str]]:
        """Process multiple images with OCR in parallel"""
        loop = asyncio.get_event_loop()
        
        async def process_one(img_data: bytes, worker_idx: int) -> List[str]:
            worker = self.workers[worker_idx % len(self.workers)]
            return await loop.run_in_executor(
                self._executor,
                worker.ocr_image,
                img_data
            )
        
        tasks = [
            process_one(img, i) 
            for i, img in enumerate(images)
        ]
        
        return await asyncio.gather(*tasks, return_exceptions=True)
    
    async def solve_captcha(self, image_data: bytes) -> Optional[str]:
        """Solve CAPTCHA using AI"""
        if not self.workers:
            return None
        
        loop = asyncio.get_event_loop()
        worker = self.workers[0]
        
        return await loop.run_in_executor(
            self._executor,
            worker.extract_captcha_text,
            image_data
        )
    
    def shutdown(self) -> None:
        """Shutdown AI pool"""
        self._executor.shutdown(wait=False)
        self.workers.clear()
        self.logger.info("AI pool shutdown")


# ============================================================
# MAIN ORCHESTRATOR - Ties Everything Together
# ============================================================

class HighPerformanceBotEngine:
    """
    Main orchestrator that combines all high-performance components:
    - Multi-browser workers (Phase 1)
    - CPU parallelism with Ray/Dask (Phase 2)
    - GPU acceleration (Phase 3)
    - Async HTTP (Phase 4)
    - Memory optimization (Phase 5)
    - High-perf libraries (Phase 6)
    - AI inference (Phase 7)
    
    Usage:
        engine = HighPerformanceBotEngine()
        await engine.initialize()
        results = await engine.run_bot_tasks(tasks)
        await engine.shutdown()
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        self.logger = logging.getLogger("HighPerformanceBotEngine")
        self.config = config or {}
        
        # Components
        self.resource_monitor = ResourceMonitor()
        self.worker_orchestrator: Optional[WorkerOrchestrator] = None
        self.distributed_pool: Optional[DistributedWorkerPool] = None
        self.gpu_accelerator: Optional[GPUAccelerator] = None
        self.http_client: Optional[AsyncHTTPClient] = None
        self.ai_pool: Optional[AIInferencePool] = None
        self.cache: Optional[SmartCache] = None
        
        # State
        self.initialized = False
        self.start_time = None
        
    async def initialize(self, 
                        num_browser_workers: int = None,
                        use_mixed_browsers: bool = True,
                        proxies: List[str] = None,
                        use_ray: bool = True,
                        use_gpu: bool = True,
                        use_ai: bool = True,
                        cache_path: str = ".cache/bot_engine") -> bool:
        """
        Initialize all engine components
        
        Args:
            num_browser_workers: Number of browser instances (auto if None)
            use_mixed_browsers: Use different browser types for diversity
            proxies: List of proxy URLs
            use_ray: Use Ray for distributed computing
            use_gpu: Enable GPU acceleration
            use_ai: Enable AI inference pool
            cache_path: Path for disk cache
        """
        self.start_time = time.time()
        self.logger.info("=" * 60)
        self.logger.info("INITIALIZING HIGH-PERFORMANCE BOT ENGINE")
        self.logger.info("=" * 60)
        
        # Print system resources
        self.resource_monitor.print_status()
        
        # Determine optimal worker count
        if num_browser_workers is None:
            num_browser_workers = self.resource_monitor.get_optimal_worker_count()
        
        success = True
        
        # Phase 1 & 2: Browser workers with orchestration
        self.logger.info("\n[Phase 1-2] Initializing browser workers and orchestration...")
        self.worker_orchestrator = WorkerOrchestrator(max_workers=num_browser_workers)
        if not await self.worker_orchestrator.initialize(
            use_mixed_browsers=use_mixed_browsers,
            proxies=proxies
        ):
            self.logger.error("Failed to initialize browser workers")
            success = False
        
        # Phase 2: Distributed computing
        if use_ray or HAS_DASK:
            self.logger.info("\n[Phase 2] Initializing distributed computing...")
            self.distributed_pool = DistributedWorkerPool(use_ray=use_ray)
            self.distributed_pool.initialize()
        
        # Phase 3: GPU acceleration
        if use_gpu:
            self.logger.info("\n[Phase 3] Initializing GPU acceleration...")
            self.gpu_accelerator = GPUAccelerator()
            gpu_info = self.gpu_accelerator.get_device_info()
            self.logger.info(f"GPU Status: {gpu_info}")
        
        # Phase 4: Async HTTP client
        self.logger.info("\n[Phase 4] Initializing async HTTP client...")
        self.http_client = AsyncHTTPClient(max_connections=100)
        await self.http_client.start()
        
        # Phase 5: Cache
        self.logger.info("\n[Phase 5] Initializing cache system...")
        self.cache = SmartCache(memory_size=5000, disk_path=cache_path)
        
        # Phase 7: AI pool
        if use_ai:
            self.logger.info("\n[Phase 7] Initializing AI inference pool...")
            self.ai_pool = AIInferencePool(num_workers=2)
            await self.ai_pool.initialize()
        
        self.initialized = success
        
        elapsed = time.time() - self.start_time
        self.logger.info(f"\n{'=' * 60}")
        self.logger.info(f"ENGINE INITIALIZATION {'COMPLETE' if success else 'FAILED'} ({elapsed:.2f}s)")
        self.logger.info(f"{'=' * 60}")
        
        return success
    
    async def shutdown(self) -> None:
        """Shutdown all components"""
        self.logger.info("Shutting down engine...")
        
        if self.worker_orchestrator:
            await self.worker_orchestrator.shutdown()
        
        if self.distributed_pool:
            self.distributed_pool.shutdown()
        
        if self.http_client:
            await self.http_client.close()
        
        if self.ai_pool:
            self.ai_pool.shutdown()
        
        if self.cache:
            self.cache.clear()
        
        self.initialized = False
        self.logger.info("Engine shutdown complete")
    
    async def run_bot_tasks(self, tasks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Run bot tasks using all available resources
        
        Task format:
            {
                'type': 'navigate' | 'click' | 'type' | 'screenshot' | 'custom',
                'url': str (for navigate),
                'selector': str (for click/type),
                'text': str (for type),
                'callback': Callable (for custom),
                ...
            }
        """
        if not self.initialized:
            self.logger.error("Engine not initialized")
            return []
        
        return await self.worker_orchestrator.run_tasks(tasks)
    
    async def create_instagram_account(self, 
                                       email: str = None,
                                       username: str = None,
                                       password: str = None,
                                       fullname: str = None) -> Dict[str, Any]:
        """
        High-level function to create an Instagram account
        Uses all engine capabilities
        """
        result = {
            'success': False,
            'email': email,
            'username': username,
            'error': None
        }
        
        if not self.worker_orchestrator or not self.worker_orchestrator.workers:
            result['error'] = "No workers available"
            return result
        
        # Get a worker
        worker = self.worker_orchestrator.workers[0]
        
        try:
            # Generate data if not provided
            if not email and HAS_FAKER:
                email = f"{fake.user_name()}{random.randint(100,999)}@gmail.com"
            if not username and HAS_FAKER:
                username = f"{fake.user_name()}{random.randint(100,999)}"
            if not password:
                password = ''.join(random.choices(
                    string.ascii_letters + string.digits + "!@#$%", k=12
                ))
            if not fullname and HAS_FAKER:
                fullname = fake.name()
            
            result['email'] = email
            result['username'] = username
            
            # Navigate to Instagram signup
            self.logger.info(f"Creating account: {username}")
            await worker.navigate("https://www.instagram.com/accounts/emailsignup/")
            await worker.wait(2000)
            
            # Fill form (using aria-labels for new Instagram layout)
            await worker.type_text('input[name="emailOrPhone"]', email)
            await worker.wait(500)
            
            await worker.type_text('input[name="fullName"]', fullname)
            await worker.wait(500)
            
            await worker.type_text('input[name="username"]', username)
            await worker.wait(500)
            
            await worker.type_text('input[name="password"]', password)
            await worker.wait(500)
            
            # Click signup button
            await worker.click("button[type='submit']")
            await worker.wait(3000)
            
            # Check for success (simplified)
            page_source = await worker.get_page_source()
            if "birthday" in page_source.lower() or "verification" in page_source.lower():
                result['success'] = True
                result['password'] = password
                result['fullname'] = fullname
                self.logger.info(f"Account creation initiated: {username}")
            else:
                result['error'] = "Signup may have failed - check screenshot"
            
            # Take screenshot
            await worker.screenshot(f"screenshots/{username}_signup.png")
            
        except Exception as e:
            result['error'] = str(e)
            self.logger.error(f"Account creation failed: {e}")
        
        return result
    
    async def batch_follow(self, target_username: str, 
                          num_follows: int = 10) -> List[Dict[str, Any]]:
        """
        Perform batch follow operations using multiple workers
        """
        results = []
        
        if not self.worker_orchestrator:
            return results
        
        # Create follow tasks
        tasks = []
        for i in range(num_follows):
            tasks.append({
                'type': 'custom',
                'callback': self._follow_user_callback,
                'params': {
                    'target': target_username,
                    'index': i
                }
            })
        
        # Run distributed
        results = await self.worker_orchestrator.run_tasks(tasks)
        return results
    
    async def _follow_user_callback(self, worker: BaseBrowserWorker, 
                                   params: Dict) -> Dict:
        """Callback for following a user"""
        target = params.get('target')
        
        try:
            await worker.navigate(f"https://www.instagram.com/{target}/")
            await worker.wait(2000)
            
            # Click follow button
            await worker.click("button:has-text('Follow')")
            await worker.wait(1000)
            
            return {'success': True, 'target': target}
        except Exception as e:
            return {'success': False, 'target': target, 'error': str(e)}
    
    def get_stats(self) -> Dict[str, Any]:
        """Get comprehensive engine statistics"""
        stats = {
            'initialized': self.initialized,
            'uptime_seconds': time.time() - self.start_time if self.start_time else 0,
        }
        
        if self.worker_orchestrator:
            stats['workers'] = self.worker_orchestrator.get_stats()
        
        if self.gpu_accelerator:
            stats['gpu'] = self.gpu_accelerator.get_device_info()
        
        if self.cache:
            stats['cache'] = self.cache.stats()
        
        stats['resources'] = self.resource_monitor.get_resources().__dict__
        
        return stats
    
    def print_stats(self) -> None:
        """Print formatted statistics"""
        stats = self.get_stats()
        
        print(f"\n{'=' * 60}")
        print("HIGH-PERFORMANCE BOT ENGINE STATISTICS")
        print(f"{'=' * 60}")
        print(f"Status: {'RUNNING' if stats['initialized'] else 'STOPPED'}")
        print(f"Uptime: {stats['uptime_seconds']:.1f}s")
        
        if 'workers' in stats:
            w = stats['workers']
            print(f"\nWorkers: {w['workers']}")
            print(f"Tasks Completed: {w['tasks_completed']}")
            print(f"Tasks Failed: {w['tasks_failed']}")
            print(f"Throughput: {w['tasks_per_second']:.1f} tasks/sec")
        
        if 'gpu' in stats:
            g = stats['gpu']
            print(f"\nGPU Available: {g['gpu_available']}")
            print(f"OpenVINO Device: {g['openvino_device']}")
        
        if 'cache' in stats:
            c = stats['cache']
            print(f"\nCache Hit Rate: {c['hit_rate']*100:.1f}%")
            print(f"Cache Size: {c['memory_size']}")
        
        print(f"{'=' * 60}\n")


# ============================================================
# CONVENIENCE FUNCTIONS AND MAIN
# ============================================================

async def quick_start(num_workers: int = None, 
                     headless: bool = True) -> HighPerformanceBotEngine:
    """
    Quick start helper for common use cases
    
    Usage:
        engine = await quick_start()
        # Use engine...
        await engine.shutdown()
    """
    engine = HighPerformanceBotEngine()
    await engine.initialize(
        num_browser_workers=num_workers,
        use_mixed_browsers=True,
        use_gpu=True,
        use_ai=True
    )
    return engine


def print_available_features() -> None:
    """Print available features based on installed libraries"""
    print("\n" + "=" * 70)
    print("HIGH-PERFORMANCE BOT ENGINE v3.0 - AVAILABLE FEATURES")
    print("=" * 70)
    
    print("\n[PHASE 1: Multi-Browser Support]")
    print(f"  Playwright (Chromium/Firefox/WebKit): {'✓' if HAS_PLAYWRIGHT else '✗'}")
    print(f"  Pyppeteer (Async Chrome):             {'✓' if HAS_PYPPETEER else '✗'}")
    print(f"  Selenium (Chrome/Firefox/Edge):       {'✓' if HAS_SELENIUM else '✗'}")
    print(f"  Undetected Chrome:                    {'✓' if HAS_UNDETECTED else '✗'}")
    print(f"  Nodriver (Async Undetected):          {'✓' if HAS_NODRIVER else '✗'}")
    print(f"  DrissionPage:                         {'✓' if HAS_DRISSIONPAGE else '✗'}")
    print(f"  Selenium-Wire:                        {'✓' if HAS_SELENIUM_WIRE else '✗'}")
    
    # Check for additional browsers
    if HAS_SELENIUM:
        browsers_found = []
        import os
        # Opera
        opera_paths = [r"C:\Program Files\Opera\launcher.exe", "/usr/bin/opera"]
        if any(os.path.exists(os.path.expandvars(p)) for p in opera_paths):
            browsers_found.append("Opera")
        # Brave
        brave_paths = [r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe", "/usr/bin/brave-browser"]
        if any(os.path.exists(os.path.expandvars(p)) for p in brave_paths):
            browsers_found.append("Brave")
        # Vivaldi
        vivaldi_paths = [r"C:\Program Files\Vivaldi\Application\vivaldi.exe", "/usr/bin/vivaldi"]
        if any(os.path.exists(os.path.expandvars(p)) for p in vivaldi_paths):
            browsers_found.append("Vivaldi")
        
        if browsers_found:
            print(f"  Additional Browsers Found:            {', '.join(browsers_found)}")
    
    print("\n[PHASE 2: CPU Parallelism]")
    print(f"  Ray (Distributed):     {'✓' if HAS_RAY else '✗'}")
    print(f"  Dask (Parallel):       {'✓' if HAS_DASK else '✗'}")
    print(f"  ProcessPoolExecutor:   ✓ (built-in)")
    print(f"  ThreadPoolExecutor:    ✓ (built-in)")
    
    print("\n[PHASE 3: GPU Acceleration]")
    print(f"  OpenVINO (Intel GPU):  {'✓' if HAS_OPENVINO else '✗'}")
    print(f"  PyOpenCL:              {'✓' if HAS_OPENCL else '✗'}")
    
    print("\n[PHASE 4: Async Network]")
    print(f"  httpx (HTTP/2):        {'✓' if HAS_HTTPX else '✗'}")
    print(f"  aiohttp:               {'✓' if HAS_AIOHTTP else '✗'}")
    print(f"  curl_cffi (TLS spoof): {'✓' if HAS_CURL_CFFI else '✗'}")
    print(f"  uvloop/winloop (fast loop): {'✓' if HAS_UVLOOP else '✗'}")
    
    print("\n[PHASE 5: Memory Optimization]")
    print(f"  diskcache:             {'✓' if HAS_DISKCACHE else '✗'}")
    print(f"  lru-dict (C):          {'✓' if HAS_LRU_DICT else '✗'}")
    print(f"  Object Pooling:        ✓ (built-in)")
    
    print("\n[PHASE 6: High-Perf Libraries (Rust/C)]")
    print(f"  orjson (10x JSON):     {'✓' if HAS_ORJSON else '✗'}")
    print(f"  selectolax (25x HTML): {'✓' if HAS_SELECTOLAX else '✗'}")
    print(f"  polars (100x pandas):  {'✓' if HAS_POLARS else '✗'}")
    
    print("\n[PHASE 7: AI/CAPTCHA Solving]")
    print(f"  ddddocr (CAPTCHA):     {'✓' if HAS_DDDDOCR else '✗'}")
    print(f"  EasyOCR (GPU):         {'✓' if HAS_EASYOCR else '✗'}")
    print(f"  PaddleOCR:             {'✓' if HAS_PADDLEOCR else '✗'}")
    print(f"  TrOCR (Transformers):  {'✓' if HAS_TRANSFORMERS else '✗'}")
    print(f"  Keras-OCR:             {'✓' if HAS_KERAS_OCR else '✗'}")
    print(f"  Tesseract:             {'✓' if HAS_TESSERACT else '✗'}")
    print(f"  YOLO (Object Det.):    {'✓' if HAS_ULTRALYTICS else '✗'}")
    print(f"  PyTorch:               {'✓' if HAS_TORCH else '✗'}")
    print(f"  ONNX Runtime:          {'✓' if HAS_ONNXRUNTIME else '✗'}")
    
    print("\n[System Monitoring]")
    print(f"  psutil:                {'✓' if HAS_PSUTIL else '✗'}")
    print(f"  GPUtil:                {'✓' if HAS_GPUTIL else '✗'}")
    
    # Summary
    total_features = 30
    available = sum([
        HAS_PLAYWRIGHT, HAS_PYPPETEER, HAS_SELENIUM, HAS_UNDETECTED, HAS_NODRIVER,
        HAS_DRISSIONPAGE, HAS_SELENIUM_WIRE,
        HAS_RAY, HAS_DASK, True, True,  # ProcessPool, ThreadPool always available
        HAS_OPENVINO, HAS_OPENCL,
        HAS_HTTPX, HAS_AIOHTTP, HAS_CURL_CFFI, HAS_UVLOOP,
        HAS_DISKCACHE, HAS_LRU_DICT, True,  # Object pooling always available
        HAS_ORJSON, HAS_SELECTOLAX, HAS_POLARS,
        HAS_DDDDOCR, HAS_EASYOCR, HAS_PADDLEOCR, HAS_TRANSFORMERS, HAS_KERAS_OCR,
        HAS_TESSERACT, HAS_ULTRALYTICS, HAS_TORCH, HAS_ONNXRUNTIME,
        HAS_PSUTIL, HAS_GPUTIL
    ])
    
    print(f"\n{'=' * 70}")
    print(f"TOTAL: {available}/{total_features} features available")
    print(f"{'=' * 70}\n")


async def demo() -> None:
    """Demo function showing engine capabilities"""
    print_available_features()
    
    print("\nStarting demo...")
    
    # Initialize engine
    engine = HighPerformanceBotEngine()
    
    try:
        # Initialize with 2 workers for demo
        await engine.initialize(
            num_browser_workers=2,
            use_mixed_browsers=True,
            use_gpu=True,
            use_ai=False  # Skip AI for faster demo
        )
        
        # Run some test tasks
        tasks = [
            {'type': 'navigate', 'url': 'https://www.instagram.com/'},
            {'type': 'screenshot', 'path': 'screenshots/demo_instagram.png'},
            {'type': 'get_source'},
        ]
        
        results = await engine.run_bot_tasks(tasks)
        
        print(f"\nCompleted {len(results)} tasks")
        for i, r in enumerate(results):
            print(f"  Task {i+1}: {'✓' if r.get('success') else '✗'}")
        
        # Print stats
        engine.print_stats()
        
    finally:
        await engine.shutdown()
    
    print("Demo complete!")


# Main entry point
if __name__ == "__main__":
    # Setup uvloop/winloop for better async performance (Linux/Mac/Windows)
    if HAS_UVLOOP:
        uvloop.install()
        print("Using uvloop/winloop for enhanced async performance")
    
    # Create screenshots directory
    os.makedirs("screenshots", exist_ok=True)
    os.makedirs(".cache/bot_engine", exist_ok=True)
    
    # Run demo
    asyncio.run(demo())


