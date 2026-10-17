@echo off
REM ArtiSynth LLM Model Modifier - GUI Launcher (Windows)
REM This script launches the GUI for modifying ArtiSynth models with AI assistance

setlocal enabledelayedexpansion

REM Get the directory where this script is located
set SCRIPT_DIR=%~dp0
for %%A in ("%SCRIPT_DIR%..") do set CORE_DIR=%%~fA

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

REM Check if google-genai is installed
python -c "import google.genai" >nul 2>&1
if %errorlevel% neq 0 (
    echo Installing required package: google-genai...
    pip install google-genai
)

REM Check if API key is set
if "%GOOGLE_API_KEY%"=="" (
    if not "%GEMINI_API_KEY%"=="" set GOOGLE_API_KEY=%GEMINI_API_KEY%
)
if "%GOOGLE_API_KEY%"=="" (
    echo Warning: GOOGLE_API_KEY environment variable is not set
    echo.
    echo To set it permanently:
    echo 1. Open Environment Variables (Windows Key + X, search for "Environment Variables")
    echo 2. Click "Edit the system environment variables"
    echo 3. Click "Environment Variables..."
    echo 4. Click "New..." and add:
    echo    Variable name: GOOGLE_API_KEY
    echo    Variable value: your-google-api-key-here
    echo.
    echo Or set it for this session:
    set /p GOOGLE_API_KEY="Enter your Gemini API key: "
)

REM Launch the GUI
cd /d "%CORE_DIR%"
python artisynth_llm_gui.py
