# PowerShell script to start all Content Generation agents in Windows Terminal
# Usage: .\start_all_agents_wt.ps1

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path

Write-Host "🚀 Starting all Content Generation agents in Windows Terminal..." -ForegroundColor Green
Write-Host ""

# Start Windows Terminal with all agents in separate panes
wt -p "Command Prompt" -d $scriptDir --title "Main API (8000)" cmd /k "echo [MAIN API - Port 8000] && python start.py" `
; split-pane -V -p "Command Prompt" -d $scriptDir --title "Subject Agent (8001)" cmd /k "echo [SUBJECT SPECIALIZED AGENT - Port 8001] && python api\subject_specialized_api.py" `
; split-pane -H -p "Command Prompt" -d $scriptDir --title "Scaffolding Agent (8002)" cmd /k "echo [SCAFFOLDING GENERATOR AGENT - Port 8002] && python api\scaffolding_generator_api.py" `
; split-pane -H -p "Command Prompt" -d $scriptDir --title "Content Generator (8003)" cmd /k "echo [CONTENT GENERATOR AGENT - Port 8003] && python api\content_generator_api.py" `
; new-tab -p "Command Prompt" -d $scriptDir --title "RLHF Validator (8004)" cmd /k "echo [RLHF VALIDATOR AGENT - Port 8004] && python api\rlhf_validator_api.py" `
; split-pane -H -p "Command Prompt" -d $scriptDir --title "LaTeX Converter (8005)" cmd /k "echo [LATEX CONVERTER AGENT - Port 8005] && python api\latex_converter_api.py"

Write-Host "✅ All agents are starting in Windows Terminal..." -ForegroundColor Green
Write-Host ""
Write-Host "📋 Agent Endpoints:" -ForegroundColor Cyan
Write-Host "   Main API:        http://localhost:8000" -ForegroundColor White
Write-Host "   Subject Agent:   http://localhost:8001" -ForegroundColor White
Write-Host "   Scaffolding:     http://localhost:8002" -ForegroundColor White
Write-Host "   Content Gen:     http://localhost:8003" -ForegroundColor White
Write-Host "   RLHF Validator:  http://localhost:8004" -ForegroundColor White
Write-Host "   LaTeX Converter: http://localhost:8005" -ForegroundColor White
Write-Host ""
Write-Host "📖 API Documentation: http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host "🔄 Agent Cards: http://localhost:8000/.well-known/agent.json" -ForegroundColor Cyan

