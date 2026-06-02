"""
Android CDP Manager for Hybrid Testing

This module provides management for connecting Playwright to real Android Chrome
via Chrome DevTools Protocol (CDP) for the hybrid testing approach.
"""

import time
from typing import Optional, Dict, Any
from playwright.sync_api import Browser, BrowserContext, sync_playwright, Playwright
from loguru import logger

from src.utils.adb_utils import ADBUtils
from src.core.config_manager import ConfigManager


class AndroidCDPManager:
    """Manager for hybrid Android CDP connections."""

    _instance = None
    _playwright: Optional[Playwright] = None
    _browser: Optional[Browser] = None
    _context: Optional[BrowserContext] = None
    _page = None
    _device_id: Optional[str] = None
    _debugging_port: int = 9222

    def __new__(cls):
        """Singleton pattern to manage single CDP connection."""
        if cls._instance is None:
            cls._instance = super(AndroidCDPManager, cls).__new__(cls)
        return cls._instance

    @classmethod
    def initialize(cls, device_id: str = None) -> None:
        """
        Initialize Android CDP connection.

        Args:
            device_id: Specific Android device ID (auto-detect if None)
        """
        instance = cls()

        # Load configuration
        cdp_config = ConfigManager.get('android_cdp', {})
        if not cdp_config.get('enabled', False):
            logger.warning("Android CDP is not enabled in configuration")
            return

        # Get configuration values
        adb_config = cdp_config.get('adb', {})
        chrome_config = cdp_config.get('chrome', {})
        device_config = cdp_config.get('device', {})

        instance._device_id = device_id or adb_config.get('device_id')
        instance._debugging_port = chrome_config.get('debugging_port', 9222)

        # Auto-detect device if needed
        if not instance._device_id and device_config.get('auto_detect', True):
            instance._device_id = cls._detect_device(device_config.get('preferred_device_type'))

        if not instance._device_id:
            raise RuntimeError("No Android device detected. Please connect a device or start an emulator.")

        logger.info(f"Using Android device: {instance._device_id}")

        # Wait for device to be ready
        wait_timeout = adb_config.get('wait_for_device_timeout', 30)
        if not ADBUtils.wait_for_device(instance._device_id, timeout=wait_timeout):
            raise RuntimeError(f"Device {instance._device_id} not ready within {wait_timeout}s")

        # Get device information
        device_info = ADBUtils.get_device_info(instance._device_id)
        logger.info(f"Device info: {device_info}")

        # Clear Chrome data if configured
        if chrome_config.get('clear_data_on_start', False):
            package = chrome_config.get('package', 'com.android.chrome')
            logger.info(f"Clearing Chrome data for {package}")
            ADBUtils.clear_chrome_data(package, instance._device_id)

        # Start Chrome with debugging
        if not chrome_config.get('use_existing_browser', False):
            package = chrome_config.get('package', 'com.android.chrome')
            additional_args = chrome_config.get('additional_args', [])

            logger.info(f"Starting Chrome with debugging on port {instance._debugging_port}")
            # Start Chrome with an initial URL to ensure at least one page exists
            if not ADBUtils.start_chrome_with_debugging(
                package=package,
                port=instance._debugging_port,
                device_id=instance._device_id,
                additional_args=additional_args,
                url="about:blank"  # Ensure Chrome starts with at least one page
            ):
                raise RuntimeError("Failed to start Chrome with debugging")

        # Set up port forwarding
        logger.info(f"Setting up port forwarding: {instance._debugging_port} -> chrome_devtools_remote")
        if not ADBUtils.forward_port(
            local_port=instance._debugging_port,
            remote_port=instance._debugging_port,
            device_id=instance._device_id
        ):
            raise RuntimeError("Failed to set up port forwarding")

        # Get CDP WebSocket URL with retries
        cdp_config_settings = cdp_config.get('cdp', {})
        retries = cdp_config_settings.get('ws_endpoint_retries', 3)
        retry_delay = cdp_config_settings.get('retry_delay', 2000) / 1000  # Convert to seconds

        ws_url = None
        for attempt in range(retries):
            ws_url = ADBUtils.get_cdp_websocket_url(instance._debugging_port)
            if ws_url:
                break

            if attempt < retries - 1:
                logger.warning(f"Failed to get CDP WebSocket URL, retrying in {retry_delay}s... (attempt {attempt + 1}/{retries})")
                time.sleep(retry_delay)

        if not ws_url:
            raise RuntimeError(f"Failed to get CDP WebSocket URL after {retries} attempts")

        logger.info(f"CDP WebSocket URL: {ws_url}")

        # Connect Playwright to CDP endpoint
        logger.info("Connecting Playwright to Android Chrome via CDP")
        instance._playwright = sync_playwright().start()

        playwright_config = cdp_config.get('playwright', {})
        connection_timeout = cdp_config_settings.get('connection_timeout', 30000)
        slow_mo = playwright_config.get('slow_mo', 0)

        try:
            # Connect to CDP endpoint - note that ws_url points to a specific page
            # For example: ws://localhost:9222/devtools/page/18
            instance._browser = instance._playwright.chromium.connect_over_cdp(
                endpoint_url=ws_url,
                timeout=connection_timeout,
                slow_mo=slow_mo
            )
            logger.info("Successfully connected Playwright to Android Chrome via CDP")

            # Initialize references
            instance._context = None
            instance._page = None

            # When connecting via CDP to a page-specific WebSocket URL,
            # Playwright should automatically create a page object for that connection
            # Get the default context
            if not instance._browser.contexts:
                raise RuntimeError("No contexts available after CDP connection")

            instance._context = instance._browser.contexts[0]
            logger.info(f"CDP Browser has {len(instance._browser.contexts)} context(s)")

            # Short wait for page initialization
            time.sleep(1)

            # Check if page is available
            pages_count = len(instance._context.pages)
            logger.info(f"Context has {pages_count} page(s)")

            if pages_count > 0:
                # Success - page is available
                instance._page = instance._context.pages[0]
                logger.info("✓ Page successfully accessed from context")
            else:
                # CDP connection doesn't auto-populate pages
                # This is a known Playwright CDP limitation when connecting to existing browsers
                logger.warning("⚠ Pages not accessible via context.pages (CDP limitation)")

                # Workaround: Create a new page which should work on Android Chrome
                try:
                    logger.info("Attempting workaround: creating new page...")
                    instance._page = instance._context.new_page()
                    logger.info("✓ New page created successfully")
                except Exception as e:
                    logger.error(f"✗ Failed to create page: {str(e)}")

                    # Final attempt: Wait longer and check multiple times
                    logger.info("Final attempt: checking for pages over 5 seconds...")
                    for i in range(5):
                        time.sleep(1)
                        if instance._context.pages:
                            instance._page = instance._context.pages[0]
                            logger.info(f"✓ Page found after {i + 1} second(s)")
                            break

                    if not instance._page:
                        logger.error("✗ Unable to access or create any pages")
                        logger.error("This is a Playwright limitation with CDP connections to existing browsers")
                        logger.info("Possible solutions:")
                        logger.info("1. Use Playwright's native Android Chrome launch instead of CDP")
                        logger.info("2. Ensure Chrome starts fresh with no existing pages")
                        logger.info("3. Use Selenium WebDriver for Android Chrome automation")

            logger.info(f"CDP initialization complete:")
            logger.info(f"  - Contexts: {len(instance._browser.contexts)}")
            logger.info(f"  - Pages in context: {len(instance._context.pages) if instance._context else 0}")
            logger.info(f"  - Page object available: {instance._page is not None}")

        except Exception as e:
            logger.error(f"Failed to connect Playwright to CDP: {str(e)}")
            instance._cleanup()
            raise

    @classmethod
    def _detect_device(cls, preferred_type: str = None) -> Optional[str]:
        """
        Auto-detect Android device.

        Args:
            preferred_type: 'emulator' or 'physical'

        Returns:
            Device ID or None
        """
        devices = ADBUtils.get_connected_devices()

        if not devices:
            logger.warning("No Android devices detected")
            return None

        # Filter by device type if preference specified
        if preferred_type:
            filtered = [d for d in devices if d.get('type') == preferred_type and d.get('status') == 'device']
            if filtered:
                device_id = filtered[0]['id']
                logger.info(f"Auto-detected {preferred_type}: {device_id}")
                return device_id

        # Return first ready device
        for device in devices:
            if device.get('status') == 'device':
                device_id = device['id']
                device_type = device.get('type', 'unknown')
                logger.info(f"Auto-detected device ({device_type}): {device_id}")
                return device_id

        return None

    @classmethod
    def get_browser(cls) -> Browser:
        """
        Get connected Browser instance.

        Returns:
            Playwright Browser instance connected to Android Chrome
        """
        instance = cls()

        if not instance._browser:
            raise RuntimeError("Android CDP not initialized. Call AndroidCDPManager.initialize() first.")

        return instance._browser

    @classmethod
    def get_context(cls, context_options: Dict[str, Any] = None) -> BrowserContext:
        """
        Create new browser context.

        Args:
            context_options: Context configuration options

        Returns:
            BrowserContext instance
        """
        browser = cls.get_browser()

        # Get default context options from config
        cdp_config = ConfigManager.get('android_cdp', {})
        playwright_config = cdp_config.get('playwright', {})

        options = {
            'viewport': None,  # Use device's native viewport
        }

        # Add custom options
        if context_options:
            options.update(context_options)

        logger.debug(f"Creating context with options: {options}")
        context = browser.new_context(**options)
        
        # Set navigation timeout on context
        if 'navigation_timeout' in playwright_config:
            context.set_default_navigation_timeout(playwright_config['navigation_timeout'])
        
        return context

    @classmethod
    def apply_network_conditions(cls, context: BrowserContext, conditions: str = None) -> None:
        """
        Apply network throttling via CDP.

        Args:
            context: BrowserContext instance
            conditions: Network condition preset ('3G', '4G', 'Slow 3G') or None to disable
        """
        cdp_config = ConfigManager.get('android_cdp', {})
        features = cdp_config.get('features', {})

        if not features.get('network_throttling', False):
            logger.debug("Network throttling disabled in configuration")
            return

        presets = features.get('network_conditions_presets', {})

        if conditions and conditions in presets:
            preset = presets[conditions]

            # Use CDP session to set network conditions
            cdp_session = context.new_cdp_session(context.pages[0] if context.pages else None)

            cdp_session.send('Network.emulateNetworkConditions', {
                'offline': False,
                'downloadThroughput': preset.get('download', 1500000),
                'uploadThroughput': preset.get('upload', 750000),
                'latency': preset.get('latency', 100)
            })

            logger.info(f"Applied network conditions: {conditions}")
        else:
            logger.debug("No network conditions applied")

    @classmethod
    def ensure_network_online(cls, context: BrowserContext) -> bool:
        """
        Ensure network connectivity is enabled via CDP.
        This fixes ERR_INTERNET_DISCONNECTED errors.

        Args:
            context: BrowserContext instance

        Returns:
            True if network was successfully configured
        """
        try:
            if not context.pages:
                logger.warning("No pages available in context to configure network")
                return False

            page = context.pages[0]
            cdp_session = context.new_cdp_session(page)
            
            # Ensure network is online (not in offline mode)
            cdp_session.send('Network.emulateNetworkConditions', {
                'offline': False,
                'downloadThroughput': -1,  # -1 means no throttling
                'uploadThroughput': -1,
                'latency': 0
            })
            
            logger.info("Network connectivity enabled via CDP")
            return True
        except Exception as e:
            logger.warning(f"Could not configure network connectivity: {str(e)}")
            return False

    @classmethod
    def get_device_info(cls) -> Dict[str, Any]:
        """
        Get Android device information.

        Returns:
            Dictionary with device details
        """
        instance = cls()

        if not instance._device_id:
            raise RuntimeError("Android CDP not initialized")

        return ADBUtils.get_device_info(instance._device_id)

    @classmethod
    def take_screenshot(cls, output_path: str) -> bool:
        """
        Take device screenshot via ADB.

        Args:
            output_path: Local path to save screenshot

        Returns:
            True if successful
        """
        instance = cls()

        if not instance._device_id:
            raise RuntimeError("Android CDP not initialized")

        return ADBUtils.take_screenshot(output_path, instance._device_id)

    @classmethod
    def _cleanup(cls) -> None:
        """Clean up resources."""
        instance = cls()

        if instance._browser:
            try:
                instance._browser.close()
            except Exception as e:
                logger.error(f"Error closing browser: {str(e)}")
            instance._browser = None

        if instance._playwright:
            try:
                instance._playwright.stop()
            except Exception as e:
                logger.error(f"Error stopping playwright: {str(e)}")
            instance._playwright = None

        # Remove port forwarding
        if instance._device_id and instance._debugging_port:
            try:
                ADBUtils.remove_port_forward(instance._debugging_port, instance._device_id)
            except Exception as e:
                logger.error(f"Error removing port forward: {str(e)}")

    @classmethod
    def cleanup(cls) -> None:
        """
        Clean up Android CDP connection.
        Call this at the end of test session.
        """
        logger.info("Cleaning up Android CDP connection")
        cls._cleanup()

        instance = cls()
        instance._device_id = None
        instance._debugging_port = 9222

    @classmethod
    def is_initialized(cls) -> bool:
        """
        Check if Android CDP is initialized.

        Returns:
            True if initialized and ready
        """
        instance = cls()
        return instance._browser is not None and instance._browser.is_connected()
