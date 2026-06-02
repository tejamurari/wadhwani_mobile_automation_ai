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


@pytest.mark.android_cdp
#@pytest.mark.asyncio(mode="manual")
@allure.feature("Wadhwani Login Page")
@allure.story("Android CDP Login Flow")
class TestWadhwaniHomePage(AndroidCDPBaseTest):
    """Tests for verifying elements on the Wadhwani Home Page."""

    def test_verify_textbox_visible(self):
        """Verify that the entrepreneurship textbox is visible on the Home Page."""
        page = self.page
        home_page = WadhwaniHomePageAndroidCDP(page)

        # Navigate to the Home Page URL
        home_url = "https://dev.wadhwanibiz.ai/en/home"
        logger.info(f"🌐 Navigating to {home_url}")
        page.goto(home_url)
        page.wait_for_timeout(5000)  # Wait 5s for the page to load

        logger.info("🔍 Checking for entrepreneurship textbox visibility...")
        is_visible = home_page.verify_textbox_visible()

        assert is_visible, "❌ Textbox not visible on the Home Page!"
        logger.info("✅ Textbox is visible on the Home Page.")



    def test_enter_and_submit_question(self):
        page = self.page
        home_page = WadhwaniHomePageAndroidCDP(page)

        # Navigate to home page first
        home_page.navigate_to_home()

        # Step 1: Enter question
        assert home_page.enter_question("What is entrepreneurship?"), "Failed to enter question"

        # Step 2: Click Submit
        assert home_page.click_submit_button(), "Failed to click submit button"

    
    def test_verify_mic_icon_visible(self):
        """
        Verify that mic icon is visible and clickable.
        """
        page = self.page
        home_page = WadhwaniHomePageAndroidCDP(page)
        home_page.navigate_to_home()
        assert home_page.click_mic_icon(), "❌ Mic icon not clickable or not found"

    
    def test_verify_textbox_placeholder(self):
        """
        Verify that the entrepreneurship textarea contains the correct placeholder text.
        """
        page = self.page
        home_page = WadhwaniHomePageAndroidCDP(page)
        home_page.navigate_to_home()

        assert home_page.verify_textbox_placeholder(), "❌ Placeholder text mismatch for entrepreneurship textarea"
 
    def test_dislike_feedback_flow(self):
        """
        Test to verify that after asking a valid business query,
        user can click dislike, select the provided reason, and submit feedback successfully.
        """
        page = self.page
        home_page = WadhwaniHomePageAndroidCDP(page)

        # Navigate + ask a valid business question so response appears
        home_page.navigate_to_home()
        assert home_page.enter_question("How to start a business"), "❌ Failed to enter question"
        assert home_page.click_submit_button(), "❌ Failed to click Submit button"

        # wait for response
        page.wait_for_selector("//div[contains(@class,'chat-response') or contains(text(),'business')]", timeout=25000)

        # Now click dislike + choose reason + submit (uses primary xpath / fallback logic)
        assert home_page.click_dislike_button(), "❌ Failed during dislike feedback flow"
