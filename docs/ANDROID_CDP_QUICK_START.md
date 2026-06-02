# Android CDP Hybrid Testing - Quick Start Guide

## 🚀 Approach 3: Hybrid (Playwright + Real Android Chrome via CDP)

**✅ Best of Both Worlds** - Playwright's excellent API + Real Android Chrome behavior!

---

## 📱 What You Get

- ✅ **Playwright's API** - Modern, reliable browser automation
- ✅ **Real Android Chrome** - Actual device behavior, not emulation
- ✅ **Real Device Features** - GPS, sensors, actual network conditions
- ✅ **CDP Protocol** - Advanced features like network throttling, performance monitoring
- ✅ **Touch Gestures** - Real touch events on Android
- ✅ **Device Screenshots** - Full device screen capture via ADB

---

## 🎯 Prerequisites

### 1. Install ADB (Android Debug Bridge)

**macOS:**
```bash
brew install android-platform-tools
```

**Linux:**
```bash
sudo apt-get install android-tools-adb
```

**Windows:**
Download from: https://developer.android.com/studio/releases/platform-tools

### 2. Verify ADB Installation

```bash
adb version
# Should show: Android Debug Bridge version X.X.X
```

### 3. Connect Android Device or Start Emulator

**Physical Device:**
1. Enable Developer Options on your Android device
2. Enable USB Debugging
3. Connect via USB
4. Verify: `adb devices`

**Android Emulator:**
1. Install Android Studio
2. Create/start an AVD (Android Virtual Device)
3. Verify: `adb devices`

You should see:
```
List of devices attached
emulator-5554   device
```

---

## 🏃 Quick Start (5 Minutes)

### 1. Verify Device Connection

```bash
# Check connected devices
adb devices

# Get device info
adb shell getprop ro.build.version.release  # Android version
adb shell getprop ro.product.model          # Device model
```

### 2. Run Your First Hybrid Test

```bash
# Run all Android CDP tests
pytest --android-cdp tests/android_cdp/

# Run with specific device
pytest --android-cdp --android-device="emulator-5554" tests/android_cdp/

# Run specific test
pytest --android-cdp tests/android_cdp/test_android_cdp_basic.py::TestAndroidCDPBasic::test_navigate_to_google
```

**That's it!** Tests will:
1. Auto-detect your Android device
2. Start Chrome with debugging enabled
3. Set up port forwarding
4. Connect Playwright to Chrome
5. Run your tests on real Android Chrome

---

## 📝 Write Your First Hybrid Test

Create `tests/android_cdp/test_my_app.py`:

```python
import pytest
from src.core.android_cdp_base_test import AndroidCDPBaseTest


@pytest.mark.android_cdp
class TestMyAndroidApp(AndroidCDPBaseTest):

    def test_android_homepage(self):
        # Navigate to your mobile site
        self.navigate_to_url("https://m.yoursite.com")

        # Use mobile-friendly touch interactions
        self.tap("#menu-button")
        self.swipe("up", distance=300)

        # Get real device info
        device_info = self.get_device_info()
        print(f"Running on Android {device_info['android_version']}")

        # Assertions
        assert "Welcome" in self.get_page_title()
        self.assert_element_visible("#content")
```

---

## 🔥 Common Commands

```bash
# Run all Android CDP tests
pytest --android-cdp tests/android_cdp/

# Run with specific device
pytest --android-cdp --android-device="emulator-5554" tests/android_cdp/

# Run specific test class
pytest --android-cdp tests/android_cdp/test_android_cdp_basic.py::TestAndroidCDPBasic

# Run in headless mode (emulator only)
pytest --android-cdp --headless tests/android_cdp/

# Generate Allure report
pytest --android-cdp --alluredir=reports/allure-results tests/android_cdp/
allure serve reports/allure-results

# Run with verbose logging
pytest --android-cdp -v -s tests/android_cdp/
```

---

## 🛠️ Hybrid-Specific Methods

