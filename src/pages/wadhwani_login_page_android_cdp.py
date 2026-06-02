"""
Wadhwani Login Page Object for Android CDP

This module contains the Android CDP-compatible page object for the Wadhwani Biz AI login page,
providing methods to interact with login elements and functionality on Android Chrome via CDP.
"""

import sys
import os
import time
from loguru import logger

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from src.core.android_cdp_base_test import AndroidCDPBaseTest
from src.core.android_cdp_manager import AndroidCDPManager
from src.utils.adb_utils import ADBUtils
from src.pages.selectors import LoginPageSelectors, ChatbotSelectors, TabSelectors


class WadhwaniLoginPageAndroidCDP:
    """Android CDP-compatible page object for Wadhwani Biz AI login page."""

    URL = "https://dev.wadhwanibiz.ai/en/login"

    def __init__(self, android_cdp_test_instance: AndroidCDPBaseTest):
        self.test_instance = android_cdp_test_instance
        self.device_id = android_cdp_test_instance.device_id
        self._ensure_page_object()
        logger.info("WadhwaniLoginPageAndroidCDP initialized")
    
    def _ensure_page_object(self):
        """Ensure we have a proper Playwright page object for DOM interactions."""
        manager = AndroidCDPManager._instance
        if not manager or not manager.is_initialized():
            logger.error("AndroidCDPManager not initialized")
            return
        
        self.browser = manager._browser
        if not self.browser:
            logger.error("Browser not available")
            return
        
        self.context = self.browser.contexts[0] if self.browser.contexts else self.browser.new_context()
        self.page = self.context.pages[0] if self.context.pages else self.context.new_page()
        logger.info("Playwright page object initialized")

    def navigate_to_login_page(self):
        """Navigate to the Wadhwani login page using Playwright."""
        logger.info(f"Navigating to login page: {self.URL}")
        if self.page:
            self.page.goto(self.URL)
            self.page.wait_for_load_state("domcontentloaded")
        else:
            self._navigate_via_adb()
        
        time.sleep(3)
        self.take_screenshot("login_loaded")

    def check_login_state(self) -> bool:
        """Check if user is already logged in."""
        if not self.page:
            return False
        
        if "login" in self.page.url.lower():
            return False
        
        logged_in_indicators = [".venture-box", ".user-menu", ".logout-button", ".dashboard", "[data-testid*='user']"]
        for indicator in logged_in_indicators:
            element = self.page.query_selector(indicator)
            if element and element.is_visible():
                return True
        
        login_form_selectors = ["input[type='tel']", "input[name*='phone']", ".login-form"]
        for selector in login_form_selectors:
            element = self.page.query_selector(selector)
            if element and element.is_visible():
                return False
        
        return True

    def ensure_logged_in(self, phone_number: str = "9036722762", otp: str = "1234"):
        """Ensure user is logged in, performing login if needed."""
        if self.check_login_state():
            logger.info("User already logged in")
            return True
        
        self.perform_complete_login_with_otp(phone_number, otp)
        logger.info("Login completed")
        return True
    
    def _navigate_via_adb(self):
        """Navigate using ADB commands as fallback."""
        ADBUtils.execute_adb_command(["shell", "pm", "clear", "com.android.chrome"], device_id=self.device_id, timeout=10)
        time.sleep(2)
        
        success = ADBUtils.start_chrome_with_debugging(
            package="com.android.chrome",
            port=9222,
            device_id=self.device_id,
            additional_args=["--disable-fre", "--no-first-run", "--disable-default-apps"],
            url=self.URL
        )
        
        if not success:
            raise Exception("Failed to start Chrome with debugging")
        
        time.sleep(8)

    def enter_phone_number(self, phone_number: str):
        """Enter phone number in the phone number input field."""
        logger.info(f"Entering phone number: {phone_number}")
        if self.page:
            self.page.fill(LoginPageSelectors.PHONE_NUMBER_INPUT, phone_number)
            time.sleep(1)
        self.take_screenshot(f"phone_number_entered_{phone_number}")

    def agree_to_terms_and_conditions(self):
        """Check the terms and conditions checkbox."""
        logger.info("Agreeing to terms and conditions")
        if self.page:
            self.page.click(LoginPageSelectors.TERMS_CHECKBOX)
            time.sleep(1)
        self.take_screenshot("terms_checkbox_checked")

    def click_send_otp_button(self):
        """Click the send OTP button."""
        logger.info("Clicking send OTP button")
        if self.page:
            self.page.click(LoginPageSelectors.SEND_OTP_BUTTON)
        else:
            ADBUtils.execute_adb_command(["shell", "input", "tap", "540", "800"], device_id=self.device_id)
        time.sleep(2)
        self.take_screenshot("send_otp_button_clicked")

    def perform_login_flow(self, phone_number: str):
        """Perform the complete login flow: enter phone number, agree to terms, and send OTP."""
        logger.info(f"Starting login flow for phone number: {phone_number}")
        self.enter_phone_number(phone_number)
        time.sleep(1)
        self.agree_to_terms_and_conditions()
        time.sleep(1)
        self.click_send_otp_button()
        time.sleep(2)
        self.take_screenshot("login_flow_completed")

    def wait_for_otp_page(self):
        """Wait for OTP verification page to load."""
        logger.info("Waiting for OTP verification page to load")
        if self.page:
            self.page.wait_for_selector(LoginPageSelectors.OTP_INPUT_CONTAINER, timeout=8000)
            self.page.wait_for_function(
                "(selector) => { const els = Array.from(document.querySelectorAll(selector)); return els.length >= 4 && els.every(e => e.offsetParent !== null); }",
                arg=LoginPageSelectors.OTP_INPUT_FIELDS,
                timeout=8000,
            )
        else:
            time.sleep(3)

    def enter_otp(self, otp: str):
        """Enter OTP safely using Playwright's type/fill methods."""
        logger.info(f"Entering OTP: {otp}")
        if not self.page:
            return

        inputs = self.page.locator(LoginPageSelectors.OTP_INPUT_FIELDS + ":visible")
        count = inputs.count()
        if count >= 1:
            digits = list(otp)
            for i in range(min(count, len(digits))):
                input_locator = inputs.nth(i)
                input_locator.fill("")
                input_locator.type(digits[i], delay=100)
                time.sleep(0.05)
        else:
            single_input = self.page.locator(LoginPageSelectors.OTP_INPUT_SINGLE)
            single_input.fill("")
            single_input.type(otp, delay=100)

        time.sleep(0.5)
        self.take_screenshot(f"otp_entered_{otp}")

    def click_verify_otp_button(self):
        """Click the verify OTP button."""
        logger.info("Clicking verify OTP button")
        if self.page:
            self.page.wait_for_function(
                "(selector) => { const btn = document.querySelector(selector); return btn && !btn.disabled; }",
                arg=LoginPageSelectors.VERIFY_OTP_BUTTON,
                timeout=8000,
            )
            self.page.click(LoginPageSelectors.VERIFY_OTP_BUTTON)
        else:
            ADBUtils.execute_adb_command(["shell", "input", "tap", "540", "900"], device_id=self.device_id)
        time.sleep(2)
        self.take_screenshot("verify_otp_button_clicked")

    def perform_otp_verification(self, otp: str):
        """Perform OTP verification: enter OTP and click verify button."""
        logger.info(f"Starting OTP verification with OTP: {otp}")
        self.wait_for_otp_page()
        self.enter_otp(otp)
        time.sleep(1)
        self.click_verify_otp_button()
        time.sleep(2)
        self.take_screenshot("otp_verification_completed")

    def perform_complete_login_with_otp(self, phone_number: str, otp: str):
        """Perform the complete login flow including OTP verification."""
        logger.info(f"Starting complete login flow with phone: {phone_number} and OTP: {otp}")
        self.perform_login_flow(phone_number)
        time.sleep(3)
        self.perform_otp_verification(otp)
        self.take_screenshot("complete_login_with_otp_completed")

    def get_error_message(self) -> str:
        """Get any error message displayed on the page."""
        js_code = f"""
        const errorElements = document.querySelectorAll('{LoginPageSelectors.ERROR_MESSAGE}');
        for (let element of errorElements) {{
            if (element.offsetParent !== null && element.textContent.trim()) {{
                return element.textContent.trim();
            }}
        }}
        return '';
        """
        result = self._execute_javascript(js_code)
        return result if result else ""

    def get_success_message(self) -> str:
        """Get any success message displayed on the page."""
        js_code = f"""
        const successElements = document.querySelectorAll('{LoginPageSelectors.SUCCESS_MESSAGE}');
        for (let element of successElements) {{
            if (element.offsetParent !== null && element.textContent.trim()) {{
                return element.textContent.trim();
            }}
        }}
        return '';
        """
        result = self._execute_javascript(js_code)
        return result if result else ""

    def is_page_loaded_correctly(self) -> bool:
        """Check if the login page loaded correctly."""
        js_code = f"""
        if (!window.location.href.includes('wadhwanibiz.ai')) return false;
        if (!document.title || document.title.trim() === '') return false;
        const loginForm = document.querySelector('{LoginPageSelectors.LOGIN_FORM}');
        return loginForm && loginForm.offsetParent !== null;
        """
        result = self._execute_javascript(js_code)
        return bool(result)

    def navigate_to_chatbot(self):
        """Navigate to or find the AI chatbot on the page."""
        logger.info("Looking for AI chatbot on the page")
        if self.is_chatbot_visible():
            logger.info("AI chatbot is already visible")
            return
        
        time.sleep(2)
        if not self.is_chatbot_visible():
            logger.warning("AI chatbot not found")
            self.take_screenshot("chatbot_not_found")

    def enter_chatbot_question(self, question: str):
        """Enter a question in the AI chatbot input field."""
        logger.info(f"Entering chatbot question: {question}")
        if not self.page:
            raise Exception("Page object not available for chatbot input")
        
        xpath_selector = "//textarea[contains(@placeholder, 'Ask any business related query')]"
        textarea = self.page.locator(xpath_selector)
        textarea.wait_for(state="visible", timeout=5000)
        textarea.focus()
        textarea.fill("")
        textarea.type(question, delay=50)
        
        logger.info(f"Question entered: {question}")
        self.take_screenshot(f"chatbot_question_entered_{question.replace(' ', '_')}")
        time.sleep(0.2)

    def submit_chatbot_question(self, timeout=5):
        """Submit the question to the AI chatbot."""
        logger.info("Submitting chatbot question")
        js_code = f"""
        (() => {{
            const buttons = document.querySelectorAll('{ChatbotSelectors.CHATBOT_SUBMIT_BUTTON}');
            let start = Date.now();
            let buttonFound = false;
            while (Date.now() - start < {timeout * 1000}) {{
                for (let button of buttons) {{
                    if (button.offsetParent !== null && !button.disabled) {{
                        button.click();
                        buttonFound = true;
                        break;
                    }}
                }}
                if (buttonFound) break;
            }}
            return buttonFound;
        }})()
        """
        result = self._execute_javascript(js_code)
        if not result:
            raise Exception("Chatbot submit button not available or disabled")
        
        logger.info("Chatbot question submitted")
       # self.take_screenshot("chatbot_question_submitted")

    def get_chatbot_response(self) -> str:
        """Get the AI chatbot response."""
        if not self.page:
            return ""
        
        time.sleep(3)
        xpath_selector = "//*[contains(@class, 'ai-response-content')]"
        response_elements = self.page.locator(xpath_selector).all()
        
        for element in response_elements:
            if element.is_visible():
                text = element.text_content()
                if text and text.strip():
                    logger.info(f"Chatbot response found: {text.strip()[:100]}...")
                    return text.strip()
        
        return ""

    def is_chatbot_visible(self) -> bool:
        """Check if the AI chatbot is visible on the page."""
        js_code = f"""
        const chatbotElements = document.querySelectorAll('{ChatbotSelectors.CHATBOT_CONTAINER}');
        for (let element of chatbotElements) {{
            if (element.offsetParent !== null) return true;
        }}
        return false;
        """
        result = self._execute_javascript(js_code)
        return bool(result) if result is not None else False

    def is_chatbot_input_visible(self) -> bool:
        """Check if the AI chatbot input field is visible."""
        js_code = f"""
        const inputElements = document.querySelectorAll('{ChatbotSelectors.CHATBOT_INPUT}');
        for (let element of inputElements) {{
            if (element.offsetParent !== null) return true;
        }}
        return false;
        """
        result = self._execute_javascript(js_code)
        return bool(result) if result is not None else False

    def click_mentors_tab(self):
        """Click on the Mentors tab."""
        logger.info("Clicking on Mentors tab")
        if not self.page:
            raise Exception("Page object not available")
        
        tab_locator = self.page.locator(TabSelectors.MENTORS_TAB).first
        tab_locator.wait_for(state="visible", timeout=7000)
        tab_locator.scroll_into_view_if_needed()
        tab_locator.click()
        self.take_screenshot("mentors_tab_clicked")
        time.sleep(0.5)

    def verify_mentors_tab_active_with_badge(self) -> tuple[bool, int]:
        """Verify that the mentors tab is active and get the badge value."""
        if not self.page:
            return (False, 0)
        
        tab_locator = self.page.locator(TabSelectors.MENTORS_TAB).first
        class_attribute = tab_locator.get_attribute('class') or ''
        is_active = 'active' in class_attribute.split()
        
        badge_locator = tab_locator.locator('.tab-badge')
        badge_value = 0
        if badge_locator.count() > 0:
            badge_text = badge_locator.text_content() or ''
            badge_value = int(badge_text.strip()) if badge_text.strip().isdigit() else 0
        
        return (is_active, badge_value)

    def click_live_sessions_tab(self):
        """Click on the Live Sessions tab."""
        logger.info("Clicking on Live Sessions tab")
        if not self.page:
            raise Exception("Page object not available")
        
        # Try the primary locator first
        tab_locator = self.page.locator(TabSelectors.LIVE_SESSIONS_TAB)
        if tab_locator.count() == 0:
            # Fallback to LIVE_SESSIONS_TAB_CONTAINER if primary doesn't work
            logger.info("Primary locator not found, trying fallback locator")
            tab_locator = self.page.locator(TabSelectors.LIVE_SESSIONS_TAB_CONTAINER)
            if tab_locator.count() == 0:
                raise Exception("Live sessions tab not found")
        
        tab_locator = tab_locator.first
        tab_locator.wait_for(state="visible", timeout=7000)
        tab_locator.scroll_into_view_if_needed()
        tab_locator.click()
        self.take_screenshot("live_sessions_tab_clicked")
        time.sleep(0.5)

    def click_other_resources_tab(self):
        """Click on the Other resources tab."""
        logger.info("Clicking on Other resources tab")
        if not self.page:
            raise Exception("Page object not available")
        
        # Try the primary locator first
        tab_locator = self.page.locator(TabSelectors.OTHER_RESOURCES_TAB)
        if tab_locator.count() == 0:
            # Fallback to RESOURCES_TAB_CONTAINER if primary doesn't work
            logger.info("Primary locator not found, trying fallback locator")
            tab_locator = self.page.locator(TabSelectors.RESOURCES_TAB_CONTAINER)
            if tab_locator.count() == 0:
                raise Exception("Other resources tab not found")
        
        tab_locator = tab_locator.first
        tab_locator.wait_for(state="visible", timeout=7000)
        tab_locator.scroll_into_view_if_needed()
        tab_locator.click()
        self.take_screenshot("other_resources_tab_clicked")
        time.sleep(0.5)

    def verify_other_resources_tab_active_with_badge(self, timeout: int = 5000) -> tuple[bool, int]:
        """Verify that the other resources tab is active and get the badge value."""
        if not self.page:
            return (False, 0)
        
        # Try the primary locator first
        tab_locator = self.page.locator(TabSelectors.OTHER_RESOURCES_TAB)
        if tab_locator.count() == 0:
            # Fallback to RESOURCES_TAB_CONTAINER if primary doesn't work
            tab_locator = self.page.locator(TabSelectors.RESOURCES_TAB_CONTAINER)
            if tab_locator.count() == 0:
                return (False, 0)
        
        tab_locator = tab_locator.first
        tab_locator.wait_for(state="visible", timeout=timeout)
        
        class_attribute = tab_locator.get_attribute('class') or ''
        is_active = 'active' in class_attribute.split()
        
        badge_locator = tab_locator.locator('.tab-badge')
        badge_value = 0
        if badge_locator.count() > 0:
            badge_text = badge_locator.text_content() or ''
            badge_value = int(badge_text.strip()) if badge_text.strip().isdigit() else 0
        
        return (is_active, badge_value)

    def is_mentors_tab_visible(self) -> bool:
        """Check if the mentors tab is visible on the page."""
        if not self.page:
            return False
        tab_locator = self.page.locator(TabSelectors.MENTORS_TAB)
        return tab_locator.count() > 0 and tab_locator.first.is_visible()

    def is_live_sessions_tab_visible(self) -> bool:
        """Check if the live sessions tab is visible on the page."""
        if not self.page:
            return False
        # Try the primary locator first
        tab_locator = self.page.locator(TabSelectors.LIVE_SESSIONS_TAB)
        if tab_locator.count() > 0 and tab_locator.first.is_visible():
            return True
        # Fallback to LIVE_SESSIONS_TAB_CONTAINER if primary doesn't work
        fallback_locator = self.page.locator(TabSelectors.LIVE_SESSIONS_TAB_CONTAINER)
        return fallback_locator.count() > 0 and fallback_locator.first.is_visible()

    def is_other_resources_tab_visible(self) -> bool:
        """Check if the other resources tab is visible on the page."""
        if not self.page:
            return False
        # Try the primary locator first
        tab_locator = self.page.locator(TabSelectors.OTHER_RESOURCES_TAB)
        if tab_locator.count() > 0 and tab_locator.first.is_visible():
            return True
        # Fallback to RESOURCES_TAB_CONTAINER if primary doesn't work
        fallback_locator = self.page.locator(TabSelectors.RESOURCES_TAB_CONTAINER)
        return fallback_locator.count() > 0 and fallback_locator.first.is_visible()

    def _execute_javascript(self, js_code: str):
        """Execute JavaScript code via CDP."""
        from src.core.android_cdp_manager import AndroidCDPManager
        
        if not AndroidCDPManager.is_initialized():
            logger.error("Android CDP Manager not initialized")
            return None
        
        browser = AndroidCDPManager.get_browser()
        if not browser:
            logger.error("Browser instance not available")
            return None
        
        contexts = browser.contexts
        if not contexts:
            logger.error("No browser contexts available")
            return None
        
        pages = contexts[0].pages
        if not pages:
            logger.error("No pages available in browser context")
            return None
        
        return pages[0].evaluate(js_code)

    def take_screenshot(self, step_description: str):
        """Take a screenshot using the test instance."""
        if hasattr(self.test_instance, 'take_device_screenshot'):
            screenshot_path = f"reports/screenshots/wadhwani_login_android_cdp_{step_description}.png"
            self.test_instance.take_device_screenshot(screenshot_path)
            logger.info(f"Screenshot captured: {screenshot_path}")
