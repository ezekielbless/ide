@echo off
REM Video Downloader Backend Setup Script for Windows

echo.
echo ========================================
echo   Universal Video Downloader Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org
    exit /b 1
)

echo [OK] Python is installed
python --version

REM Create virtual environment
echo.
echo Creating virtual environment...
python -m venv venv

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo.
echo Installing dependencies...
pip install --upgrade pip
pip install -r requirements.txt

echo.
echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo Next steps:
echo.
echo 1. Activate virtual environment:
echo    venv\Scripts\activate.bat
echo.
echo 2. Run the Flask server:
echo    python app.py
echo.
echo 3. Server will start on http://localhost:5000
echo.
echo Make sure to update API_BASE in frontend/pages/home.tsx
echo to point to your backend URL
echo.

pause
