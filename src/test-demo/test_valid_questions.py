"""
Test cases for validating chatbot responses with questions from CSV file.

This module contains test cases that read valid business questions from a CSV file
and verifies that the chatbot provides appropriate responses for each question.
"""

import pytest
import sys
import os
import csv
import time
import allure
from datetime import datetime
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, PatternFill

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from src.core.android_cdp_base_test import AndroidCDPBaseTest
from src.pages.wadhwani_login_page_android_cdp import WadhwaniLoginPageAndroidCDP
from src.fixtures.login_fixtures import logged_in_session
from src.utils.allure_utils import AllureStepHelper
from src.utils.gpt_validator import ModelResponseValidator
from loguru import logger


def load_questions_from_csv():
    """Load questions from CSV file."""
    csv_path = os.path.join(project_root, "assets", "valid_questions_demo.csv")
    with open(csv_path, 'r', encoding='utf-8') as csvfile:
        questions = [row[0].strip() for row in csv.reader(csvfile) if row and row[0].strip()]
    return questions


VALID_QUESTIONS = load_questions_from_csv()

# Skip the entire test class if no questions are loaded
if not VALID_QUESTIONS:
    pytestmark = pytest.mark.skip(reason="No questions loaded from CSV file")


def append_result_to_excel(question, answer, test_result):
    """
    Append test result to Excel file.
    
    Args:
        question: The question that was tested
        answer: The chatbot response/answer
        test_result: Test result (PASSED or FAILED)
    """
    excel_path = os.path.join(project_root, "reports", "valid_questions_test_results.xlsx")
    
    # Ensure reports directory exists
    os.makedirs(os.path.dirname(excel_path), exist_ok=True)
    
    # Check if file exists
    file_exists = os.path.isfile(excel_path)
    
    try:
        if file_exists:
            # Load existing workbook
            workbook = load_workbook(excel_path)
            worksheet = workbook.active
        else:
            # Create new workbook
            workbook = Workbook()
            worksheet = workbook.active
            worksheet.title = "Valid Questions Results"
            
            # Write headers with styling
            headers = ["Question", "Response", "Test Status", "Timestamp"]
            for col_num, header in enumerate(headers, 1):
                cell = worksheet.cell(row=1, column=col_num)
                cell.value = header
                cell.font = Font(bold=True, color="FFFFFF")
                cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        
        # Append the test result
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        row_data = [question, answer, test_result, timestamp]
        worksheet.append(row_data)
        
        # Auto-adjust column widths
        for column in worksheet.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 100)  # Cap at 100 characters
            worksheet.column_dimensions[column_letter].width = adjusted_width
        
        # Save workbook
        workbook.save(excel_path)
        logger.info(f"Test result appended to Excel: {excel_path}")
    except Exception as e:
        logger.error(f"Failed to append result to Excel: {e}")


@pytest.mark.android_cdp
@allure.feature("Chatbot - Valid Questions Validation")
@allure.story("Chatbot Response Verification")
class TestValidQuestions(AndroidCDPBaseTest):
    """
    Test class for validating chatbot responses with valid business questions.
    
    This class reads questions from a CSV file and creates individual test cases
    for each question to verify chatbot responses.
    """

    def setup_method(self, method):
        """Setup method called before each test."""
        self.login_page = None

    @pytest.mark.parametrize("question", VALID_QUESTIONS)
    @allure.testcase("CHAT-VALID-QUESTIONS")
    @allure.description("To verify that chatbot provides relevant response for valid business questions and live sessions tab and other resources tab are accessible")
    @allure.severity(allure.severity_level.NORMAL)
    def test_valid_question(self, logged_in_session, question):
        """
        Test to verify chatbot response for a valid question and access to mentors tab.
        
        Args:
            question: The business question to test
        """
        # Add question as dynamic parameter to show in Allure report
        AllureStepHelper.add_parameter("Question", question)
        
        with allure.step("Initialize login page"):
            self.login_page = WadhwaniLoginPageAndroidCDP(self)
        
        with allure.step("Navigate to homepage"):
            self.page.goto("https://dev.wadhwanibiz.ai/en")
            time.sleep(5)
            assert self.page is not None, "Page object not available"
            time.sleep(2)
        
        with allure.step(f"Enter question in chatbot: {question[:50]}{'...' if len(question) > 50 else ''}"):
            self.login_page.enter_chatbot_question(question)
            time.sleep(1)
        
        with allure.step("Submit question to chatbot"):
            self.login_page.submit_chatbot_question()
            time.sleep(1)
        
        with allure.step("Wait for chatbot response"):
            time.sleep(8)
        
        with allure.step("Verify chatbot response"):
            response = self.login_page.get_chatbot_response()
            
            assert response, f"No response received for question: '{question}'"
            assert len(response.strip()) > 0, f"Empty response received for question: '{question}'"
            
            # Attach response to Allure
            AllureStepHelper.attach_text(
                f"Question: {question}\n\nResponse: {response}",
                "Chatbot Response"
            )
            
            screenshot_name = f"response_received_{question.replace(' ', '_').replace('?', '').replace('/', '_')[:50]}"
            self.take_device_screenshot(
                f"reports/screenshots/{screenshot_name}.png",
                step_name="Response Received"
            )
        
        with allure.step("Validate response using GPT"):
            validator = ModelResponseValidator()
            
            with allure.step("Call GPT API for validation"):
                is_valid, explanation = validator.validate_valid_question_response(question, response)
                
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
                    logger.warning(f"GPT Validation FAILED: Response may not be appropriate. Explanation: {explanation}")
                    AllureStepHelper.attach_text(
                        f"Validation Status: FAILED\n\nGPT Explanation: {explanation}",
                        "GPT Validation - FAILED"
                    )
            
            # Use try-finally to ensure Excel is saved even if assert fails
            try:
                assert is_valid, f"GPT Validation FAILED: Response did not appropriately answer the question. Question: '{question}'. Explanation: {explanation}, chatbot response: {response[:200]}..."
                test_result = "PASSED"
            except AssertionError:
                test_result = "FAILED"
                raise
            finally:
                with allure.step("Save test result to Excel"):
                    append_result_to_excel(question, response, test_result)
                    logger.info(f"Test result saved: Question='{question[:50]}...', Result={test_result}")
        
        # Verify tabs with structured steps
        if self.login_page.is_mentors_tab_visible():
            with allure.step("Verify mentors tab"):
                self.login_page.click_mentors_tab()
                time.sleep(1)
                is_active, badge_value = self.login_page.verify_mentors_tab_active_with_badge()
                assert badge_value > 0, f"Mentors tab badge value is {badge_value}, expected > 0"
                AllureStepHelper.attach_text(
                    f"Mentors Tab - Active: {is_active}, Badge Value: {badge_value}",
                    "Mentors Tab Verification"
                )
        
        if self.login_page.is_live_sessions_tab_visible():
            with allure.step("Verify live sessions tab"):
                self.login_page.click_live_sessions_tab()
                time.sleep(2)
                AllureStepHelper.attach_text("Live sessions tab clicked successfully", "Live Sessions Tab")
        
        if self.login_page.is_other_resources_tab_visible():
            with allure.step("Verify other resources tab"):
                self.login_page.click_other_resources_tab()
                time.sleep(1)
                is_active_resources, badge_value_resources = self.login_page.verify_other_resources_tab_active_with_badge()
                assert badge_value_resources > 0, f"Other resources tab badge value is {badge_value_resources}, expected > 0"
                AllureStepHelper.attach_text(
                    f"Other Resources Tab - Active: {is_active_resources}, Badge Value: {badge_value_resources}",
                    "Other Resources Tab Verification"
                )
