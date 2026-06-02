"""
WebDriver Manager for Test Automation Framework

This module handles WebDriver initialization, management, and cleanup
for different browsers with support for local and remote execution.
"""

import os
import platform
from typing import Optional, Dict, Any
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.safari.service import Service as SafariService
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.safari.options import Options as SafariOptions
from selenium.webdriver.common.desired_capabilities import DesiredCapabilities
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from webdriver_manager.microsoft import EdgeChromiumDriverManager
from threading import local
from loguru import logger
from src.core.config_manager import ConfigManager


class WebDriverManager:
    """
    Thread-safe WebDriver manager that handles browser initialization,
    configuration, and cleanup for different browsers and execution modes.
    """

    _thread_local = local()

    @classmethod
    def get_driver(cls, browser: str = None, headless: bool = None,
                   window_size: str = None, grid_url: str = None,
                   capabilities: Dict[str, Any] = None) -> webdriver.Remote:
        """
        Get WebDriver instance with specified configuration.

        Args:
            browser: Browser name (chrome, firefox, edge, safari)
            headless: Run browser in headless mode
            window_size: Browser window size (e.g., '1920x1080')
            grid_url: Selenium Grid hub URL for remote execution
            capabilities: Additional desired capabilities

        Returns:
            WebDriver instance

        Raises:
            Exception: If WebDriver initialization fails
        """
        try:
            # Use provided values or fall back to configuration
            browser = browser or ConfigManager.get_browser()
            headless = headless if headless is not None else ConfigManager.is_headless()
            window_size = window_size or ConfigManager.get_window_size()
            grid_url = grid_url if grid_url is not None else (
                ConfigManager.get_grid_hub_url() if ConfigManager.is_grid_enabled() else None
            )

            logger.info(f"Initializing WebDriver - Browser: {browser}, Headless: {headless}, "
                       f"Window Size: {window_size}, Grid URL: {grid_url}")

            # Create WebDriver based on browser type and execution mode
            if grid_url:
                driver = cls._create_remote_driver(browser, headless, window_size, grid_url, capabilities)
            else:
                driver = cls._create_local_driver(browser, headless, window_size, capabilities)

            # Configure driver settings
            cls._configure_driver(driver)

            # Store driver in thread-local storage
            cls._thread_local.driver = driver
            logger.info(f"WebDriver initialized successfully: {driver.session_id}")

            return driver

        except Exception as e:
            logger.error(f"Failed to initialize WebDriver: {str(e)}")
            raise

    @classmethod
    def _create_local_driver(cls, browser: str, headless: bool, window_size: str,
                            capabilities: Dict[str, Any] = None) -> webdriver.Remote:
        """Create local WebDriver instance."""
        browser = browser.lower()

        if browser == 'chrome':
            return cls._create_chrome_driver(headless, window_size, capabilities)
        elif browser == 'firefox':
            return cls._create_firefox_driver(headless, window_size, capabilities)
        elif browser == 'edge':
            return cls._create_edge_driver(headless, window_size, capabilities)
        elif browser == 'safari':
            return cls._create_safari_driver(window_size, capabilities)
        else:
            raise ValueError(f"Unsupported browser: {browser}")

    @classmethod
    def _create_remote_driver(cls, browser: str, headless: bool, window_size: str,
                             grid_url: str, capabilities: Dict[str, Any] = None) -> webdriver.Remote:
        """Create remote WebDriver instance for Selenium Grid."""
        browser = browser.lower()

        # Get base capabilities for the browser
        if browser == 'chrome':
            caps = DesiredCapabilities.CHROME.copy()
            options = cls._get_chrome_options(headless, window_size)
        elif browser == 'firefox':
            caps = DesiredCapabilities.FIREFOX.copy()
            options = cls._get_firefox_options(headless, window_size)
        elif browser == 'edge':
            caps = DesiredCapabilities.EDGE.copy()
            options = cls._get_edge_options(headless, window_size)
        else:
            raise ValueError(f"Unsupported browser for remote execution: {browser}")

        # Add custom capabilities if provided
        if capabilities:
            caps.update(capabilities)

        # Add browser options to capabilities
        if options:
            caps.update(options.to_capabilities())

        return webdriver.Remote(command_executor=grid_url, desired_capabilities=caps)

    @classmethod
    def _create_chrome_driver(cls, headless: bool, window_size: str,
                             capabilities: Dict[str, Any] = None) -> webdriver.Chrome:
        """Create Chrome WebDriver instance."""
        options = cls._get_chrome_options(headless, window_size)
        service = ChromeService(ChromeDriverManager().install())

        if capabilities:
            for key, value in capabilities.items():
                options.add_argument(f'--{key}={value}')

        return webdriver.Chrome(service=service, options=options)

    @classmethod
    def _create_firefox_driver(cls, headless: bool, window_size: str,
                              capabilities: Dict[str, Any] = None) -> webdriver.Firefox:
        """Create Firefox WebDriver instance."""
        options = cls._get_firefox_options(headless, window_size)
        service = FirefoxService(GeckoDriverManager().install())

        if capabilities:
            for key, value in capabilities.items():
                options.set_preference(key, value)

        return webdriver.Firefox(service=service, options=options)

    @classmethod
    def _create_edge_driver(cls, headless: bool, window_size: str,
                           capabilities: Dict[str, Any] = None) -> webdriver.Edge:
        """Create Edge WebDriver instance."""
        options = cls._get_edge_options(headless, window_size)
        service = EdgeService(EdgeChromiumDriverManager().install())

        if capabilities:
            for key, value in capabilities.items():
                options.add_argument(f'--{key}={value}')

        return webdriver.Edge(service=service, options=options)

    @classmethod
    def _create_safari_driver(cls, window_size: str,
                             capabilities: Dict[str, Any] = None) -> webdriver.Safari:
        """Create Safari WebDriver instance."""
        if platform.system() != 'Darwin':
            raise ValueError("Safari is only supported on macOS")

        options = SafariOptions()

        if capabilities:
            logger.warning("Custom capabilities are not fully supported for Safari")

        driver = webdriver.Safari(options=options)

        # Set window size for Safari
        if window_size:
            width, height = map(int, window_size.split('x'))
            driver.set_window_size(width, height)

        return driver

    @classmethod
    def _get_chrome_options(cls, headless: bool, window_size: str) -> ChromeOptions:
        """Get Chrome browser options."""
        options = ChromeOptions()

        # Basic options
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-extensions')
        options.add_argument('--disable-plugins')
        options.add_argument('--disable-images')
        options.add_argument('--disable-notifications')
        options.add_argument('--disable-popup-blocking')

        # Headless mode
        if headless:
            options.add_argument('--headless=new')

        # Window size
        if window_size:
            options.add_argument(f'--window-size={window_size.replace("x", ",")}')

        # Performance optimizations
        options.add_argument('--disable-background-timer-throttling')
        options.add_argument('--disable-backgrounding-occluded-windows')
        options.add_argument('--disable-renderer-backgrounding')
        options.add_argument('--disable-features=TranslateUI')
        options.add_argument('--disable-ipc-flooding-protection')

        return options

    @classmethod
    def _get_firefox_options(cls, headless: bool, window_size: str) -> FirefoxOptions:
        """Get Firefox browser options."""
        options = FirefoxOptions()

        # Headless mode
        if headless:
            options.add_argument('--headless')

        # Window size
        if window_size:
            width, height = window_size.split('x')
            options.add_argument(f'--width={width}')
            options.add_argument(f'--height={height}')

        # Performance optimizations
        options.set_preference('dom.webnotifications.enabled', False)
        options.set_preference('media.volume_scale', '0.0')
        options.set_preference('dom.push.enabled', False)

        return options

    @classmethod
    def _get_edge_options(cls, headless: bool, window_size: str) -> EdgeOptions:
        """Get Edge browser options."""
        options = EdgeOptions()

        # Basic options (similar to Chrome)
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        options.add_argument('--disable-gpu')
        options.add_argument('--disable-extensions')

        # Headless mode
        if headless:
            options.add_argument('--headless=new')

        # Window size
        if window_size:
            options.add_argument(f'--window-size={window_size.replace("x", ",")}')

        return options

    @classmethod
    def _configure_driver(cls, driver: webdriver.Remote):
        """Configure WebDriver with timeout and other settings."""
        # Set timeouts
        driver.implicitly_wait(ConfigManager.get_implicit_wait())
        driver.set_page_load_timeout(ConfigManager.get_page_load_timeout())
        driver.set_script_timeout(ConfigManager.get('browser.script_timeout', 30))

        # Maximize window if not headless
        if not ConfigManager.is_headless():
            try:
                driver.maximize_window()
            except Exception as e:
                logger.warning(f"Failed to maximize window: {str(e)}")

    @classmethod
    def get_current_driver(cls) -> Optional[webdriver.Remote]:
        """Get current WebDriver instance from thread-local storage."""
        return getattr(cls._thread_local, 'driver', None)

    @classmethod
    def quit_driver(cls):
        """Quit current WebDriver instance."""
        driver = cls.get_current_driver()
        if driver:
            try:
                session_id = driver.session_id
                driver.quit()
                logger.info(f"WebDriver session {session_id} closed successfully")
            except Exception as e:
                logger.error(f"Error closing WebDriver: {str(e)}")
            finally:
                cls._thread_local.driver = None

    @classmethod
    def quit_all_drivers(cls):
        """Quit all WebDriver instances (for cleanup)."""
        # Note: This is a simple implementation. In a more complex scenario,
        # you might want to track all active drivers across threads.
        cls.quit_driver()

    @classmethod
    def restart_driver(cls, browser: str = None, headless: bool = None,
                      window_size: str = None, grid_url: str = None,
                      capabilities: Dict[str, Any] = None) -> webdriver.Remote:
        """Restart WebDriver with new or same configuration."""
        logger.info("Restarting WebDriver...")
        cls.quit_driver()
        return cls.get_driver(browser, headless, window_size, grid_url, capabilities)

    @classmethod
    def is_driver_active(cls) -> bool:
        """Check if WebDriver is active and responsive."""
        driver = cls.get_current_driver()
        if not driver:
            return False

        try:
            # Try to get current URL to check if driver is responsive
            driver.current_url
            return True
        except Exception:
            return False

    @classmethod
    def get_driver_info(cls) -> Dict[str, Any]:
        """Get information about current WebDriver instance."""
        driver = cls.get_current_driver()
        if not driver:
            return {}

        try:
            return {
                'session_id': driver.session_id,
                'browser_name': driver.capabilities.get('browserName', 'Unknown'),
                'browser_version': driver.capabilities.get('browserVersion', 'Unknown'),
                'platform': driver.capabilities.get('platformName', 'Unknown'),
                'current_url': driver.current_url,
                'window_size': driver.get_window_size(),
                'window_position': driver.get_window_position()
            }
        except Exception as e:
            logger.error(f"Error getting driver info: {str(e)}")
            return {}