# Windows Installation Requirements

Complete guide for installing the Python Test Automation Framework on Windows systems.

## 📋 Prerequisites

### Required Software

#### 1. **Python 3.10 or Higher**
- **Download**: https://www.python.org/downloads/
- **Installation**:
  - Download the Windows installer (`.exe`)
  - ✅ **Important**: Check "Add Python to PATH" during installation
  - Verify installation:
    ```cmd
    python --version
    pip --version
    ```
- **Recommended**: Python 3.11 or 3.12 for best compatibility

#### 2. **Microsoft Visual C++ Build Tools** (May be Required)
- **When needed**: Some Python packages (like `opencv-python`, `pillow`, etc.) require C++ compilers
- **Download**: https://visualstudio.microsoft.com/visual-cpp-build-tools/
- **Installation**:
  - Download "Build Tools for Visual Studio"
  - During installation, select:
    - ✅ "Desktop development with C++"
    - ✅ "MSVC v143 - VS 2022 C++ x64/x86 build tools"
    - ✅ "Windows 10/11 SDK"
- **Alternative**: Install Visual Studio Community (includes build tools)

### Optional (for Android CDP Testing)

#### 3. **Android SDK Platform Tools (ADB)**
- **Purpose**: Required for Android device/emulator testing via CDP
- **Download**: https://developer.android.com/studio/releases/platform-tools
- **Installation Steps**:
  1. Download `platform-tools-latest-windows.zip`
  2. Extract to a directory (e.g., `C:\platform-tools`)
  3. Add to PATH:
     - Open **System Properties** → **Advanced** → **Environment Variables**
     - Under "System variables", find `Path` and click **Edit**
     - Click **New** and add: `C:\platform-tools`
     - Click **OK** on all dialogs
  4. Restart Command Prompt/PowerShell
  5. Verify:
     ```cmd
     adb --version
     ```
     Should show: `Android Debug Bridge version X.X.X`

#### 4. **Android Studio** (Optional - for Android Emulator)
- **Purpose**: Create and run Android emulators for testing
- **Download**: https://developer.android.com/studio
- **Installation**:
  1. Download Android Studio installer
  2. Run installer and follow setup wizard
  3. During installation, ensure:
     - ✅ Android SDK is installed
     - ✅ Android SDK Platform-Tools is installed
     - ✅ Android Emulator is installed
  4. After installation:
     - Open Android Studio
     - Go to **Tools** → **SDK Manager**
     - Install at least one Android SDK Platform (recommended: API 29 or higher)
     - Go to **Tools** → **Device Manager** → Create Virtual Device
     - Create an AVD (Android Virtual Device) for testing

#### 5. **Java Development Kit (JDK)** (Required if using Android Studio)
- **Purpose**: Required by Android Studio and Android SDK
- **Download**: 
  - **Option 1**: Comes with Android Studio (recommended)
  - **Option 2**: Download separately from:
    - Oracle JDK: https://www.oracle.com/java/technologies/downloads/
    - OpenJDK: https://adoptium.net/ (recommended)
- **Version**: JDK 11 or higher (JDK 17 recommended)
- **Installation**:
  1. Download Windows installer
  2. Run installer
  3. ✅ Check "Add to PATH" if option available
  4. Verify:
     ```cmd
     java -version
     javac -version
     ```
- **Note**: Android Studio includes its own JDK, so separate installation may not be needed

---

## 🚀 Installation Steps

### Step 1: Install Python

1. Download Python 3.10+ from https://www.python.org/downloads/
2. Run installer
3. ✅ **CRITICAL**: Check "Add Python to PATH"
4. Click "Install Now" or "Customize installation"
5. Verify:
   ```cmd
   python --version
   pip --version
   ```

### Step 2: Install Microsoft Visual C++ Build Tools (If Needed)

**Skip this if you already have Visual Studio installed.**

1. Download from: https://visualstudio.microsoft.com/visual-cpp-build-tools/
2. Run installer
3. Select "Desktop development with C++"
4. Install
5. Restart computer if prompted

**Note**: You may not need this immediately. Install it if you encounter errors like:
```
error: Microsoft Visual C++ 14.0 is required
```

### Step 3: Install Python Dependencies

```cmd
# Navigate to project directory
cd python-automation-framework

# Create virtual environment (recommended)
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Upgrade pip
python -m pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

### Step 4: Install Playwright Browsers

```cmd
# Install Playwright browsers
playwright install

