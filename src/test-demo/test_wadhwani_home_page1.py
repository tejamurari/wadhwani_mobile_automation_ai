"""
Test Script for Wadhwani Home Page using Android CDP + Playwright

This test verifies that the entrepreneurship textbox ('Ask any business related question')
is visible on the Wadhwani Biz AI Home Page.
"""
from src.core.android_cdp_base_test import AndroidCDPBaseTest

import pytest
import sys
import os
import time
import allure
from loguru import logger
from src.pages.wadhwani_login_page_android_cdp import WadhwaniLoginPageAndroidCDP
from src.pages.wadhwani_home_page_android_cdp import WadhwaniHomePageAndroidCDP
from src.utils.allure_utils import AllureStepHelper


@pytest.mark.android_cdp
#@pytest.mark.asyncio(mode="manual")
@allure.feature("Wadhwani Home Page")
@allure.story("Android CDP Home Page Features")
class TestWadhwaniHomePage(AndroidCDPBaseTest):
    """Tests for verifying elements on the Wadhwani Home Page."""

    @pytest.fixture(scope="function")
    def setup_home_page(self):
        """
        Returns the Playwright Page and Home Page object.
        """
        logger.info("🚀 Setting up Home Page Test with Android CDP session")

        page = self.page
        if not page:
            raise RuntimeError("Page object is not available. Ensure Android CDP is properly initialized.")
        
        home_page = WadhwaniHomePageAndroidCDP(page)

        # ✅ Navigate to the Home Page URL
        home_url = "https://dev.wadhwanibiz.ai/en/home"
        logger.info(f"🌐 Navigating to {home_url}")
        page.goto(home_url)
        page.wait_for_timeout(5000)  # Wait 5s for the page to load

        return page, home_page


    # def test_verify_textbox_visible(self, setup_home_page):
    #     """Verify that the entrepreneurship textbox is visible on the Home Page."""
    #     # Initialize the Wadhwani login page for Android CDP
        
    #     home_page: WadhwaniHomePageAndroidCDP
    #     page, home_page = setup_home_page  

    #     logger.info("🔍 Checking for entrepreneurship textbox visibility...")
    #     is_visible = home_page.verify_textbox_visible()

    #     assert is_visible, "❌ Textbox not visible on the Home Page!"
    #     logger.info("✅ Textbox is visible on the Home Page.")

    # def test_enter_and_submit_question(self):
    #     """Test entering and submitting a question."""
    #     page = self.page
    #     home_page = WadhwaniHomePageAndroidCDP(page)

    #     # Step 1: Enter question
    #     assert home_page.enter_question("What is entrepreneurship?"), "Failed to enter question"

    #     # Step 2: Click Submit
    #     assert home_page.click_submit_button(), "Failed to click submit button"

    # def test_verify_mic_icon_visible(self):
    #     """
    #     Verify that mic icon is visible and clickable.
    #     """
    #     page = self.page
    #     home_page = WadhwaniHomePageAndroidCDP(page)
    #     home_page.navigate_to_home()
    #     assert home_page.click_mic_icon(), "❌ Mic icon not clickable or not found"

    # def test_dislike_feedback_flow(self):
    #     """
    #     Test to verify that after asking a valid business query,
    #     user can click dislike, select the provided reason, and submit feedback successfully.
    #     """
    #     page = self.page
    #     home_page = WadhwaniHomePageAndroidCDP(page)

    #     # Navigate + ask a valid business question so response appears
    #     home_page.navigate_to_home()
    #     assert home_page.enter_question("How to start a business"), "❌ Failed to enter question"
    #     assert home_page.click_submit_button(), "❌ Failed to click Submit button"

    #     # wait for response
    #     page.wait_for_selector("//div[contains(@class,'chat-response') or contains(text(),'business')]", timeout=25000)

    #     # Now click dislike + choose reason + submit (uses primary xpath / fallback logic)
    #     assert home_page.click_dislike_button(), "❌ Failed during dislike feedback flow"

    # def test_verify_textbox_placeholder(self):
    #     """
    #     Verify that the entrepreneurship textarea contains the correct placeholder text.
    #     """
    #     page = self.page
    #     home_page = WadhwaniHomePageAndroidCDP(page)
    #     home_page.navigate_to_home()

    #     assert home_page.verify_textbox_placeholder(), "❌ Placeholder text mismatch for entrepreneurship textarea"
 
   
    @allure.testcase("HOME-CAPTURE-MENTORS")
    @allure.description("Verify that from the chat response page, mentor tab opens and all mentor screenshots are captured successfully")
    @allure.severity(allure.severity_level.NORMAL)
    def test_capture_all_mentors(self):
        """
        Verify that from the chat response page, mentor tab opens and all mentor screenshots are captured successfully.
        """
        with allure.step("Initialize home page"):
            page = self.page
            home_page = WadhwaniHomePageAndroidCDP(page)
            AllureStepHelper.attach_text("Home page initialized successfully", "Page Initialization")

        with allure.step("Navigate to home page"):
            home_page.navigate_to_home()
            AllureStepHelper.attach_text("Navigated to home page", "Navigation")

        with allure.step("Capture all mentors"):
            result = home_page.capture_all_mentors()
            AllureStepHelper.attach_text(
                f"Mentor capture flow completed: {'SUCCESS' if result else 'FAILED'}",
                "Mentor Capture Result"
            )
            
            assert result, "❌ Mentor capture flow failed"
    
    @allure.testcase("HOME-CAPTURE-LIVE-SESSIONS")
    @allure.description("Test to verify that all live sessions are visible and screenshots are captured")
    @allure.severity(allure.severity_level.NORMAL)
    def test_capture_all_live_sessions(self):
        """
        Test to verify that all live sessions are visible and screenshots are captured.
        """
        with allure.step("Initialize home page"):
            page = self.page
            home_page = WadhwaniHomePageAndroidCDP(page)
            AllureStepHelper.attach_text("Home page initialized successfully", "Page Initialization")

        with allure.step("Navigate to home page"):
            home_page.navigate_to_home()
            AllureStepHelper.attach_text("Navigated to home page", "Navigation")

        with allure.step("Capture all live sessions"):
            result = home_page.capture_all_live_sessions()
            AllureStepHelper.attach_text(
                f"Live sessions capture completed: {'SUCCESS' if result else 'FAILED'}",
                "Live Sessions Capture Result"
            )
            
            assert result, "❌ Failed to capture all live sessions"

    @allure.testcase("HOME-CAPTURE-RESOURCES")
    @allure.description("Test to verify that all Resources are visible and screenshots are captured")
    @allure.severity(allure.severity_level.NORMAL)
    def test_capture_all_resources(self):
        """
        Test to verify that all Resources are visible and screenshots are captured.
        """
        with allure.step("Initialize home page"):
            page = self.page
            home_page = WadhwaniHomePageAndroidCDP(page)
            AllureStepHelper.attach_text("Home page initialized successfully", "Page Initialization")

        with allure.step("Navigate to home page"):
            home_page.navigate_to_home()
            AllureStepHelper.attach_text("Navigated to home page", "Navigation")

        with allure.step("Capture all resources"):
            result = home_page.capture_all_resources()
            AllureStepHelper.attach_text(
                f"Resources capture completed: {'SUCCESS' if result else 'FAILED'}",
                "Resources Capture Result"
            )
            
            assert result, "❌ Failed to capture all resources"


    
    @allure.testcase("HOME-ACTION-PLAN-EXPLORE")
    @allure.description("Test to verify Action Plan is displayed and Explore button works correctly")
    @allure.severity(allure.severity_level.NORMAL)
    def test_action_plan_and_explore_flow(self):
        """
        Test to verify Action Plan is displayed and Explore button works correctly.
        """
        with allure.step("Initialize home page"):
            page = self.page
            home_page = WadhwaniHomePageAndroidCDP(page)
            AllureStepHelper.attach_text("Home page initialized successfully", "Page Initialization")

        with allure.step("Navigate to home page"):
            home_page.navigate_to_home()
            AllureStepHelper.attach_text("Navigated to home page", "Navigation")

        with allure.step("Execute Action Plan and Explore flow"):
            result = home_page.ask_action_plan_and_capture_explore()
            AllureStepHelper.attach_text(
                f"Action Plan and Explore flow completed: {'SUCCESS' if result else 'FAILED'}",
                "Action Plan and Explore Result"
            )
            
            assert result, "❌ Failed during Action Plan and Explore flow"
        
    @allure.testcase("HOME-BRANCH-FOLLOWUP-CHAT")
    @allure.description("Verify that after asking a valid question and an unrelated follow-up question, the 'Branch New Chat' button appears, and clicking it retains the older response")
    @allure.severity(allure.severity_level.NORMAL)
    def test_branch_followup_chat_flow(self):
        """
        Verify that after asking a valid question and an unrelated follow-up question,
        the 'Branch New Chat' button appears, and clicking it retains the older response.
        """
        with allure.step("Initialize home page"):
            page = self.page
            home_page = WadhwaniHomePageAndroidCDP(page)
            AllureStepHelper.attach_text("Home page initialized successfully", "Page Initialization")

        with allure.step("Navigate to home page"):
            home_page.navigate_to_home()
            AllureStepHelper.attach_text("Navigated to home page", "Navigation")

        with allure.step("Execute branch follow-up chat flow"):
            result = home_page.branch_followup_chat_flow()
            AllureStepHelper.attach_text(
                f"Branch follow-up chat flow completed: {'SUCCESS' if result else 'FAILED'}",
                "Branch Follow-up Chat Result"
            )
            
            assert result, "❌ Branch follow-up chat flow failed"