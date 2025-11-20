# 🚀 Starting All Agents - Quick Guide

## **Option 1: Windows Terminal (Recommended)**

### **Double-click to start:**
```
start_all_agents_wt_simple.bat
```

### **Or run from command line:**
```bash
start_all_agents_wt_simple.bat
```

### **Or use PowerShell:**
```powershell
.\start_all_agents_wt.ps1
```

This will automatically open Windows Terminal with all agents in separate panes:

**Tab 1:**
- Main API (Port 8000) - Left pane
- Subject Specialized Agent (Port 8001) - Right pane
- Scaffolding Generator Agent (Port 8002) - Bottom left
- Content Generator Agent (Port 8003) - Bottom right

**Tab 2:**
- RLHF Validator Agent (Port 8004) - Left pane
- LaTeX Converter Agent (Port 8005) - Right pane

## **Option 2: Manual Start (Individual Terminals)**

If you prefer to start agents manually:

```bash
# Terminal 1: Main API
python start.py

# Terminal 2: Subject Agent
python api\subject_specialized_api.py

# Terminal 3: Scaffolding Agent
python api\scaffolding_generator_api.py

# Terminal 4: Content Generator
python api\content_generator_api.py

# Terminal 5: RLHF Validator
python api\rlhf_validator_api.py

# Terminal 6: LaTeX Converter
python api\latex_converter_api.py
```

## **Option 3: Main API Only (LLM Fallback)**

If you only want to run the main API (it will use LLM fallback when remote agents are offline):

```bash
python start.py
```

The system will automatically:
- Discover available remote agents
- Use them if online
- Fall back to LLM if offline

## **Agent Endpoints**

Once started, you can access:

- **Main API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Agent Card**: http://localhost:8000/.well-known/agent.json
- **Subject Agent**: http://localhost:8001/.well-known/agent.json
- **Content Generator**: http://localhost:8003/.well-known/agent.json
- **LaTeX Converter**: http://localhost:8005/.well-known/agent.json
- **RLHF Validator**: http://localhost:8004/.well-known/agent.json

## **Testing Multi-Agent System**

```bash
# Test agent discovery
curl http://localhost:8000/.well-known/agent.json

# Generate content (will use remote agents if available)
curl -X POST "http://localhost:8000/api/v1/content/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "subject": "Mathematics",
    "grade": "Grade 10",
    "topic": "Real Numbers",
    "content_type": "Notes"
  }'
```

## **Stopping All Agents**

Press `Ctrl+C` in each pane/tab to stop individual agents, or close the Windows Terminal window to stop all.

## **Troubleshooting**

### **Port Already in Use**
If you get port conflicts:
```bash
# Check what's using the port
netstat -ano | findstr :8000

# Stop the process (replace PID with actual process ID)
taskkill /F /PID <PID>
```

### **Agents Not Starting**
1. Check if Python is in PATH
2. Verify dependencies: `pip install -r requirements.txt`
3. Check OpenAI API key in `config.env`
4. Review logs in `logs/agents/` folder

### **Windows Terminal Not Found**
If `wt` command is not recognized:
- Install Windows Terminal from Microsoft Store
- Or use the batch file which should work with default terminal
