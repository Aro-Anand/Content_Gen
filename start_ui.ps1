# PowerShell script to start Streamlit UI
# Usage: .\start_ui.ps1

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "🚀 Starting Content Generation System UI..." -ForegroundColor Green
Write-Host ""
Write-Host "⚠️  Make sure the API server is running at http://localhost:8000" -ForegroundColor Yellow
Write-Host "   You can start it with: python start.py" -ForegroundColor Yellow
Write-Host "   Or use: start_all_agents_wt_simple.bat" -ForegroundColor Yellow
Write-Host ""

Set-Location $scriptDir

streamlit run ui\streamlit_app.py

