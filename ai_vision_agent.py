"""
AI Vision Agent for Instagram Bot
==================================
An autonomous AI agent that uses computer vision and LLMs to understand
and interact with web pages intelligently.

Features:
- Local OCR detection (EasyOCR/Tesseract)
- Vision API fallback (GPT-4V/Gemini)
- Autonomous decision making
- Element detection and interaction

Requirements:
    pip install easyocr opencv-python pillow numpy torch torchvision
    pip install openai google-generativeai
    pip install pytesseract  # Also need Tesseract installed
"""

import os
import io
import re
import time
import json
import base64
import logging
from typing import Dict, List, Optional, Tuple, Any, Union
from dataclasses import dataclass, field
from enum import Enum
from PIL import Image
import numpy as np

# Selenium imports
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("AIVisionAgent")


class PageState(Enum):
    """Detected page states"""
    UNKNOWN = "unknown"
    SIGNUP_FORM = "signup_form"
    BIRTHDAY_SELECTION = "birthday_selection"
    VERIFICATION_CODE = "verification_code"
    HUMAN_VERIFICATION = "human_verification"
    CAPTCHA = "captcha"
    SUCCESS = "success"
    ERROR = "error"
    LOGIN_PAGE = "login_page"
    PROFILE_SETUP = "profile_setup"


class ActionType(Enum):
    """Types of actions the agent can take"""
    CLICK = "click"
    TYPE = "type"
    SELECT = "select"
    SCROLL = "scroll"
    WAIT = "wait"
    SCREENSHOT = "screenshot"
    NAVIGATE = "navigate"
    NONE = "none"


@dataclass
class DetectedElement:
    """Represents a detected UI element"""
    element_type: str  # button, input, dropdown, text, etc.
    text: str
    confidence: float
    bbox: Tuple[int, int, int, int]  # x1, y1, x2, y2
    center: Tuple[int, int]
    attributes: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentAction:
    """Represents an action the agent decides to take"""
    action_type: ActionType
    target: Optional[DetectedElement] = None
    value: Optional[str] = None
    coordinates: Optional[Tuple[int, int]] = None
    reasoning: str = ""
    confidence: float = 0.0


@dataclass
class PageAnalysis:
    """Complete analysis of a page"""
    state: PageState
    elements: List[DetectedElement]
    text_content: str
    suggested_actions: List[AgentAction]
    raw_ocr: str = ""
    ai_description: str = ""
    confidence: float = 0.0


