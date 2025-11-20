@echo off
REM Simple batch file to start all agents in Windows Terminal
REM Double-click this file or run: start_all_agents_wt_simple.bat

cd /d "%~dp0"

echo.
echo ========================================
echo  Content Generation System - All Agents
echo ========================================
echo.
echo Starting all agents in Windows Terminal...
echo.

wt -p "Command Prompt" -d "%CD%" --title "Main API (8000)" cmd /k "echo [MAIN API - Port 8000] && python start.py" ^

; split-pane -V -p "Command Prompt" -d "%CD%" --title "Subject Agent (8001)" cmd /k "echo [SUBJECT SPECIALIZED AGENT - Port 8001] && python api\subject_specialized_api.py" ^

; split-pane -H -p "Command Prompt" -d "%CD%" --title "Scaffolding Agent (8002)" cmd /k "echo [SCAFFOLDING GENERATOR AGENT - Port 8002] && python api\scaffolding_generator_api.py" ^

; split-pane -H -p "Command Prompt" -d "%CD%" --title "Content Generator (8003)" cmd /k "echo [CONTENT GENERATOR AGENT - Port 8003] && python api\content_generator_api.py" ^

; new-tab -p "Command Prompt" -d "%CD%" --title "RLHF Validator (8004)" cmd /k "echo [RLHF VALIDATOR AGENT - Port 8004] && python api\rlhf_validator_api.py" ^

; split-pane -H -p "Command Prompt" -d "%CD%" --title "LaTeX Converter (8005)" cmd /k "echo [LATEX CONVERTER AGENT - Port 8005] && python api\latex_converter_api.py"

echo.
echo All agents are starting in Windows Terminal...
echo.
echo Agent Endpoints:
echo   Main API:        http://localhost:8000
echo   Subject Agent:   http://localhost:8001
echo   Scaffolding:     http://localhost:8002
echo   Content Gen:     http://localhost:8003
echo   RLHF Validator:  http://localhost:8004
echo   LaTeX Converter: http://localhost:8005
echo.
echo API Documentation: http://localhost:8000/docs
echo.

pause

