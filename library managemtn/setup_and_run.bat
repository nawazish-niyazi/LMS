@echo off
setlocal
:: Ensure we are in the script's directory
cd /d "%~dp0"

echo ===========================================
echo   Library Management System - DEBUG MODE
echo ===========================================
echo Current Folder: %cd%
echo.

:: 1. Check if Python is installed
echo [STEP 1] Checking Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [!] Python is NOT found on your system.
    echo [!] Attempting to install Python via winget...
    winget install --id Python.Python.3.11 --exact --silent --accept-package-agreements --accept-source-agreements
    if %errorlevel% neq 0 (
        echo [ERROR] Automatic installation failed. 
        echo Please install Python manually from: https://www.python.org/downloads/
        pause
        exit /b
    )
    echo [SUCCESS] Python installed! Please RESTART this .bat file.
    pause
    exit /b
)
echo Python is ready.
echo.

:: 2. Installing requirements
echo [STEP 2] Installing necessary libraries (Flask, etc.)...
python -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Installation failed. Check your internet connection.
    pause
    exit /b
)
echo.

:: 3. Seeding initial data
echo [STEP 3] Setting up Database...
python seed_data.py
if %errorlevel% neq 0 (
    echo [ERROR] Database setup failed.
    pause
    exit /b
)
echo.

:: 4. Starting the application
echo [STEP 4] Starting the Library System...
echo The app will open in your browser shortly...
start http://127.0.0.1:5000
python app.py

echo.
echo Server stopped.
pause
