#!/bin/bash
echo "Setting up Mobile Automation Environment for macOS..."

# Check and install Homebrew
if ! command -v brew &> /dev/null; then
    echo "Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi

# Install Node.js using Homebrew if not installed
if ! command -v node &> /dev/null; then
    echo "Installing Node.js..."
    brew install node
fi

# Install Java if not installed
if ! command -v java &> /dev/null; then
    echo "Installing Java..."
    brew install openjdk
fi

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -r ../requirements.txt

# Install Appium and tools
echo "Installing Appium and related tools..."
npm install -g appium
npm install -g appium-installer
npm install -g appium-doctor

# Install Appium drivers
echo "Installing Appium drivers..."
appium-installer driver install uiautomator2

# Check environment setup
echo "Checking environment setup..."
appium-doctor
