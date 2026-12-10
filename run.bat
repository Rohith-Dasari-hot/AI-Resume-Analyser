@echo off
title AI Resume Analyzer
cd /d "%~dp0"

echo ==========================================
echo   AI Resume Analyzer - setup and run
echo ==========================================

where python >nul 2>nul
if errorlevel 1 goto nopython

if exist venv\Scripts\python.exe goto install
echo [1/4] Creating virtual environment...
python -m venv venv
if errorlevel 1 goto fail

:install
echo [2/4] Installing packages (first time takes 1-3 minutes)...
venv\Scripts\python.exe -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 goto fail

echo [3/4] Checking API key...
if not exist .env goto askkey
findstr /C:"paste_your_key_here" .env >nul
if errorlevel 1 goto haskey

:askkey
echo.
echo   Get a free key at: https://aistudio.google.com/apikey
set /p KEY=  Paste your Gemini API key here and press Enter: 
if "%KEY%"=="" goto askkey
>.env echo GEMINI_API_KEY=%KEY%
>>.env echo GEMINI_MODEL=gemini-2.5-flash
echo   Key saved to .env

:haskey
if not exist "%USERPROFILE%\.streamlit" mkdir "%USERPROFILE%\.streamlit"
if not exist "%USERPROFILE%\.streamlit\credentials.toml" (
  >"%USERPROFILE%\.streamlit\credentials.toml" echo [general]
  >>"%USERPROFILE%\.streamlit\credentials.toml" echo email = ""
)

echo [4/4] Starting app... your browser will open at http://localhost:8501
echo       (Press Ctrl+C in this window to stop)
echo.
venv\Scripts\python.exe -m streamlit run app.py
pause
exit /b

:nopython
echo.
echo   Python is not installed or not on PATH.
echo   1. Download it from https://www.python.org/downloads
echo   2. In the installer, TICK "Add python.exe to PATH"
echo   3. Close and reopen VS Code, then run this again.
pause
exit /b

:fail
echo.
echo   Something went wrong. Copy the red text above and send it to Claude.
pause
