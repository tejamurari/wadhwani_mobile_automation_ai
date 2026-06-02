"""
Element Selectors for Wadhwani Biz AI Pages

This module contains all CSS selectors and XPath expressions used across
different page objects for better maintainability and reusability.
"""


class LoginPageSelectors:
    """Selectors for the login page elements."""
    
    # Phone number input
    PHONE_NUMBER_INPUT = "input[type='tel'].phone-input, input[name*='phone'], input[name*='mobile'], #phone, #mobile"
    
    # Terms and conditions
    TERMS_CHECKBOX = "input[type='checkbox'].ant-checkbox-input"
    
    # OTP related
    SEND_OTP_BUTTON = "button.send-otp-button, button.ant-btn.send-otp-button, button[class*='send-otp-button']"
    OTP_INPUT_CONTAINER = ".otp-input-container"
    OTP_INPUT_FIELDS = ".otp-input-container .otp-input"
    OTP_INPUT_SINGLE = "input[name*='otp'], #otp, .otp-input, input[type='text'][maxlength='4'], input[type='number'][maxlength='4']"
    VERIFY_OTP_BUTTON = "button.verify-button, button.ant-btn.verify-button, button[class*='verify-button'], button[type='submit'], button.verify-otp-button"
    
    # Form and messages
    LOGIN_FORM = "form, .login-form, .auth-form"
    ERROR_MESSAGE = ".error-message, .alert-error, .validation-error"
    SUCCESS_MESSAGE = ".success-message, .alert-success"


class ChatbotSelectors:
    """Selectors for chatbot elements."""
    
    CHATBOT_CONTAINER = ".venture-box"
    CHATBOT_INPUT = "textarea[placeholder*='Ask any business related query'], .input, textarea.input, input[class*='input']"
    CHATBOT_SUBMIT_BUTTON = "button.venture-box-voice-button"
    CHATBOT_RESPONSE = ".ai-response-content"


class TabSelectors:
    """Selectors for tab navigation elements."""
    
    MENTORS_TAB = ".tab-item[data-tab-id='mentors']"
    LIVE_SESSIONS_TAB = ".tab-item.popup-tab-item[data-tab-id='sessions']"
    OTHER_RESOURCES_TAB = ".tab-item.popup-tab-item[data-tab-id='resources']"
    RESOURCES_TAB_CONTAINER = ".tab-item[data-tab-id='resources']"
    LIVE_SESSIONS_TAB_CONTAINER = ".tab-item[data-tab-id='sessions']"

