@echo off
REM Start all Content Generation agents in Windows Terminal panes

wt -p "Command Prompt" -d "%~dp0" --title "Main API (8000)" cmd /k "echo [MAIN API - Port 8000] && python start.py" ^

; split-pane -V -p "Command Prompt" -d "%~dp0" --title "Subject Agent (8001)" cmd /k "echo [SUBJECT SPECIALIZED AGENT - Port 8001] && python api\subject_specialized_api.py" ^

; split-pane -H -p "Command Prompt" -d "%~dp0" --title "Scaffolding Agent (8002)" cmd /k "echo [SCAFFOLDING GENERATOR AGENT - Port 8002] && python api\scaffolding_generator_api.py" ^

; split-pane -H -p "Command Prompt" -d "%~dp0" --title "Content Generator (8003)" cmd /k "echo [CONTENT GENERATOR AGENT - Port 8003] && python api\content_generator_api.py" ^

; new-tab -p "Command Prompt" -d "%~dp0" --title "RLHF Validator (8004)" cmd /k "echo [RLHF VALIDATOR AGENT - Port 8004] && python api\rlhf_validator_api.py" ^

; split-pane -H -p "Command Prompt" -d "%~dp0" --title "LaTeX Converter (8005)" cmd /k "echo [LATEX CONVERTER AGENT - Port 8005] && python api\latex_converter_api.py"

