@echo off
REM ArtiSynth LLM Modifier - Windows Quick Start
REM This batch file helps set up and run the tool

setlocal enabledelayedexpansion

echo.
echo ================================================================================
echo ArtiSynth LLM Modifier - Windows Quick Start
echo ================================================================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH
    echo.
    echo Please install Python from https://www.python.org/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
)

echo [OK] Python is installed
echo.

REM Check if google-genai is installed
python -c "import google.genai" >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Installing google-genai...
    pip install google-genai
    if %errorlevel% neq 0 (
        echo [ERROR] Failed to install google-genai
        pause
        exit /b 1
    )
    echo [OK] google-genai installed
) else (
    echo [OK] google-genai is already installed
)

echo.

REM Check if API key is set
if "%GOOGLE_API_KEY%"=="" (
    if not "%GEMINI_API_KEY%"=="" set GOOGLE_API_KEY=%GEMINI_API_KEY%
)
if "%GOOGLE_API_KEY%"=="" (
    echo [WARNING] GOOGLE_API_KEY environment variable is not set
    echo.
    echo To set it permanently:
    echo 1. Open Environment Variables:
    echo    - Press Windows Key + X, search for "Environment Variables"
    echo    - Click "Edit the system environment variables"
    echo 2. Click "Environment Variables..."
    echo 3. Click "New..." and add:
    echo    Variable name: GOOGLE_API_KEY
    echo    Variable value: your-google-api-key-here
    echo.
    echo Or set it for this session:
    set /p GOOGLE_API_KEY="Enter your Gemini API key: "
) else (
    echo [OK] GOOGLE_API_KEY is set
    echo Value (first 10 chars): %GOOGLE_API_KEY:~0,10%...
)

echo.

REM Main menu
:menu
echo.
echo ================================================================================
echo What would you like to do?
echo ================================================================================
echo.
echo 1. Run Quick Start Guide
echo 2. Run Examples
echo 3. Modify a Model (interactive)
echo 4. Open README
echo 5. Exit
echo.
set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" (
    echo.
    python quickstart.py
    goto menu
)

if "%choice%"=="2" (
    echo.
    python examples.py
    goto menu
)

if "%choice%"=="3" (
    echo.
    set /p model_file="Enter path to model file: "
    set /p modification="Enter modification request: "
    python artisynth_llm_modifier.py "!model_file!" "!modification!" --interactive
    goto menu
)

if "%choice%"=="4" (
    if exist README_ARTISYNTH_LLM.md (
        start README_ARTISYNTH_LLM.md
    ) else (
        echo README_ARTISYNTH_LLM.md not found
    )
    goto menu
)

if "%choice%"=="5" (
    echo Goodbye!
    exit /b 0
)

echo Invalid choice
goto menu
