@echo off
REM ArtiSynth LLM Modifier - Windows Quick Start

echo.
echo ================================================================================
echo ArtiSynth LLM Modifier - Quick Start
echo ================================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo Install Python from https://www.python.org/ and check "Add Python to PATH".
    pause
    exit /b 1
)

REM Check if google-genai is installed
python -c "import google.genai" >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Installing google-genai...
    pip install google-genai
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install google-genai.
        pause
        exit /b 1
    )
)

REM Everything else (API key + connection check) is handled by quickstart.py
echo.
python quickstart.py
pause
