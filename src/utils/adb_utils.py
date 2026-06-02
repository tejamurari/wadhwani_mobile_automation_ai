"""
ADB Utilities for Android Device Management

This module provides utilities for interacting with Android devices via ADB
(Android Debug Bridge) for the hybrid CDP approach.
"""

import subprocess
import time
import re
from typing import List, Dict, Optional, Tuple
from loguru import logger


class ADBUtils:
    """Utility class for ADB operations."""

    @staticmethod
    def execute_adb_command(command: List[str], timeout: int = 30, device_id: str = None) -> Tuple[str, str, int]:
        """
        Execute ADB command.

        Args:
            command: ADB command as list of strings
            timeout: Command timeout in seconds
            device_id: Specific device ID to target

        Returns:
            Tuple of (stdout, stderr, return_code)
        """
        try:
            # Build full command
            full_command = ["adb"]

            # Add device specifier if provided
            if device_id:
                full_command.extend(["-s", device_id])

            full_command.extend(command)

            logger.debug(f"Executing ADB command: {' '.join(full_command)}")

            result = subprocess.run(
                full_command,
                capture_output=True,
                text=True,
                timeout=timeout
            )

            return result.stdout, result.stderr, result.returncode

        except subprocess.TimeoutExpired:
            logger.error(f"ADB command timed out after {timeout}s: {command}")
            return "", f"Command timed out after {timeout}s", 1

        except Exception as e:
            logger.error(f"Failed to execute ADB command: {str(e)}")
            return "", str(e), 1

    @staticmethod
    def get_connected_devices() -> List[Dict[str, str]]:
        """
        Get list of connected Android devices.

        Returns:
            List of device dictionaries with 'id' and 'status' keys
        """
        stdout, stderr, returncode = ADBUtils.execute_adb_command(["devices", "-l"])

        if returncode != 0:
            logger.error(f"Failed to get devices: {stderr}")
            return []

        devices = []
        lines = stdout.strip().split('\n')[1:]  # Skip header

        for line in lines:
            if line.strip():
                parts = line.split()
                if len(parts) >= 2:
                    device_info = {
                        'id': parts[0],
                        'status': parts[1],
                        'type': 'emulator' if 'emulator' in parts[0] else 'device'
                    }

                    # Extract model if available
                    if 'model:' in line:
                        model_match = re.search(r'model:(\S+)', line)
                        if model_match:
                            device_info['model'] = model_match.group(1)

                    devices.append(device_info)

        logger.info(f"Found {len(devices)} connected devices")
        return devices

    @staticmethod
    def is_device_connected(device_id: str) -> bool:
        """Check if specific device is connected."""
        devices = ADBUtils.get_connected_devices()
        return any(d['id'] == device_id and d['status'] == 'device' for d in devices)

    @staticmethod
    def wait_for_device(device_id: str = None, timeout: int = 30) -> bool:
        """
        Wait for device to be connected and ready.

        Args:
            device_id: Specific device to wait for (None for any device)
            timeout: Maximum wait time in seconds

        Returns:
            True if device is ready
        """
        command = ["wait-for-device"]
        stdout, stderr, returncode = ADBUtils.execute_adb_command(
            command, timeout=timeout, device_id=device_id
        )

        if returncode == 0:
            logger.info(f"Device ready: {device_id or 'any'}")
            return True

        logger.error(f"Device not ready within {timeout}s")
        return False

    @staticmethod
    def get_device_property(property_name: str, device_id: str = None) -> Optional[str]:
        """
        Get device system property.

        Args:
            property_name: Property name (e.g., 'ro.build.version.release')
            device_id: Device ID

        Returns:
            Property value or None
        """
        stdout, stderr, returncode = ADBUtils.execute_adb_command(
            ["shell", "getprop", property_name],
            device_id=device_id
        )

        if returncode == 0:
            return stdout.strip()

        return None

    @staticmethod
    def get_device_info(device_id: str = None) -> Dict[str, str]:
        """
        Get comprehensive device information.

        Args:
            device_id: Device ID

        Returns:
            Dictionary with device information
        """
        info = {}

        # Get Android version
        android_version = ADBUtils.get_device_property('ro.build.version.release', device_id)
        if android_version:
            info['android_version'] = android_version

        # Get API level
        api_level = ADBUtils.get_device_property('ro.build.version.sdk', device_id)
        if api_level:
            info['api_level'] = api_level

        # Get device model
        model = ADBUtils.get_device_property('ro.product.model', device_id)
        if model:
            info['model'] = model

        # Get manufacturer
        manufacturer = ADBUtils.get_device_property('ro.product.manufacturer', device_id)
        if manufacturer:
            info['manufacturer'] = manufacturer

        # Get screen resolution
        stdout, _, returncode = ADBUtils.execute_adb_command(
            ["shell", "wm", "size"],
            device_id=device_id
        )
        if returncode == 0:
            match = re.search(r'(\d+)x(\d+)', stdout)
            if match:
                info['screen_width'] = match.group(1)
                info['screen_height'] = match.group(2)

        logger.info(f"Device info for {device_id}: {info}")
        return info

    @staticmethod
    def forward_port(local_port: int, remote_port: int, device_id: str = None) -> bool:
        """
        Forward local port to device port.

        Args:
            local_port: Local port number
            remote_port: Remote port on device
            device_id: Device ID

        Returns:
            True if successful
        """
        stdout, stderr, returncode = ADBUtils.execute_adb_command(
            ["forward", f"tcp:{local_port}", f"localabstract:chrome_devtools_remote"],
            device_id=device_id
        )

        if returncode == 0:
            logger.info(f"Port forwarding established: {local_port} -> chrome_devtools_remote")
            return True

        logger.error(f"Failed to forward port: {stderr}")
        return False

    @staticmethod
    def remove_port_forward(local_port: int = None, device_id: str = None) -> bool:
        """
        Remove port forwarding.

        Args:
            local_port: Local port to remove (None for all)
            device_id: Device ID

        Returns:
            True if successful
        """
        if local_port:
            command = ["forward", "--remove", f"tcp:{local_port}"]
        else:
            command = ["forward", "--remove-all"]

        stdout, stderr, returncode = ADBUtils.execute_adb_command(command, device_id=device_id)

        if returncode == 0:
            logger.info(f"Port forwarding removed: {local_port or 'all'}")
            return True

        return False

    @staticmethod
    def start_chrome_with_debugging(package: str = "com.android.chrome",
                                    port: int = 9222,
                                    device_id: str = None,
                                    additional_args: List[str] = None,
                                    url: str = None) -> bool:
        """
        Start Chrome with remote debugging enabled using the CORRECT Android method.

        Args:
            package: Chrome package name
            port: Debugging port
            device_id: Device ID
            additional_args: Additional Chrome arguments
            url: Optional URL to open

        Returns:
            True if successful
        """
        try:
            # Stop Chrome first
            ADBUtils.stop_chrome(package, device_id)
            time.sleep(1)

            # Build Chrome command with debugging flags
            chrome_cmd = f"chrome --remote-debugging-port={port} --no-first-run --disable-fre --disable-default-apps"
            
            # Add additional args if provided
            if additional_args:
                for arg in additional_args:
                    chrome_cmd += f" {arg}"

            # Write flags to Chrome's command-line file (CORRECT METHOD)
            write_cmd = ["shell", "echo", f'"{chrome_cmd}"', ">", "/data/local/tmp/chrome-command-line"]
            stdout, stderr, returncode = ADBUtils.execute_adb_command(write_cmd, device_id=device_id)
            
            if returncode != 0:
                logger.error(f"Failed to write Chrome command-line file: {stderr}")
                return False
            
            # Fix permissions
            chmod_cmd = ["shell", "chmod", "755", "/data/local/tmp/chrome-command-line"]
            stdout, stderr, returncode = ADBUtils.execute_adb_command(chmod_cmd, device_id=device_id)
            
            if returncode != 0:
                logger.error(f"Failed to set permissions: {stderr}")
                return False

            # Start Chrome (now it will read the flags from the file)
            start_cmd = ["shell", "am", "start", "-n", f"{package}/com.google.android.apps.chrome.Main"]
            
            if url:
                start_cmd.extend(["-d", url])
            else:
                start_cmd.extend(["-d", "about:blank"])

            stdout, stderr, returncode = ADBUtils.execute_adb_command(start_cmd, device_id=device_id)

            if returncode == 0:
                logger.info(f"Chrome started with debugging on port {port} using command-line file method")
                time.sleep(2)  # Wait for Chrome to initialize
                return True
            else:
                logger.error(f"Failed to start Chrome: {stderr}")
                return False

        except Exception as e:
            logger.error(f"Failed to start Chrome with debugging: {str(e)}")
            return False

    @staticmethod
    def stop_chrome(package: str = "com.android.chrome", device_id: str = None) -> bool:
        """
        Stop Chrome application.

        Args:
            package: Chrome package name
            device_id: Device ID

        Returns:
            True if successful
        """
        stdout, stderr, returncode = ADBUtils.execute_adb_command(
            ["shell", "am", "force-stop", package],
            device_id=device_id
        )

        if returncode == 0:
            logger.info(f"Chrome stopped: {package}")
            return True

        return False

    @staticmethod
    def clear_chrome_data(package: str = "com.android.chrome", device_id: str = None) -> bool:
        """
        Clear Chrome application data.

        Args:
            package: Chrome package name
            device_id: Device ID

        Returns:
            True if successful
        """
        stdout, stderr, returncode = ADBUtils.execute_adb_command(
            ["shell", "pm", "clear", package],
            device_id=device_id
        )

        if returncode == 0:
            logger.info(f"Chrome data cleared: {package}")
            return True

        logger.error(f"Failed to clear Chrome data: {stderr}")
        return False

    @staticmethod
    def is_chrome_running(package: str = "com.android.chrome", device_id: str = None) -> bool:
        """
        Check if Chrome is running.

        Args:
            package: Chrome package name
            device_id: Device ID

        Returns:
            True if Chrome is running
        """
        stdout, stderr, returncode = ADBUtils.execute_adb_command(
            ["shell", "pidof", package],
            device_id=device_id
        )

        return returncode == 0 and bool(stdout.strip())

    @staticmethod
    def get_chrome_version(package: str = "com.android.chrome", device_id: str = None) -> Optional[str]:
        """
        Get Chrome version.

        Args:
            package: Chrome package name
            device_id: Device ID

        Returns:
            Chrome version string or None
        """
        stdout, stderr, returncode = ADBUtils.execute_adb_command(
            ["shell", "dumpsys", "package", package, "|", "grep", "versionName"],
            device_id=device_id
        )

        if returncode == 0:
            match = re.search(r'versionName=(\S+)', stdout)
            if match:
                return match.group(1)

        return None

    @staticmethod
    def take_screenshot(output_path: str, device_id: str = None) -> bool:
        """
        Take device screenshot via ADB.

        Args:
            output_path: Local path to save screenshot
            device_id: Device ID

        Returns:
            True if successful
        """
        # Take screenshot on device
        device_path = "/sdcard/screenshot.png"

        stdout, stderr, returncode = ADBUtils.execute_adb_command(
            ["shell", "screencap", "-p", device_path],
            device_id=device_id
        )

        if returncode != 0:
            logger.error(f"Failed to capture screenshot: {stderr}")
            return False

        # Pull screenshot to local
        stdout, stderr, returncode = ADBUtils.execute_adb_command(
            ["pull", device_path, output_path],
            device_id=device_id
        )

        if returncode == 0:
            logger.info(f"Screenshot saved: {output_path}")

            # Clean up device screenshot
            ADBUtils.execute_adb_command(
                ["shell", "rm", device_path],
                device_id=device_id
            )
            return True

        logger.error(f"Failed to pull screenshot: {stderr}")
        return False

    @staticmethod
    def get_chrome_pages(port: int = 9222) -> List[Dict]:
        """
        Get list of Chrome pages/tabs via CDP.

        Args:
            port: Local forwarded port

        Returns:
            List of page dictionaries
        """
        try:
            import requests
            response = requests.get(f"http://localhost:{port}/json", timeout=5)

            if response.status_code == 200:
                pages = response.json()
                logger.info(f"Found {len(pages)} Chrome pages")
                return pages

        except Exception as e:
            logger.error(f"Failed to get Chrome pages: {str(e)}")

        return []

    @staticmethod
    def get_cdp_browser_websocket_url(port: int = 9222) -> Optional[str]:
        """
        Get CDP browser WebSocket URL for connecting Playwright.
        This connects to the browser endpoint, not a specific page.

        Args:
            port: Local forwarded port

        Returns:
            Browser WebSocket URL or None
        """
        try:
            import requests
            response = requests.get(f"http://localhost:{port}/json/version", timeout=5)

            if response.status_code == 200:
                version_info = response.json()
                ws_url = version_info.get('webSocketDebuggerUrl')
                if ws_url:
                    logger.info(f"CDP Browser WebSocket URL: {ws_url}")
                    return ws_url

        except Exception as e:
            logger.error(f"Failed to get browser WebSocket URL: {str(e)}")

        return None

    @staticmethod
    def get_cdp_websocket_url(port: int = 9222, page_index: int = 0, use_browser_endpoint: bool = True) -> Optional[str]:
        """
        Get CDP WebSocket URL for connecting Playwright.

        Args:
            port: Local forwarded port
            page_index: Page/tab index to connect to (when use_browser_endpoint=False)
            use_browser_endpoint: If True, returns browser endpoint; if False, returns page endpoint

        Returns:
            WebSocket URL or None
        """
        # Playwright's connect_over_cdp() should use the browser endpoint
        if use_browser_endpoint:
            ws_url = ADBUtils.get_cdp_browser_websocket_url(port)
            if ws_url:
                return ws_url

            logger.warning("Browser endpoint not available, falling back to page endpoint")

        # Fallback to page-specific endpoint
        pages = ADBUtils.get_chrome_pages(port)

        if pages and len(pages) > page_index:
            ws_url = pages[page_index].get('webSocketDebuggerUrl')
            if ws_url:
                logger.info(f"CDP Page WebSocket URL: {ws_url}")
                return ws_url

        logger.error(f"Could not get CDP WebSocket URL")
        return None
