@echo off
REM Start Streamlit UI for Content Generation System

echo.
echo ========================================
echo  Content Generation System - UI
echo ========================================
echo.
echo Starting Streamlit UI...
echo.
echo Make sure the API server is running at http://localhost:8000
echo You can start it with: python start.py
echo.

cd /d "%~dp0"

streamlit run ui\streamlit_app.py

pause

