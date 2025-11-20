# Content Generation System

A professional educational content generation API system using A2A (Agent-to-Agent) protocol for creating high-quality educational materials.

## 🚀 Features

- **Multi-Agent Architecture**: Distributed agents for specialized content generation tasks
- **A2A Protocol**: Agent-to-Agent communication for scalable and reliable workflows
- **Multiple Content Types**: Notes, Materials, Exercises, and Examples
- **LaTeX Generation**: Professional LaTeX output with custom class files
- **Content Validation**: AI-powered quality assessment and feedback
- **RESTful API**: Complete API for frontend integration
- **Vector Search**: Content indexing and similarity search (optional)

## 📋 Table of Contents

- [Quick Start](#quick-start)
- [Architecture](#architecture)
- [API Documentation](#api-documentation)
- [Content Types](#content-types)
- [LaTeX Templates](#latex-templates)
- [Configuration](#configuration)
- [Development](#development)
- [Deployment](#deployment)

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- OpenAI API key (for content generation)
- Optional: LaTeX distribution (for PDF compilation)

### Installation

#### Option 1: Automated Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Content_Gen
   ```

2. **Run installation script**
   ```bash
   python install.py
   ```

3. **Configure environment**
   ```bash
   # Edit config.env and add your OpenAI API key
   OPENAI_API_KEY=your_actual_api_key_here
   ```

4. **Start the system**

   **Option A: Start all agents automatically (Recommended)**
   ```bash
   # Double-click or run:
   start_all_agents_wt_simple.bat
   ```
   This opens Windows Terminal with all agents in separate panes automatically.

   **Option B: Start main API only (with LLM fallback)**
   ```bash
   python start.py
   ```
   The system will discover and use remote agents if available, or fall back to LLM.

#### Option 2: Manual Installation

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   
   If you get a pydantic-settings error, install it separately:
   ```bash
   pip install pydantic-settings==2.1.0
   ```

2. **Set up environment**
   ```bash
   cp config.env.example config.env
   # Edit config.env with your OpenAI API key
   ```

3. **Start the API**

   **Start all agents (Windows Terminal):**
   ```bash
   start_all_agents_wt_simple.bat
   ```

   **Or start main API only:**
   ```bash
   python start.py
   ```

The API will be available at `http://localhost:8000`

> **💡 Tip**: See [README_START_AGENTS.md](README_START_AGENTS.md) for detailed startup options and troubleshooting.

### Using the Web UI

**Start the Streamlit UI:**
```bash
# Option 1: Double-click
start_ui.bat

# Option 2: Run from command line
streamlit run ui/streamlit_app.py
```

The UI will open in your browser at `http://localhost:8501`

> **Note**: Make sure the API server is running first (see [Starting the System](#start-the-system))

### Quick API Test

```bash
curl -X POST "http://localhost:8000/api/v1/content/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "subject": "Mathematics",
    "grade": "Grade 10", 
    "chapter": "Number Systems",
    "topic": "Introduction to Real Numbers",
    "content_type": "Notes",
    "prep_level": "Intermediate"
  }'
```

## 🏗 Architecture

### System Overview

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend UI   │───▶│   Content API   │───▶│  Agent Service  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │ LaTeX Service   │    │ Client Agent    │
                       └─────────────────┘    └─────────────────┘
                                │                       │
                                ▼                       ▼
                       ┌─────────────────┐    ┌─────────────────┐
                       │ Vector Store    │    │ A2A Protocol    │
                       └─────────────────┘    └─────────────────┘
```

### Agent Architecture

The system uses a multi-agent architecture with the following agents:

1. **Client Agent** (Port 8000): Orchestrates the content generation workflow
2. **Subject Specialized Agent** (Port 8001): Provides subject-specific expertise
3. **Scaffolding Generator Agent** (Port 8002): Creates content structure
4. **Content Generator Agent** (Port 8003): Generates educational content
5. **RLHF Validator Agent** (Port 8004): Validates and scores content quality
6. **LaTeX Converter Agent** (Port 8005): Converts content to LaTeX format

### Directory Structure

```
Content_Gen/
├── app/                          # New unified API application
│   ├── api/                      # API endpoints and routing
│   │   ├── routes/               # Route definitions
│   │   └── main.py               # FastAPI application factory
│   ├── core/                     # Core utilities and configuration
│   ├── models/                   # Pydantic data models
│   ├── services/                 # Business logic services
│   ├── agents/                   # Agent management
│   ├── database/                 # Database and vector store
│   └── templates/                # Template management
├── templates/                    # LaTeX templates and class files
│   └── latex/
│       ├── cls/                  # LaTeX class files
│       │   ├── notes.cls         # Notes template
│       │   ├── material.cls      # Material template
│       │   ├── exercise.cls      # Exercise template
│       │   └── examples.cls      # Examples template
│       └── README.md             # Template documentation
├── src/                          # Legacy agent implementations
├── database/                     # Vector store and indexing
├── logs/                         # Application logs
├── output/                       # Generated content output
├── main.py                       # Application entry point
└── README.md                     # This file
```

## 📚 API Documentation

### Base URL
```
http://localhost:8000
```

### Authentication
Currently no authentication required (add as needed for production).

### Main Endpoints

#### Generate Content
```http
POST /api/v1/content/generate
```

**Request Body:**
```json
{
  "subject": "Mathematics",
  "grade": "Grade 10",
  "chapter": "Number Systems", 
  "topic": "Introduction to Real Numbers",
  "content_type": "Notes",
  "prep_level": "Intermediate",
  "additional_requirements": "Include visual examples"
}
```

**Response:**
```json
{
  "status": "completed",
  "workflow_id": "workflow_1732023456789",
  "execution_time": 12.5,
  "content": {
    "metadata": { ... },
    "subtopics": ["Definition", "Types", "Properties"],
    "sections": [ ... ],
    "main_content": "# Introduction to Real Numbers\n...",
    "summary": "Real numbers include..."
  },
  "latex_output": {
    "latex_content": "\\documentclass{notes}\n...",
    "class_file_used": "notes.cls",
    "compilation_ready": true
  },
  "validation": {
    "score": 8.5,
    "feedback": "Excellent content...",
    "age_appropriate": true
  },
  "steps_completed": [
    "Generated subtopics",
    "Created content sections",
    "Generated LaTeX formatting", 
    "Performed content validation"
  ]
}
```

#### Get Content Types
```http
GET /api/v1/content/types
```

#### Check Health
```http
GET /health
GET /health/detailed
GET /health/agents
```

#### Agent Management
```http
GET /api/v1/agents/
GET /api/v1/agents/{agent_id}/card
GET /api/v1/agents/{agent_id}/health
```

### Interactive Documentation

Visit `http://localhost:8000/docs` for interactive API documentation (Swagger UI).

## 📖 Content Types

### 1. Notes
- **Purpose**: Presentation slides and lecture notes
- **Template**: `notes.cls` (Beamer-based)
- **Features**: Sections, Q&A pages, multiple themes
- **Best for**: Lectures, presentations, study notes

### 2. Material
- **Purpose**: Comprehensive educational materials
- **Template**: `material.cls` (Article-based)
- **Features**: Definitions, examples, warnings, notes
- **Best for**: Textbooks, study guides, reference materials

### 3. Exercise
- **Purpose**: Problem sets and practice exercises
- **Template**: `exercise.cls`
- **Features**: Problems, solutions, hints, scoring
- **Best for**: Homework, practice sets, assessments

### 4. Examples
- **Purpose**: Worked examples with solutions
- **Template**: `examples.cls`
- **Features**: Step-by-step solutions, explanations
- **Best for**: Tutorials, demonstrations, worked solutions

## 🎨 LaTeX Templates

### Class Files Location
```
templates/latex/cls/
├── notes.cls      # Presentation template
├── material.cls   # Material template  
├── exercise.cls   # Exercise template
└── examples.cls   # Examples template
```

### Usage in LaTeX
```latex
\documentclass{notes}  % or material, exercise, examples
\subject{Mathematics}
\grade{Grade 10}
\title{Introduction to Real Numbers}
\author{Content Generation System}
\date{\today}

\begin{document}
\maketitle

% Content sections will be inserted here

\end{document}
```

### Custom Environments

Each template provides specific environments:

**Notes Template:**
- Standard Beamer environments
- `\QApage` - Q&A slide
- `\themecolor{colorbg|white}` - Theme switching

**Material Template:**
- `\begin{definition}...\end{definition}`
- `\begin{example}...\end{example}`
- `\begin{note}...\end{note}`
- `\begin{warning}...\end{warning}`

**Exercise Template:**
- `\begin{problem}...\end{problem}`
- `\begin{solution}...\end{solution}`
- `\begin{hint}...\end{hint}`
- `\answerline[width]` - Answer lines

**Examples Template:**
- `\begin{example}...\end{example}`
- `\begin{step}...\end{step}`
- `\begin{result}...\end{result}`
- `\begin{tryit}...\end{tryit}`

## ⚙️ Configuration

### Environment Variables

Create a `.env` file:

```env
# OpenAI Configuration
OPENAI_API_KEY=your_openai_api_key_here

# API Configuration  
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=false

# Agent Configuration
AGENT_TIMEOUT=30
MAX_RETRIES=3

# Content Generation
MAX_SUBTOPICS=8
MAX_SECTIONS=5
DEFAULT_CONTENT_TYPE=Notes
DEFAULT_PREP_LEVEL=Intermediate

# Logging
LOG_LEVEL=INFO
```

### Application Settings

Key settings in `app/core/config.py`:

- **API Settings**: Host, port, CORS configuration
- **Agent Settings**: Timeouts, retries, endpoints
- **Content Settings**: Limits, defaults
- **File Paths**: Templates, output, logs
- **Logging**: Levels, formats, rotation

## 🛠 Development

### Project Setup

1. **Install development dependencies**
   ```bash
   pip install -r requirements-dev.txt
   ```

2. **Run tests**
   ```bash
   pytest tests/
   ```

3. **Code formatting**
   ```bash
   black app/ src/
   isort app/ src/
   ```

4. **Type checking**
   ```bash
   mypy app/
   ```

### Adding New Content Types

1. Create new LaTeX class file in `templates/latex/cls/`
2. Update `LaTeXService._get_class_file_for_content_type()`
3. Add to `ContentType` enum in `app/models/content_models.py`
4. Update API documentation

### Adding New Agents

1. Create agent in `src/agents/new_agent/`
2. Implement `BaseA2AAgent` interface
3. Register in `AgentService`
4. Update configuration

### Running in Development Mode

```bash
# Start with auto-reload
python main.py

# Or with uvicorn directly
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 🚀 Deployment

### Production Deployment

1. **Environment Setup**
   ```bash
   export OPENAI_API_KEY=your_key
   export DEBUG=false
   export LOG_LEVEL=WARNING
   ```

2. **Using Gunicorn**
   ```bash
   gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker
   ```

3. **Using Docker**
   ```dockerfile
   FROM python:3.9
   COPY . /app
   WORKDIR /app
   RUN pip install -r requirements.txt
   CMD ["python", "main.py"]
   ```

### Health Monitoring

Monitor these endpoints:
- `/health` - Basic health check
- `/health/detailed` - Detailed system status
- `/health/agents` - Agent-specific health

### Performance Considerations

- **Concurrent Requests**: Use multiple workers
- **Agent Scaling**: Deploy agents on separate servers
- **Caching**: Implement Redis for workflow caching
- **Database**: Use PostgreSQL for production data
- **Monitoring**: Add Prometheus metrics

## 🔧 Troubleshooting

### Common Issues

1. **Agent Communication Failures**
   - Check agent ports are available
   - Verify A2A protocol configuration
   - Check logs in `logs/agents/`

2. **LaTeX Generation Errors**
   - Verify template files exist
   - Check LaTeX class file syntax
   - Review content formatting

3. **API Errors**
   - Check OpenAI API key
   - Verify request format
   - Review API logs

### Log Files

- **API Logs**: `logs/content_generation.log`
- **Agent Logs**: `logs/agents/{agent_id}.log`
- **Communication**: `logs/communication/a2a_communication.log`
- **Errors**: `logs/errors/`

### Debug Mode

Enable debug mode for detailed logging:
```env
DEBUG=true
LOG_LEVEL=DEBUG
```

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📧 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation at `/docs`
- Review logs for error details

---

**Content Generation System v2.0** - Professional Educational Content Generation with A2A Protocol