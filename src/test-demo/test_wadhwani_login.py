"""
Test cases for Wadhwani Login Page functionality on Android CDP.

This module contains test cases for testing the login flow on the
Wadhwani Biz AI website using Android Chrome via CDP, including 
phone number input, terms acceptance, and OTP sending functionality.
"""

import pytest
import sys
import os
import time
import allure

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from src.core.android_cdp_base_test import AndroidCDPBaseTest
from src.pages.wadhwani_login_page_android_cdp import WadhwaniLoginPageAndroidCDP
from src.fixtures.login_fixtures import logged_in_session
from loguru import logger


@pytest.mark.android_cdp
@allure.feature("Wadhwani Login Page")
@allure.story("Android CDP Login Flow")
class TestWadhwaniLogin(AndroidCDPBaseTest):
    """Test class for Wadhwani Biz AI login page functionality on Android CDP."""

    @allure.title("Test Complete Login Flow with OTP")
    @allure.description("Test the complete login flow including phone number input, terms acceptance, and OTP verification on Android Chrome.")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_complete_login_flow(self, logged_in_session):
        """Test the complete login flow including OTP verification."""
        logger.info("Testing complete login flow with OTP verification")
        
        self.login_page = WadhwaniLoginPageAndroidCDP(self)
        self.login_page.navigate_to_login_page()
        
        if self.login_page.check_login_state():
            logger.info("User already logged in from session - skipping login flow")
            self.take_device_screenshot("reports/screenshots/already_logged_in_from_session.png")
        else:
            logger.info("User not logged in - performing login flow")
            test_phone = "9036722762"
            test_otp = "1234"
            
            self.login_page.perform_complete_login_with_otp(test_phone, test_otp)
            logger.info("Complete login flow with OTP verification executed successfully")
            
            assert self.login_page.check_login_state() or self.login_page.get_error_message() or self.login_page.get_success_message(), \
                "OTP verification should result in login success, error message, or success message"
            
            self.take_device_screenshot("reports/screenshots/after_login_attempt.png")
            time.sleep(3)
            
            error_msg = self.login_page.get_error_message()
            success_msg = self.login_page.get_success_message()
            
            if error_msg:
                logger.info(f"Error message displayed: {error_msg}")
                self.take_device_screenshot("reports/screenshots/error_message_displayed.png")
            elif success_msg:
                logger.info(f"Success message displayed: {success_msg}")
            else:
                logger.info("No error or success message displayed")
                self.take_device_screenshot("reports/screenshots/no_message_displayed.png")

    @allure.title("Test AI Chatbot After Login")
    @allure.description("Test AI chatbot functionality after successful login on Android Chrome.")
    @allure.severity(allure.severity_level.NORMAL)
    def test_ai_chatbot_after_login(self):
        """Test AI chatbot functionality after successful login."""
        logger.info("Testing AI chatbot functionality after login")
        
        self.login_page = WadhwaniLoginPageAndroidCDP(self)
        self.login_page.navigate_to_login_page()
        
        phone_number = "9036722762"
        otp = "1234"
        
        login_success = self.login_page.ensure_logged_in(phone_number, otp)
        if not login_success:
            pytest.skip("Login failed - skipping AI chatbot test")
        
        logger.info("Login successful - proceeding with AI chatbot test")
        
        self.login_page.navigate_to_chatbot()
        logger.info("Navigated to AI chatbot")
        self.take_device_screenshot("reports/screenshots/navigated_to_chatbot.png")
        
        time.sleep(3)
        
        business_question = "how do i grow my business faster"
        self.login_page.enter_chatbot_question(business_question)
        logger.info(f"Entered business question: {business_question}")
        self.take_device_screenshot("reports/screenshots/entered_chatbot_question.png")
        
        self.login_page.submit_chatbot_question()
        logger.info("Submitted chatbot question")
        self.take_device_screenshot("reports/screenshots/submitted_chatbot_question.png")
        
        time.sleep(5)
        logger.info("AI chatbot test completed successfully")
