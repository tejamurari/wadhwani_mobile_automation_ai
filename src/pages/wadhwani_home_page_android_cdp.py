"""
Wadhwani Home Page Object for Android CDP

This module contains the Android CDP-compatible page object for the Wadhwani Biz AI home page,
providing methods to interact with home screen elements and functionality on Android Chrome via CDP.
"""

import sys
import os
import allure
import time
from loguru import logger
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError

# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from src.core.android_cdp_base_test import AndroidCDPBaseTest
from src.utils.adb_utils import ADBUtils


class WadhwaniHomePageAndroidCDP:
    """Page Object for Wadhwani Biz AI Home Page (Android CDP)."""

    # ✅ Your confirmed XPath
    TEXTBOX_XPATH = '//*[@id="app__layout__inner_content"]/div[2]/div[3]/div/div[2]/textarea'
    SUBMIT_BUTTON_XPATH = "//*[@id='app__layout__inner_content']/div[2]/div[3]/div/div[2]/div/button"
    DISLIKE_BUTTON_XPATH = "//*[@id='app__layout__inner_content']/div/div/div[2]/div/button[2]"
    MIC_ICON_XPATH = "//*[@id='app__layout__inner_content']/div[2]/div[3]/div/div[2]/div/div/div/img"
    followup_textbox_xpath = "//*[@id='app__layout__inner_content']/div/div/div[4]/div/div[2]/textarea"
    followup_submit_xpath = "//*[@id='app__layout__inner_content']/div/div/div[4]/div/div[2]/div/button"


    URL = "https://dev.wadhwanibiz.ai/en/home"

    def __init__(self, page: Page):
        self.page = page
        self.logger = logger 

    def navigate_to_home(self):
        """Navigate to the Wadhwani Home Page."""
        logger.info(f"🌐 Navigating to Home Page: {self.URL}")
        self.page.goto(self.URL, timeout=60000)
        time.sleep(5)  # Allow extra time for UI rendering
        logger.info(f"✅ Current page: {self.page.url}")

    def capture_screenshot(self, name_prefix: str):
        screenshot_path = f"reports/screenshots/{name_prefix}_{int(time.time())}.png"
        os.makedirs(os.path.dirname(screenshot_path), exist_ok=True)
        self.page.screenshot(path=screenshot_path)
        allure.attach.file(
            screenshot_path,
            name=name_prefix,
            attachment_type=allure.attachment_type.PNG
        )
        logger.info(f"📸 Screenshot captured: {screenshot_path}")

    def verify_textbox_visible(self):
        """Check if entrepreneurship textbox is visible."""
        try:
            logger.info("🔍 Checking visibility of the entrepreneurship textbox...")
            textbox = self.page.locator(self.TEXTBOX_XPATH)
            textbox.wait_for(state="visible", timeout=20000)

            if textbox.is_visible():
                logger.info("✅ Textbox is visible on the home page.")
                return True
            else:
                logger.warning("❌ Textbox is NOT visible on the home page.")
                return False

        except Exception as e:
            logger.error(f"❌ Exception during textbox visibility check: {e}")
            logger.info(f"🧭 Current URL: {self.page.url}")
            return False


    def enter_question(self, question_text: str):
        """
        Enter a question into the entrepreneurship textbox and capture a screenshot.
        """
        try:
            logger.info(f"📝 Entering question: {question_text}")
            textbox = self.page.locator(self.TEXTBOX_XPATH)
            textbox.wait_for(state="visible", timeout=20000)
            textbox.fill(question_text)

            # Screenshot after entering text
            screenshot_path = f"reports/screenshots/enter_question_{int(time.time())}.png"
            os.makedirs(os.path.dirname(screenshot_path), exist_ok=True)
            self.page.screenshot(path=screenshot_path)
            allure.attach.file(
                screenshot_path,
                name="Question_Entered",
                attachment_type=allure.attachment_type.PNG
            )

            logger.info(f"✅ Successfully entered question. Screenshot saved at: {screenshot_path}")
            return True

        except Exception as e:
            logger.error(f"❌ Failed to enter question: {e}")
            logger.info(f"🧭 Current URL: {self.page.url}")
            return False

    def click_submit_button(self):
        """
        Click the submit (Ask) button and capture a screenshot.
        """
        try:
            logger.info("🚀 Clicking on the Submit/Ask button...")
            submit_button = self.page.locator(self.SUBMIT_BUTTON_XPATH)
            submit_button.wait_for(state="visible", timeout=20000)
            submit_button.click()

            # Screenshot after clicking submit
            time.sleep(2)  # give UI a moment to update
            screenshot_path = f"reports/screenshots/after_submit_{int(time.time())}.png"
            os.makedirs(os.path.dirname(screenshot_path), exist_ok=True)
            self.page.screenshot(path=screenshot_path)
            allure.attach.file(
                screenshot_path,
                name="After_Submit_Click",
                attachment_type=allure.attachment_type.PNG
            )

            logger.info(f"✅ Successfully clicked submit. Screenshot saved at: {screenshot_path}")
            return True

        except Exception as e:
            logger.error(f"❌ Failed to click submit button: {e}")
            logger.info(f"🧭 Current URL: {self.page.url}")
            return False
    
    def click_mic_icon(self):
        """
        Clicks the mic icon to start recording.
        """
        MIC_ICON_XPATH = "//*[@id='app__layout__inner_content']//img[contains(@src,'mic') or contains(@alt,'mic')]"
        try:
            self.page.wait_for_selector(MIC_ICON_XPATH, timeout=10000)
            mic_icon = self.page.locator(MIC_ICON_XPATH)
            mic_icon.click()
            logger.info("🎙️ Mic clicked — recording started successfully")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to click mic icon: {e}")
            self.page.screenshot(path="reports/screenshots/mic_click_fail.png")
            return False
        
    def verify_textbox_placeholder(self):
        """
        Verify that the entrepreneurship textarea contains the expected placeholder text.
        """
        TEXTBOX_XPATH = '//*[@id="app__layout__inner_content"]/div[2]/div[3]/div/div[2]/textarea'
        expected_text = "Ask anything about entrepreneurship"

        try:
            textbox = self.page.locator(TEXTBOX_XPATH)
            self.page.wait_for_selector(TEXTBOX_XPATH, timeout=10000)

            # Get the placeholder attribute or inner text
            actual_placeholder = textbox.get_attribute("placeholder")

            if not actual_placeholder:
                # Fallback: sometimes textareas use textContent instead of placeholder
                actual_placeholder = textbox.text_content()

            self.logger.info(f"🧩 Placeholder found: '{actual_placeholder}'")
            self.page.screenshot(path="reports/screenshots/textbox_placeholder_check.png")

            if expected_text.lower() in actual_placeholder.lower():
                self.logger.info("✅ Correct placeholder text is displayed.")
                return True
            else:
                self.logger.error(f"❌ Expected '{expected_text}', but found '{actual_placeholder}'.")
                return False

        except Exception as e:
            self.logger.error(f"⚠️ Error verifying placeholder text: {e}")
            self.page.screenshot(path="reports/screenshots/textbox_placeholder_error.png")
            return False

    #def branch_new_chat_flow(self):
        """
        Verify that after submitting an unrelated (invalid) question,
        the 'Branch New Chat' button appears, and clicking it
        reopens the previous question and its response (no new question entered).
        """
        try:
            BRANCH_NEW_CHAT_XPATH = "//*[@id='app__layout__inner_content']//button[contains(., 'Branch New Chat')]"
            CHAT_RESPONSE_XPATH = "//*[@id='app__layout__inner_content']//div[contains(@class,'chat-response')]"
            QUESTION_TEXT_XPATH = "//*[@id='app__layout__inner_content']//div[contains(@class,'chat-question')]"

            # Step 1: Enter an invalid question
            textbox = self.page.locator(self.TEXTBOX_XPATH)
            textbox.wait_for(state="visible", timeout=10000)
            textbox.fill("What is the weather on Mars?")
            print("✅ Entered invalid/unrelated question")

            # Step 2: Click Submit
            submit_button = self.page.locator(self.SUBMIT_BUTTON_XPATH)
            submit_button.wait_for(state="visible", timeout=10000)
            submit_button.click()
            print("✅ Clicked Submit button")

            # Step 3: Wait for Branch New Chat button to appear
            branch_button = self.page.locator(BRANCH_NEW_CHAT_XPATH)
            branch_button.wait_for(state="visible", timeout=15000)
            print("✅ 'Branch New Chat' button appeared")

            # Step 4: Click Branch New Chat
            branch_button.click()
            print("✅ Clicked 'Branch New Chat'")

            # Step 5: Verify that the same question and response are displayed
            self.page.wait_for_timeout(4000)
            question_visible = self.page.locator(QUESTION_TEXT_XPATH).is_visible()
            response_visible = self.page.locator(CHAT_RESPONSE_XPATH).is_visible()

            if question_visible and response_visible:
                print("✅ Question and response from previous chat are visible after branching.")
                return True
            else:
                print("❌ Question or response not visible after branching.")
                return False

        except Exception as e:
            print(f"❌ Error during branch new chat flow: {e}")
            return False
    
    def click_dislike_button(self):
        """
        Clicks on the Dislike button, selects a reason, and submits feedback.
        """
        try:
            logger.info("👎 Clicking on the Dislike button...")
            dislike_button = self.page.locator(self.DISLIKE_BUTTON_XPATH)
            dislike_button.wait_for(state="visible", timeout=20000)
            dislike_button.click()
            logger.info("✅ Dislike button clicked.")
            time.sleep(2)

            # ✅ Try multiple locators for reason options
            reason_locators = [
                "//button[contains(text(),'Not') or contains(text(),'help') or contains(text(),'Relevant')]",
                "//div[contains(@class,'MuiDialogContent-root')]//button",
                "//div[@role='dialog']//button",
                "/html/body/div[3]/div/div[4]/button[1]"  # known working one
            ]

            reason_selected = False
            for locator in reason_locators:
                try:
                    logger.debug(f"🔍 Trying reason locator: {locator}")
                    reason = self.page.locator(locator)
                    reason.wait_for(state="visible", timeout=5000)
                    if reason.count() > 0:
                        reason.first.click()
                        logger.info(f"✅ Clicked reason option using: {locator}")
                        reason_selected = True
                        break
                except Exception as e:
                    logger.debug(f"⚠️ Locator failed: {locator} — {e}")
                    continue

            if not reason_selected:
                logger.error("❌ Could not find any reason option to select.")
                return False

           # ✅ Wait for Submit button to become enabled
            submit_button_xpath = "xpath=/html/body/div[3]/div/button"
            logger.info("🕒 Waiting for Submit button to become enabled...")
            submit_button = self.page.locator(submit_button_xpath)
            submit_button.wait_for(state="visible", timeout=10000)

            # Wait until the button is actually enabled
            self.page.wait_for_function(
                "el => !el.disabled",
                arg=submit_button.element_handle(),
                timeout=10000
            )

            # ✅ Click Submit
            submit_button.click()
            logger.info("✅ Feedback submitted successfully!")


            # ✅ Screenshot after submission
            screenshot_path = f"reports/screenshots/dislike_feedback_{int(time.time())}.png"
            os.makedirs(os.path.dirname(screenshot_path), exist_ok=True)
            self.page.screenshot(path=screenshot_path)
            allure.attach.file(
                screenshot_path,
                name="Dislike_Feedback_Submitted",
                attachment_type=allure.attachment_type.PNG
            )

            return True

        except Exception as e:
            logger.error(f"❌ Failed during dislike feedback flow: {e}")
            return False
 
    def capture_all_mentors(self):
        """
        Captures screenshots of all mentors visible in the scrollable popup.
        """
        try:
            logger.info("🌐 Navigating to Chat Response Page...")
            self.page.goto("https://dev.wadhwanibiz.ai/en/chat/690c35f4c589f5df2f13d813")
            self.page.wait_for_load_state("networkidle", timeout=25000)
            time.sleep(2)  # Additional wait for dynamic content
            logger.info("✅ Navigated to Chat Page.")

            # Take screenshot of initial page state
            initial_screenshot = f"reports/screenshots/mentor_flow_initial_{int(time.time())}.png"
            os.makedirs(os.path.dirname(initial_screenshot), exist_ok=True)
            self.page.screenshot(path=initial_screenshot)
            logger.info(f"📸 Initial page screenshot: {initial_screenshot}")

            # --- Click on Mentor tab ---
            mentor_tab_xpath = "//*[@id='app__layout__inner_content']/div/div/div[4]/div/div[1]/div/div/div[1]"
            logger.info("🟢 Waiting for Mentor tab to be visible...")
            
            try:
                mentor_tab = self.page.locator(f"xpath={mentor_tab_xpath}")
                mentor_tab.wait_for(state="visible", timeout=15000)
                logger.info("✅ Mentor tab is visible")
            except Exception as e:
                logger.error(f"❌ Mentor tab not found: {e}")
                # Take screenshot for debugging
                error_screenshot = f"reports/screenshots/mentor_tab_not_found_{int(time.time())}.png"
                self.page.screenshot(path=error_screenshot)
                allure.attach.file(error_screenshot, name="Mentor_Tab_Not_Found", attachment_type=allure.attachment_type.PNG)
                return False

            self.page.evaluate("(el) => el.scrollIntoView({block: 'center'})", mentor_tab.element_handle())
            time.sleep(1)

            # Retry clicking in multiple safe ways
            tab_clicked = False
            for attempt in range(3):
                try:
                    mentor_tab.click(timeout=10000, force=True)
                    logger.info("✅ Mentor tab clicked successfully.")
                    tab_clicked = True
                    time.sleep(2)  # Wait for popup to appear
                    break
                except Exception as e:
                    logger.warning(f"⚠️ Attempt {attempt+1}/3 to click Mentor tab failed: {e}")
                    if attempt < 2:
                        self.page.mouse.move(100, 100)
                        time.sleep(1)
            
            if not tab_clicked:
                logger.error("❌ Mentor tab could not be clicked after retries")
                error_screenshot = f"reports/screenshots/mentor_tab_click_failed_{int(time.time())}.png"
                self.page.screenshot(path=error_screenshot)
                allure.attach.file(error_screenshot, name="Mentor_Tab_Click_Failed", attachment_type=allure.attachment_type.PNG)
                return False

            # --- Wait for popup ---
            mentor_popup_xpath = "/html/body/div[3]/div/div[4]"
            logger.info("🕒 Waiting for Mentor pop-up to appear...")
            try:
                self.page.wait_for_selector(f"xpath={mentor_popup_xpath}", timeout=15000)
                logger.info("✅ Mentor pop-up appeared.")
            except Exception as e:
                logger.error(f"❌ Mentor pop-up did not appear: {e}")
                error_screenshot = f"reports/screenshots/mentor_popup_not_found_{int(time.time())}.png"
                self.page.screenshot(path=error_screenshot, full_page=True)
                allure.attach.file(error_screenshot, name="Mentor_Popup_Not_Found", attachment_type=allure.attachment_type.PNG)
                return False

            # --- Capture mentors inside popup ---
            mentor_cards_xpath = "/html/body/div[3]/div/div[4]/div/div"
            scroll_container_xpath = "/html/body/div[3]/div/div[4]/div"
            
            try:
                scroll_container = self.page.locator(f"xpath={scroll_container_xpath}")
                scroll_container.wait_for(state="visible", timeout=5000)
                logger.info("✅ Scroll container found")
            except Exception as e:
                logger.error(f"❌ Scroll container not found: {e}")
                error_screenshot = f"reports/screenshots/scroll_container_not_found_{int(time.time())}.png"
                self.page.screenshot(path=error_screenshot, full_page=True)
                allure.attach.file(error_screenshot, name="Scroll_Container_Not_Found", attachment_type=allure.attachment_type.PNG)
                return False

            mentors = self.page.locator(f"xpath={mentor_cards_xpath}")
            screenshot_dir = "reports/screenshots/mentors"
            os.makedirs(screenshot_dir, exist_ok=True)
            captured = 0
            seen_cards = set()
            last_scroll = 0
            max_scroll_attempts = 20  # Prevent infinite loops
            scroll_attempts = 0

            logger.info("🧑‍🏫 Starting to capture mentors...")

            while scroll_attempts < max_scroll_attempts:
                scroll_attempts += 1
                count = mentors.count()
                logger.info(f"🔍 Found {count} mentor cards in current view (attempt {scroll_attempts})")
                
                if count == 0:
                    logger.warning("⚠️ No mentors found in this view.")
                    # Try alternative selector
                    alt_mentor_xpath = "//*[@id='app__layout__inner_content']//div[contains(@class,'mentor') or contains(@class,'card')]"
                    alt_count = self.page.locator(f"xpath={alt_mentor_xpath}").count()
                    logger.info(f"🔍 Alternative selector found {alt_count} elements")
                    if alt_count == 0:
                        break
                    else:
                        mentors = self.page.locator(f"xpath={alt_mentor_xpath}")
                        count = alt_count

                for i in range(count):
                    try:
                        card = mentors.nth(i)
                        if not card.is_visible():
                            logger.debug(f"⏭️ Card {i+1} is not visible, skipping")
                            continue
                        
                        # Generate unique key for this card
                        try:
                            key = card.inner_text(timeout=2000)[:50].strip()
                            if not key:
                                key = f"mentor_{i}_{scroll_attempts}"
                        except Exception:
                            key = f"mentor_{i}_{scroll_attempts}"
                        
                        if key in seen_cards:
                            logger.debug(f"⏭️ Card {i+1} already captured (key: {key[:20]}...)")
                            continue
                        
                        seen_cards.add(key)
                        logger.info(f"📸 Capturing mentor {captured+1} (key: {key[:30]}...)")

                        # Scroll card into view
                        card.scroll_into_view_if_needed()
                        time.sleep(0.5)
                        
                        # Capture screenshot
                        path = os.path.join(screenshot_dir, f"mentor_{captured+1}.png")
                        card.screenshot(path=path)
                        allure.attach.file(
                            path,
                            name=f"Mentor_{captured+1}",
                            attachment_type=allure.attachment_type.PNG
                        )
                        logger.info(f"✅ Captured mentor screenshot: {path}")
                        captured += 1
                    except Exception as e:
                        logger.warning(f"⚠️ Could not capture mentor {i+1}: {e}")
                        continue

                # Scroll down
                try:
                    scroll_container_handle = scroll_container.element_handle()
                    if scroll_container_handle:
                        self.page.evaluate("(el) => el.scrollBy(0, 400)", scroll_container_handle)
                        time.sleep(1.5)
                        
                        # Check if we've reached the end
                        new_scroll = self.page.evaluate("(el) => el.scrollTop", scroll_container_handle)
                        if new_scroll == last_scroll:
                            logger.info("✅ Reached end of mentor list (no scroll change).")
                            break
                        last_scroll = new_scroll
                    else:
                        logger.warning("⚠️ Could not get scroll container handle")
                        break
                except Exception as e:
                    logger.warning(f"⚠️ Scroll failed: {e}")
                    break

            if captured > 0:
                logger.info(f"✅ Successfully captured {captured} mentor screenshots.")
                # Take final screenshot of popup
                final_screenshot = os.path.join(screenshot_dir, f"mentor_popup_final_{int(time.time())}.png")
                self.page.screenshot(path=final_screenshot)
                allure.attach.file(final_screenshot, name="Mentor_Popup_Final", attachment_type=allure.attachment_type.PNG)
                return True
            else:
                logger.error("❌ No mentor screenshots captured.")
                # Take screenshot for debugging
                no_capture_screenshot = f"reports/screenshots/mentor_no_capture_{int(time.time())}.png"
                self.page.screenshot(path=no_capture_screenshot, full_page=True)
                allure.attach.file(no_capture_screenshot, name="Mentor_No_Capture", attachment_type=allure.attachment_type.PNG)
                return False

        except Exception as e:
            logger.error(f"❌ Mentor capture flow failed: {e}")
            import traceback
            logger.error(f"📋 Traceback: {traceback.format_exc()}")
            # Take error screenshot
            error_screenshot = f"reports/screenshots/mentor_capture_error_{int(time.time())}.png"
            os.makedirs(os.path.dirname(error_screenshot), exist_ok=True)
            try:
                self.page.screenshot(path=error_screenshot, full_page=True)
                allure.attach.file(error_screenshot, name="Mentor_Capture_Error", attachment_type=allure.attachment_type.PNG)
            except:
                pass
            return False

    def capture_all_live_sessions(self):
        """
        Captures screenshots of all Live Sessions visible in the scrollable popup.
        """
        try:
            logger.info("🌐 Navigating to Chat Response Page...")
            self.page.goto("https://dev.wadhwanibiz.ai/en/chat/690c4583c589f5df2f13d814")
            self.page.wait_for_load_state("networkidle", timeout=25000)
            logger.info("✅ Navigated to Chat Page.")

            # --- Click on Live Session tab ---
            live_tab_xpath = "//*[@id='app__layout__inner_content']/div/div/div[4]/div/div[1]/div/div/div[2]"
            live_tab = self.page.locator(f"xpath={live_tab_xpath}")

            logger.info("🟢 Waiting for Live Session tab to be visible...")
            live_tab.wait_for(state="visible", timeout=15000)
            self.page.evaluate("(el) => el.scrollIntoView({block: 'center'})", live_tab.element_handle())
            time.sleep(1)

            # Retry clicking in multiple safe ways
            for attempt in range(3):
                try:
                    live_tab.click(timeout=10000, force=True)
                    logger.info("✅ Live Session tab clicked successfully.")
                    break
                except Exception as e:
                    logger.warning(f"⚠️ Attempt {attempt+1}/3 to click Live Session tab failed: {e}")
                    self.page.mouse.move(100, 100)
                    time.sleep(1)
            else:
                raise Exception("Live Session tab could not be clicked after retries")

            # --- Wait for popup ---
            popup_xpath = "/html/body/div[3]/div/div[4]"
            self.page.wait_for_selector(f"xpath={popup_xpath}", timeout=15000)
            logger.info("✅ Live Session pop-up appeared.")

            # --- Capture Live Session cards ---
            card_xpath = "/html/body/div[3]/div/div[4]/div/div/div"
            scroll_container = self.page.locator(f"xpath=/html/body/div[3]/div/div[4]/div")
            cards = self.page.locator(f"xpath={card_xpath}")

            screenshot_dir = "reports/screenshots/live_sessions"
            os.makedirs(screenshot_dir, exist_ok=True)
            captured = 0
            seen_cards = set()
            last_scroll = 0

            logger.info("🎥 Starting to capture Live Session cards...")

            while True:
                count = cards.count()
                if count == 0:
                    logger.warning("⚠️ No live sessions found in this view.")
                    break

                for i in range(count):
                    card = cards.nth(i)
                    if not card.is_visible():
                        continue
                    try:
                        key = card.inner_text(timeout=3000)[:50]
                    except Exception:
                        key = f"session_{i}"
                    if key in seen_cards:
                        continue
                    seen_cards.add(key)

                    try:
                        card.scroll_into_view_if_needed()
                        time.sleep(1)
                        path = os.path.join(screenshot_dir, f"live_session_{captured+1}.png")
                        card.screenshot(path=path)
                        allure.attach.file(
                            path,
                            name=f"Live_Session_{captured+1}",
                            attachment_type=allure.attachment_type.PNG
                        )
                        logger.info(f"📸 Captured live session screenshot: {path}")
                        captured += 1
                    except Exception as e:
                        logger.warning(f"⚠️ Could not capture session {i+1}: {e}")

                # Scroll down
                self.page.evaluate("(el) => el.scrollBy(0, 400)", scroll_container.element_handle())
                time.sleep(1.5)

                # Stop if end of list reached
                new_scroll = self.page.evaluate("(el) => el.scrollTop", scroll_container.element_handle())
                if new_scroll == last_scroll:
                    logger.info("✅ Reached end of live session list.")
                    break
                last_scroll = new_scroll

            if captured > 0:
                logger.info(f"✅ Captured {captured} live session screenshots successfully.")
                return True
            else:
                logger.error("❌ No live session screenshots captured.")
                return False

        except Exception as e:
            logger.error(f"❌ Live session capture flow failed: {e}")
            return False
    
    def capture_all_resources(self):
        """
        Captures screenshots of Resources in two batches (first 5, then next 5)
        from the scrollable popup.
        """
        resources_tab_xpath = "xpath=//*[@id='app__layout__inner_content']/div/div/div[4]/div/div[1]/div/div/div[3]"
        resources_popup_xpath = "xpath=/html/body/div[2]/div/div[4]"
        resources_card_xpath = "xpath=/html/body/div[2]/div/div[4]/div/a"

        try:
            logger.info("🌐 Navigating to Chat Response Page...")
            self.page.goto("https://dev.wadhwanibiz.ai/en/chat/690c35f4c589f5df2f13d813")
            self.page.wait_for_load_state("networkidle", timeout=25000)
            logger.info("✅ Navigated to Chat Page successfully.")

            # --- Click on Resources tab ---
            logger.info("🟢 Waiting for Resources tab to be visible...")
            resources_tab = self.page.locator(resources_tab_xpath)
            resources_tab.wait_for(state="visible", timeout=15000)

            el = resources_tab.element_handle()
            self.page.evaluate("(el) => el.scrollIntoView({block: 'center'})", el)
            time.sleep(1)

            # Safe click retries
            for attempt in range(3):
                try:
                    resources_tab.click(timeout=10000, force=True)
                    logger.info("✅ Resources tab clicked successfully.")
                    break
                except Exception as e:
                    logger.warning(f"⚠️ Attempt {attempt+1}/3 to click Resources tab failed: {e}")
                    time.sleep(1)
            else:
                raise Exception("Resources tab could not be clicked after retries")

            # --- Wait for popup ---
            logger.info("🕒 Waiting for Resources pop-up...")
            self.page.wait_for_selector(resources_popup_xpath, timeout=15000)
            logger.info("✅ Resources pop-up appeared.")
            time.sleep(2)

            # --- Setup for capture ---
            scroll_container = self.page.locator(resources_popup_xpath)
            screenshot_dir = "reports/screenshots/resources"
            os.makedirs(screenshot_dir, exist_ok=True)

            # --- Batch 1: Capture first 5 resources ---
            logger.info("📸 Capturing first batch of resources...")
            scroll_container.scroll_into_view_if_needed()
            time.sleep(1)

            batch1_path = os.path.join(screenshot_dir, "resources_batch_1.png")
            scroll_container.screenshot(path=batch1_path)
            allure.attach.file(
                batch1_path,
                name="Resources_Batch_1",
                attachment_type=allure.attachment_type.PNG
            )
            logger.info(f"✅ Captured first batch: {batch1_path}")

            # --- Scroll down to show next 5 ---
            logger.info("🔽 Scrolling to show next batch of resources...")
            self.page.evaluate("(el) => el.scrollBy(0, el.scrollHeight / 2)", scroll_container.element_handle())
            time.sleep(2)

            # --- Batch 2: Capture next 5 resources ---
            batch2_path = os.path.join(screenshot_dir, "resources_batch_2.png")
            scroll_container.screenshot(path=batch2_path)
            allure.attach.file(
                batch2_path,
                name="Resources_Batch_2",
                attachment_type=allure.attachment_type.PNG
            )
            logger.info(f"✅ Captured second batch: {batch2_path}")

            logger.info("🎉 Successfully captured both batches of resource screenshots.")
            return True

        except Exception as e:
            logger.error(f"❌ Resource capture flow failed: {e}")
            return False
    def ask_action_plan_and_capture_explore(self):
        try:
            logger.info("🗣️ Asking first question: How to grow my potato business")
            textbox = self.page.locator(self.TEXTBOX_XPATH)
            textbox.wait_for(state="visible", timeout=10000)
            textbox.fill("How to grow my potato business")

            submit_button = self.page.locator(self.SUBMIT_BUTTON_XPATH)
            submit_button.wait_for(state="visible", timeout=10000)
            submit_button.click()
            logger.info("✅ Submitted first question")
            self.page.wait_for_timeout(6000)

            # ✅ Step 2: Ask follow-up question
            followup_question = "Can you give me Action plan"
            logger.info(f"🗣️ Asking follow-up question: {followup_question}")
            self.page.locator(self.followup_textbox_xpath).fill(followup_question)
            self.page.locator(self.followup_submit_xpath).click()
            logger.info("✅ Submitted follow-up question")
            self.page.wait_for_timeout(9000)

            # ✅ Step 3: Wait for Action Plan response
            logger.info("📋 Waiting for Action Plan response...")
            action_plan_xpath = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[4]/div/div"
            response_area = self.page.locator(action_plan_xpath).first
            response_area.wait_for(state="visible", timeout=20000)

            # ✅ Step 4: Capture Action Plan Screenshot
            screenshot_dir = "reports/screenshots/action_plan"
            os.makedirs(screenshot_dir, exist_ok=True)

            logger.info("📜 Scrolling Action Plan section for full view...")
            for _ in range(3):
                self.page.mouse.wheel(0, 800)
                self.page.wait_for_timeout(1000)

            action_plan_screenshot = os.path.join(screenshot_dir, f"action_plan_{int(time.time())}.png")
            response_area.screenshot(path=action_plan_screenshot)
            allure.attach.file(
                action_plan_screenshot,
                name="Action_Plan_Response",
                attachment_type=allure.attachment_type.PNG
            )
            logger.info("📸 Captured Action Plan screenshot")

            # ✅ Step 5: Find and click Explore button
            explore_button_xpath = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[4]/div/div/div/div/div[2]/div/div[1]/div/div[2]/button"
            logger.info("🔎 Searching for Explore button...")

            for attempt in range(6):
                if self.page.locator(explore_button_xpath).is_visible():
                    logger.info(f"✅ Explore button found (attempt {attempt+1})")
                    break
                self.page.mouse.wheel(0, 1000)
                self.page.wait_for_timeout(1000)
            else:
                raise Exception("❌ Explore button not visible after multiple scrolls")

            explore_button = self.page.locator(explore_button_xpath)
            explore_button.scroll_into_view_if_needed()
            self.page.wait_for_timeout(1000)

            # ✅ Scroll up slightly so button is fully visible (avoid textbox overlay)
            self.page.mouse.wheel(0, -600)
            self.page.wait_for_timeout(1000)

            # Capture screenshot of Explore button clearly visible
            explore_button_screenshot = os.path.join(screenshot_dir, f"explore_button_visible_{int(time.time())}.png")
            self.page.screenshot(path=explore_button_screenshot, full_page=True)
            allure.attach.file(
                explore_button_screenshot,
                name="Explore_Button_Visible",
                attachment_type=allure.attachment_type.PNG
            )
            logger.info("📸 Captured Explore button visible screenshot")

            # ✅ Click Explore button safely
            explore_button.click(force=True)
            logger.info("🧭 Explore button clicked")

            # ✅ Re-enable pointer events for chat area
            self.page.evaluate("""
                () => {
                    const chat = document.querySelector('.messages-container');
                    if (chat) chat.style.pointerEvents = 'auto';
                }
            """)

            # ✅ Step 6: Wait until Explore response is fully generated
            logger.info("🕒 Waiting for Explore response to load completely...")
            explore_response_xpath = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[2]/div/div/div/div"
            explore_response = self.page.locator(explore_response_xpath).first

            explore_response.wait_for(state="visible", timeout=30000)
            self.page.wait_for_timeout(3000)

            # ✅ Step 7: Capture Explore Response screenshot
            self.page.mouse.wheel(0, -800)
            explore_screenshot = os.path.join(screenshot_dir, f"explore_response_{int(time.time())}.png")
            self.page.screenshot(path=explore_screenshot, full_page=True)
            allure.attach.file(
                explore_screenshot,
                name="Explore_Response",
                attachment_type=allure.attachment_type.PNG
            )
            logger.info("📸 Captured Explore response screenshot")

            logger.info("✅ Completed Action Plan + Explore flow successfully")
            return True

        except Exception as e:
            logger.error(f"❌ Action Plan and Explore flow failed: {e}")
            error_path = f"reports/screenshots/error_action_plan_{int(time.time())}.png"
            os.makedirs(os.path.dirname(error_path), exist_ok=True)
            self.page.screenshot(path=error_path, full_page=True)
            allure.attach.file(error_path, name="Error_Action_Plan", attachment_type=allure.attachment_type.PNG)
            return False

        
    def branch_followup_chat_flow(self):
        """
        1. Ask a valid question and submit.
        2. Ask a follow-up unrelated question and submit.
        3. Wait for 'Branch New Chat' button to appear.
        4. Click 'Branch New Chat' and verify that the old response (follow-up) still appears.
        """
        try:
            # ✅ Step 1: Ask a valid business question
            logger.info("🟢 Asking first valid question...")
            textbox = self.page.locator(self.TEXTBOX_XPATH)
            textbox.wait_for(state="visible", timeout=10000)
            textbox.fill("How to grow my potato business")

            submit_button = self.page.locator(self.SUBMIT_BUTTON_XPATH)
            submit_button.wait_for(state="visible", timeout=10000)
            submit_button.click()
            logger.info("✅ Submitted first question: How to grow my potato business")

            # Wait for response
            self.page.wait_for_timeout(6000)

            # ✅ Step 2: Ask follow-up question (non-business related)
            logger.info("🟡 Asking follow-up unrelated question...")
            followup_textbox_xpath = "//*[@id='app__layout__inner_content']/div/div/div[4]/div/div[2]/textarea"
            followup_submit_xpath = "//*[@id='app__layout__inner_content']/div/div/div[4]/div/div[2]/div/button"

            followup_textbox = self.page.locator(followup_textbox_xpath)
            followup_textbox.wait_for(state="visible", timeout=10000)
            followup_textbox.fill("What is semiconductor")

            followup_submit = self.page.locator(followup_submit_xpath)
            followup_submit.wait_for(state="visible", timeout=10000)
            followup_submit.click()
            logger.info("✅ Submitted follow-up question: What is semiconductor")

            # Wait for branch button to appear
            branch_button_xpath = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[4]/div/div/div/div/button"
            logger.info("🕒 Waiting for 'Branch New Chat' button...")
            branch_button = self.page.locator(branch_button_xpath)
            branch_button.wait_for(state="visible", timeout=15000)
            logger.info("✅ 'Branch New Chat' button appeared!")

            # ✅ Scroll the button into full view (center)
            branch_button.evaluate("el => el.scrollIntoView({behavior: 'smooth', block: 'center'})")
            self.page.wait_for_timeout(1500)

            # ✅ Capture screenshot showing the button clearly
            screenshot_path_button = f"reports/screenshots/branch_button_visible_{int(time.time())}.png"
            os.makedirs(os.path.dirname(screenshot_path_button), exist_ok=True)
            self.page.screenshot(path=screenshot_path_button)
            allure.attach.file(
                screenshot_path_button,
                name="Branch_New_Chat_Button",
                attachment_type=allure.attachment_type.PNG
            )
            logger.info("📸 Captured screenshot with 'Branch New Chat' button clearly visible")

            # ✅ Step 4: Click Branch New Chat
            branch_button.click()
            logger.info("✅ Clicked 'Branch New Chat'")

           # ✅ Step 5: Verify that previous (follow-up) response still appears
            old_response_xpath = "//*[@id='app__layout__inner_content']/div/div/div[3]/div[2]"

            # Scroll up a bit just in case
            self.page.evaluate("window.scrollBy(0, -400)")

            try:
                self.page.locator(old_response_xpath).wait_for(state="visible", timeout=15000)
                logger.info("✅ Old response related to 'semiconductor' is visible after branching.")
                old_response_visible = True
            except Exception:
                logger.warning("⚠️ Old response not visible after branching even after waiting 15s.")
                old_response_visible = False


            # ✅ Final screenshot
            screenshot_path = f"reports/screenshots/branch_followup_{int(time.time())}.png"
            os.makedirs(os.path.dirname(screenshot_path), exist_ok=True)
            self.page.screenshot(path=screenshot_path)
            allure.attach.file(
                screenshot_path,
                name="Branch_Followup_Chat",
                attachment_type=allure.attachment_type.PNG
            )

            return old_response_visible

        except Exception as e:
            logger.error(f"❌ Error during branch follow-up chat flow: {e}")
            return False