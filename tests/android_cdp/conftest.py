"""
Pytest configuration for Android CDP hybrid tests.
"""

import pytest
from src.core.android_cdp_manager import AndroidCDPManager


def pytest_addoption(parser):
    """Add custom command line options for Android CDP testing."""
    parser.addoption(
        "--android-cdp",
        action="store_true",
        default=False,
        help="Run tests with Android CDP (real Android Chrome)"
    )

    parser.addoption(
        "--android-device",
        action="store",
        default=None,
        help="Android device ID (e.g., 'emulator-5554', 'DEVICE123')"
    )


def pytest_configure(config):
    """Configure pytest with Android CDP markers."""
    # Register Android CDP markers
    config.addinivalue_line(
        "markers",
        "android_cdp: Mark test to run with Android CDP (real Android Chrome)"
    )

    config.addinivalue_line(
        "markers",
        "android_device(id): Specify Android device ID"
    )

    config.addinivalue_line(
        "markers",
        "network_conditions(preset): Set network conditions ('3G', '4G', 'Slow 3G')"
    )

    # Store Android device option
    if config.getoption("--android-device"):
        pytest.android_device = config.getoption("--android-device")


def pytest_collection_modifyitems(config, items):
    """Modify test collection based on Android CDP options and test ordering."""
    android_cdp_flag = config.getoption("--android-cdp")

    if android_cdp_flag:
        # Running with --android-cdp flag, run only android_cdp tests
        skip_non_android = pytest.mark.skip(reason="Not an Android CDP test")
        for item in items:
            if "android_cdp" not in item.keywords:
                item.add_marker(skip_non_android)
    else:
        # Running without --android-cdp flag, skip android_cdp tests
        skip_android = pytest.mark.skip(reason="Android CDP tests require --android-cdp flag")
        for item in items:
            if "android_cdp" in item.keywords:
                item.add_marker(skip_android)
    
    # Order tests: valid tests first, then invalid tests
    def get_test_order(item):
        """Determine test order based on file name."""
        file_path = str(item.fspath)
        if "test_valid" in file_path:
            return 0  # Valid tests run first
        elif "test_invalid" in file_path:
            return 1  # Invalid tests run second
        return 2  # Other tests run last
    
    # Sort items by test order
    items.sort(key=get_test_order)


@pytest.fixture(scope="session", autouse=True)
def android_cdp_session(request):
    """
    Session-level fixture for Android CDP initialization and cleanup.
    """
    if request.config.getoption("--android-cdp"):
        # Initialize Android CDP at session start
        device_id = request.config.getoption("--android-device")
        AndroidCDPManager.initialize(device_id=device_id)

        yield

        # Cleanup at session end
        AndroidCDPManager.cleanup()
    else:
        yield
