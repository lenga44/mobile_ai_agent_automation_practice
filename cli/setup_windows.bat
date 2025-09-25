@echo off
echo Setting up Mobile Automation Environment for Window....

:: Check for Node.js
where node >null 2>null
if %errorlevel% neq 0 (
    echo Installing Node.js...
    winget install OpenJs.NodeJS
    echo Please restart this script after Node.js installation
    exit /b
)

:: Install Python dependencies
echo Installing Python dependencies...
pip install -r ../requirements.txt

:: Install Appium and tools
echo Installing Appium and related tools...
call npm install -g appium
call npm install -g appium-installer
call npm install -g appium-doctor

:: Install Appium drivers
echo Install Appium drivers...
call appium-installer driver install uiautomator2

:: Check setup
echo Checing enviroment setup...
call appium-doctor