class LocalVisionProcessor:
    """
    Local vision processing using OCR and OpenCV.
    Fast, privacy-preserving, no API costs.
    """
    
    def __init__(self):
        self.ocr_engine = None
        self.tesseract_available = False
        self.easyocr_available = False
        self._init_ocr()
    
    def _init_ocr(self):
        """Initialize OCR engines"""
        # Try EasyOCR first (better accuracy)
        try:
            import easyocr
            self.ocr_engine = easyocr.Reader(['en'], gpu=True)
            self.easyocr_available = True
            logger.info("EasyOCR initialized successfully (GPU enabled)")
        except Exception as e:
            try:
                import easyocr
                self.ocr_engine = easyocr.Reader(['en'], gpu=False)
                self.easyocr_available = True
                logger.info("EasyOCR initialized (CPU mode)")
            except Exception as e2:
                logger.warning(f"EasyOCR not available: {e2}")
        
        # Try Tesseract as fallback
        try:
            import pytesseract
            # Test if tesseract is installed
            pytesseract.get_tesseract_version()
            self.tesseract_available = True
            logger.info("Tesseract OCR available")
        except Exception as e:
            logger.warning(f"Tesseract not available: {e}")
    
    def extract_text(self, image: Image.Image) -> Tuple[str, List[Dict]]:
        """
        Extract text from image using available OCR engine.
        Returns (full_text, list of {text, bbox, confidence})
        """
        img_array = np.array(image)
        
        if self.easyocr_available:
            return self._extract_with_easyocr(img_array)
        elif self.tesseract_available:
            return self._extract_with_tesseract(img_array)
        else:
            logger.error("No OCR engine available!")
            return "", []
    
    def _extract_with_easyocr(self, img_array: np.ndarray) -> Tuple[str, List[Dict]]:
        """Extract text using EasyOCR"""
        try:
            results = self.ocr_engine.readtext(img_array)
            
            text_items = []
            full_text_parts = []
            
            for (bbox, text, conf) in results:
                # bbox is [[x1,y1], [x2,y1], [x2,y2], [x1,y2]]
                x1 = int(min(p[0] for p in bbox))
                y1 = int(min(p[1] for p in bbox))
                x2 = int(max(p[0] for p in bbox))
                y2 = int(max(p[1] for p in bbox))
                
                text_items.append({
                    'text': text,
                    'bbox': (x1, y1, x2, y2),
                    'confidence': conf,
                    'center': ((x1 + x2) // 2, (y1 + y2) // 2)
                })
                full_text_parts.append(text)
            
            return ' '.join(full_text_parts), text_items
            
        except Exception as e:
            logger.error(f"EasyOCR extraction failed: {e}")
            return "", []
    
    def _extract_with_tesseract(self, img_array: np.ndarray) -> Tuple[str, List[Dict]]:
        """Extract text using Tesseract"""
        try:
            import pytesseract
            from PIL import Image
            
            # Convert to PIL Image if needed
            if isinstance(img_array, np.ndarray):
                image = Image.fromarray(img_array)
            else:
                image = img_array
            
            # Get detailed data
            data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            text_items = []
            full_text_parts = []
            
            n_boxes = len(data['text'])
            for i in range(n_boxes):
                text = data['text'][i].strip()
                conf = int(data['conf'][i])
                
                if text and conf > 30:  # Filter low confidence
                    x = data['left'][i]
                    y = data['top'][i]
                    w = data['width'][i]
                    h = data['height'][i]
                    
                    text_items.append({
                        'text': text,
                        'bbox': (x, y, x + w, y + h),
                        'confidence': conf / 100.0,
                        'center': (x + w // 2, y + h // 2)
                    })
                    full_text_parts.append(text)
            
            return ' '.join(full_text_parts), text_items
            
        except Exception as e:
            logger.error(f"Tesseract extraction failed: {e}")
            return "", []
    
    def detect_ui_elements(self, image: Image.Image) -> List[DetectedElement]:
        """
        Detect UI elements using computer vision techniques.
        Identifies buttons, input fields, dropdowns, etc.
        """
        import cv2
        
        img_array = np.array(image)
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        elements = []
        
        # Detect rectangles (potential buttons/inputs)
        edges = cv2.Canny(gray, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            
            # Filter by size (reasonable UI element sizes)
            if w > 50 and h > 20 and w < image.width * 0.9 and h < image.height * 0.5:
                aspect_ratio = w / h
                
                # Classify element type based on shape
                if 2 < aspect_ratio < 10 and h < 60:
                    element_type = "input"
                elif 1.5 < aspect_ratio < 5 and h < 80:
                    element_type = "button"
                elif aspect_ratio < 1.5:
                    element_type = "dropdown"
                else:
                    element_type = "unknown"
                
                elements.append(DetectedElement(
                    element_type=element_type,
                    text="",
                    confidence=0.5,
                    bbox=(x, y, x + w, y + h),
                    center=(x + w // 2, y + h // 2)
                ))
        
        return elements


class VisionAPIProcessor:
    """
    Vision API processor for complex analysis.
    Supports OpenAI GPT-4V and Google Gemini.
    """
    
    def __init__(self, openai_key: Optional[str] = None, gemini_key: Optional[str] = None):
        self.openai_key = openai_key or os.getenv('OPENAI_API_KEY')
        self.gemini_key = gemini_key or os.getenv('GOOGLE_API_KEY') or os.getenv('GEMINI_API_KEY')
        
        self.openai_available = False
        self.gemini_available = False
        
        self._init_apis()
    
    def _init_apis(self):
        """Initialize API clients"""
        if self.openai_key:
            try:
                import openai
                self.openai_client = openai.OpenAI(api_key=self.openai_key)
                self.openai_available = True
                logger.info("OpenAI GPT-4V API available")
            except Exception as e:
                logger.warning(f"OpenAI API not available: {e}")
        
        if self.gemini_key:
            try:
                import google.generativeai as genai
                genai.configure(api_key=self.gemini_key)
                self.gemini_model = genai.GenerativeModel('gemini-1.5-flash')
                self.gemini_available = True
                logger.info("Google Gemini Vision API available")
            except Exception as e:
                logger.warning(f"Gemini API not available: {e}")
    
    def _image_to_base64(self, image: Image.Image) -> str:
        """Convert PIL Image to base64 string"""
        buffer = io.BytesIO()
        image.save(buffer, format='PNG')
        return base64.b64encode(buffer.getvalue()).decode('utf-8')
    
    def analyze_with_gpt4v(self, image: Image.Image, prompt: str) -> str:
        """Analyze image using GPT-4 Vision"""
        if not self.openai_available:
            raise RuntimeError("OpenAI API not available")
        
        base64_image = self._image_to_base64(image)
        
        response = self.openai_client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/png;base64,{base64_image}",
                                "detail": "high"
                            }
                        }
                    ]
                }
            ],
            max_tokens=1500
        )
        
        return response.choices[0].message.content
    
    def analyze_with_gemini(self, image: Image.Image, prompt: str) -> str:
        """Analyze image using Google Gemini"""
        if not self.gemini_available:
            raise RuntimeError("Gemini API not available")
        
        response = self.gemini_model.generate_content([prompt, image])
        return response.text
    
    def analyze_page(self, image: Image.Image, context: str = "") -> str:
        """
        Analyze page using best available API.
        Returns structured JSON response.
        """
        prompt = f"""Analyze this Instagram signup/verification page screenshot.

Context: {context}

Identify and return a JSON object with:
{{
    "page_type": "signup_form|verification_code|birthday_selection|human_verification|captcha|success|error|unknown",
    "visible_elements": [
        {{"type": "button|input|dropdown|text|checkbox", "label": "text on element", "state": "enabled|disabled|filled|empty", "position": "top|middle|bottom"}}
    ],
    "current_state": "description of current page state",
    "required_action": "what action needs to be taken next",
    "action_target": "specific element to interact with",
    "action_value": "value to enter if applicable (null otherwise)",
    "confidence": 0.0-1.0
}}

Be specific about button text, input field labels, and any error messages visible."""

        try:
            if self.openai_available:
                return self.analyze_with_gpt4v(image, prompt)
            elif self.gemini_available:
                return self.analyze_with_gemini(image, prompt)
            else:
                return '{"error": "No vision API available"}'
        except Exception as e:
            logger.error(f"Vision API analysis failed: {e}")
            return f'{{"error": "{str(e)}"}}'


