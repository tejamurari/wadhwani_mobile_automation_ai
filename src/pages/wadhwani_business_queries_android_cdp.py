"""
Wadhwani Business Queries Object for Android CDP

This module contains the Android CDP-compatible page object for the Wadhwani Biz AI home page,
providing methods to interact with home screen elements and functionality on Android Chrome via CDP.
"""

import sys
import os
import allure
import time
from loguru import logger
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from src.pages.wadhwani_xpaths import BusinessQueriesXPaths


# Add project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

from src.core.android_cdp_base_test import AndroidCDPBaseTest
from src.utils.adb_utils import ADBUtils


class WadhwaniBusinessQueriesAndroidCDP:
    """Page Object for Wadhwani Biz AI BusinessQueries (Android CDP)."""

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


    def ask_question(self, question_text: str):
        """
        Enters a business query into the textbox and sends it.
        Navigates to fixed chat page URL as required.
        """
        try:
        

            logger.info("✍️ Typing business question...")
            input_box = self.page.locator(BusinessQueriesXPaths.TEXTBOX_XPATH)
            input_box.wait_for(state="visible", timeout=10000)
            input_box.fill(question_text)

            send_button = self.page.locator(BusinessQueriesXPaths.SUBMIT_BUTTON_XPATH)
            send_button.wait_for(state="visible", timeout=10000)
            send_button.click()

            logger.info("📨 Question submitted successfully.")
            return True

        except Exception as e:
            logger.error(f"❌ Failed to send business query: {e}")
            screenshot = f"reports/screenshots/error_business_query_{int(time.time())}.png"
            self.page.screenshot(path=screenshot)
            allure.attach.file(
                screenshot,
                name="Error_Business_Query",
                attachment_type=allure.attachment_type.PNG
            )
            return False
        
    def ask_followup_question(self, question_text: str, timeout: int = 60000):
        """
        Sends a follow-up question inside the chat page and waits for response.
        """
        try:
            logger.info(f"✍️ Typing follow-up question: {question_text}")
            input_box = self.page.locator(BusinessQueriesXPaths.CHAT_TEXTBOX)
            input_box.wait_for(state="visible", timeout=10000)
            input_box.fill(question_text)

            send_button = self.page.locator(BusinessQueriesXPaths.CHAT_SUBMIT_BUTTON)
            send_button.wait_for(state="visible", timeout=10000)
            send_button.click()

            logger.info("📨 Question submitted. Waiting for response...")

            # Wait for follow-up response container to be visible and contain text
            response_locator = self.page.locator(BusinessQueriesXPaths.FOLLOWUP_RESPONSE_CONTAINER)
            response_locator.wait_for(state="visible", timeout=timeout)

            response_text = response_locator.inner_text(timeout=timeout)
            if not response_text.strip():
                raise Exception("Follow-up response container loaded but empty.")

            logger.info(f"✅ Follow-up response received: {response_text[:50]}...")
            return True

        except Exception as e:
            logger.error(f"❌ Failed to send follow-up business query: {e}")
            screenshot = f"reports/screenshots/error_followup_query_{int(time.time())}.png"
            os.makedirs(os.path.dirname(screenshot), exist_ok=True)
            self.page.screenshot(path=screenshot)
            allure.attach.file(
                screenshot,
                name="Error_Followup_Query",
                attachment_type=allure.attachment_type.PNG
            )
            return False

    def verify_business_query_and_related_questions(self):
        """
        Verify that after asking a valid business query (e.g., 'How to start the business'),
        a relevant response is displayed along with related questions below it.
        """
        try:
            logger.info("🧠 Starting test: Verify business query and related questions display")

            # ✅ Step 1: Enter a valid business query
            query = "How to start the business"
            logger.info(f"💬 Asking query: {query}")
            textbox = self.page.locator(BusinessQueriesXPaths.TEXTBOX_XPATH)
            textbox.wait_for(state="visible", timeout=10000)
            textbox.fill(query)

            submit_btn = self.page.locator(BusinessQueriesXPaths.SUBMIT_BUTTON_XPATH)
            submit_btn.wait_for(state="visible", timeout=10000)
            submit_btn.click()
            logger.info("✅ Submitted valid business query")

            # ✅ Step 2: Wait for response to appear
            logger.info("⏳ Waiting for relevant response to load...")
            response_locator = self.page.locator(BusinessQueriesXPaths.res_xpath).first
            response_locator.wait_for(state="visible", timeout=30000)
            response_text = response_locator.inner_text().strip()

            # ✅ Step 3: Validate the response content
            if not response_text:
                raise Exception("❌ Response text is empty after asking business query.")
            logger.info(f"✅ Response received: {response_text[:150]}...")

            # ✅ Step 4: Scroll to related questions area
            logger.info("📜 Scrolling to related questions section...")
            self.page.mouse.wheel(0, 1000)
            self.page.wait_for_timeout(2000)

            # ✅ Step 5: Verify related questions are displayed
            related_section = self.page.locator(BusinessQueriesXPaths.related_xpath)
            related_section.wait_for(state="visible", timeout=20000)
            related_text = related_section.inner_text().strip()

            if not related_text:
                raise Exception("❌ Related questions section is empty or not visible.")
            logger.info(f"✅ Related questions displayed: {related_text[:120]}...")

            # ✅ Step 6: Capture screenshot for Allure report
            screenshot_dir = "reports/screenshots/business_query"
            os.makedirs(screenshot_dir, exist_ok=True)
            screenshot_path = os.path.join(screenshot_dir, f"related_questions_{int(time.time())}.png")
            self.page.screenshot(path=screenshot_path, full_page=True)
            allure.attach.file(
                screenshot_path,
                name="Related_Questions_Section",
                attachment_type=allure.attachment_type.PNG
            )
            logger.info("📸 Captured screenshot of related questions")

            logger.info("✅ Test passed: Relevant response and related questions displayed successfully")
            return True

        except Exception as e:
            logger.error(f"❌ Business query and related question verification failed: {e}")
            error_path = f"reports/screenshots/error_business_query_{int(time.time())}.png"
            os.makedirs(os.path.dirname(error_path), exist_ok=True)
            self.page.screenshot(path=error_path, full_page=True)
            allure.attach.file(
                error_path,
                name="Error_Business_Query",
                attachment_type=allure.attachment_type.PNG
            )
            return False
    

    def verify_related_questions_flow(self):
        try:
            question = "How to grow my business"
            logger.info(f"💬 Asking business question: {question}")

            # Type the question
            input_box = self.page.locator(BusinessQueriesXPaths.TEXTBOX_XPATH)
            input_box.wait_for(state="visible", timeout=15000)
            input_box.fill(question)

            # Click Send button
            send_btn = self.page.locator(BusinessQueriesXPaths.SUBMIT_BUTTON_XPATH)
            send_btn.click()

            logger.info("⏳ Waiting for main bot response...")
            self.page.wait_for_timeout(4000)

            # Wait for main response
            self.page.locator(BusinessQueriesXPaths.MAIN_RESPONSE_BLOCK).wait_for(
                state="visible", timeout=40000
            )
            logger.info("📌 Main response loaded.")

            # --- WAIT UNTIL RELATED QUESTIONS ARE FULLY VISIBLE ---
            related_section = self.page.locator(BusinessQueriesXPaths.RELATED_QUESTIONS_SECTION)
            related_section.wait_for(state="visible", timeout=30000)

            # Small delay to allow inner items to load
            self.page.wait_for_timeout(2000)

            # ---- SCROLL RELATED QUESTIONS INTO VIEW BEFORE SCREENSHOT ----
            self.page.evaluate("el => el.scrollIntoView({behavior: 'smooth', block: 'center'})",
                            related_section.element_handle())
            self.page.wait_for_timeout(1500)

           # ---- SCREENSHOT RELATED QUESTIONS INSIDE ALLORE STEP ----
            with allure.step("📸 Verify user can select a related question and view a new response"):
                related_q_path = "reports/screenshots/related_questions.png"
                self.page.screenshot(path=related_q_path, full_page=True)
                allure.attach.file(
                    related_q_path,
                    name="Related_Questions",
                    attachment_type=allure.attachment_type.PNG
                )
                logger.info(f"📸 Screenshot captured: {related_q_path}")


            # Click 1st related question
            first_question = self.page.locator(BusinessQueriesXPaths.RELATED_QUESTION_BUTTON)
            related_text = first_question.inner_text()
            first_question.click()
            logger.info(f"👉 Clicked related question: {related_text}")

          # --- WAIT FOR NEW BOT RESPONSE ---
            new_response = self.page.locator(BusinessQueriesXPaths.MAIN_RESPONSE_BLOCK)

            # Wait until the block appears
            new_response.wait_for(state="visible", timeout=40000)

            # EXTRA WAIT to ensure full answer is generated
            logger.info("⏳ Waiting extra time for chatbot to finish generating response...")
            self.page.wait_for_timeout(6000)   # <-- 6 seconds extra wait

            # Now read the text
            response_text = new_response.inner_text().strip()


            # ---- SCROLL TO NEW RESPONSE BEFORE TAKING SCREENSHOT ----
            self.page.evaluate("el => el.scrollIntoView({behavior: 'smooth', block: 'center'})",
                            new_response.element_handle())
            self.page.wait_for_timeout(1500)

            # ---- SCREENSHOT NEW RESPONSE ----
            with allure.step("🧪 Validate that selecting a related question generated a new response"):
                new_resp_path = "reports/screenshots/related_question_response.png"

            # ---- SCREENSHOT NEW RESPONSE ----
            self.page.screenshot(path=new_resp_path, full_page=True)
            logger.info(f"📸 Screenshot captured: {new_resp_path}")

            # Attach screenshot to Allure
            allure.attach.file(
                new_resp_path,
                name="Related Question Response",
                attachment_type=allure.attachment_type.PNG
            )

            # --- VALIDATION ---
            if len(response_text.strip()) > 0:
                logger.info("✅ New response loaded successfully.")
                return True

            logger.error("❌ New response text empty!")
            return False

        except Exception as e:
            logger.error(f"❌ verify_related_questions_flow FAILED: {e}")
            return False
  
    def branch_followup_chat_flow(self):
        """
        Follow-up Chat Branching Flow:
        1. Navigate directly to existing chat link
        2. Ask a follow-up unrelated question
        3. Wait for 'Branch New Chat' button
        4. Click it & verify previous response stays
        """
        try:
             # -------------------------------
            #  Ask first question
            # -------------------------------
            logger.info("💬 Asking first question: How to grow my business")
            first_resp = self.ask_question("How to grow my business")

            if not first_resp:
                logger.error("❌ First response not loaded!")
                return False

            # -------------------------------
            # Ask follow-up question
            # -------------------------------
            logger.info("💬 Asking follow-up question: What is semiconductor")
            second_resp = self.ask_followup_question("What is semiconductor")

            if not second_resp:
                logger.error("❌ Second (follow-up) response not loaded!")
                return False

            # EXTRA WAIT to ensure Branch button becomes visible
            self.page.wait_for_timeout(2000)

            # Wait for Branch New Chat button to appear
            branch_btn = self.page.locator(BusinessQueriesXPaths.BRANCH_BUTTON)
            logger.info("⏳ Waiting for 'Branch New Chat' button...")
            branch_btn.wait_for(state="visible", timeout=25000)

            logger.info("✅ Branch New Chat button appeared!")

            # Scroll into view
            branch_btn.evaluate("el => el.scrollIntoView({behavior: 'smooth', block: 'center'})")
            self.page.wait_for_timeout(1500)

            # Screenshot
            screenshot_path = f"reports/screenshots/branch_button_{int(time.time())}.png"
            os.makedirs(os.path.dirname(screenshot_path), exist_ok=True)
            self.page.screenshot(path=screenshot_path)

            allure.attach.file(
                screenshot_path,
                name="Branch_New_Chat_Button",
                attachment_type=allure.attachment_type.PNG
            )

            logger.info("📸 Screenshot of Branch New Chat button captured.")

            return True

        except Exception as e:
            logger.error(f"❌ verify_branch_button_flow FAILED: {e}")
            return False
        
    def branch_new_chat_flow(self):
        """
        Correct branching flow:
        1. Ask first question
        2. Ask follow-up question so that Branch New Chat button appears
        3. Click Branch New Chat
        4. Validate previous response appears in the branched chat
        """
        try:
            # -------------------------------
            #  Ask first question
            # -------------------------------
            logger.info("💬 Asking first question: How to grow my business")
            first_resp = self.ask_question("How to grow my business")

            if not first_resp:
                logger.error("❌ First response not loaded!")
                return False

            # -------------------------------
            # Ask follow-up question
            # -------------------------------
            logger.info("💬 Asking follow-up question: What is semiconductor")
            second_resp = self.ask_followup_question("What is semiconductor")

            if not second_resp:
                logger.error("❌ Second (follow-up) response not loaded!")
                return False

            # EXTRA WAIT to ensure Branch button becomes visible
            self.page.wait_for_timeout(2000)


            # STEP 3: Click Branch New Chat
            logger.info("🔀 Clicking Branch New Chat button")
            branch_btn = self.page.locator(BusinessQueriesXPaths.BRANCH_BUTTON)
            branch_btn.wait_for(state="visible", timeout=15000)
            
            # ✅ Step 4: Click Branch New Chat
            branch_btn.click()
            logger.info("✅ Clicked 'Branch New Chat'")

           # ✅ Step 5: Verify that previous (follow-up) response still appears
            old_response_xpath = BusinessQueriesXPaths.OLD_RESPONSE_BLOCK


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

    def verify_action_plan_response(self):
        try:
            logger.info("💬 Asking: Action plan")
            
            # -------------------------------------
            # STEP 1: Type question and screenshot it
            # -------------------------------------
            question = "Action plan"
            
            # Locate textbox
            input_box = self.page.locator(BusinessQueriesXPaths.TEXTBOX_XPATH)
            input_box.wait_for(state="visible", timeout=15000)

            # Type text manually (instead of ask_question() first)
            input_box.fill(question)
            logger.info("📌 Question typed into textbox.")

            # Screenshot question typed in textbox
            question_ss = f"reports/screenshots/action_plan_question_{int(time.time())}.png"
            os.makedirs(os.path.dirname(question_ss), exist_ok=True)
            self.page.screenshot(path=question_ss, full_page=True)

            allure.attach.file(
                question_ss,
                name="ActionPlan_Question_Typed",
                attachment_type=allure.attachment_type.PNG
            )

            logger.info("📸 Screenshot captured for question typed in textbox.")

            # Now click submit
            send_button = self.page.locator(BusinessQueriesXPaths.SUBMIT_BUTTON_XPATH)
            send_button.click()

            # -------------------------------------
            # STEP 2: WAIT FOR ACTION PLAN RESPONSE BLOCK
            # -------------------------------------
            action_locator = self.page.locator(BusinessQueriesXPaths.ACTION_PLAN_RESPONSE)
            action_locator.wait_for(state="visible", timeout=30000)
            logger.info("📌 Action Plan container is visible.")

            # -------------------------------------
            # STEP 3: WAIT FOR COMPLETE RESPONSE (STABILITY CHECK)
            # -------------------------------------
            logger.info("⏳ Waiting for Action Plan response to finish loading...")

            last_text = ""
            stable_count = 0
            MAX_STABLE = 3
            MAX_WAIT = 40
            SLEEP = 1

            for _ in range(MAX_WAIT):
                current_text = action_locator.inner_text().strip()

                if current_text == last_text and len(current_text) > 20:
                    stable_count += 1
                else:
                    stable_count = 0

                last_text = current_text

                if stable_count >= MAX_STABLE:
                    logger.info("✅ Full Action Plan response loaded.")
                    break

                time.sleep(SLEEP)
            else:
                logger.error("❌ Response never stabilized — incomplete text.")
                return False

            # -------------------------------------
            # STEP 4: SCROLL + RESPONSE SCREENSHOT
            # -------------------------------------
            self.page.evaluate("window.scrollBy(0, 500)")
            self.page.wait_for_timeout(1500)

            response_ss = f"reports/screenshots/action_plan_response_{int(time.time())}.png"
            self.page.screenshot(path=response_ss, full_page=True)

            allure.attach.file(
                response_ss,
                name="ActionPlan_Response",
                attachment_type=allure.attachment_type.PNG
            )

            logger.info("📸 Screenshot captured after full response loaded.")

            return True

        except Exception as e:
            logger.error(f"❌ Error in verify_action_plan_response: {e}")
            return False
 
    @allure.step("Verify Explore button flow after Action Plan response")
    def verify_explore_button_flow(self, action_plan_text="Action Plan"):
        """
        Steps:
        1. Reuse Action Plan verification
        2. Click Explore button
        3. Wait for explore response
        4. Validate question appears as a tab
        5. Capture screenshots AFTER full response loads
        """

        # ------------------------------------
        # Step 1 — Reuse Action Plan Response flow
        # ------------------------------------
        action_result = self.verify_action_plan_response()
        if not action_result:
            return False

        # ------------------------------------
        # Step 2 — Click Explore button
        # ------------------------------------
        with allure.step("Clicking on the Explore button"):
            try:
                explore_btn = self.page.locator(BusinessQueriesXPaths.EXPLORE_BUTTON)
                explore_btn.wait_for(state="visible", timeout=20000)
                explore_btn.click()
                self.page.wait_for_timeout(1000)
            except Exception as e:
                allure.attach(str(e), "Explore Button Error", allure.attachment_type.TEXT)
                return False

        # ------------------------------------
        # Step 3 — Wait for Explore Response
        # ------------------------------------
        with allure.step("Waiting for Explore response to appear"):
            try:
                explore_res = self.page.locator(BusinessQueriesXPaths.EXPLORE_RESPONSE)
                explore_res.wait_for(state="visible", timeout=40000)

                # Small delay to ensure content fully loads
                self.page.wait_for_timeout(1500)

            except Exception as e:
                allure.attach(str(e), "Explore Response Error", allure.attachment_type.TEXT)
                return False

        # ------------------------------------
        # Step 4 — Validate Question Tab at top
        # ------------------------------------
        with allure.step("Validating the question tab at the top"):
            try:
                tab = self.page.locator(BusinessQueriesXPaths.TOP_TAB)
                tab.wait_for(state="visible", timeout=25000)

                screenshot_tab = f"reports/screenshots/explore_tab_{int(time.time())}.png"
                self.page.screenshot(path=screenshot_tab)
                allure.attach.file(screenshot_tab, name="Question Tab Screenshot",
                                attachment_type=allure.attachment_type.PNG)

            except Exception as e:
                allure.attach(str(e), "Top Tab Error", allure.attachment_type.TEXT)
                return False

        # ------------------------------------
        # Step 5 — Capture Explore Response Screenshot
        # ------------------------------------
        with allure.step("Capturing Explore response screenshot"):
            screenshot_resp = f"reports/screenshots/explore_response_{int(time.time())}.png"
            self.page.screenshot(path=screenshot_resp)
            allure.attach.file(screenshot_resp, name="Explore Response Screenshot",
                            attachment_type=allure.attachment_type.PNG)

        return True
