@echo off
echo ========================================
echo   Emotion-Aware Speech Pipeline Web UI
echo ========================================
echo.

cd /d "%~dp0web_ui"

echo Checking dependencies...
pip show flask >nul 2>&1
if errorlevel 1 (
    echo Installing web UI dependencies...
    pip install -r requirements.txt
)

echo.
echo Starting web server...
echo Open http://localhost:5000 in your browser
echo Press Ctrl+C to stop
echo.

python app.py
