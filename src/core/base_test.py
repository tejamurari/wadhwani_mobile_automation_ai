"""
Base Test Class for Test Automation Framework

This module provides the base test class that handles WebDriver lifecycle,
test setup/teardown, and common test utilities for pytest-based tests.
"""

import pytest
import os
from typing import Optional, Dict, Any
from loguru import logger
from src.core.webdriver_manager import WebDriverManager
from src.core.config_manager import ConfigManager
from src.utils.screenshot_utils import ScreenshotUtils


class BaseTest:
    """
    Base test class that provides common test setup and teardown functionality.

    All test classes should inherit from this class to get WebDriver management,
    configuration handling, and common test utilities.
    """

    driver = None

    @classmethod
    def setup_class(cls):
        """
        Class-level setup - runs once before all tests in the class.
        Initialize any class-level resources here.
        """
        logger.info(f"=== Starting Test Class: {cls.__name__} ===")
        logger.info(f"Environment: {ConfigManager.get('environment.default', 'test')}")
        logger.info(f"Browser: {ConfigManager.get_browser()}")
        logger.info(f"Headless: {ConfigManager.is_headless()}")
        logger.info(f"Parallel Execution: {ConfigManager.is_parallel_execution_enabled()}")

    @classmethod
    def teardown_class(cls):
        """
        Class-level teardown - runs once after all tests in the class.
        Clean up any class-level resources here.
        """
        logger.info(f"=== Finished Test Class: {cls.__name__} ===")

    def setup_method(self, method):
        """
        Method-level setup - runs before each test method.

        Args:
            method: The test method that will be executed
        """
        test_name = method.__name__
        class_name = self.__class__.__name__

        logger.info(f"Starting test: {class_name}.{test_name}")

        # Initialize screenshot collection for this test
        self._collected_screenshots = []

        # Get browser configuration from pytest markers or use default
        browser = self._get_browser_from_markers(method)
        environment = self._get_environment_from_markers(method)

        # Initialize WebDriver
        try:
            self.driver = self._initialize_webdriver(browser, environment, test_name)
            logger.info(f"WebDriver initialized successfully for test: {test_name}")

        except Exception as e:
            logger.error(f"Failed to initialize WebDriver for test {test_name}: {str(e)}")
            raise

    def teardown_method(self, method):
        """
        Method-level teardown - runs after each test method.

        Args:
            method: The test method that was executed
        """
        test_name = method.__name__

        # Screenshots are now handled by pytest_runtest_makereport hook
        # No need to take screenshots here to avoid duplication

        # Clean up WebDriver
        if self.driver:
            try:
                WebDriverManager.quit_driver()
                logger.info(f"WebDriver cleaned up successfully for test: {test_name}")
            except Exception as e:
                logger.error(f"Error during WebDriver cleanup: {str(e)}")

        logger.info(f"Finished test: {test_name}")

    def _initialize_webdriver(self, browser: str, environment: str, test_name: str):
        """
        Initialize WebDriver with specified configuration.

        Args:
            browser: Browser name
            environment: Test environment
            test_name: Name of the test

        Returns:
            WebDriver instance
        """
        # Get additional capabilities if needed
        capabilities = self._get_test_capabilities(test_name)

        # Initialize WebDriver
        driver = WebDriverManager.get_driver(
            browser=browser,
            headless=ConfigManager.is_headless(),
            window_size=ConfigManager.get_window_size(),
            grid_url=ConfigManager.get_grid_hub_url() if ConfigManager.is_grid_enabled() else None,
            capabilities=capabilities
        )

        return driver

    def _get_browser_from_markers(self, method) -> str:
        """
        Get browser configuration from pytest markers.

        Args:
            method: Test method

        Returns:
            Browser name
        """
        # Check for browser marker
        if hasattr(method, 'pytestmark'):
            for marker in method.pytestmark:
                if marker.name == 'browser':
                    return marker.args[0]

        # Check class-level markers
        if hasattr(self.__class__, 'pytestmark'):
            for marker in self.__class__.pytestmark:
                if marker.name == 'browser':
                    return marker.args[0]

        # Use pytest command line option or default
        browser = getattr(pytest, 'browser', None)
        return browser or ConfigManager.get_browser()

    def _get_environment_from_markers(self, method) -> str:
        """
        Get environment configuration from pytest markers.

        Args:
            method: Test method

        Returns:
            Environment name
        """
        # Check for environment marker
        if hasattr(method, 'pytestmark'):
            for marker in method.pytestmark:
                if marker.name == 'environment':
                    return marker.args[0]

        # Use pytest command line option or default
        environment = getattr(pytest, 'environment', None)
        return environment or ConfigManager.get('environment.default', 'test')

    def _get_test_capabilities(self, test_name: str) -> Optional[Dict[str, Any]]:
        """
        Get test-specific capabilities.

        Args:
            test_name: Name of the test

        Returns:
            Dictionary of capabilities or None
        """
        capabilities = {}

        # Add test name to capabilities for better tracking
        capabilities['testName'] = test_name

        # Add other default capabilities
        capabilities['seleniumVersion'] = '4.x'
        capabilities['timeZone'] = 'UTC'

        return capabilities if capabilities else None

    def _handle_test_failure(self, test_name: str):
        """
        Handle test failure - take screenshot and gather additional info.

        Args:
            test_name: Name of the failed test
        """
        if ConfigManager.is_screenshot_on_failure_enabled() and self.driver:
            try:
                screenshot_path = ScreenshotUtils.take_screenshot(
                    self.driver, f"{test_name}_FAILED"
                )
                logger.info(f"Screenshot saved for failed test: {screenshot_path}")

                # Store screenshot path for pytest hook
                self._screenshot_path = screenshot_path

                # Log additional debugging information
                self._log_failure_info(test_name)

            except Exception as e:
                logger.error(f"Failed to capture screenshot for failed test: {str(e)}")

    def _handle_test_completion(self, test_name: str):
        """
        Handle test completion - take screenshot for passed tests.

        Args:
            test_name: Name of the completed test
        """
        if ConfigManager.get('screenshot.on_all_tests', True) and self.driver:
            try:
                screenshot_path = ScreenshotUtils.take_screenshot(
                    self.driver, f"{test_name}_PASSED"
                )
                logger.info(f"Screenshot saved for passed test: {screenshot_path}")

                # Store screenshot path for pytest hook
                self._screenshot_path = screenshot_path

            except Exception as e:
                logger.error(f"Failed to capture screenshot for passed test: {str(e)}")

    def _log_failure_info(self, test_name: str):
        """
        Log additional information for debugging failed tests.

        Args:
            test_name: Name of the failed test
        """
        try:
            if self.driver:
                logger.error(f"Test '{test_name}' failed on page: {self.driver.current_url}")
                logger.error(f"Page title: {self.driver.title}")

                # Log console errors if available
                try:
                    console_logs = self.driver.get_log('browser')
                    if console_logs:
                        logger.error("Browser console errors:")
                        for log in console_logs[-5:]:  # Log last 5 errors
                            logger.error(f"  {log['level']}: {log['message']}")
                except Exception:
                    pass  # Some browsers don't support console logs

        except Exception as e:
            logger.error(f"Error logging failure info: {str(e)}")

    # =============================================================================
    # Test Utility Methods
    # =============================================================================

    def navigate_to_url(self, url: str):
        """
        Navigate to specified URL.

        Args:
            url: URL to navigate to
        """
        if not self.driver:
            raise RuntimeError("WebDriver not initialized")

        logger.info(f"Navigating to: {url}")
        self.driver.get(url)

    def navigate_to_environment_url(self, environment: str = None):
        """
        Navigate to URL for specified environment.

        Args:
            environment: Environment name (uses default if None)
        """
        url = ConfigManager.get_test_url(environment)
        self.navigate_to_url(url)

    def get_current_url(self) -> str:
        """Get current page URL."""
        if not self.driver:
            raise RuntimeError("WebDriver not initialized")
        return self.driver.current_url

    def get_page_title(self) -> str:
        """Get current page title."""
        if not self.driver:
            raise RuntimeError("WebDriver not initialized")
        return self.driver.title

    def refresh_page(self):
        """Refresh current page."""
        if not self.driver:
            raise RuntimeError("WebDriver not initialized")
        logger.info("Refreshing page")
        self.driver.refresh()

    def take_screenshot(self, name: str = None) -> str:
        """
        Take screenshot of current page.

        Args:
            name: Custom name for screenshot

        Returns:
            Path to saved screenshot
        """
        if not self.driver:
            raise RuntimeError("WebDriver not initialized")

        if not name:
            test_name = getattr(self, '_pytest_current_test', 'unknown_test')
            name = f"{test_name}_{int(__import__('time').time())}"

        return ScreenshotUtils.take_screenshot(self.driver, name)

    def wait_for_page_load(self, timeout: int = 30):
        """
        Wait for page to load completely.

        Args:
            timeout: Maximum time to wait in seconds
        """
        if not self.driver:
            raise RuntimeError("WebDriver not initialized")

        from selenium.webdriver.support.ui import WebDriverWait
        WebDriverWait(self.driver, timeout).until(
            lambda driver: driver.execute_script("return document.readyState") == "complete"
        )

    def execute_javascript(self, script: str, *args):
        """
        Execute JavaScript code.

        Args:
            script: JavaScript code to execute
            *args: Arguments to pass to the script

        Returns:
            Result of script execution
        """
        if not self.driver:
            raise RuntimeError("WebDriver not initialized")
        return self.driver.execute_script(script, *args)

    def get_browser_logs(self, log_type: str = 'browser') -> list:
        """
        Get browser logs.

        Args:
            log_type: Type of logs to retrieve ('browser', 'driver', 'client', 'server')

        Returns:
            List of log entries
        """
        if not self.driver:
            raise RuntimeError("WebDriver not initialized")

        try:
            return self.driver.get_log(log_type)
        except Exception as e:
            logger.warning(f"Could not retrieve {log_type} logs: {str(e)}")
            return []

    def switch_to_new_window(self):
        """Switch to the newest window."""
        if not self.driver:
            raise RuntimeError("WebDriver not initialized")

        all_windows = self.driver.window_handles
        self.driver.switch_to.window(all_windows[-1])
        logger.debug("Switched to new window")

    def close_current_window(self):
        """Close current window."""
        if not self.driver:
            raise RuntimeError("WebDriver not initialized")

        self.driver.close()
        logger.debug("Closed current window")

    def get_window_handles(self) -> list:
        """Get all window handles."""
        if not self.driver:
            raise RuntimeError("WebDriver not initialized")
        return self.driver.window_handles

    # =============================================================================
    # Assertion Helper Methods
    # =============================================================================

    def assert_url_contains(self, expected_text: str, message: str = None):
        """
        Assert that current URL contains expected text.

        Args:
            expected_text: Text that should be in the URL
            message: Custom assertion message
        """
        current_url = self.get_current_url()
        assert expected_text in current_url, (
            message or f"Expected URL to contain '{expected_text}', but was '{current_url}'"
        )

    def assert_title_equals(self, expected_title: str, message: str = None):
        """
        Assert that page title equals expected value.

        Args:
            expected_title: Expected page title
            message: Custom assertion message
        """
        actual_title = self.get_page_title()
        assert actual_title == expected_title, (
            message or f"Expected title '{expected_title}', but was '{actual_title}'"
        )

    def assert_title_contains(self, expected_text: str, message: str = None):
        """
        Assert that page title contains expected text.

        Args:
            expected_text: Text that should be in the title
            message: Custom assertion message
        """
        actual_title = self.get_page_title()
        assert expected_text in actual_title, (
            message or f"Expected title to contain '{expected_text}', but was '{actual_title}'"
        )

    # =============================================================================
    # Pytest Hooks
    # =============================================================================

    def pytest_runtest_setup(self, item):
        """Pytest hook - called before each test."""
        self._pytest_current_test = item.name

    def pytest_runtest_makereport(self, item, call):
        """Pytest hook - called after each test phase."""
        if call.when == 'call':
            self._pytest_current_test_outcome = 'PASSED' if call.excinfo is None else 'FAILED'

    def take_screenshot(self, name: str = None, add_timestamp: bool = True) -> str:
        """
        Take screenshot and add it to the collected screenshots list.
        
        Args:
            name: Custom name for screenshot
            add_timestamp: Whether to add timestamp to filename
            
        Returns:
            Path to saved screenshot file
        """
        if not self.driver:
            logger.warning("No WebDriver available for screenshot")
            return None
            
        try:
            # Take screenshot using ScreenshotUtils
            screenshot_path = ScreenshotUtils.take_screenshot(
                self.driver, name, add_timestamp
            )
            
            # Add to collected screenshots if not already present
            if screenshot_path and screenshot_path not in self._collected_screenshots:
                # Use absolute path for HTML report compatibility to avoid path issues
                absolute_path = os.path.abspath(screenshot_path)
                self._collected_screenshots.append(absolute_path)
                logger.info(f"Screenshot collected: {os.path.basename(screenshot_path)}")
            
            return screenshot_path
            
        except Exception as e:
            logger.error(f"Failed to take screenshot: {e}")
            return None