# Install Chromium, Firefox, and WebKit
playwright install chromium firefox webkit
```

**Note**: On Windows, Playwright automatically installs browser dependencies, so no additional system dependencies are needed.

### Step 5: Install Android SDK Platform Tools (For Android CDP Testing)

**Only needed if you plan to run Android CDP tests.**

1. Download: https://developer.android.com/studio/releases/platform-tools
2. Extract `platform-tools-latest-windows.zip` to `C:\platform-tools`
3. Add to PATH (see detailed steps above)
4. Restart terminal
5. Verify:
   ```cmd
   adb --version
   adb devices
   ```

### Step 6: Set Up Android Device/Emulator (For Android CDP Testing)

**Option A: Physical Android Device**
1. Enable Developer Options on Android device:
   - Go to **Settings** → **About phone**
   - Tap **Build number** 7 times
2. Enable USB Debugging:
   - Go to **Settings** → **Developer options**
   - Enable **USB debugging**
3. Connect device via USB
4. Verify:
   ```cmd
   adb devices
   ```
   Should show your device ID with "device" status

**Option B: Android Emulator (via Android Studio)**
1. Install Android Studio (see above)
2. Create AVD:
   - Open Android Studio
   - **Tools** → **Device Manager**
   - Click **Create Device**
   - Select device (e.g., Pixel 5)
   - Select system image (e.g., API 33)
   - Finish setup
3. Start emulator from Android Studio or command line:
   ```cmd
   emulator -avd <AVD_NAME>
   ```
4. Verify:
   ```cmd
   adb devices
   ```
   Should show: `emulator-5554   device`

---

## ✅ Verification

### Verify Python Installation
```cmd
python --version
pip --version
pytest --version
playwright --version
```

### Verify Playwright Browsers
```cmd
playwright show-browsers
```

### Verify Android Setup (If Applicable)
```cmd
adb --version
adb devices -l
```

### Run Test Suite
```cmd
# Run all tests
pytest tests/ -v

# Run Android CDP tests (requires device/emulator)
pytest tests/android_cdp/ --android-cdp -v
```

---

## 🐛 Troubleshooting

### Issue: `python` command not found
**Solution**:
- Python not added to PATH during installation
- Reinstall Python and check "Add Python to PATH"
- Or manually add Python to PATH:
  - Find Python installation (usually `C:\Users\<username>\AppData\Local\Programs\Python\Python3XX`)
  - Add to PATH: `C:\Users\<username>\AppData\Local\Programs\Python\Python3XX`
  - Add Scripts to PATH: `C:\Users\<username>\AppData\Local\Programs\Python\Python3XX\Scripts`

### Issue: `error: Microsoft Visual C++ 14.0 is required`
**Solution**:
- Install Microsoft C++ Build Tools (see Step 2 above)
- Or install Visual Studio Community
- Restart terminal after installation

### Issue: `adb: command not found`
**Solution**:
- ADB not in PATH
- Verify platform-tools directory exists
- Add `C:\platform-tools` to PATH (see Step 5 above)
- Restart terminal

### Issue: Android device not detected
**Solution**:
1. Check USB cable (use data cable, not charge-only)
2. Enable USB debugging on device
3. Authorize computer on device (popup will appear)
4. Try:
   ```cmd
   adb kill-server
   adb start-server
   adb devices
   ```
5. Install USB drivers for your device (if needed)

### Issue: Playwright browsers not installing
**Solution**:
```cmd
# Try installing with verbose output
playwright install --with-deps chromium

# Or install system dependencies manually
playwright install-deps
```

### Issue: Permission errors during pip install
**Solution**:
```cmd
# Use user installation
pip install --user -r requirements.txt

# Or use virtual environment (recommended)
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Issue: Certificate/SSL errors
**Solution**:
```cmd
# Update certificates
pip install --upgrade certifi

# Use trusted hosts if behind corporate proxy
pip install -r requirements.txt --trusted-host pypi.org --trusted-host files.pythonhosted.org
```

---

## 📦 Complete Software List

### Required
- ✅ Python 3.10+ (https://www.python.org/downloads/)
- ✅ pip (comes with Python)

### May Be Required
- ⚠️ Microsoft Visual C++ Build Tools (if Python packages fail to compile)
  - Download: https://visualstudio.microsoft.com/visual-cpp-build-tools/

### Optional (for Android CDP Testing)
- 📱 Android SDK Platform Tools (ADB)
  - Download: https://developer.android.com/studio/releases/platform-tools
- 📱 Android Studio (for emulator)
  - Download: https://developer.android.com/studio
- ☕ Java JDK (if using Android Studio)
  - Download: https://adoptium.net/ (OpenJDK recommended)

---

## 🎯 Quick Installation Checklist

- [ ] Install Python 3.10+ (with PATH)
- [ ] Install Microsoft Visual C++ Build Tools (if needed)
- [ ] Create virtual environment
- [ ] Install Python dependencies: `pip install -r requirements.txt`
- [ ] Install Playwright browsers: `playwright install`
- [ ] (Optional) Install Android SDK Platform Tools
- [ ] (Optional) Install Android Studio (for emulator)
- [ ] (Optional) Set up Android device/emulator
- [ ] Verify installation: `pytest --version`
- [ ] Run test: `pytest tests/ -v`

---

## 📚 Additional Resources

- **Python Installation**: https://www.python.org/downloads/
- **Android SDK Platform Tools**: https://developer.android.com/studio/releases/platform-tools
- **Android Studio**: https://developer.android.com/studio
- **Microsoft C++ Build Tools**: https://visualstudio.microsoft.com/visual-cpp-build-tools/
- **OpenJDK**: https://adoptium.net/

---

## 💡 Tips for Windows Users

1. **Use PowerShell or Command Prompt as Administrator** if you encounter permission issues
2. **Virtual Environment is Recommended** - Keeps dependencies isolated
3. **Add to PATH Carefully** - Only add directories you trust
4. **Restart Terminal After PATH Changes** - Changes only take effect in new terminal sessions
5. **Use Windows Defender Exclusions** - Add project directory to exclusions if antivirus slows down test execution
6. **Check Windows Firewall** - May block ADB connections to Android devices
7. **Use USB 3.0 Ports** - For better Android device connection reliability

---

**Installation Complete! Happy Testing! 🚀**

