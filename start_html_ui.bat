@echo off
REM Open the HTML UI in default browser

echo.
echo ========================================
echo  Content Generation System - HTML UI
echo ========================================
echo.
echo Opening HTML UI in browser...
echo.
echo Make sure the API server is running at http://localhost:8000
echo You can start it with: python start.py
echo.

start http://localhost:8000/ui/index.html

echo.
echo UI opened in browser!
echo.
pause

