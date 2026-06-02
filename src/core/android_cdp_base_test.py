"""
Android CDP Base Test Class for Hybrid Testing

Base test class for tests using real Android Chrome browser via CDP.
Combines Playwright's API with real Android device behavior.
"""

import pytest
import os
import time
import allure
from typing import Optional, Dict, Any
from playwright.sync_api import Browser, BrowserContext, Page
from loguru import logger

from src.core.android_cdp_manager import AndroidCDPManager
from src.core.config_manager import ConfigManager
from src.core.session_manager import SessionManager
from src.utils.adb_utils import ADBUtils
from src.utils.allure_utils import AllureStepHelper


class AndroidCDPBaseTest:
    """
    Base class for Android CDP hybrid tests.

    Provides access to real Android Chrome browser through Playwright API.
    Tests inherit from this class to run on actual Android devices/emulators.
    """

    browser: Optional[Browser] = None
    context: Optional[BrowserContext] = None
    page: Optional[Page] = None
    device_id: Optional[str] = None

    @pytest.fixture(autouse=True)
    def setup_android_cdp(self, request):
        """
        Setup Android CDP connection before each test.

        Args:
            request: pytest request fixture
        """
        logger.info("Setting up Android CDP for test")

        # Initialize screenshot collection for this test
        self._collected_screenshots = []

        # Initialize Session Manager
        SessionManager.initialize()

        # Get device ID from marker or config
        device_id = None
        for marker in request.node.iter_markers('android_device'):
            if marker.args:
                device_id = marker.args[0]
                break

        # Initialize Android CDP connection
        if not AndroidCDPManager.is_initialized():
            AndroidCDPManager.initialize(device_id=device_id)

        # Get browser instance
        self.browser = AndroidCDPManager.get_browser()
        self.device_id = AndroidCDPManager._instance._device_id

        # Get context options from markers
        context_options = self._get_context_options(request)

        # Track whether we created the context/page (for cleanup)
        self._created_context = False
        self._created_page = False

        # For CDP connections, we use the existing context and page
        # instead of creating new ones
        self.context = self.browser.contexts[0] if self.browser.contexts else None
        self.page = self.context.pages[0] if self.context and self.context.pages else None

        logger.info(f"Browser contexts: {len(self.browser.contexts) if self.browser.contexts else 0}")
        logger.info(f"Context pages: {len(self.context.pages) if self.context and self.context.pages else 0}")

        # Fallback: Try to get the page from CDP manager if not found
        if not self.page and AndroidCDPManager._instance._page:
            self.page = AndroidCDPManager._instance._page
            logger.info("Using page from CDP manager")

        # Final fallback: If still no page, look for any page in any context
        if not self.page:
            logger.warning("No page found in default context, searching all contexts")
            for ctx in self.browser.contexts:
                if ctx.pages:
                    self.page = ctx.pages[0]
                    self.context = ctx
                    logger.info(f"Found page in alternate context: {len(ctx.pages)} pages available")
                    break

        # If still no page exists, create a new one
        if not self.page:
            logger.warning("No page found in any context, creating a new page")
            try:
                # Ensure we have a context
                if not self.context:
                    logger.info("No context available, using first context or creating new one")
                    if self.browser.contexts:
                        self.context = self.browser.contexts[0]
                    else:
                        logger.error("No browser contexts available - cannot create page")
                        raise RuntimeError("No browser contexts available")
                
                # Create a new page in the context
                self.page = self.context.new_page()
                self._created_page = True
                logger.info("✓ Successfully created new page")
            except Exception as e:
                logger.error(f"Failed to create new page: {str(e)}")
                # Provide detailed error information
                contexts_info = []
                for idx, ctx in enumerate(self.browser.contexts):
                    contexts_info.append(f"  Context {idx}: {len(ctx.pages)} pages")

                error_msg = (
                    f"Failed to initialize page for Android CDP test.\n"
                    f"Browser contexts: {len(self.browser.contexts)}\n"
                    f"{''.join(contexts_info)}\n"
                    f"CDP Manager context: {AndroidCDPManager._instance._context is not None}\n"
                    f"CDP Manager page: {AndroidCDPManager._instance._page is not None}\n"
                    f"Error creating new page: {str(e)}"
                )
                raise RuntimeError(error_msg)

        logger.info(f"Final page: {self.page is not None}")

        # Enable touch emulation for mobile testing via CDP
        # This is necessary because CDP connections don't auto-enable touch support
        try:
            cdp_session = self.page.context.new_cdp_session(self.page)
            cdp_session.send('Emulation.setTouchEmulationEnabled', {
                'enabled': True
            })
            logger.debug("Touch emulation enabled via CDP")
        except Exception as e:
            logger.warning(f"Could not enable touch emulation: {str(e)}")
            logger.info("Touch methods (tap, swipe) may not work. Use click_element() as fallback.")

        # Ensure network connectivity is enabled via CDP
        # This fixes ERR_INTERNET_DISCONNECTED errors
        AndroidCDPManager.ensure_network_online(self.context)

        # Apply network conditions if specified
        network_marker = request.node.get_closest_marker('network_conditions')
        if network_marker and network_marker.args:
            AndroidCDPManager.apply_network_conditions(self.context, network_marker.args[0])

        logger.info(f"Android CDP setup complete - Device: {self.device_id}")

        yield

        # Cleanup after test
        logger.info("Tearing down Android CDP test")

        # Only close resources we created
        try:
            if self._created_page and self.page and not self.page.is_closed():
                logger.debug("Closing page created by test")
                self.page.close()

            if self._created_context and self.context:
                logger.debug("Closing context created by test")
                self.context.close()
        except Exception as e:
            logger.warning(f"Error during cleanup: {str(e)}")

        self.page = None
        self.context = None

    def _get_context_options(self, request) -> Dict[str, Any]:
        """
        Extract context options from pytest markers.

        Args:
            request: pytest request fixture

        Returns:
            Dictionary of context options
        """
        options = {}

        # Check for geolocation marker
        geolocation_marker = request.node.get_closest_marker('geolocation')
        if geolocation_marker:
            if 'latitude' in geolocation_marker.kwargs and 'longitude' in geolocation_marker.kwargs:
                options['geolocation'] = {
                    'latitude': geolocation_marker.kwargs['latitude'],
                    'longitude': geolocation_marker.kwargs['longitude'],
                    'accuracy': geolocation_marker.kwargs.get('accuracy', 0)
                }
                options['permissions'] = options.get('permissions', []) + ['geolocation']

        # Check for permissions marker
        permissions_marker = request.node.get_closest_marker('permissions')
        if permissions_marker and permissions_marker.args:
            options['permissions'] = list(permissions_marker.args[0])

        return options

    def _load_storage_state_if_available(self):
        """Load Playwright storage state if available for session persistence."""
        try:
            storage_file = SessionManager.load_storage_state("wadhwani_session")
            if storage_file and self.context:
                # Note: For CDP connections, we can't easily reload storage state
                # because the context is already created. This is a limitation of CDP.
                # The storage state is more useful for fresh browser launches.
                logger.info(f"Storage state file found: {storage_file}")
                logger.info("Note: Storage state loading is limited with CDP connections")
            else:
                logger.info("No storage state file found - will perform fresh login if needed")
        except Exception as e:
            logger.error(f"Error loading storage state: {str(e)}")

    def _check_existing_login_state(self):
        """Check if user is already logged in and update session state."""
        try:
            if not self.page:
                logger.warning("No page available to check login state")
                return
            
            # Check login state from current page
            is_logged_in = SessionManager.check_login_state_from_page(self.page)
            logger.info(f"Login state check result: {is_logged_in}")
            
            if is_logged_in:
                logger.info("✅ User is already logged in - skipping login flow")
            else:
                logger.info("❌ User is not logged in - login will be required")
                
        except Exception as e:
            logger.error(f"Error checking existing login state: {str(e)}")

    def is_logged_in(self, session_key: str = "default") -> bool:
        """
        Check if user is logged in for current session.
        
        Args:
            session_key: Unique identifier for the session
            
        Returns:
            True if logged in
        """
        return SessionManager.is_logged_in(session_key)

    def ensure_logged_in(self, login_callback, session_key: str = "default"):
        """
        Ensure user is logged in, calling login_callback if needed.
        
        Args:
            login_callback: Function to call if login is needed
            session_key: Unique identifier for the session
        """
        if not self.is_logged_in(session_key):
            logger.info("User not logged in, performing login...")
            login_callback()
            # Re-check login state after login attempt
            if self.page:
                SessionManager.check_login_state_from_page(self.page, session_key)
        else:
            logger.info("User already logged in, skipping login")

    # Navigation Methods
    def navigate_to_url(self, url: str, timeout: int = None, wait_until: str = "load") -> None:
        """
        Navigate to URL.

        Args:
            url: Target URL
            timeout: Navigation timeout in milliseconds
            wait_until: When to consider navigation succeeded: 'load', 'domcontentloaded', 'networkidle', 'commit'
        """
        timeout = timeout or ConfigManager.get('android_cdp.playwright.navigation_timeout', 60000)
        logger.info(f"Navigating to: {url}")
        
        # Ensure network is online before navigation
        AndroidCDPManager.ensure_network_online(self.context)
        
        # Navigate with retry on network errors
        max_retries = 2
        for attempt in range(max_retries):
            try:
                self.page.goto(url, timeout=timeout, wait_until=wait_until)
                logger.info(f"Successfully navigated to: {url}")
                return
            except Exception as e:
                error_msg = str(e)
                if "ERR_INTERNET_DISCONNECTED" in error_msg or "net::ERR" in error_msg:
                    if attempt < max_retries - 1:
                        logger.warning(f"Network error on navigation attempt {attempt + 1}/{max_retries}: {error_msg}")
                        logger.info("Retrying navigation after ensuring network connectivity...")
                        # Ensure network is online again
                        AndroidCDPManager.ensure_network_online(self.context)
                        time.sleep(1)  # Brief wait before retry
                        continue
                    else:
                        logger.error(f"Failed to navigate after {max_retries} attempts: {error_msg}")
                        raise RuntimeError(f"Network connectivity issue: {error_msg}. Please check device internet connection.")
                else:
                    # Non-network error, raise immediately
                    raise

    def reload_page(self, timeout: int = None) -> None:
        """Reload current page."""
        timeout = timeout or ConfigManager.get('android_cdp.playwright.navigation_timeout', 60000)
        logger.debug("Reloading page")
        self.page.reload(timeout=timeout)

    def go_back(self, timeout: int = None) -> None:
        """Navigate back in history."""
        timeout = timeout or ConfigManager.get('android_cdp.playwright.default_timeout', 30000)
        logger.debug("Navigating back")
        self.page.go_back(timeout=timeout)

    def go_forward(self, timeout: int = None) -> None:
        """Navigate forward in history."""
        timeout = timeout or ConfigManager.get('android_cdp.playwright.default_timeout', 30000)
        logger.debug("Navigating forward")
        self.page.go_forward(timeout=timeout)

    # Touch Interaction Methods
    def tap(self, selector: str, timeout: int = None) -> None:
        """
        Tap element (mobile-friendly click).

        Note: When using CDP connections, Playwright's tap() may not work.
        This method falls back to click() which works on Android.

        Args:
            selector: Element selector
            timeout: Timeout in milliseconds
        """
        timeout = timeout or ConfigManager.get('android_cdp.playwright.default_timeout', 30000)
        logger.debug(f"Tapping element: {selector}")
        locator = self.page.locator(selector)

        # Try tap first, fall back to click if tap is not supported
        try:
            locator.tap(timeout=timeout)
        except Exception as e:
            if "does not support tap" in str(e):
                logger.debug(f"Tap not supported, using click() instead")
                locator.click(timeout=timeout)
            else:
                raise

    def double_tap(self, selector: str, timeout: int = None) -> None:
        """
        Double tap element.

        Args:
            selector: Element selector
            timeout: Timeout in milliseconds
        """
        timeout = timeout or ConfigManager.get('android_cdp.playwright.default_timeout', 30000)
        logger.debug(f"Double tapping element: {selector}")
        locator = self.page.locator(selector)
        locator.dblclick(timeout=timeout)

    def long_press(self, selector: str, duration: int = 1000, timeout: int = None) -> None:
        """
        Long press on element.

        Args:
            selector: Element selector
            duration: Press duration in milliseconds
            timeout: Timeout in milliseconds
        """
        timeout = timeout or ConfigManager.get('android_cdp.playwright.default_timeout', 30000)
        logger.debug(f"Long pressing element: {selector} for {duration}ms")

        locator = self.page.locator(selector)
        box = locator.bounding_box(timeout=timeout)

        if box:
            x = box['x'] + box['width'] / 2
            y = box['y'] + box['height'] / 2

            self.page.mouse.move(x, y)
            self.page.mouse.down()
            self.page.wait_for_timeout(duration)
            self.page.mouse.up()

    def swipe(self, direction: str, distance: int = 300, duration: int = 300) -> None:
        """
        Perform swipe gesture that scrolls the page.

        For mobile web pages, this uses JavaScript to directly scroll the page
        which is more reliable than mouse/touch events.

        Args:
            direction: 'up', 'down', 'left', 'right'
            distance: Swipe distance in pixels
            duration: Swipe duration in milliseconds (for animation smoothness)
        """
        logger.debug(f"Swiping {direction} with distance {distance}px")

        if direction.lower() not in ['up', 'down', 'left', 'right']:
            raise ValueError(f"Invalid swipe direction: {direction}")

        # Use smooth scrolling via JavaScript for reliable page scrolling
        # Swipe up means scrolling down, swipe down means scrolling up
        scroll_script = """
        (params) => {
            const { direction, distance, duration } = params;
            const startX = window.pageXOffset || document.documentElement.scrollLeft;
            const startY = window.pageYOffset || document.documentElement.scrollTop;

            let targetX = startX;
            let targetY = startY;

            // Calculate target scroll position based on swipe direction
            if (direction === 'up') {
                // Swipe up = scroll down
                targetY = startY + distance;
            } else if (direction === 'down') {
                // Swipe down = scroll up
                targetY = startY - distance;
            } else if (direction === 'left') {
                // Swipe left = scroll right
                targetX = startX + distance;
            } else if (direction === 'right') {
                // Swipe right = scroll left
                targetX = startX - distance;
            }

            // Perform smooth scroll
            window.scrollTo({
                top: targetY,
                left: targetX,
                behavior: 'smooth'
            });

            // Return the target position for verification
            return { targetX, targetY };
        }
        """

        # Execute the scroll - pass parameters as a single object
        self.page.evaluate(scroll_script, {
            'direction': direction.lower(),
            'distance': distance,
            'duration': duration
        })

        # Wait for scroll animation to complete
        self.page.wait_for_timeout(duration)

    # Device Methods
    def get_device_info(self) -> Dict[str, Any]:
        """
        Get Android device information.

        Returns:
            Dictionary with device details
        """
        return AndroidCDPManager.get_device_info()

    def take_device_screenshot(self, output_path: str, step_name: Optional[str] = None) -> bool:
        """
        Take screenshot via ADB (captures entire device screen).

        Args:
            output_path: Local path to save screenshot
            step_name: Optional step name for Allure attachment context

        Returns:
            True if successful
        """
        with allure.step(f"Take device screenshot: {os.path.basename(output_path)}"):
            logger.info(f"Taking device screenshot: {output_path}")
            success = AndroidCDPManager.take_screenshot(output_path)
            
            # Track screenshot for Allure attachment
            if success and os.path.exists(output_path):
                if not hasattr(self, '_collected_screenshots'):
                    self._collected_screenshots = []
                absolute_path = os.path.abspath(output_path)
                if absolute_path not in self._collected_screenshots:
                    self._collected_screenshots.append(absolute_path)
                    logger.info(f"Device screenshot collected: {absolute_path}")
                
                # Attach screenshot to Allure with step context
                AllureStepHelper.attach_screenshot(absolute_path, step_name=step_name)
            
            return success

    def take_screenshot(self, name: str = None, full_page: bool = False, step_name: Optional[str] = None) -> str:
        """
        Take screenshot via Playwright (captures page content).

        Args:
            name: Screenshot name (auto-generated if None)
            full_page: Capture full scrollable page
            step_name: Optional step name for Allure attachment context

        Returns:
            Path to saved screenshot
        """
        screenshot_dir = ConfigManager.get('reporting.screenshot_dir', 'reports/screenshots')
        os.makedirs(screenshot_dir, exist_ok=True)

        if name is None:
            import datetime
            timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
            name = f"screenshot_{timestamp}.png"

        screenshot_path = os.path.join(screenshot_dir, name)

        with allure.step(f"Take page screenshot: {name}"):
            logger.info(f"Taking page screenshot: {screenshot_path}")
            self.page.screenshot(path=screenshot_path, full_page=full_page)

            # Track screenshot for Allure attachment
            if os.path.exists(screenshot_path):
                if not hasattr(self, '_collected_screenshots'):
                    self._collected_screenshots = []
                absolute_path = os.path.abspath(screenshot_path)
                if absolute_path not in self._collected_screenshots:
                    self._collected_screenshots.append(absolute_path)
                    logger.info(f"Page screenshot collected: {absolute_path}")
                
                # Attach screenshot to Allure with step context
                AllureStepHelper.attach_screenshot(absolute_path, step_name=step_name)

        return screenshot_path

    # Element Interaction Methods
    def fill_text(self, selector: str, text: str, timeout: int = None) -> None:
        """
        Fill text into input field.

        Args:
            selector: Element selector
            text: Text to fill
            timeout: Timeout in milliseconds
        """
        timeout = timeout or ConfigManager.get('android_cdp.playwright.default_timeout', 30000)
        with allure.step(f"Fill text into {selector}: {text[:50]}{'...' if len(text) > 50 else ''}"):
            logger.debug(f"Filling text into {selector}: {text}")
            locator = self.page.locator(selector)
            locator.fill(text, timeout=timeout)

    def click_element(self, selector: str, timeout: int = None) -> None:
        """
        Click element (use tap() for mobile-friendly touch).

        Args:
            selector: Element selector
            timeout: Timeout in milliseconds
        """
        timeout = timeout or ConfigManager.get('android_cdp.playwright.default_timeout', 30000)
        with allure.step(f"Click element: {selector}"):
            logger.debug(f"Clicking element: {selector}")
            locator = self.page.locator(selector)
            locator.click(timeout=timeout)

    def get_text(self, selector: str, timeout: int = None) -> str:
        """
        Get element text content.

        Args:
            selector: Element selector
            timeout: Timeout in milliseconds

        Returns:
            Element text
        """
        timeout = timeout or ConfigManager.get('android_cdp.playwright.default_timeout', 30000)
        logger.debug(f"Getting text from: {selector}")
        locator = self.page.locator(selector)
        return locator.text_content(timeout=timeout)

    def is_visible(self, selector: str, timeout: int = None) -> bool:
        """
        Check if element is visible.

        Args:
            selector: Element selector
            timeout: Timeout in milliseconds

        Returns:
            True if visible
        """
        timeout = timeout or ConfigManager.get('android_cdp.playwright.default_timeout', 30000)
        logger.debug(f"Checking visibility: {selector}")
        locator = self.page.locator(selector)
        try:
            return locator.is_visible(timeout=timeout)
        except Exception:
            return False

    def wait_for_selector(self, selector: str, state: str = 'visible', timeout: int = None) -> None:
        """
        Wait for element to reach specific state.

        Args:
            selector: Element selector
            state: 'visible', 'hidden', 'attached', 'detached'
            timeout: Timeout in milliseconds
        """
        timeout = timeout or ConfigManager.get('android_cdp.playwright.default_timeout', 30000)
        logger.debug(f"Waiting for {selector} to be {state}")
        self.page.wait_for_selector(selector, state=state, timeout=timeout)

    # Assertion Methods
    def assert_element_visible(self, selector: str, timeout: int = None) -> None:
        """Assert element is visible."""
        timeout = timeout or ConfigManager.get('android_cdp.playwright.default_timeout', 30000)
        locator = self.page.locator(selector)
        assert locator.is_visible(timeout=timeout), f"Element not visible: {selector}"

    def assert_element_hidden(self, selector: str) -> None:
        """Assert element is hidden."""
        locator = self.page.locator(selector)
        assert locator.is_hidden(), f"Element not hidden: {selector}"

    def assert_text_contains(self, selector: str, expected_text: str, timeout: int = None) -> None:
        """Assert element text contains expected text."""
        timeout = timeout or ConfigManager.get('android_cdp.playwright.default_timeout', 30000)
        locator = self.page.locator(selector)
        actual_text = locator.text_content(timeout=timeout)
        assert expected_text in actual_text, f"Text '{expected_text}' not found in '{actual_text}'"

    def assert_url_contains(self, expected_url: str) -> None:
        """Assert current URL contains expected string."""
        actual_url = self.page.url
        assert expected_url in actual_url, f"URL '{expected_url}' not found in '{actual_url}'"

    # Page Information Methods
    def get_page_title(self) -> str:
        """Get page title."""
        return self.page.title()

    def get_current_url(self) -> str:
        """Get current URL."""
        return self.page.url

    def get_viewport_size(self) -> Dict[str, int]:
        """
        Get viewport size.

        Note: For CDP connections, viewport_size may be None.
        This method falls back to getting viewport size via JavaScript.

        Returns:
            Dictionary with 'width' and 'height'
        """
        # Try to get viewport from page (works for regular Playwright connections)
        viewport = self.page.viewport_size

        # For CDP connections, viewport_size is None, so get it via JavaScript
        if viewport is None:
            viewport = self.page.evaluate("""() => {
                return {
                    width: window.innerWidth,
                    height: window.innerHeight
                };
            }""")

        return viewport

    # Performance Methods
    def get_performance_metrics(self) -> Dict[str, Any]:
        """
        Get performance metrics via CDP.

        Returns:
            Dictionary with performance data
        """
        logger.debug("Collecting performance metrics")

        try:
            # Get performance timing from page
            timing = self.page.evaluate("""() => {
                const timing = window.performance.timing;
                return {
                    navigationStart: timing.navigationStart,
                    domContentLoadedEventEnd: timing.domContentLoadedEventEnd,
                    loadEventEnd: timing.loadEventEnd,
                    responseEnd: timing.responseEnd,
                    domInteractive: timing.domInteractive
                };
            }""")

            metrics = {
                'page_load_time': timing['loadEventEnd'] - timing['navigationStart'],
                'dom_content_loaded': timing['domContentLoadedEventEnd'] - timing['navigationStart'],
                'dom_interactive': timing['domInteractive'] - timing['navigationStart'],
                'response_time': timing['responseEnd'] - timing['navigationStart']
            }

            logger.info(f"Performance metrics: {metrics}")
            return metrics

        except Exception as e:
            logger.error(f"Failed to get performance metrics: {str(e)}")
            return {}

    # Network Methods
    def apply_network_throttling(self, conditions: str) -> None:
        """
        Apply network throttling.

        Args:
            conditions: '3G', '4G', 'Slow 3G', or None to disable
        """
        logger.info(f"Applying network throttling: {conditions}")
        AndroidCDPManager.apply_network_conditions(self.context, conditions)

    # Utility Methods
    def wait(self, milliseconds: int) -> None:
        """
        Wait for specified milliseconds.

        Args:
            milliseconds: Wait duration
        """
        logger.debug(f"Waiting {milliseconds}ms")
        self.page.wait_for_timeout(milliseconds)

    def execute_script(self, script: str) -> Any:
        """
        Execute JavaScript in page context.

        Args:
            script: JavaScript code

        Returns:
            Script result
        """
        logger.debug(f"Executing script: {script[:100]}...")
        return self.page.evaluate(script)