```python
class TestAndroidCDP(AndroidCDPBaseTest):

    def test_hybrid_features(self):
        # Navigation
        self.navigate_to_url("https://example.com")
        self.go_back()
        self.go_forward()
        self.reload_page()

        # Touch interactions (real touch events)
        self.tap("#button")                       # Touch tap
        self.double_tap("#element")               # Double tap
        self.long_press("#item", duration=1500)   # Long press
        self.swipe("up", distance=300)            # Swipe gesture

        # Device information (real device)
        device_info = self.get_device_info()
        # Returns: android_version, api_level, model, manufacturer, screen_width, screen_height

        # Screenshots
        self.take_screenshot("page.png")          # Playwright screenshot (page)
        self.take_device_screenshot("device.png") # ADB screenshot (full screen)

        # Performance metrics (real device)
        metrics = self.get_performance_metrics()
        # Returns: page_load_time, dom_content_loaded, dom_interactive, response_time

        # Network throttling (via CDP)
        self.apply_network_throttling("3G")       # Throttle to 3G speeds

        # JavaScript execution
        result = self.execute_script("return navigator.userAgent")

        # Assertions
        self.assert_element_visible("#header")
        self.assert_text_contains("#title", "Welcome")
        self.assert_url_contains("/home")
```

---

## 🎭 Advanced Features

### Test with Network Throttling

```python
@pytest.mark.android_cdp
@pytest.mark.network_conditions("3G")
def test_slow_network(self):
    # Test automatically runs with 3G throttling
    self.navigate_to_url("https://example.com")
    # Page load will be throttled to 3G speeds
```

### Test with Real Geolocation

```python
@pytest.mark.android_cdp
@pytest.mark.geolocation(latitude=37.7749, longitude=-122.4194)
def test_location_feature(self):
    # Note: Requires device location services enabled
    self.navigate_to_url("https://example.com/map")
    # Can use real device GPS
```

### Test with Specific Device

```python
@pytest.mark.android_cdp
@pytest.mark.android_device("emulator-5554")
def test_on_specific_device(self):
    self.navigate_to_url("https://example.com")
    # Runs on specified device only
```

### Test Device Features

```python
def test_real_device_capabilities(self):
    # Get comprehensive device info
    device_info = self.get_device_info()

    assert 'android_version' in device_info
    assert 'model' in device_info
    assert 'screen_width' in device_info

    print(f"Testing on {device_info['manufacturer']} {device_info['model']}")
    print(f"Android {device_info['android_version']} (API {device_info['api_level']})")
    print(f"Screen: {device_info['screen_width']}x{device_info['screen_height']}")
```

---

## ⚙️ Configuration

Settings are in `config/config.yaml`:

```yaml
android_cdp:
  enabled: true

  # ADB Configuration
  adb:
    device_id: null              # Auto-detect or specify
    adb_path: "adb"
    port_forward_start: 9222
    wait_for_device_timeout: 30

  # Chrome Configuration
  chrome:
    package: "com.android.chrome"
    debugging_port: 9222
    use_existing_browser: false
    clear_data_on_start: false   # Clear Chrome data before tests

  # Device Configuration
  device:
    auto_detect: true            # Auto-detect connected device
    preferred_device_type: "emulator"  # or "physical"

  # CDP Connection
  cdp:
    connection_timeout: 30000
    command_timeout: 10000
    ws_endpoint_retries: 3
    retry_delay: 2000

  # Features
  features:
    use_real_geolocation: true   # Use device's actual GPS
    use_real_sensors: true       # Use device's sensors
    network_throttling: true     # Enable network throttling
    performance_tracking: true   # Track performance metrics
```

---

## 🆚 Hybrid vs Playwright Emulation

| Feature | Hybrid CDP (This Approach) | Playwright Emulation |
|---------|---------------------------|---------------------|
| Setup | ✅ One-time ADB setup | ✅ Zero setup |
| Speed | ⚠️ Moderate (~5-10s per test) | ✅ Fast (~2-3s per test) |
| Real Device | ✅ Real Android Chrome | ⚠️ Emulated browser |
| Device Features | ✅ GPS, sensors, camera | ⚠️ Limited emulation |
| Network | ✅ Real device network + throttling | ✅ Throttling only |
| Screenshots | ✅ Full device screen + page | ✅ Page only |
| Best For | Real device behavior, native features | Fast web testing, CI/CD |

**When to Use Hybrid CDP:**
- Need real Android Chrome behavior
- Testing location-based features with real GPS
- Device-specific bug reproduction
- Performance testing on real devices
- Camera/sensor integration

**When to Use Playwright Emulation:**
- Fast mobile web testing
- CI/CD pipelines
- Responsive design validation
- Cross-device compatibility

