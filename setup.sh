#!/bin/bash

# ============================================================================
# Python Test Automation Framework - Setup Script
# ============================================================================
#
# This script automates the setup process for the test automation framework
# on new systems.
#
# Usage:
#   chmod +x setup.sh
#   ./setup.sh
#
# ============================================================================

set -e  # Exit on error

echo "============================================================================"
echo "Python Test Automation Framework - Setup"
echo "============================================================================"
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "✓ Python version: $python_version"
echo ""

# Check if pip is available
echo "Checking pip..."
if ! command -v pip3 &> /dev/null; then
    echo "✗ pip3 not found. Please install pip first."
    exit 1
fi
echo "✓ pip3 is available"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip3 install --upgrade pip
echo ""

# Install Python dependencies
echo "Installing Python dependencies from requirements.txt..."
pip3 install -r requirements.txt
echo "✓ Python dependencies installed"
echo ""

# Install Playwright browsers
echo "Installing Playwright browsers..."
playwright install chromium firefox webkit
echo "✓ Playwright browsers installed"
echo ""

# Install Playwright system dependencies (Linux only)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    echo "Detected Linux system. Installing Playwright system dependencies..."
    playwright install-deps
    echo "✓ Playwright system dependencies installed"
    echo ""
fi

# Check for ADB (optional for Android CDP testing)
echo "Checking for Android Debug Bridge (ADB)..."
if command -v adb &> /dev/null; then
    adb_version=$(adb --version | head -n 1)
    echo "✓ ADB found: $adb_version"

    # Check for connected devices
    echo ""
    echo "Checking for connected Android devices..."
    adb devices -l
    echo ""
else
    echo "⚠ ADB not found (optional - only needed for Android CDP testing)"
    echo "  To enable Android CDP testing:"
    echo "  - Install Android SDK Platform Tools"
    echo "  - Add ADB to your system PATH"
    echo "  - Download: https://developer.android.com/studio/releases/platform-tools"
    echo ""
fi

# Create necessary directories
echo "Creating necessary directories..."
mkdir -p reports
mkdir -p reports/screenshots
mkdir -p reports/coverage
mkdir -p logs
echo "✓ Directories created"
echo ""

# Run a quick test to verify setup
echo "Running verification test..."
if pytest --version &> /dev/null; then
    echo "✓ pytest is working correctly"
    pytest_version=$(pytest --version)
    echo "  $pytest_version"
else
    echo "✗ pytest verification failed"
    exit 1
fi
echo ""

echo "============================================================================"
echo "Setup Complete!"
echo "============================================================================"
echo ""
echo "Next steps:"
echo "  1. Review configuration in config/config.yaml"
echo "  2. Run basic tests: pytest tests/"
echo "  3. Run Android CDP tests: pytest tests/android_cdp/ --android-cdp"
echo ""
echo "For more information, see README.md"
echo ""
