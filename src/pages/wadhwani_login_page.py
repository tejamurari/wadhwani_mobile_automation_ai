"""
Wadhwani Login Page Object

This module contains the page object for the Wadhwani Biz AI login page,
providing methods to interact with login elements and functionality.
"""

import sys
import os

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from src.core.playwright_base_page import PlaywrightBasePage
from src.utils.page_screenshot_utils import PageScreenshotUtils
from loguru import logger


class WadhwaniLoginPage(PlaywrightBasePage):
    """
    Page object for Wadhwani Biz AI login page.
    
    This class provides methods to interact with the login page elements
    and functionality on the Wadhwani Biz AI website.
    """

    # Page URL
    URL = "https://dev.wadhwanibiz.ai/en/login"

    # Element selectors for the login page
    # Login form elements
    PHONE_NUMBER_INPUT = "input[type='tel'].phone-input, input[name*='phone'], input[name*='mobile'], #phone, #mobile"
    TERMS_CHECKBOX = "input[type='checkbox'].ant-checkbox-input"
    SEND_OTP_BUTTON = "button.send-otp-button, button.ant-btn.send-otp-button, button[class*='send-otp-button']"
    
    # Login form container
    LOGIN_FORM = "form, .login-form, .auth-form"
    
    # Error messages
    ERROR_MESSAGE = ".error-message, .alert-error, .validation-error"
    
    # Success messages
    SUCCESS_MESSAGE = ".success-message, .alert-success"
    
    # OTP verification elements
    OTP_INPUT_CONTAINER = ".otp-input-container"
    OTP_INPUT_FIELDS = ".otp-input-container .otp-input"
    OTP_INPUT_SINGLE = "input[name*='otp'], #otp, .otp-input, input[type='text'][maxlength='4'], input[type='number'][maxlength='4']"
    VERIFY_OTP_BUTTON = "button.verify-button, button.ant-btn.verify-button, button[class*='verify-button'], button[type='submit'], button.verify-otp-button"
    RESEND_OTP_BUTTON = "button.resend-otp-button, button.ant-btn.resend-otp-button, button[class*='resend-otp-button']"
    OTP_FORM = "form, .otp-form, .verify-otp-form"
    
    # Common elements
    LOGO = ".logo, .navbar-brand, [class*='logo']"
    PAGE_TITLE = "h1, .page-title, .login-title"
    
    # AI Chatbot elements
    CHATBOT_CONTAINER = ".venture-box"
    CHATBOT_INPUT = "textarea[placeholder*='Ask any business related query'], .input, textarea.input, input[class*='input']"
    CHATBOT_SUBMIT_BUTTON = "button.venture-box-voice-button"
    CHATBOT_RESPONSE = ".ai-response-content"
    CHATBOT_MESSAGES = ".chat-messages, .messages, .conversation"
    
    # Chat page tabs
    MENTORS_TAB = "[data-tab-id='mentors']"
    LIVE_SESSIONS_TAB = ".tab-item.popup-tab-item[data-tab-id='sessions']"
    OTHER_RESOURCES_TAB = ".tab-item.popup-tab-item[data-tab-id='resources']"
    TAB_CONTAINER = ".loader-tabs-container"

    def __init__(self, page=None, test_instance=None):
        """
        Initialize Wadhwani login page.
        
        Args:
            page: Playwright Page instance (optional)
            test_instance: Test instance for screenshot collection
        """
        super().__init__(page)
        self.test_instance = test_instance
        if page:
            self.screenshot_utils = PageScreenshotUtils(page, test_instance)
        logger.info("WadhwaniLoginPage initialized")

    def navigate_to_login_page(self):
        """Navigate to the Wadhwani login page."""
        logger.info(f"Navigating to Wadhwani login page: {self.URL}")
        self.navigate_to(self.URL)
        self.wait_for_page_load()
        
        # Take screenshot after navigation
        if hasattr(self, 'screenshot_utils'):
            self.screenshot_utils.take_navigation_screenshot(self.URL, "loaded")

    def wait_for_page_load(self):
        """Wait for the login page to load completely."""
        try:
            # Wait for login form to be visible
            self.wait_for_element(self.LOGIN_FORM, state='visible', timeout=10000)
            logger.info("Wadhwani login page loaded successfully")
        except Exception as e:
            logger.warning(f"Login form not found with primary selector, trying alternative approach: {str(e)}")
            # Fallback: wait for any content
            self.wait_for_element("body", state='visible', timeout=10000)
            logger.info("Wadhwani login page loaded (fallback detection)")

    def enter_phone_number(self, phone_number: str):
        """
        Enter phone number in the phone number input field.
        
        Args:
            phone_number: Phone number to enter
        """
        logger.info(f"Entering phone number: {phone_number}")
        try:
            if self.is_element_visible(self.PHONE_NUMBER_INPUT, timeout=5000):
                self.fill(self.PHONE_NUMBER_INPUT, phone_number)
                logger.info(f"Phone number entered successfully: {phone_number}")
            else:
                logger.error("Phone number input field not found")
                raise Exception("Phone number input field not available")
        except Exception as e:
            logger.error(f"Failed to enter phone number: {str(e)}")
            self.take_screenshot(f"phone_number_input_failed_{phone_number}")
            raise

    def agree_to_terms_and_conditions(self):
        """Check the terms and conditions checkbox."""
        logger.info("Agreeing to terms and conditions")
        try:
            if self.is_element_visible(self.TERMS_CHECKBOX, timeout=5000):
                # Check if checkbox is already checked
                is_checked = self.is_element_checked(self.TERMS_CHECKBOX)
                if not is_checked:
                    self.click(self.TERMS_CHECKBOX)
                    logger.info("Terms and conditions checkbox checked successfully")
                else:
                    logger.info("Terms and conditions checkbox was already checked")
            else:
                logger.error("Terms and conditions checkbox not found")
                raise Exception("Terms and conditions checkbox not available")
        except Exception as e:
            logger.error(f"Failed to check terms and conditions: {str(e)}")
            self.take_screenshot("terms_checkbox_failed")
            raise

    def click_send_otp_button(self):
        """Click the send OTP button."""
        logger.info("Clicking send OTP button")
        try:
            if self.is_element_visible(self.SEND_OTP_BUTTON, timeout=5000):
                self.click(self.SEND_OTP_BUTTON)
                logger.info("Send OTP button clicked successfully")
            else:
                logger.error("Send OTP button not found")
                raise Exception("Send OTP button not available")
        except Exception as e:
            logger.error(f"Failed to click send OTP button: {str(e)}")
            self.take_screenshot("send_otp_button_failed")
            raise

    def perform_login_flow(self, phone_number: str):
        """
        Perform the complete login flow: enter phone number, agree to terms, and send OTP.
        
        Args:
            phone_number: Phone number to enter for login
        """
        logger.info(f"Starting login flow for phone number: {phone_number}")
        try:
            # Step 1: Enter phone number
            self.enter_phone_number(phone_number)
            
            # Step 2: Agree to terms and conditions
            self.agree_to_terms_and_conditions()
            
            # Step 3: Click send OTP button
            self.click_send_otp_button()
            
            logger.info("Login flow completed successfully")
        except Exception as e:
            logger.error(f"Login flow failed: {str(e)}")
            self.take_screenshot("login_flow_failed")
            raise

    def wait_for_otp_page(self):
        """Wait for the OTP verification page to load."""
        logger.info("Waiting for OTP verification page to load")
        try:
            # First try to wait for OTP input container
            self.wait_for_element(self.OTP_INPUT_CONTAINER, state='visible', timeout=10000)
            logger.info("OTP verification page loaded successfully")
        except Exception as e:
            logger.warning(f"OTP container not found, trying OTP input fields: {str(e)}")
            try:
                # Fallback: wait for OTP input fields
                self.wait_for_element(self.OTP_INPUT_FIELDS, state='visible', timeout=10000)
                logger.info("OTP verification page loaded (fallback detection)")
            except Exception as e2:
                logger.warning(f"OTP input fields not found, trying single OTP input: {str(e2)}")
                try:
                    # Final fallback: wait for single OTP input
                    self.wait_for_element(self.OTP_INPUT_SINGLE, state='visible', timeout=10000)
                    logger.info("OTP verification page loaded (single input fallback)")
                except Exception as e3:
                    logger.error(f"OTP verification page not found: {str(e3)}")
                    raise

    def enter_otp(self, otp: str):
        """
        Enter OTP in the OTP input fields (handles multiple input fields).
        
        Args:
            otp: OTP code to enter (e.g., "1234")
        """
        logger.info(f"Entering OTP: {otp}")
        try:
            # Check if OTP container exists (multiple input fields)
            if self.is_element_visible(self.OTP_INPUT_CONTAINER, timeout=5000):
                logger.info("Found OTP container with multiple input fields")
                self._enter_otp_multiple_fields(otp)
            elif self.is_element_visible(self.OTP_INPUT_SINGLE, timeout=5000):
                logger.info("Found single OTP input field")
                self._enter_otp_single_field(otp)
            else:
                logger.error("No OTP input fields found")
                raise Exception("OTP input fields not available")
                
            logger.info(f"OTP entered successfully: {otp}")
        except Exception as e:
            logger.error(f"Failed to enter OTP: {str(e)}")
            self.take_screenshot(f"otp_input_failed_{otp}")
            raise

    def _enter_otp_multiple_fields(self, otp: str):
        """
        Enter OTP in multiple input fields (one digit per field).
        
        Args:
            otp: OTP code to enter (e.g., "1234")
        """
        logger.info(f"Entering OTP in multiple fields: {otp}")
        
        # Get all OTP input fields
        otp_fields = self.page.locator(self.OTP_INPUT_FIELDS)
        field_count = otp_fields.count()
        
        logger.info(f"Found {field_count} OTP input fields")
        
        if field_count == 0:
            raise Exception("No OTP input fields found")
        
        # Clear any existing values
        for i in range(field_count):
            otp_fields.nth(i).clear()
        
        # Enter each digit in its respective field
        for i, digit in enumerate(otp):
            if i >= field_count:
                logger.warning(f"OTP has more digits ({len(otp)}) than available fields ({field_count})")
                break
            
            logger.info(f"Entering digit '{digit}' in field {i+1}")
            otp_fields.nth(i).fill(digit)
            
            # Small delay between fields to ensure proper input
            self.page.wait_for_timeout(100)

    def _enter_otp_single_field(self, otp: str):
        """
        Enter OTP in a single input field.
        
        Args:
            otp: OTP code to enter (e.g., "1234")
        """
        logger.info(f"Entering OTP in single field: {otp}")
        self.fill(self.OTP_INPUT_SINGLE, otp)

    def click_verify_otp_button(self):
        """Click the verify OTP button."""
        logger.info("Clicking verify OTP button")
        try:
            if self.is_element_visible(self.VERIFY_OTP_BUTTON, timeout=5000):
                # Check if button is disabled
                button_element = self.page.locator(self.VERIFY_OTP_BUTTON).first
                is_disabled = button_element.is_disabled()
                
                if is_disabled:
                    logger.warning("Verify OTP button is disabled - waiting for it to become enabled")
                    # Wait for button to become enabled (up to 10 seconds)
                    button_element.wait_for(state="enabled", timeout=10000)
                    logger.info("Verify OTP button is now enabled")
                
                self.click(self.VERIFY_OTP_BUTTON)
                logger.info("Verify OTP button clicked successfully")
            else:
                logger.error("Verify OTP button not found")
                raise Exception("Verify OTP button not available")
        except Exception as e:
            logger.error(f"Failed to click verify OTP button: {str(e)}")
            self.take_screenshot("verify_otp_button_failed")
            raise

    def click_resend_otp_button(self):
        """Click the resend OTP button."""
        logger.info("Clicking resend OTP button")
        try:
            if self.is_element_visible(self.RESEND_OTP_BUTTON, timeout=5000):
                self.click(self.RESEND_OTP_BUTTON)
                logger.info("Resend OTP button clicked successfully")
            else:
                logger.error("Resend OTP button not found")
                raise Exception("Resend OTP button not available")
        except Exception as e:
            logger.error(f"Failed to click resend OTP button: {str(e)}")
            self.take_screenshot("resend_otp_button_failed")
            raise

    def perform_otp_verification(self, otp: str):
        """
        Perform OTP verification: enter OTP and click verify button.
        
        Args:
            otp: OTP code to enter for verification
        """
        logger.info(f"Starting OTP verification with OTP: {otp}")
        try:
            # Step 1: Wait for OTP page to load
            self.wait_for_otp_page()
            
            # Step 2: Enter OTP
            self.enter_otp(otp)
            
            # Step 3: Click verify OTP button
            self.click_verify_otp_button()
            
            logger.info("OTP verification completed successfully")
        except Exception as e:
            logger.error(f"OTP verification failed: {str(e)}")
            self.take_screenshot("otp_verification_failed")
            raise

    def perform_complete_login_with_otp(self, phone_number: str, otp: str):
        """
        Perform the complete login flow including OTP verification.
        
        Args:
            phone_number: Phone number to enter for login
            otp: OTP code to enter for verification
        """
        logger.info(f"Starting complete login flow with phone: {phone_number} and OTP: {otp}")
        try:
            # Step 1: Perform initial login flow
            self.perform_login_flow(phone_number)
            
            # Step 2: Wait for navigation to OTP page
            self.page.wait_for_timeout(2000)  # Wait for navigation
            
            # Step 3: Perform OTP verification
            self.perform_otp_verification(otp)
            
            logger.info("Complete login with OTP verification completed successfully")
        except Exception as e:
            logger.error(f"Complete login with OTP verification failed: {str(e)}")
            self.take_screenshot("complete_login_with_otp_failed")
            raise

    def get_error_message(self) -> str:
        """
        Get any error message displayed on the page.
        
        Returns:
            Error message text or empty string if no error
        """
        try:
            if self.is_element_visible(self.ERROR_MESSAGE, timeout=2000):
                error_text = self.get_text(self.ERROR_MESSAGE)
                logger.info(f"Error message found: {error_text}")
                return error_text
            else:
                logger.info("No error message found")
                return ""
        except Exception as e:
            logger.error(f"Error getting error message: {str(e)}")
            return ""

    def get_success_message(self) -> str:
        """
        Get any success message displayed on the page.
        
        Returns:
            Success message text or empty string if no success message
        """
        try:
            if self.is_element_visible(self.SUCCESS_MESSAGE, timeout=2000):
                success_text = self.get_text(self.SUCCESS_MESSAGE)
                logger.info(f"Success message found: {success_text}")
                return success_text
            else:
                logger.info("No success message found")
                return ""
        except Exception as e:
            logger.error(f"Error getting success message: {str(e)}")
            return ""

    def is_login_form_visible(self) -> bool:
        """
        Check if the login form is visible on the page.
        
        Returns:
            True if login form is visible
        """
        try:
            return self.is_element_visible(self.LOGIN_FORM, timeout=2000)
        except Exception as e:
            logger.error(f"Error checking login form visibility: {str(e)}")
            return False

    def is_phone_number_field_visible(self) -> bool:
        """
        Check if the phone number input field is visible.
        
        Returns:
            True if phone number field is visible
        """
        try:
            return self.is_element_visible(self.PHONE_NUMBER_INPUT, timeout=2000)
        except Exception as e:
            logger.error(f"Error checking phone number field visibility: {str(e)}")
            return False

    def is_terms_checkbox_visible(self) -> bool:
        """
        Check if the terms and conditions checkbox is visible.
        
        Returns:
            True if terms checkbox is visible
        """
        try:
            return self.is_element_visible(self.TERMS_CHECKBOX, timeout=2000)
        except Exception as e:
            logger.error(f"Error checking terms checkbox visibility: {str(e)}")
            return False

    def is_send_otp_button_visible(self) -> bool:
        """
        Check if the send OTP button is visible.
        
        Returns:
            True if send OTP button is visible
        """
        try:
            return self.is_element_visible(self.SEND_OTP_BUTTON, timeout=2000)
        except Exception as e:
            logger.error(f"Error checking send OTP button visibility: {str(e)}")
            return False

    def is_otp_input_visible(self) -> bool:
        """
        Check if the OTP input fields are visible.
        
        Returns:
            True if OTP input fields are visible
        """
        try:
            # Check for OTP container first (multiple fields)
            if self.is_element_visible(self.OTP_INPUT_CONTAINER, timeout=2000):
                return True
            # Fallback to single OTP input
            return self.is_element_visible(self.OTP_INPUT_SINGLE, timeout=2000)
        except Exception as e:
            logger.error(f"Error checking OTP input visibility: {str(e)}")
            return False

    def is_verify_otp_button_visible(self) -> bool:
        """
        Check if the verify OTP button is visible.
        
        Returns:
            True if verify OTP button is visible
        """
        try:
            return self.is_element_visible(self.VERIFY_OTP_BUTTON, timeout=2000)
        except Exception as e:
            logger.error(f"Error checking verify OTP button visibility: {str(e)}")
            return False

    def is_verify_otp_button_enabled(self) -> bool:
        """
        Check if the verify OTP button is enabled (not disabled).
        
        Returns:
            True if verify OTP button is enabled
        """
        try:
            if self.is_element_visible(self.VERIFY_OTP_BUTTON, timeout=2000):
                button_element = self.page.locator(self.VERIFY_OTP_BUTTON).first
                return not button_element.is_disabled()
            return False
        except Exception as e:
            logger.error(f"Error checking verify OTP button enabled state: {str(e)}")
            return False

    def is_resend_otp_button_visible(self) -> bool:
        """
        Check if the resend OTP button is visible.
        
        Returns:
            True if resend OTP button is visible
        """
        try:
            return self.is_element_visible(self.RESEND_OTP_BUTTON, timeout=2000)
        except Exception as e:
            logger.error(f"Error checking resend OTP button visibility: {str(e)}")
            return False

    def is_otp_page_loaded(self) -> bool:
        """
        Check if the OTP verification page is loaded.
        
        Returns:
            True if OTP page is loaded correctly
        """
        try:
            # Check if OTP container is present (preferred method)
            if self.is_element_visible(self.OTP_INPUT_CONTAINER, timeout=2000):
                logger.info("OTP container found - checking for input fields")
                # Verify that there are actual input fields within the container
                otp_fields = self.page.locator(self.OTP_INPUT_FIELDS)
                field_count = otp_fields.count()
                if field_count > 0:
                    logger.info(f"Found {field_count} OTP input fields in container")
                    
                    # Also check if verify button is present
                    if self.is_verify_otp_button_visible():
                        logger.info("Verify OTP button is visible")
                        return True
                    else:
                        logger.warning("OTP fields found but verify button not visible")
                        return False
                else:
                    logger.warning("OTP container found but no input fields inside")
                    return False
            
            # Fallback: check for single OTP input
            if self.is_element_visible(self.OTP_INPUT_SINGLE, timeout=2000):
                logger.info("Single OTP input field found")
                if self.is_verify_otp_button_visible():
                    logger.info("Verify OTP button is visible")
                    return True
                else:
                    logger.warning("Single OTP field found but verify button not visible")
                    return False
            
            logger.warning("No OTP input fields found")
            return False
        except Exception as e:
            logger.error(f"Error checking OTP page load: {str(e)}")
            return False

    def get_page_info(self) -> dict:
        """
        Get comprehensive information about the current login page.
        
        Returns:
            Dictionary with page information
        """
        try:
            return {
                'url': self.get_current_url(),
                'title': self.get_page_title(),
                'has_login_form': self.is_login_form_visible(),
                'has_phone_field': self.is_phone_number_field_visible(),
                'has_terms_checkbox': self.is_terms_checkbox_visible(),
                'has_send_otp_button': self.is_send_otp_button_visible(),
                'has_logo': self.is_element_visible(self.LOGO, timeout=2000),
                'has_page_title': self.is_element_visible(self.PAGE_TITLE, timeout=2000),
                'error_message': self.get_error_message(),
                'success_message': self.get_success_message()
            }
        except Exception as e:
            logger.error(f"Error getting page info: {str(e)}")
            return {
                'url': self.get_current_url(),
                'title': self.get_page_title(),
                'error': str(e)
            }

    def is_page_loaded_correctly(self) -> bool:
        """
        Check if the login page loaded correctly.
        
        Returns:
            True if page loaded correctly
        """
        try:
            # Basic checks
            current_url = self.get_current_url()
            page_title = self.get_page_title()
            
            # Check if we're on the correct domain
            if 'wadhwanibiz.ai' not in current_url:
                logger.warning(f"Not on Wadhwani domain: {current_url}")
                return False
            
            # Check if page has a title
            if not page_title or len(page_title.strip()) == 0:
                logger.warning("Page has no title")
                return False
            
            # Check if login form is present
            if not self.is_login_form_visible():
                logger.warning("Login form not visible")
                return False
            
            logger.info("Login page loaded correctly")
            return True
        except Exception as e:
            logger.error(f"Error checking page load: {str(e)}")
            return False

    
    def navigate_to_chatbot(self):
        """Navigate to or find the AI chatbot on the page."""
        logger.info("Looking for AI chatbot on the page")
        try:
            # Check if we're already on a page with chatbot
            if self.is_chatbot_visible():
                logger.info("AI chatbot is already visible on current page")
                return
            
            # Try to navigate to a chatbot page (this might be the same page after login)
            current_url = self.get_current_url()
            logger.info(f"Current URL: {current_url}")
            
            # Wait for any dynamic content to load
            self.page.wait_for_timeout(2000)
            
            # Check if chatbot is now visible
            if self.is_chatbot_visible():
                logger.info("AI chatbot found on current page")
            else:
                logger.warning("AI chatbot not found on current page")
                # Take screenshot for debugging
                self.take_screenshot("chatbot_not_found")
                
        except Exception as e:
            logger.error(f"Error navigating to chatbot: {str(e)}")
            self.take_screenshot("navigate_to_chatbot_failed")
            raise

    def enter_chatbot_question(self, question: str):
        """
        Enter a question in the AI chatbot input field.
        
        Args:
            question: The business question to ask the AI chatbot
        """
        logger.info(f"Entering chatbot question: {question}")
        try:
            if self.is_element_visible(self.CHATBOT_INPUT, timeout=5000):
                # Clear any existing text
                self.clear_field(self.CHATBOT_INPUT)
                
                # Type the question
                self.fill(self.CHATBOT_INPUT, question)
                logger.info(f"Question entered successfully: {question}")
                
                # Wait a moment for the input to be processed
                self.page.wait_for_timeout(1000)
            else:
                logger.error("Chatbot input field not found")
                raise Exception("Chatbot input field not available")
        except Exception as e:
            logger.error(f"Failed to enter chatbot question: {str(e)}")
            self.take_screenshot(f"chatbot_question_input_failed_{question.replace(' ', '_')}")
            raise

    def submit_chatbot_question(self):
        """Submit the question to the AI chatbot."""
        logger.info("Submitting chatbot question")
        try:
            # Try different submit button selectors in order of preference
            # Include selectors for both home page and chat page
            submit_selectors = [
                "button.venture-box-voice-button",
                "button[aria-label='Submit']",
                "button[class*='submit']",
                "button[type='submit']",
                ".submit-button",
                ".send-button",
                ".chat-submit",
                "button[class*='send']",
                "button[class*='chat']"
            ]
            
            submit_button_found = False
            for selector in submit_selectors:
                try:
                    if self.is_element_visible(selector, timeout=2000):
                        logger.debug(f"Submit button found with selector: {selector}")
                        
                        # Check if button is disabled
                        button_element = self.page.locator(selector).first
                        is_disabled = button_element.is_disabled()
                        
                        if is_disabled:
                            logger.warning("Chatbot submit button is disabled - waiting for it to become enabled")
                            # Wait for button to become enabled (up to 10 seconds)
                            button_element.wait_for(state="enabled", timeout=10000)
                            logger.info("Chatbot submit button is now enabled")
                        
                        self.click(selector)
                        logger.info("Chatbot question submitted successfully")
                        submit_button_found = True
                        break
                except Exception as e:
                    logger.debug(f"Selector {selector} failed: {str(e)}")
                    continue
            
            if not submit_button_found:
                logger.error("Chatbot submit button not found with any selector")
                raise Exception("Chatbot submit button not available")
                
        except Exception as e:
            logger.error(f"Failed to submit chatbot question: {str(e)}")
            self.take_screenshot("chatbot_submit_failed")
            raise

    def get_chatbot_response(self) -> str:
        """
        Get the AI chatbot response.
        
        Returns:
            Chatbot response text or empty string if no response
        """
        try:
            # Wait for response to appear
            self.page.wait_for_timeout(3000)
            
            # Try different selectors for chatbot response in order of preference
            response_selectors = [
                ".ai-response-content",
                ".conversation-message-container.ai-response",
                ".ai-response",
                ".new-response-area",
                ".message:last-child",
                ".chat-message:last-child"
            ]
            
            for selector in response_selectors:
                try:
                    if self.is_element_visible(selector, timeout=2000):
                        response_text = self.get_text(selector)
                        if response_text and len(response_text.strip()) > 0:
                            logger.info(f"Chatbot response found with selector {selector}: {response_text[:100]}...")
                            return response_text
                except Exception as e:
                    logger.debug(f"Selector {selector} failed: {str(e)}")
                    continue
            
            logger.warning("No chatbot response found with any selector")
            return ""
        except Exception as e:
            logger.error(f"Error getting chatbot response: {str(e)}")
            return ""

    def is_chatbot_visible(self) -> bool:
        """
        Check if the AI chatbot is visible on the page.
        
        Returns:
            True if chatbot is visible
        """
        try:
            # Try different selectors in order of preference
            # Include selectors for both home page and chat page
            selectors = [
                ".venture-box",
                ".ai-chat-container", 
                ".chatbot-container",
                ".conversation-message-container",
                ".messages-container",
                ".chat-interface",
                ".ai-response-content",
                ".new-response-area"
            ]
            
            for selector in selectors:
                try:
                    if self.is_element_visible(selector, timeout=2000):
                        logger.debug(f"Chatbot found with selector: {selector}")
                        return True
                except Exception:
                    continue
                    
            return False
        except Exception as e:
            logger.error(f"Error checking chatbot visibility: {str(e)}")
            return False

    def is_chatbot_input_visible(self) -> bool:
        """
        Check if the AI chatbot input field is visible.
        
        Returns:
            True if chatbot input is visible
        """
        try:
            return self.is_element_visible(self.CHATBOT_INPUT, timeout=3000)
        except Exception as e:
            logger.error(f"Error checking chatbot input visibility: {str(e)}")
            return False

    def is_chatbot_submit_button_visible(self) -> bool:
        """
        Check if the AI chatbot submit button is visible.
        
        Returns:
            True if chatbot submit button is visible
        """
        try:
            # Try different submit button selectors in order of preference
            # Include selectors for both home page and chat page
            submit_selectors = [
                "button.venture-box-voice-button",
                "button[aria-label='Submit']",
                "button[class*='submit']",
                "button[type='submit']",
                ".submit-button",
                ".send-button",
                ".chat-submit",
                "button[class*='send']",
                "button[class*='chat']"
            ]
            
            for selector in submit_selectors:
                try:
                    if self.is_element_visible(selector, timeout=2000):
                        logger.debug(f"Submit button found with selector: {selector}")
                        return True
                except Exception:
                    continue
                    
            return False
        except Exception as e:
            logger.error(f"Error checking chatbot submit button visibility: {str(e)}")
            return False

    def is_chatbot_submit_button_enabled(self) -> bool:
        """
        Check if the AI chatbot submit button is enabled.
        
        Returns:
            True if chatbot submit button is enabled
        """
        try:
            # Try different submit button selectors in order of preference
            # Include selectors for both home page and chat page
            submit_selectors = [
                "button.venture-box-voice-button",
                "button[aria-label='Submit']",
                "button[class*='submit']",
                "button[type='submit']",
                ".submit-button",
                ".send-button",
                ".chat-submit",
                "button[class*='send']",
                "button[class*='chat']"
            ]
            
            for selector in submit_selectors:
                try:
                    if self.is_element_visible(selector, timeout=2000):
                        button_element = self.page.locator(selector).first
                        return not button_element.is_disabled()
                except Exception:
                    continue
                    
            return False
        except Exception as e:
            logger.error(f"Error checking chatbot submit button enabled state: {str(e)}")
            return False

    def get_chatbot_messages(self) -> list:
        """
        Get all messages from the chatbot conversation.
        
        Returns:
            List of message texts
        """
        try:
            messages = []
            if self.is_element_visible(self.CHATBOT_MESSAGES, timeout=2000):
                message_elements = self.page.locator(".message, .chat-message, [class*='message']")
                count = message_elements.count()
                
                for i in range(count):
                    message_text = message_elements.nth(i).text_content()
                    if message_text and message_text.strip():
                        messages.append(message_text.strip())
                
                logger.info(f"Found {len(messages)} chatbot messages")
            else:
                logger.warning("Chatbot messages container not found")
            
            return messages
        except Exception as e:
            logger.error(f"Error getting chatbot messages: {str(e)}")
            return []

    def clear_chatbot_input(self):
        """Clear the chatbot input field."""
        logger.info("Clearing chatbot input field")
        try:
            if self.is_element_visible(self.CHATBOT_INPUT, timeout=3000):
                self.clear_field(self.CHATBOT_INPUT)
                logger.info("Chatbot input field cleared successfully")
            else:
                logger.warning("Chatbot input field not found for clearing")
        except Exception as e:
            logger.error(f"Error clearing chatbot input: {str(e)}")

    def wait_for_chatbot_response(self, timeout: int = 10000) -> bool:
        """
        Wait for the chatbot to provide a response.
        
        Args:
            timeout: Maximum time to wait in milliseconds
            
        Returns:
            True if response was received within timeout
        """
        logger.info(f"Waiting for chatbot response (timeout: {timeout}ms)")
        try:
            # Wait for any response element to appear
            self.wait_for_element(self.CHATBOT_RESPONSE, state='visible', timeout=timeout)
            logger.info("Chatbot response received")
            return True
        except Exception as e:
            logger.warning(f"Chatbot response not received within timeout: {str(e)}")
            return False

    def click_mentors_tab(self):
        """
        Click on the Mentors tab in the chat page.
        
        Returns:
            True if successfully clicked, False otherwise
        """
        logger.info("Clicking on Mentors tab")
        try:
            # Wait for the tab container to be visible
            if self.is_element_visible(self.TAB_CONTAINER, timeout=5000):
                # Try different selectors for the mentors tab
                mentors_selectors = [
                    self.MENTORS_TAB,
                    "[data-tab-id='mentors']",
                    ".tab-item[data-tab-id='mentors']",
                    ".tab-item:has(.tab-text:contains('Mentors'))"
                ]
                
                for selector in mentors_selectors:
                    try:
                        if self.is_element_visible(selector, timeout=2000):
                            logger.debug(f"Mentors tab found with selector: {selector}")
                            self.click(selector)
                            logger.info("Successfully clicked on Mentors tab")
                            
                            # Wait a moment for the tab to activate
                            self.page.wait_for_timeout(1000)
                            return True
                    except Exception as e:
                        logger.debug(f"Selector {selector} failed: {str(e)}")
                        continue
                
                logger.error("Mentors tab not found with any selector")
                return False
            else:
                logger.error("Tab container not found")
                return False
                
        except Exception as e:
            logger.error(f"Failed to click Mentors tab: {str(e)}")
            self.take_screenshot("mentors_tab_click_failed")
            return False

    def click_live_sessions_tab(self):
        """
        Click on the Live sessions tab in the chat page.
        
        Returns:
            True if successfully clicked, False otherwise
        """
        logger.info("Clicking on Live sessions tab")
        try:
            # Wait for the tab container to be visible
            if self.is_element_visible(self.TAB_CONTAINER, timeout=5000):
                # Try different selectors for the live sessions tab
                sessions_selectors = [
                    self.LIVE_SESSIONS_TAB,
                    "[data-tab-id='sessions']",
                    ".tab-item[data-tab-id='sessions']",
                    ".tab-item.popup-tab-item[data-tab-id='sessions']",
                    ".popup-tab-item[data-tab-id='sessions']",
                    ".tab-item:has(.tab-text:contains('Live sessions'))"
                ]
                
                for selector in sessions_selectors:
                    try:
                        if self.is_element_visible(selector, timeout=2000):
                            logger.debug(f"Live sessions tab found with selector: {selector}")
                            self.click(selector)
                            logger.info("Successfully clicked on Live sessions tab")
                            
                            # Wait a moment for the tab to activate
                            self.page.wait_for_timeout(1000)
                            return True
                    except Exception as e:
                        logger.debug(f"Selector {selector} failed: {str(e)}")
                        continue
                
                logger.error("Live sessions tab not found with any selector")
                return False
            else:
                logger.error("Tab container not found")
                return False
                
        except Exception as e:
            logger.error(f"Failed to click Live sessions tab: {str(e)}")
            self.take_screenshot("live_sessions_tab_click_failed")
            return False

    def click_other_resources_tab(self):
        """
        Click on the Other resources tab in the chat page.
        
        Returns:
            True if successfully clicked, False otherwise
        """
        logger.info("Clicking on Other resources tab")
        try:
            # Wait for the tab container to be visible
            if self.is_element_visible(self.TAB_CONTAINER, timeout=5000):
                # Try different selectors for the other resources tab
                resources_selectors = [
                    self.OTHER_RESOURCES_TAB,
                    "[data-tab-id='resources']",
                    ".tab-item[data-tab-id='resources']",
                    ".tab-item.popup-tab-item[data-tab-id='resources']",
                    ".popup-tab-item[data-tab-id='resources']",
                    ".tab-item:has(.tab-text:contains('Other resources'))"
                ]
                
                for selector in resources_selectors:
                    try:
                        if self.is_element_visible(selector, timeout=2000):
                            logger.debug(f"Other resources tab found with selector: {selector}")
                            self.click(selector)
                            logger.info("Successfully clicked on Other resources tab")
                            
                            # Wait a moment for the tab to activate
                            self.page.wait_for_timeout(1000)
                            return True
                    except Exception as e:
                        logger.debug(f"Selector {selector} failed: {str(e)}")
                        continue
                
                logger.error("Other resources tab not found with any selector")
                return False
            else:
                logger.error("Tab container not found")
                return False
                
        except Exception as e:
            logger.error(f"Failed to click Other resources tab: {str(e)}")
            self.take_screenshot("other_resources_tab_click_failed")
            return False

    def is_tab_container_visible(self) -> bool:
        """
        Check if the tab container is visible on the page.
        
        Returns:
            True if tab container is visible
        """
        try:
            return self.is_element_visible(self.TAB_CONTAINER, timeout=3000)
        except Exception as e:
            logger.error(f"Error checking tab container visibility: {str(e)}")
            return False