class AIVisionAgent:
    """
    Autonomous AI Vision Agent for Instagram automation.
    
    This agent:
    1. Takes screenshots of the current page
    2. Analyzes them using local OCR + Vision APIs
    3. Decides what action to take
    4. Executes the action
    5. Verifies the result
    """
    
    def __init__(
        self,
        driver: WebDriver,
        openai_key: Optional[str] = None,
        gemini_key: Optional[str] = None,
        use_local_first: bool = True,
        max_retries: int = 3,
        action_delay: float = 0.5
    ):
        self.driver = driver
        self.use_local_first = use_local_first
        self.max_retries = max_retries
        self.action_delay = action_delay
        
        # Initialize processors
        self.local_processor = LocalVisionProcessor()
        self.api_processor = VisionAPIProcessor(openai_key, gemini_key)
        
        # State tracking
        self.current_state = PageState.UNKNOWN
        self.action_history: List[AgentAction] = []
        self.screenshot_history: List[Image.Image] = []
        
        # Form data storage
        self.form_data: Dict[str, str] = {}
        
        logger.info("AI Vision Agent initialized")
        logger.info(f"  Local OCR: EasyOCR={self.local_processor.easyocr_available}, Tesseract={self.local_processor.tesseract_available}")
        logger.info(f"  Vision APIs: OpenAI={self.api_processor.openai_available}, Gemini={self.api_processor.gemini_available}")
    
    def set_form_data(self, data: Dict[str, str]):
        """Set form data to be used when filling forms"""
        self.form_data = data
        logger.info(f"Form data set: {list(data.keys())}")
    
    def take_screenshot(self) -> Image.Image:
        """Capture current page screenshot"""
        screenshot_bytes = self.driver.get_screenshot_as_png()
        image = Image.open(io.BytesIO(screenshot_bytes))
        self.screenshot_history.append(image)
        
        # Keep only last 10 screenshots
        if len(self.screenshot_history) > 10:
            self.screenshot_history = self.screenshot_history[-10:]
        
        return image
    
    def analyze_page(self, use_api_fallback: bool = True) -> PageAnalysis:
        """
        Analyze the current page state.
        
        1. Take screenshot
        2. Run local OCR
        3. Detect UI elements
        4. Classify page state
        5. Optionally use API for complex analysis
        """
        logger.info("Analyzing page...")
        
        # Take screenshot
        screenshot = self.take_screenshot()
        
        # Local OCR extraction
        ocr_text, text_items = self.local_processor.extract_text(screenshot)
        logger.info(f"OCR extracted {len(text_items)} text regions")
        
        # Detect UI elements
        ui_elements = self.local_processor.detect_ui_elements(screenshot)
        logger.info(f"Detected {len(ui_elements)} UI elements")
        
        # Combine text items with UI elements
        detected_elements = self._merge_text_and_elements(text_items, ui_elements)
        
        # Classify page state based on local analysis
        state, confidence = self._classify_page_state(ocr_text, detected_elements)
        logger.info(f"Local classification: {state.value} (confidence: {confidence:.2f})")
        
        # If confidence is low and APIs are available, use them
        ai_description = ""
        if use_api_fallback and confidence < 0.7:
            if self.api_processor.openai_available or self.api_processor.gemini_available:
                logger.info("Low confidence, using Vision API for better analysis...")
                try:
                    api_result = self.api_processor.analyze_page(
                        screenshot, 
                        context=f"Current OCR text: {ocr_text[:500]}"
                    )
                    ai_description = api_result
                    
                    # Parse API response to update state
                    state, confidence = self._parse_api_response(api_result, state)
                    logger.info(f"API classification: {state.value} (confidence: {confidence:.2f})")
                except Exception as e:
                    logger.warning(f"API analysis failed: {e}")
        
        # Generate suggested actions
        suggested_actions = self._generate_actions(state, detected_elements, ocr_text)
        
        self.current_state = state
        
        return PageAnalysis(
            state=state,
            elements=detected_elements,
            text_content=ocr_text,
            suggested_actions=suggested_actions,
            raw_ocr=ocr_text,
            ai_description=ai_description,
            confidence=confidence
        )
    
    def _merge_text_and_elements(
        self, 
        text_items: List[Dict], 
        ui_elements: List[DetectedElement]
    ) -> List[DetectedElement]:
        """Merge OCR text results with detected UI elements"""
        elements = []
        
        # Convert text items to DetectedElements
        for item in text_items:
            elements.append(DetectedElement(
                element_type="text",
                text=item['text'],
                confidence=item['confidence'],
                bbox=item['bbox'],
                center=item['center']
            ))
        
        # Add UI elements (they might overlap with text)
        for elem in ui_elements:
            # Try to find text that belongs to this element
            for text_item in text_items:
                if self._bbox_overlap(elem.bbox, text_item['bbox']):
                    elem.text = text_item['text']
                    break
            elements.append(elem)
        
        return elements
    
    def _bbox_overlap(self, bbox1: Tuple, bbox2: Tuple) -> bool:
        """Check if two bounding boxes overlap"""
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2
        
        return not (x2_1 < x1_2 or x2_2 < x1_1 or y2_1 < y1_2 or y2_2 < y1_1)
    
    def _classify_page_state(
        self, 
        ocr_text: str, 
        elements: List[DetectedElement]
    ) -> Tuple[PageState, float]:
        """Classify page state based on OCR text and detected elements"""
        text_lower = ocr_text.lower()
        
        # Define patterns for each state
        patterns = {
            PageState.SIGNUP_FORM: [
                ('sign up', 0.9),
                ('create account', 0.9),
                ('email', 0.5),
                ('password', 0.5),
                ('username', 0.5),
                ('full name', 0.5),
                ('mobile number', 0.5),
            ],
            PageState.BIRTHDAY_SELECTION: [
                ('birthday', 0.9),
                ('date of birth', 0.9),
                ('month', 0.6),
                ('day', 0.5),
                ('year', 0.5),
            ],
            PageState.VERIFICATION_CODE: [
                ('verification code', 0.95),
                ('confirmation code', 0.95),
                ('enter the code', 0.9),
                ('we sent', 0.7),
                ('digit code', 0.9),
                ('check your email', 0.8),
            ],
            PageState.HUMAN_VERIFICATION: [
                ('verify you\'re human', 0.95),
                ('security check', 0.9),
                ('confirm it\'s you', 0.9),
                ('suspicious', 0.7),
                ('robot', 0.7),
            ],
            PageState.CAPTCHA: [
                ('captcha', 0.95),
                ('select all', 0.7),
                ('i\'m not a robot', 0.9),
                ('recaptcha', 0.95),
            ],
            PageState.SUCCESS: [
                ('welcome', 0.8),
                ('profile', 0.5),
                ('save your login', 0.9),
                ('turn on notifications', 0.9),
                ('add a photo', 0.8),
                ('suggested for you', 0.8),
            ],
            PageState.ERROR: [
                ('error', 0.7),
                ('something went wrong', 0.9),
                ('try again', 0.6),
                ('couldn\'t', 0.5),
                ('invalid', 0.7),
            ],
            PageState.LOGIN_PAGE: [
                ('log in', 0.9),
                ('forgot password', 0.8),
                ('don\'t have an account', 0.8),
            ],
        }
        
        scores = {state: 0.0 for state in PageState}
        
        for state, keywords in patterns.items():
            for keyword, weight in keywords:
                if keyword in text_lower:
                    scores[state] += weight
        
        # Get best match
        best_state = max(scores, key=scores.get)
        best_score = scores[best_state]
        
        # Normalize confidence
        confidence = min(best_score / 3.0, 1.0)  # Max 3 points = 100% confidence
        
        if confidence < 0.3:
            return PageState.UNKNOWN, confidence
        
        return best_state, confidence
    
    def _parse_api_response(
        self, 
        response: str, 
        fallback_state: PageState
    ) -> Tuple[PageState, float]:
        """Parse API response to extract state classification"""
        try:
            # Try to extract JSON from response
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                data = json.loads(json_match.group())
                
                page_type = data.get('page_type', '').lower()
                confidence = float(data.get('confidence', 0.5))
                
                state_mapping = {
                    'signup_form': PageState.SIGNUP_FORM,
                    'signup': PageState.SIGNUP_FORM,
                    'verification_code': PageState.VERIFICATION_CODE,
                    'verification': PageState.VERIFICATION_CODE,
                    'birthday_selection': PageState.BIRTHDAY_SELECTION,
                    'birthday': PageState.BIRTHDAY_SELECTION,
                    'human_verification': PageState.HUMAN_VERIFICATION,
                    'captcha': PageState.CAPTCHA,
                    'success': PageState.SUCCESS,
                    'error': PageState.ERROR,
                    'login': PageState.LOGIN_PAGE,
                }
                
                return state_mapping.get(page_type, fallback_state), confidence
        except Exception as e:
            logger.debug(f"Failed to parse API response: {e}")
        
        return fallback_state, 0.5
    
    def _generate_actions(
        self, 
        state: PageState, 
        elements: List[DetectedElement],
        ocr_text: str
    ) -> List[AgentAction]:
        """Generate suggested actions based on page state"""
        actions = []
        
        if state == PageState.SIGNUP_FORM:
            # Look for input fields to fill
            for elem in elements:
                text_lower = elem.text.lower()
                
                if 'email' in text_lower or 'phone' in text_lower:
                    actions.append(AgentAction(
                        action_type=ActionType.TYPE,
                        target=elem,
                        value=self.form_data.get('email', ''),
                        reasoning="Fill email/phone field",
                        confidence=0.8
                    ))
                elif 'password' in text_lower:
                    actions.append(AgentAction(
                        action_type=ActionType.TYPE,
                        target=elem,
                        value=self.form_data.get('password', ''),
                        reasoning="Fill password field",
                        confidence=0.8
                    ))
                elif 'name' in text_lower and 'user' not in text_lower:
                    actions.append(AgentAction(
                        action_type=ActionType.TYPE,
                        target=elem,
                        value=self.form_data.get('fullname', ''),
                        reasoning="Fill full name field",
                        confidence=0.8
                    ))
                elif 'username' in text_lower:
                    actions.append(AgentAction(
                        action_type=ActionType.TYPE,
                        target=elem,
                        value=self.form_data.get('username', ''),
                        reasoning="Fill username field",
                        confidence=0.8
                    ))
            
            # Look for submit button
            for elem in elements:
                if elem.element_type == 'button' or 'sign up' in elem.text.lower() or 'next' in elem.text.lower():
                    actions.append(AgentAction(
                        action_type=ActionType.CLICK,
                        target=elem,
                        reasoning="Click submit/sign up button",
                        confidence=0.7
                    ))
        
        elif state == PageState.BIRTHDAY_SELECTION:
            # Look for dropdown elements
            for elem in elements:
                text_lower = elem.text.lower()
                if 'month' in text_lower:
                    actions.append(AgentAction(
                        action_type=ActionType.SELECT,
                        target=elem,
                        value=self.form_data.get('birth_month', 'January'),
                        reasoning="Select birth month",
                        confidence=0.8
                    ))
                elif 'day' in text_lower:
                    actions.append(AgentAction(
                        action_type=ActionType.SELECT,
                        target=elem,
                        value=self.form_data.get('birth_day', '15'),
                        reasoning="Select birth day",
                        confidence=0.8
                    ))
                elif 'year' in text_lower:
                    actions.append(AgentAction(
                        action_type=ActionType.SELECT,
                        target=elem,
                        value=self.form_data.get('birth_year', '1995'),
                        reasoning="Select birth year",
                        confidence=0.8
                    ))
        
        elif state == PageState.VERIFICATION_CODE:
            actions.append(AgentAction(
                action_type=ActionType.TYPE,
                value=self.form_data.get('verification_code', ''),
                reasoning="Enter verification code",
                confidence=0.9
            ))
            
            # Look for continue/next button
            for elem in elements:
                if any(kw in elem.text.lower() for kw in ['continue', 'next', 'verify', 'confirm']):
                    actions.append(AgentAction(
                        action_type=ActionType.CLICK,
                        target=elem,
                        reasoning="Click continue/verify button",
                        confidence=0.8
                    ))
        
        elif state == PageState.HUMAN_VERIFICATION:
            # Look for continue button
            for elem in elements:
                if any(kw in elem.text.lower() for kw in ['continue', 'verify', 'confirm', 'next']):
                    actions.append(AgentAction(
                        action_type=ActionType.CLICK,
                        target=elem,
                        reasoning="Click continue on human verification",
                        confidence=0.9
                    ))
        
        elif state == PageState.SUCCESS:
            # Look for skip/continue buttons
            for elem in elements:
                if any(kw in elem.text.lower() for kw in ['skip', 'not now', 'continue', 'next']):
                    actions.append(AgentAction(
                        action_type=ActionType.CLICK,
                        target=elem,
                        reasoning="Skip/continue past success page",
                        confidence=0.7
                    ))
        
        return actions
    
    def execute_action(self, action: AgentAction) -> bool:
        """Execute a single action"""
        logger.info(f"Executing action: {action.action_type.value} - {action.reasoning}")
        
        try:
            if action.action_type == ActionType.CLICK:
                return self._execute_click(action)
            elif action.action_type == ActionType.TYPE:
                return self._execute_type(action)
            elif action.action_type == ActionType.SELECT:
                return self._execute_select(action)
            elif action.action_type == ActionType.SCROLL:
                return self._execute_scroll(action)
            elif action.action_type == ActionType.WAIT:
                time.sleep(action.value if action.value else 1)
                return True
            else:
                logger.warning(f"Unknown action type: {action.action_type}")
                return False
        except Exception as e:
            logger.error(f"Action execution failed: {e}")
            return False
        finally:
            self.action_history.append(action)
            time.sleep(self.action_delay)
    
    def _execute_click(self, action: AgentAction) -> bool:
        """Execute click action"""
        if action.coordinates:
            # Click at specific coordinates
            from selenium.webdriver.common.action_chains import ActionChains
            ac = ActionChains(self.driver)
            ac.move_by_offset(action.coordinates[0], action.coordinates[1]).click().perform()
            ac.reset_actions()
            return True
        
        if action.target:
            # Try to find element by text
            text_to_find = action.target.text
            
            # Try multiple strategies
            strategies = [
                (By.XPATH, f"//*[contains(text(), '{text_to_find}')]"),
                (By.XPATH, f"//button[contains(., '{text_to_find}')]"),
                (By.XPATH, f"//div[@role='button'][contains(., '{text_to_find}')]"),
                (By.CSS_SELECTOR, f"button"),
            ]
            
            for by, selector in strategies:
                try:
                    elements = self.driver.find_elements(by, selector)
                    for elem in elements:
                        if elem.is_displayed() and (not text_to_find or text_to_find.lower() in elem.text.lower()):
                            elem.click()
                            logger.info(f"Clicked element: '{elem.text[:30] if elem.text else 'no text'}'")
                            return True
                except:
                    continue
            
            # Fallback: click at detected coordinates
            if action.target.center:
                from selenium.webdriver.common.action_chains import ActionChains
                body = self.driver.find_element(By.TAG_NAME, 'body')
                ac = ActionChains(self.driver)
                ac.move_to_element_with_offset(body, action.target.center[0], action.target.center[1]).click().perform()
                return True
        
        return False
    
    def _execute_type(self, action: AgentAction) -> bool:
        """Execute type action"""
        if not action.value:
            logger.warning("No value to type")
            return False
        
        # Find input element
        if action.target and action.target.text:
            label_text = action.target.text.lower()
            
            # Try to find input by label or placeholder
            strategies = [
                (By.XPATH, f"//input[@aria-label[contains(translate(., 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), '{label_text}')]]"),
                (By.XPATH, f"//input[contains(@placeholder, '{label_text}')]"),
                (By.XPATH, f"//label[contains(., '{action.target.text}')]/following::input[1]"),
                (By.CSS_SELECTOR, "input[type='text'], input[type='email'], input[type='password']"),
            ]
            
            for by, selector in strategies:
                try:
                    elements = self.driver.find_elements(by, selector)
                    for elem in elements:
                        if elem.is_displayed():
                            elem.clear()
                            elem.send_keys(action.value)
                            logger.info(f"Typed into field: '{action.value[:20]}...'")
                            return True
                except:
                    continue
        
        # Fallback: find any visible input
        try:
            inputs = self.driver.find_elements(By.CSS_SELECTOR, "input:not([type='hidden'])")
            for inp in inputs:
                if inp.is_displayed() and inp.is_enabled():
                    inp.clear()
                    inp.send_keys(action.value)
                    return True
        except:
            pass
        
        return False
    
    def _execute_select(self, action: AgentAction) -> bool:
        """Execute select action (for dropdowns)"""
        if not action.value:
            return False
        
        # For Instagram's custom dropdowns (combobox)
        if action.target:
            # Click the dropdown
            self._execute_click(AgentAction(
                action_type=ActionType.CLICK,
                target=action.target,
                reasoning="Open dropdown"
            ))
            time.sleep(0.5)
            
            # Find and click the option
            try:
                options = self.driver.find_elements(By.CSS_SELECTOR, "[role='option'], [role='listbox'] span")
                for opt in options:
                    if opt.is_displayed() and action.value.lower() in opt.text.lower():
                        opt.click()
                        logger.info(f"Selected option: '{action.value}'")
                        return True
            except:
                pass
        
        return False
    
    def _execute_scroll(self, action: AgentAction) -> bool:
        """Execute scroll action"""
        try:
            if action.value == 'down':
                self.driver.execute_script("window.scrollBy(0, 300);")
            elif action.value == 'up':
                self.driver.execute_script("window.scrollBy(0, -300);")
            return True
        except:
            return False
    
    def run_autonomous(
        self, 
        max_iterations: int = 20,
        goal: str = "complete_signup"
    ) -> bool:
        """
        Run the agent autonomously until goal is achieved or max iterations reached.
        
        Goals:
        - complete_signup: Complete the Instagram signup process
        - reach_verification: Get to verification code entry
        - reach_success: Complete entire flow including verification
        """
        logger.info(f"Starting autonomous run - Goal: {goal}, Max iterations: {max_iterations}")
        
        for iteration in range(max_iterations):
            logger.info(f"\n{'='*50}")
            logger.info(f"ITERATION {iteration + 1}/{max_iterations}")
            logger.info(f"{'='*50}")
            
            # Analyze current page
            analysis = self.analyze_page()
            logger.info(f"Page state: {analysis.state.value}")
            logger.info(f"Confidence: {analysis.confidence:.2f}")
            logger.info(f"Detected {len(analysis.elements)} elements")
            logger.info(f"Suggested actions: {len(analysis.suggested_actions)}")
            
            # Check if goal achieved
            if self._goal_achieved(goal, analysis.state):
                logger.info(f"🎉 Goal '{goal}' achieved!")
                return True
            
            # Check for terminal states
            if analysis.state == PageState.ERROR:
                logger.error("Encountered error state")
                return False
            
            if analysis.state == PageState.CAPTCHA:
                logger.warning("Captcha detected - cannot proceed automatically")
                return False
            
            # Execute suggested actions
            if analysis.suggested_actions:
                # Sort by confidence and execute best action
                best_action = max(analysis.suggested_actions, key=lambda a: a.confidence)
                logger.info(f"Best action: {best_action.action_type.value} - {best_action.reasoning}")
                
                success = self.execute_action(best_action)
                if success:
                    logger.info("✓ Action executed successfully")
                else:
                    logger.warning("✗ Action failed, trying next...")
                    # Try other actions
                    for action in analysis.suggested_actions:
                        if action != best_action:
                            if self.execute_action(action):
                                break
            else:
                logger.warning("No suggested actions, waiting...")
                time.sleep(2)
            
            # Wait for page to update
            time.sleep(1)
        
        logger.warning(f"Max iterations ({max_iterations}) reached without achieving goal")
        return False
    
    def _goal_achieved(self, goal: str, state: PageState) -> bool:
        """Check if the specified goal has been achieved"""
        if goal == "complete_signup":
            return state == PageState.VERIFICATION_CODE
        elif goal == "reach_verification":
            return state == PageState.VERIFICATION_CODE
        elif goal == "reach_success":
            return state == PageState.SUCCESS
        return False


# Convenience function to create agent
def create_agent(
    driver: WebDriver,
    form_data: Optional[Dict[str, str]] = None,
    **kwargs
) -> AIVisionAgent:
    """Create and configure an AI Vision Agent"""
    agent = AIVisionAgent(driver, **kwargs)
    if form_data:
        agent.set_form_data(form_data)
    return agent


# Example usage
if __name__ == "__main__":
    print("AI Vision Agent Module")
    print("=" * 50)
    print("\nThis module provides an autonomous AI agent for Instagram automation.")
    print("\nUsage:")
    print("  from ai_vision_agent import AIVisionAgent, create_agent")
    print("  ")
    print("  agent = create_agent(driver, form_data={")
    print("      'email': 'test@example.com',")
    print("      'password': 'securepassword',")
    print("      'username': 'testuser',")
    print("      'fullname': 'Test User',")
    print("  })")
    print("  ")
    print("  success = agent.run_autonomous(goal='complete_signup')")
    print("\nRequired packages:")
    print("  pip install easyocr opencv-python pillow numpy")
    print("  pip install openai google-generativeai  # For API fallback")
