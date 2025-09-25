@echo off
echo Killing Appium on Port 4723...
taskkill /F /IM node.exe >nul 2>&1
if %errorlevel% equ 0 (
    echo SUCCESS: Node processes killed!
) else (
    echo No Node processes found or access denied
)

echo Checking port 4723...
netstat -ano | findstr :4723 | findstr LISTENING >nul
if %errorlevel% equ 0 (
    echo Port 4723 still in use
) else (
    echo SUCCESS: Port 4723 is free!
)