---

## 🐛 Troubleshooting

### Device Not Detected

```bash
# Check ADB connection
adb devices

# Restart ADB server
adb kill-server
adb start-server

# Check device authorization
adb devices  # Should show "device", not "unauthorized"
```

### Chrome Not Starting

```bash
# Check if Chrome is installed
adb shell pm list packages | grep chrome

# Force stop Chrome
adb shell am force-stop com.android.chrome

# Clear Chrome data manually
adb shell pm clear com.android.chrome
```

### Port Forwarding Issues

```bash
# Check current port forwards
adb forward --list

# Remove all forwards
adb forward --remove-all

# Set up manually
adb forward tcp:9222 localabstract:chrome_devtools_remote
```

### CDP Connection Timeout

1. Ensure Chrome is running with debugging:
   ```bash
   adb shell dumpsys window | grep chrome
   ```

2. Check port forwarding:
   ```bash
   adb forward --list
   ```

3. Test CDP endpoint:
   ```bash
   curl http://localhost:9222/json
   ```

### Tests Not Running

```bash
# Make sure you use the --android-cdp flag
pytest --android-cdp tests/android_cdp/

# Check if android_cdp marker exists
pytest --markers | grep android_cdp
```

---

## 📊 Example Test Suite

```python
import pytest
from src.core.android_cdp_base_test import AndroidCDPBaseTest


@pytest.mark.android_cdp
class TestMobileWebsite(AndroidCDPBaseTest):

    def test_homepage_loads(self):
        """Verify homepage loads on real Android."""
        self.navigate_to_url("https://m.example.com")

        # Get real device info
        device = self.get_device_info()
        print(f"Testing on {device['model']}")

        assert "Welcome" in self.get_page_title()

    def test_search_works(self):
        """Test search on real Android Chrome."""
        self.navigate_to_url("https://m.example.com")

        # Use touch interactions
        self.tap("#search")
        self.fill_text("#search", "test query")
        self.page.keyboard.press("Enter")

        # Verify results
        self.wait(2000)
        self.assert_url_contains("/search")

    @pytest.mark.network_conditions("3G")
    def test_slow_network_performance(self):
        """Test performance on 3G."""
        import time

        start = time.time()
        self.navigate_to_url("https://m.example.com")
        load_time = (time.time() - start) * 1000

        print(f"Load time on 3G: {load_time:.2f}ms")

        # Get detailed metrics
        metrics = self.get_performance_metrics()
        print(f"Metrics: {metrics}")

    def test_touch_gestures(self):
        """Test mobile gestures on real device."""
        self.navigate_to_url("https://m.example.com")

        # Swipe down to refresh
        self.swipe("down", distance=200)
        self.wait(1000)

        # Swipe up to scroll
        self.swipe("up", distance=400)
        self.wait(500)

        # Long press
        self.long_press("h1", duration=1500)
```

---

## 🚀 Next Steps

1. ✅ Set up ADB and connect Android device
2. ✅ Run example tests: `pytest --android-cdp tests/android_cdp/`
3. ✅ Create your first hybrid test
4. ✅ Test device-specific features (GPS, sensors)
5. ✅ Add to CI/CD pipeline (with emulator)

---

## 📚 More Resources

- **Full Documentation**: See `CLAUDE.md` - "Android CDP Hybrid Testing" section
- **Example Tests**: `tests/android_cdp/test_android_cdp_basic.py`
- **Configuration**: `config/config.yaml` - `android_cdp:` section
- **Playwright Emulation Alternative**: `docs/MOBILE_QUICK_START.md`

---

## 💡 Pro Tips

1. **Use emulators for CI/CD** - More reliable than physical devices
2. **Clear Chrome data between test runs** - Set `clear_data_on_start: true`
3. **Take device screenshots** - Captures full screen including system UI
4. **Monitor performance** - Use `get_performance_metrics()` for real device metrics
5. **Test network conditions** - Use `@pytest.mark.network_conditions()` for throttling
6. **Combine with Playwright emulation** - Use emulation for fast tests, hybrid for verification
7. **Keep ADB updated** - Latest platform-tools have best device support

---

**Ready to test on real Android!** 📱✨

Run: `pytest --android-cdp tests/android_cdp/`
