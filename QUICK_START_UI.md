# 🚀 Quick Start Guide - Web UI

## Simple 3-Step Process

### Step 1: Start the API Server

**Option A: Start all agents (Recommended)**
```bash
start_all_agents_wt_simple.bat
```

**Option B: Start main API only**
```bash
python start.py
```

Wait until you see: `Uvicorn running on http://0.0.0.0:8000`

### Step 2: Start the Web UI

**Double-click:**
```
start_ui.bat
```

**Or run:**
```bash
streamlit run ui/streamlit_app.py
```

The UI will open automatically in your browser at `http://localhost:8501`

### Step 3: Generate Content

1. Fill in the form:
   - Select **Grade**: Grade 10
   - Select **Subject**: Mathematics
   - Select **Content Type**: Notes
   - Enter **Chapter**: Number Systems
   - Enter **Topic**: Introduction to Real Numbers
   - Select **Preparation Level**: Intermediate

2. Click **"🚀 Generate Content"**

3. Wait 30-60 seconds for generation

4. View results in the tabs:
   - **Content**: See the generated content
   - **LaTeX**: Download the LaTeX file
   - **Validation**: Check quality scores
   - **Details**: View workflow info

## ✅ That's It!

The UI is simple and ready to use. No additional configuration needed!

## 📋 What You Need

- ✅ Python 3.8+
- ✅ API server running (port 8000)
- ✅ Streamlit installed (`pip install streamlit`)

## 🆘 Troubleshooting

**UI shows "API Server is not running"**
→ Start the API first with `python start.py`

**UI won't start**
→ Install Streamlit: `pip install streamlit requests`

**Content generation fails**
→ Check that agents are running (use `start_all_agents_wt_simple.bat`)

