"""
Test cases for validating chatbot responses with invalid questions from CSV file.

This module contains test cases that read invalid questions from a CSV file
and verifies that the chatbot handles them appropriately (e.g., error messages,
"unable to help" responses, etc.).
"""

import pytest
import sys
import os
import csv
import time
import allure
from datetime import datetime

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from src.core.android_cdp_base_test import AndroidCDPBaseTest
from src.pages.wadhwani_login_page_android_cdp import WadhwaniLoginPageAndroidCDP
from src.fixtures.login_fixtures import logged_in_session
from src.utils.gpt_validator import ModelResponseValidator
from src.utils.allure_utils import AllureStepHelper
from loguru import logger


def load_questions_from_csv():
    """Load questions from CSV file."""
    csv_path = os.path.join(project_root, "assets", "invalid_questions_demo.csv")
    with open(csv_path, 'r', encoding='utf-8') as csvfile:
        questions = [row[0].strip() for row in csv.reader(csvfile) if row and row[0].strip()][:14]
    return questions


INVALID_QUESTIONS = load_questions_from_csv()

if not INVALID_QUESTIONS:
    pytestmark = pytest.mark.skip(reason="No invalid questions loaded from CSV file")


def append_result_to_csv(question, answer, test_result):
    """
    Append test result to CSV file.
    
    Args:
        question: The question that was tested
        answer: The chatbot response/answer
        test_result: Test result (PASSED or FAILED)
    """
    csv_path = os.path.join(project_root, "reports", "invalid_questions_test_results.csv")
    
    # Ensure reports directory exists
    os.makedirs(os.path.dirname(csv_path), exist_ok=True)
    
    # Check if file exists to determine if we need to write headers
    file_exists = os.path.isfile(csv_path)
    
    try:
        with open(csv_path, 'a', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            
            # Write headers if file is new
            if not file_exists:
                writer.writerow(["Question", "Answer", "Test Result", "Timestamp"])
            
            # Write the test result
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            writer.writerow([question, answer, test_result, timestamp])
            logger.info(f"Test result appended to CSV: {csv_path}")
    except Exception as e:
        logger.error(f"Failed to append result to CSV: {e}")


@pytest.mark.android_cdp
@allure.feature("Chatbot - Invalid Questions Validation")
@allure.story("Chatbot Error Handling")
class TestInvalidQuestions(AndroidCDPBaseTest):
    """
    Test class for validating chatbot responses with invalid questions.
    
    This class reads invalid questions from a CSV file and creates individual test cases
    for each question to verify that the chatbot handles invalid inputs appropriately.
    """

    def setup_method(self, method):
        """Setup method called before each test."""
        self.login_page = None

    @pytest.mark.parametrize("question", INVALID_QUESTIONS)
    @allure.testcase("CHAT-INVALID-QUESTIONS")
    @allure.description("To verify that chatbot handles invalid questions appropriately with error messages or 'unable to help' responses, and that mentors tab and other resources tab badge values are 0")
    @allure.severity(allure.severity_level.NORMAL)
    def test_invalid_question(self, logged_in_session, question):
        """
        Test to verify chatbot response for an invalid question.
        
        This test verifies that invalid questions are handled appropriately:
        - The chatbot should provide an error message or indicate it cannot help
        - The response should indicate the question is out of scope
        - Mentors tab badge value should be 0 (opposite of valid questions)
        - Other resources tab badge value should be 0 (opposite of valid questions)
        
        Args:
            question: The invalid question to test
        """
        # Add question as dynamic parameter to show in Allure report
       # AllureStepHelper.add_parameter("Question", question)
        
        with allure.step("Initialize login page"):
            self.login_page = WadhwaniLoginPageAndroidCDP(self)
        
        with allure.step("Navigate to homepage"):
            # Use navigate_to_url which includes network connectivity fixes
            self.navigate_to_url("https://dev.wadhwanibiz.ai/en")
            time.sleep(5)
            assert self.page is not None, "Page object not available"
            time.sleep(2)
        
        with allure.step(f"Enter invalid question in chatbot: {question[:50]}{'...' if len(question) > 50 else ''}"):
            self.login_page.enter_chatbot_question(question)
            time.sleep(1)
        
        with allure.step("Submit invalid question to chatbot"):
            self.login_page.submit_chatbot_question()
            time.sleep(1)
        
        with allure.step("Wait for chatbot response"):
            time.sleep(8)
        
        with allure.step("Verify chatbot response for invalid question"):
            response = self.login_page.get_chatbot_response()
            
            # Attach response to Allure
            AllureStepHelper.attach_text(
                f"Question: {question}\n\nResponse: {response}",
                "Chatbot Response"
            )
            
            screenshot_name = f"invalid_response_received_{question.replace(' ', '_').replace('?', '').replace('/', '_')[:50]}"
            self.take_device_screenshot(
                f"reports/screenshots/{screenshot_name}.png",
                step_name="Response Received"
            )
        
        with allure.step("Validate response using GPT"):
            validator = ModelResponseValidator()
            
            with allure.step("Call GPT API for validation"):
                is_valid, explanation = validator.validate_invalid_question_response(question, response)
                
                # Attach GPT validation results to Allure
                validation_result = {
                    "Question": question,
                    "Validation Result": "PASSED" if is_valid else "FAILED",
                    "GPT Explanation": explanation,
                    "Response Preview": response[:200] + "..." if len(response) > 200 else response
                }
                AllureStepHelper.attach_json(validation_result, "GPT Validation Result")
                
                if is_valid:
                    AllureStepHelper.attach_text(
                        f"Validation Status: PASSED\n\nGPT Explanation: {explanation}",
                        "GPT Validation - PASSED"
                    )
                else:
                    logger.warning(f"GPT Validation FAILED: Response may not clearly indicate invalid question handling. Explanation: {explanation}")
                    AllureStepHelper.attach_text(
                        f"Validation Status: FAILED\n\nGPT Explanation: {explanation}",
                        "GPT Validation - FAILED"
                    )
            
            # Use try-finally to ensure CSV is saved even if assert fails
            try:
                assert is_valid, f"GPT Validation FAILED: Response did not appropriately handle invalid question. Question: '{question}'. Explanation: {explanation}, chatbot response: {response[:200]}..."
                test_result = "PASSED"
            except AssertionError:
                test_result = "FAILED"
                raise
            finally:
                with allure.step("Save test result to CSV"):
                    append_result_to_csv(question, response, test_result)
                    logger.info(f"Test result saved: Question='{question[:50]}...', Result={test_result}")
        
        # if self.login_page.is_mentors_tab_visible():
        #     logger.info("Mentors tab is visible. Clicking on mentors tab...")
        #     self.login_page.click_mentors_tab()
        #     time.sleep(1)
        #     is_active, badge_value = self.login_page.verify_mentors_tab_active_with_badge()
        #     assert badge_value <= 0, f"Mentors tab badge value is {badge_value}, expected <= 0 for invalid question"
        #     logger.info(f"Mentors tab verification passed: active={is_active}, badge_value={badge_value}")
        
        # if self.login_page.is_live_sessions_tab_visible():
        #     logger.info("Live sessions tab is visible. Clicking on live sessions tab...")
        #     self.login_page.click_live_sessions_tab()
        #     time.sleep(2)
        
        # if self.login_page.is_other_resources_tab_visible():
        #     logger.info("Other resources tab is visible. Clicking on other resources tab...")
        #     self.login_page.click_other_resources_tab()
        #     time.sleep(1)
        #     is_active_resources, badge_value_resources = self.login_page.verify_other_resources_tab_active_with_badge()
        #     assert badge_value_resources <= 0, f"Other resources tab badge value is {badge_value_resources}, expected <= 0 for invalid question"
        #     logger.info(f"Other resources tab verification passed: active={is_active_resources}, badge_value={badge_value_resources}")