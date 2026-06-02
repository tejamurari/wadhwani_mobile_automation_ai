"""
Test Script for Wadhwani Business Queries using Android CDP + Playwright
"""

import pytest
import allure
from loguru import logger

from src.core.android_cdp_base_test import AndroidCDPBaseTest
from src.pages.wadhwani_login_page_android_cdp import WadhwaniLoginPageAndroidCDP
from src.pages.wadhwani_home_page_android_cdp import WadhwaniHomePageAndroidCDP
from src.pages.wadhwani_business_queries_android_cdp import WadhwaniBusinessQueriesAndroidCDP


@pytest.mark.android_cdp
@allure.feature("Wadhwani Business Queries")
@allure.story("Android CDP Business Queries Page Features")
class TestWadhwaniBusinessQueries(AndroidCDPBaseTest):
    """Tests to verify Business Queries Page"""

    @pytest.fixture(scope="function")
    def setup_business_queries_page(self):
        """
        Returns the Playwright Page and Business Queries Page object.
        """
        logger.info("🚀 Setting up Business Queries Test with Android CDP session")

        page = self.page
        if not page:
            raise RuntimeError("❌ Page object is not available. Ensure Android CDP initialized properly.")

        
        bq_page = WadhwaniBusinessQueriesAndroidCDP(page)

        # Navigate to Business Queries URL
        url = "https://dev.wadhwanibiz.ai/en/home"
        logger.info(f"🌐 Navigating to: {url}")
        page.goto(url)
        page.wait_for_timeout(5000)

        return page, bq_page
    
 
   
    @allure.testcase("BQ-TC6-RELATED-QUESTIONS")
    @allure.description("Verify that after asking a valid business query, a relevant response and related questions appear.")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_business_query_related_questions(self, setup_business_queries_page):   # TC6

        with allure.step("Initialize Android CDP and navigate to Business Queries Page"):
            page, bq_page = setup_business_queries_page
            allure.attach("Navigated to Business Queries Page", 
                          name="Navigation", 
                          attachment_type=allure.attachment_type.TEXT)

        with allure.step("Ask a valid business-related question"):
            question_text = "How to start the business"
            allure.attach(question_text, 
                          name="Asked Question", 
                          attachment_type=allure.attachment_type.TEXT)

        with allure.step("Execute business query flow and verify response + related questions"):
            result = bq_page.verify_business_query_and_related_questions()
        with allure.step("Validate that relevant response and related questions appeared"):
            assert result, "❌ Relevant response or related questions not displayed for valid business query"

        allure.attach(body="✅ Test passed successfully", 
                      name="Result Summary", 
                      attachment_type=allure.attachment_type.TEXT)




    @allure.testcase("BQ-TC7-RELATED-QUESTIONS-FLOW")
    @allure.description(
    "Verify that after receiving a business query response, the user can select a question "
    "from the related questions list and a new relevant response appears."
)
    @allure.severity(allure.severity_level.CRITICAL)
    def test_related_questions_flow(self, setup_business_queries_page):   # TC7

        with allure.step("Initialize Android CDP and navigate to Business Queries Page"):
            page, bq_page = setup_business_queries_page
            allure.attach("Business Queries Page initialized successfully",
                        name="Initialization",
                        attachment_type=allure.attachment_type.TEXT)

        with allure.step("Verify user can select a related question and view a new response"):
            result = bq_page.verify_related_questions_flow()

        with allure.step("Validate that selecting a related question generated a new response"):
            assert result, (
                "❌ User was NOT able to select a related question OR no new response was generated."
            )

        allure.attach("✅ Related question selection and response verification passed.",
                    name="Result Summary",
                    attachment_type=allure.attachment_type.TEXT)




    @allure.testcase("BQ-TC8-BRANCH-FOLLOWUP-CHAT-FLOW")
    @allure.description(
        "Verify that when the user submits a follow-up unrelated question in an existing chat, "
        "a 'Branch New Chat' button appears, and clicking it preserves the previous follow-up "
        "response in the new branched chat."
    )
    @allure.severity(allure.severity_level.CRITICAL)
    def test_branch_followup_chat_flow(self, setup_business_queries_page):  # TC8

        with allure.step("Initialize Android CDP and navigate to Existing Chat Page"):
            page, bq_page = setup_business_queries_page
            allure.attach(
                "Existing chat page initialized successfully",
                name="Initialization",
                attachment_type=allure.attachment_type.TEXT
            )

        with allure.step("Ask follow-up question and verify 'Branch New Chat' button appears"):
            result = bq_page.branch_followup_chat_flow()

        with allure.step("Validate follow-up response persistence after branching"):
            assert result, (
                "❌ Branch flow failed: Either the 'Branch New Chat' button did not appear "
                "OR the previous follow-up response did not remain visible after branching."
            )

        allure.attach(
            "✅ Branch Follow-Up Chat Flow test passed successfully.",
            name="Result Summary",
            attachment_type=allure.attachment_type.TEXT
        )




    @allure.testcase("BQ-TC8-BRANCH-NEW-CHAT-FLOW")
    @allure.description(
        "Verify that after asking follow-up questions, the Branch New Chat button appears, "
        "a new branched chat starts, and responses are generated."
    )
    @allure.severity(allure.severity_level.CRITICAL)
    def test_branch_new_chat_flow(self, setup_business_queries_page):   # TC8

        with allure.step("Initialize Android CDP and navigate to Business Queries Page"):
            page, bq_page = setup_business_queries_page

        with allure.step("Verify user can start a branched chat and receive new responses"):
            result = bq_page.branch_new_chat_flow()

        assert result, "❌ Branch New Chat flow failed — new chat or response not generated."

        allure.attach(
            "✅ Branch New Chat flow executed successfully.",
            name="Result Summary",
            attachment_type=allure.attachment_type.TEXT
        )


    @allure.testcase("BQ-TC9-ACTION-PLAN-FLOW")
    @allure.description(
        "Verify that when the user enters 'Action plan', the Action Plan response section loads, "
        "the screen scrolls down, and the response is captured in a screenshot."
    )
    @allure.severity(allure.severity_level.CRITICAL)
    def test_action_plan_flow(self, setup_business_queries_page):   # TC9

        with allure.step("Initialize Android CDP and navigate to Business Queries Page"):
            page, bq_page = setup_business_queries_page

        with allure.step("Verify Action Plan response is displayed after asking the query"):
            result = bq_page.verify_action_plan_response()

        assert result, "❌ Action Plan flow failed — response block did not appear."

        allure.attach(
            "✅ Action Plan flow executed successfully.",
            name="Result Summary",
            attachment_type=allure.attachment_type.TEXT
        )




    @allure.testcase("BQ-TC9-EXPLORE-BUTTON-FLOW")
    @allure.description(
        "Verify that after clicking the Explore button under Action Plan results, "
        "user receives a relevant business response and the question appears as a tab."
    )
    @allure.severity(allure.severity_level.CRITICAL)
    def test_explore_button_flow(self, setup_business_queries_page):  # TC9

        with allure.step("Initialize Android CDP and navigate to Business Queries Page"):
            page, bq_page = setup_business_queries_page

        with allure.step("Verify Explore button flow generates business response"):
            result = bq_page.verify_explore_button_flow()

        assert result, "❌ Explore Button Flow failed — Explore response or tab not generated."

        allure.attach(
            "✅ Explore button flow executed successfully.",
            name="Result Summary",
            attachment_type=allure.attachment_type.TEXT
        )
