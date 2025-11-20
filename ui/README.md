# 📚 Content Generation System - Web UI

Simple Streamlit-based web interface for the Content Generation System.

## 🚀 Quick Start

### Prerequisites

1. **Install dependencies:**
   ```bash
   pip install streamlit requests
   ```

2. **Start the API server:**
   ```bash
   # Option 1: Start all agents
   start_all_agents_wt_simple.bat
   
   # Option 2: Start main API only
   python start.py
   ```

3. **Start the UI:**
   ```bash
   # Option 1: Double-click
   start_ui.bat
   
   # Option 2: Run from command line
   streamlit run ui/streamlit_app.py
   ```

The UI will automatically open in your browser at `http://localhost:8501`

## 📖 How to Use

### 1. Fill in the Form

- **Grade/Class**: Select the target grade level (1-12)
- **Subject**: Choose the subject (Mathematics, Science, etc.)
- **Content Type**: Select Notes, Material, Exercise, or Examples
- **Chapter Name**: Enter the chapter name (e.g., "Number Systems")
- **Main Topic**: Enter the specific topic (e.g., "Introduction to Real Numbers")
- **Preparation Level**: Choose Beginner, Intermediate, or Advanced
- **Additional Requirements**: (Optional) Add any specific requirements

### 2. Generate Content

Click the **"🚀 Generate Content"** button. The system will:
- Generate subtopics automatically
- Create comprehensive content
- Format it in LaTeX
- Validate the quality

### 3. View Results

Results are displayed in 4 tabs:
- **📄 Content**: View the generated educational content
- **📝 LaTeX**: See and download the LaTeX code
- **✅ Validation**: Check quality scores and feedback
- **📊 Details**: View workflow information and full JSON response

## 🎯 Features

- ✅ Simple, intuitive interface
- ✅ Real-time API health checking
- ✅ Agent status monitoring
- ✅ Content preview and download
- ✅ LaTeX code viewing and download
- ✅ Quality validation display
- ✅ Workflow tracking

## 🔧 Troubleshooting

### "API Server is not running" Error

**Solution**: Start the API server first:
```bash
python start.py
```

### UI Not Loading

**Solution**: Check if Streamlit is installed:
```bash
pip install streamlit
```

### Connection Timeout

**Solution**: 
- Verify API is running at `http://localhost:8000`
- Check firewall settings
- Try accessing `http://localhost:8000/health` in your browser

## 📝 Notes

- The UI connects to the API at `http://localhost:8000`
- Content generation may take 30-60 seconds
- Make sure all agents are running for best results
- The UI will automatically check API health on load

