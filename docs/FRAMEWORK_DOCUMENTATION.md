# Python Automation Framework - Complete Documentation

## 📋 Table of Contents

1. [Framework Overview](#framework-overview)
2. [Architecture](#architecture)
3. [Android Device/Emulator Connection](#android-deviceemulator-connection)
4. [Project Structure](#project-structure)
5. [Key Components](#key-components)
6. [Configuration](#configuration)
7. [Running Tests](#running-tests)
8. [File Cleanup Recommendations](#file-cleanup-recommendations)

---

## Framework Overview

This is a **hybrid Python test automation framework** that combines:
- **Playwright** for browser automation
- **Android CDP (Chrome DevTools Protocol)** for real Android device testing
- **Selenium WebDriver** (legacy support) for traditional browser automation
- **pytest** as the test runner
- **Allure** for rich test reporting

### Key Features

✅ **Multi-Approach Testing**:
- Playwright native browser automation
- Android CDP hybrid testing (real Android Chrome via CDP)
- Selenium WebDriver (legacy)

✅ **Real Device Testing**: Connect to physical Android devices or emulators via ADB

✅ **Modern API**: Playwright's excellent API with auto-waiting and reliable selectors

✅ **Rich Reporting**: Allure reports with screenshots, videos, and detailed test steps

✅ **Session Management**: Persistent login sessions to avoid repeated authentication

✅ **GPT Validation**: AI-powered response validation for chatbot testing

---

## Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Test Execution Layer                      │
│  (pytest + test files in tests/android_cdp/)                │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Base Test Classes                               │
│  - AndroidCDPBaseTest (for Android CDP tests)                │
│  - PlaywrightBaseTest (for Playwright tests)                 │
│  - BaseTest (for Selenium tests - legacy)                   │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Core Managers                                   │
│  - AndroidCDPManager (CDP connection management)            │
│  - PlaywrightManager (Playwright browser management)        │
│  - WebDriverManager (Selenium WebDriver - legacy)           │
│  - ConfigManager (Configuration management)                │
│  - SessionManager (Session persistence)                      │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              Utility Layer                                   │
│  - ADBUtils (Android device management)                      │
│  - AllureUtils (Allure reporting)                           │
│  - GPTValidator (AI validation)                            │
│  - ScreenshotUtils (Screenshot management)                  │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              External Connections                           │
│  - ADB (Android Debug Bridge)                               │
│  - Android Device/Emulator                                  │
│  - Chrome Browser (on Android)                              │
│  - Playwright (via CDP WebSocket)                           │
└─────────────────────────────────────────────────────────────┘
```

### Android CDP Connection Flow

```
1. Test Execution Starts
   │
   ├─> pytest conftest.py detects --android-cdp flag
   │
   ├─> AndroidCDPManager.initialize() called
   │
   ├─> ADBUtils.get_connected_devices() - Detect Android device
   │
   ├─> ADBUtils.start_chrome_with_debugging() - Start Chrome with CDP enabled
   │   └─> Writes Chrome flags to /data/local/tmp/chrome-command-line
   │   └─> Launches Chrome with --remote-debugging-port=9222
   │
   ├─> ADBUtils.forward_port() - Set up port forwarding
   │   └─> adb forward tcp:9222 localabstract:chrome_devtools_remote
   │
   ├─> ADBUtils.get_cdp_websocket_url() - Get WebSocket URL
   │   └─> GET http://localhost:9222/json/version
   │   └─> Extract webSocketDebuggerUrl
   │
   ├─> Playwright.connect_over_cdp() - Connect to Android Chrome
   │   └─> Creates Browser instance connected via WebSocket
   │
   └─> Test execution begins with real Android Chrome
```

---

## Android Device/Emulator Connection

### How It Works

The framework connects to Android devices/emulators using a **hybrid approach**:

1. **ADB (Android Debug Bridge)**: Manages device communication
2. **Chrome DevTools Protocol (CDP)**: Enables remote debugging of Chrome
3. **Playwright**: Controls Chrome via CDP WebSocket connection

### Connection Process

#### Step 1: Device Detection

```python
# Location: src/utils/adb_utils.py
ADBUtils.get_connected_devices()
# Executes: adb devices -l
# Returns: List of connected devices (emulator-5554, physical devices)
```

#### Step 2: Chrome Launch with Debugging

```python
# Location: src/utils/adb_utils.py
ADBUtils.start_chrome_with_debugging(
    package="com.android.chrome",
    port=9222,
    device_id="emulator-5554"
)
# Process:
# 1. Stops existing Chrome: adb shell am force-stop com.android.chrome
# 2. Writes Chrome flags: echo "chrome --remote-debugging-port=9222" > /data/local/tmp/chrome-command-line
# 3. Starts Chrome: adb shell am start -n com.android.chrome/.Main
```

#### Step 3: Port Forwarding

```python
# Location: src/utils/adb_utils.py
ADBUtils.forward_port(local_port=9222, remote_port=9222)
# Executes: adb forward tcp:9222 localabstract:chrome_devtools_remote
# This forwards local port 9222 to Chrome's CDP endpoint on device
```

#### Step 4: CDP WebSocket Connection

```python
# Location: src/utils/adb_utils.py
ADBUtils.get_cdp_websocket_url(port=9222)
# Process:
# 1. GET http://localhost:9222/json/version
# 2. Extract webSocketDebuggerUrl from response
# 3. Returns: ws://localhost:9222/devtools/browser/...
```

#### Step 5: Playwright Connection

```python
# Location: src/core/android_cdp_manager.py
playwright.chromium.connect_over_cdp(
    endpoint_url=ws_url,  # WebSocket URL from step 4
    timeout=30000
)
# Creates Browser instance connected to Android Chrome
```

### Visual Connection Diagram

```
┌──────────────┐         ┌──────────────┐         ┌──────────────┐
│   Your PC    │         │   ADB        │         │   Android    │
│              │         │   Bridge     │         │   Device     │
│              │         │              │         │              │
│  Playwright  │◄──WS───►│  Port        │◄──USB──►│  Chrome      │
│  (Python)    │         │  Forward     │         │  (CDP)       │
│              │         │  9222        │         │  Port 9222   │
└──────────────┘         └──────────────┘         └──────────────┘
     │                          │                         │
     │                          │                         │
     └────────── ADB Commands ──┴─────────────────────────┘
                (device detection, Chrome launch, etc.)
```

### Prerequisites

1. **ADB Installation**:
   ```bash
   # macOS
   brew install android-platform-tools
   
   # Linux
   sudo apt-get install android-tools-adb
   
   # Windows
   # Download from: https://developer.android.com/studio/releases/platform-tools
   ```

2. **Android Device/Emulator**:
   - Physical device: Enable USB debugging
   - Emulator: Start via Android Studio or command line

3. **Chrome on Android**: Must be installed on device/emulator

4. **Verify Connection**:
   ```bash
   adb devices
   # Should show: emulator-5554   device
   ```

---

## Project Structure

```
python-automation-framework/
│
├── src/                                    # Source code
│   ├── core/                              # Core framework components
│   │   ├── android_cdp_manager.py         # Android CDP connection manager
│   │   ├── android_cdp_base_test.py       # Base class for Android CDP tests
│   │   ├── playwright_manager.py          # Playwright browser manager
│   │   ├── playwright_base_test.py       # Base class for Playwright tests
│   │   ├── base_test.py                   # Base class for Selenium tests (legacy)
│   │   ├── base_page.py                   # Base page object (Selenium)
│   │   ├── playwright_base_page.py        # Base page object (Playwright)
│   │   ├── config_manager.py              # Configuration management
│   │   ├── session_manager.py              # Session persistence
│   │   └── webdriver_manager.py            # Selenium WebDriver manager (legacy)
│   │
│   ├── pages/                              # Page Object Model classes
│   │   ├── wadhwani_login_page_android_cdp.py    # Android CDP login page
│   │   ├── wadhwani_home_page_android_cdp.py      # Android CDP home page
│   │   ├── wadhwani_login_page.py                 # Selenium login page (legacy)
│   │   └── selectors.py                           # Shared selectors
│   │
│   ├── utils/                              # Utility modules
│   │   ├── adb_utils.py                    # ADB operations (device management)
│   │   ├── allure_utils.py                 # Allure reporting utilities
│   │   ├── gpt_validator.py                # GPT-based response validation
│   │   ├── screenshot_utils.py             # Screenshot utilities
│   │   └── page_screenshot_utils.py        # Page screenshot utilities
│   │
│   ├── fixtures/                            # pytest fixtures
│   │   └── login_fixtures.py               # Login-related fixtures
│   │
│   ├── test-demo/                          # ⚠️ DEMO FILES (can be removed)
│   │   ├── test_valid_questions.py        # Demo test file
│   │   ├── test_invalid_questions.py       # Demo test file
│   │   ├── test_wadhwani_login.py         # Demo test file
│   │   └── test_chatbot.py                # Demo test file
│   │
│   └── test/                               # ⚠️ EMPTY/UNUSED (can be removed)
│
├── tests/                                   # Main test directory
│   └── android_cdp/                        # Android CDP tests
│       ├── __init__.py
│       ├── conftest.py                     # pytest configuration for Android CDP
│       └── test_invalid_questions.py       # Production test file
│
├── config/                                  # Configuration files
│   └── config.yaml                         # Main configuration file
│
├── assets/                                  # Test data and resources
│   ├── valid_questions.csv                 # Valid test questions
│   ├── invalid_questions.csv               # Invalid test questions
│   ├── valid_questions_demo.csv           # Demo CSV (can be removed)
│   ├── invalid_questions_demo.csv          # Demo CSV (can be removed)
│   └── prompts/                            # GPT prompts
│       └── gpt_prompts.yaml
│
├── reports/                                 # Generated reports
│   ├── allure-results/                     # Allure test results
│   ├── screenshots/                        # Test screenshots
│   └── test_logs.log                       # Test logs
│
├── docs/                                    # Documentation
│   ├── FRAMEWORK_DOCUMENTATION.md          # This file
│   ├── ANDROID_CDP_QUICK_START.md          # Quick start guide
│   ├── ANDROID_CDP_IMPLEMENTATION_SUMMARY.md
│   └── ... (other docs)
│
├── conftest.py                              # Root pytest configuration
├── pytest.ini                               # pytest settings
├── requirements.txt                         # Python dependencies
├── Dockerfile                               # Docker configuration
├── docker-compose.yml                       # Docker Compose configuration
└── README.md                                # Project README
```

---

## Key Components

### 1. AndroidCDPManager (`src/core/android_cdp_manager.py`)

**Purpose**: Manages the connection between Playwright and Android Chrome via CDP.

**Key Methods**:
- `initialize(device_id)`: Sets up CDP connection (device detection, Chrome launch, port forwarding, Playwright connection)
- `get_browser()`: Returns connected Playwright Browser instance
- `get_context()`: Creates new browser context
- `apply_network_conditions()`: Applies network throttling via CDP
- `cleanup()`: Cleans up connections and resources

**Usage**:
```python
# Automatically called by conftest.py when --android-cdp flag is used
AndroidCDPManager.initialize(device_id="emulator-5554")
browser = AndroidCDPManager.get_browser()
```

### 2. ADBUtils (`src/utils/adb_utils.py`)

**Purpose**: Provides ADB operations for Android device management.

**Key Methods**:
- `get_connected_devices()`: List all connected Android devices
- `start_chrome_with_debugging()`: Launch Chrome with CDP enabled
- `forward_port()`: Set up TCP port forwarding
- `get_cdp_websocket_url()`: Get WebSocket URL for Playwright connection
- `take_screenshot()`: Capture device screenshot via ADB
- `get_device_info()`: Get comprehensive device information

**Usage**:
```python
devices = ADBUtils.get_connected_devices()
ADBUtils.start_chrome_with_debugging(port=9222, device_id="emulator-5554")
ws_url = ADBUtils.get_cdp_websocket_url(port=9222)
```

### 3. AndroidCDPBaseTest (`src/core/android_cdp_base_test.py`)

**Purpose**: Base class for all Android CDP tests. Provides Playwright API methods for Android Chrome.

**Key Methods**:
- `navigate_to_url()`: Navigate to URL
- `tap()`, `swipe()`, `long_press()`: Touch interactions
- `fill_text()`, `click_element()`: Element interactions
- `take_device_screenshot()`: Full device screenshot via ADB
- `take_screenshot()`: Page screenshot via Playwright
- `get_device_info()`: Get Android device information
- `apply_network_throttling()`: Apply network conditions

**Usage**:
```python
@pytest.mark.android_cdp
class TestMyApp(AndroidCDPBaseTest):
    def test_example(self):
        self.navigate_to_url("https://example.com")
        self.tap("#button")
        device_info = self.get_device_info()
```

### 4. ConfigManager (`src/core/config_manager.py`)

**Purpose**: Manages configuration from `config/config.yaml`.

**Key Methods**:
- `get(key, default)`: Get configuration value
- `get_browser()`: Get default browser
- `is_headless()`: Check if headless mode is enabled

**Configuration Structure**:
```yaml
android_cdp:
  enabled: true
  adb:
    device_id: null  # Auto-detect
    debugging_port: 9222
  chrome:
    package: "com.android.chrome"
    clear_data_on_start: false
```

### 5. SessionManager (`src/core/session_manager.py`)

**Purpose**: Manages persistent login sessions to avoid repeated authentication.

**Key Features**:
- Saves Playwright storage state after login
- Loads storage state for subsequent tests
- Checks login state from page

---

## Configuration

### Main Configuration File: `config/config.yaml`

#### Android CDP Configuration

```yaml
android_cdp:
  enabled: true
  
  # ADB Configuration
  adb:
    device_id: null              # Auto-detect or specify (e.g., "emulator-5554")
    adb_path: "adb"
    port_forward_start: 9222
    wait_for_device_timeout: 30
  
  # Chrome Configuration
  chrome:
    package: "com.android.chrome"
    debugging_port: 9222
    use_existing_browser: false
    clear_data_on_start: false
    additional_args:
      - "--disable-fre"
      - "--no-default-browser-check"
  
  # Device Configuration
  device:
    auto_detect: true
    preferred_device_type: "emulator"  # or "physical"
  
  # CDP Connection
  cdp:
    connection_timeout: 30000
    ws_endpoint_retries: 3
    retry_delay: 2000
  
  # Playwright Integration
  playwright:
    default_timeout: 30000
    navigation_timeout: 60000
  
  # Features
  features:
    network_throttling: true
    network_conditions_presets:
      "3G": {download: 1500000, upload: 750000, latency: 100}
      "4G": {download: 4000000, upload: 3000000, latency: 20}
```

### Environment Variables

You can override configuration with environment variables:

```bash
export ANDROID_DEVICE_ID="emulator-5554"
export CHROME_DEBUGGING_PORT="9222"
```

---

## Running Tests

### Prerequisites

1. **Install ADB**:
   ```bash
   brew install android-platform-tools  # macOS
   ```

2. **Connect Android Device or Start Emulator**:
   ```bash
   adb devices
   # Should show: emulator-5554   device
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Running Android CDP Tests

```bash
# Run all Android CDP tests
pytest --android-cdp tests/android_cdp/

# Run with specific device
pytest --android-cdp --android-device="emulator-5554" tests/android_cdp/

# Run specific test file
pytest --android-cdp tests/android_cdp/test_invalid_questions.py

# Run with Allure reporting
pytest --android-cdp --alluredir=reports/allure-results tests/android_cdp/
allure serve reports/allure-results

# Run with verbose logging
pytest --android-cdp -v -s tests/android_cdp/
```

### Test Markers

```python
@pytest.mark.android_cdp  # Required for Android CDP tests
@pytest.mark.android_device("emulator-5554")  # Specify device
@pytest.mark.network_conditions("3G")  # Apply network throttling
```

---

## File Cleanup Recommendations

### Files That Can Be Deleted

#### 1. Demo/Test Files in `src/test-demo/` ⚠️

These appear to be duplicate demo files that were moved to `tests/android_cdp/`:

- `src/test-demo/test_valid_questions.py` - Duplicate of production test
- `src/test-demo/test_invalid_questions.py` - Duplicate (if exists)
- `src/test-demo/test_wadhwani_login.py` - Demo file
- `src/test-demo/test_chatbot.py` - Demo file

**Recommendation**: Delete entire `src/test-demo/` directory if production tests exist in `tests/android_cdp/`.

#### 2. Empty/Unused Directories

- `src/test/` - Appears to be empty or unused
- `src/plugins/` - Check if used, otherwise delete
- `src/tests/` - Check if used, otherwise delete

#### 3. Demo CSV Files

- `assets/valid_questions_demo.csv` - Demo file (keep `valid_questions.csv`)
- `assets/invalid_questions_demo.csv` - Demo file (keep `invalid_questions.csv`)

#### 4. Legacy Selenium Files (If Not Used)

If you're only using Android CDP and Playwright, these Selenium files can be removed:

- `src/core/base_test.py` - Selenium base test (if not used)
- `src/core/base_page.py` - Selenium base page (if not used)
- `src/core/webdriver_manager.py` - Selenium WebDriver manager (if not used)
- `src/pages/wadhwani_login_page.py` - Selenium page object (if not used)

**⚠️ Warning**: Only delete these if you're certain they're not used by any tests.

#### 5. Jupyter Notebook (If Not Needed)

- `test_llm_responses.ipynb` - Development/testing notebook (can be moved to `docs/` or deleted)

#### 6. Old Documentation (If Redundant)

Review and consolidate:
- `docs/architecture.md` vs `docs/UPDATED_ARCHITECTURE.md` - Keep one
- Multiple Android CDP docs - Consider consolidating

### Files to Keep

✅ **Core Framework Files**:
- All files in `src/core/` (except legacy Selenium if not used)
- All files in `src/utils/`
- All files in `src/pages/` (Android CDP versions)
- All files in `src/fixtures/`

✅ **Production Test Files**:
- `tests/android_cdp/` directory
- `conftest.py` (root and in tests/android_cdp/)

✅ **Configuration**:
- `config/config.yaml`
- `pytest.ini`
- `requirements.txt`

✅ **Documentation**:
- `README.md`
- `docs/ANDROID_CDP_QUICK_START.md`
- `docs/ANDROID_CDP_IMPLEMENTATION_SUMMARY.md`
- This file (`FRAMEWORK_DOCUMENTATION.md`)

### Cleanup Script

You can create a cleanup script to remove unnecessary files:

```bash
#!/bin/bash
# cleanup.sh

echo "Removing demo files..."
rm -rf src/test-demo/
rm -rf src/test/  # If empty
rm -f assets/valid_questions_demo.csv
rm -f assets/invalid_questions_demo.csv
rm -f test_llm_responses.ipynb  # Or move to docs/

echo "Cleanup complete!"
```

---

## Troubleshooting

### Device Not Detected

```bash
# Restart ADB server
adb kill-server
adb start-server
adb devices
```

### Chrome Not Starting

```bash
# Force stop and clear Chrome
adb shell am force-stop com.android.chrome
adb shell pm clear com.android.chrome
```

### Port Forwarding Issues

```bash
# Check port forwards
adb forward --list

# Remove all forwards
adb forward --remove-all

# Set up manually
adb forward tcp:9222 localabstract:chrome_devtools_remote
```

### CDP Connection Timeout

1. Verify Chrome is running with debugging:
   ```bash
   adb shell dumpsys window | grep chrome
   ```

2. Test CDP endpoint:
   ```bash
   curl http://localhost:9222/json/version
   ```

3. Check port forwarding:
   ```bash
   adb forward --list
   ```

---

## Summary

### Framework Architecture Summary

- **Primary Approach**: Android CDP Hybrid Testing (Playwright + Real Android Chrome)
- **Connection Method**: ADB → Port Forwarding → CDP WebSocket → Playwright
- **Test Base Class**: `AndroidCDPBaseTest`
- **Device Management**: `ADBUtils`
- **Connection Management**: `AndroidCDPManager`

### Key Takeaways

1. **Framework connects to Android devices via ADB and CDP**
2. **Uses Playwright API with real Android Chrome behavior**
3. **Session-level connection management for efficiency**
4. **Rich reporting with Allure integration**
5. **Supports both emulators and physical devices**

### Next Steps

1. Review and delete unnecessary demo files
2. Consolidate documentation if needed
3. Remove legacy Selenium files if not used
4. Set up CI/CD with Android emulator
5. Add more test coverage

---

**Last Updated**: January 2025
**Framework Version**: 1.0
**Maintained By**: Automation Team

