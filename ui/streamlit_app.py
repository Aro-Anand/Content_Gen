"""
Simple Streamlit UI for Content Generation System
Connects to the FastAPI backend at http://localhost:8000
"""
import streamlit as st
import requests
import json
from typing import Dict, Any, Optional
import time

# API Configuration
API_BASE_URL = "http://localhost:8000"
API_ENDPOINT = f"{API_BASE_URL}/api/v1/content/generate"
UPLOAD_ENDPOINT = f"{API_BASE_URL}/api/v1/content/upload"
UPLOADS_LIST_ENDPOINT = f"{API_BASE_URL}/api/v1/content/uploads"
HEALTH_ENDPOINT = f"{API_BASE_URL}/health"
AGENTS_ENDPOINT = f"{API_BASE_URL}/api/v1/agents/"

# Page Configuration
st.set_page_config(
    page_title="Content Generation System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

def check_api_health() -> bool:
    """Check if the API is running"""
    try:
        response = requests.get(HEALTH_ENDPOINT, timeout=2)
        return response.status_code == 200
    except:
        return False

def get_available_agents() -> list:
    """Get list of available agents"""
    try:
        response = requests.get(AGENTS_ENDPOINT, timeout=2)
        if response.status_code == 200:
            return response.json().get("agents", [])
    except:
        pass
    return []

def generate_content(request_data: Dict[str, Any]) -> Dict[str, Any]:
    """Call the API to generate content"""
    try:
        response = requests.post(
            API_ENDPOINT,
            json=request_data,
            timeout=300  # 5 minutes timeout for content generation
        )
        
        # Handle validation errors (422)
        if response.status_code == 422:
            error_detail = response.json()
            validation_errors = error_detail.get("detail", [])
            error_messages = []
            for error in validation_errors:
                field = error.get("loc", [])[-1] if error.get("loc") else "unknown"
                msg = error.get("msg", "Validation error")
                error_messages.append(f"{field}: {msg}")
            return {
                "error": "Validation Error",
                "detail": "; ".join(error_messages),
                "full_error": error_detail,
                "status": "error"
            }
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e), "status": "error"}

def upload_file(file_data, filename: str) -> Dict[str, Any]:
    """Upload file to the API"""
    try:
        files = {"file": (filename, file_data, "application/octet-stream")}
        response = requests.post(
            UPLOAD_ENDPOINT,
            files=files,
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e), "status": "error"}

def list_uploads() -> Dict[str, Any]:
    """Get list of uploaded files"""
    try:
        response = requests.get(UPLOADS_LIST_ENDPOINT, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        return {"error": str(e), "uploads": []}

def main():
    """Main Streamlit application"""
    
    # Title and Header
    st.title("📚 Educational Content Generation System")
    st.markdown("Generate high-quality educational content using AI agents")
    st.markdown("---")
    
    # Check API Health
    if not check_api_health():
        st.error("❌ **API Server is not running!**")
        st.info("""
        **Please start the API server first:**
        1. Run `python start.py` in a terminal, OR
        2. Run `start_all_agents_wt_simple.bat` to start all agents
        
        The API should be available at: `http://localhost:8000`
        """)
        st.stop()
    else:
        st.success("✅ **API Server is running**")
    
    # Sidebar - Agent Status
    with st.sidebar:
        st.header("🤖 Agent Status")
        if st.button("🔄 Refresh Status"):
            agents = get_available_agents()
            if agents:
                for agent in agents:
                    status = "🟢 Online" if agent.get("online", False) else "🔴 Offline"
                    st.write(f"**{agent.get('name', 'Unknown')}**: {status}")
            else:
                st.info("No agents discovered yet")
        
        st.markdown("---")
        st.markdown("### 📖 Quick Links")
        st.markdown(f"- [API Docs]({API_BASE_URL}/docs)")
        st.markdown(f"- [Health Check]({API_BASE_URL}/health)")
        st.markdown(f"- [Agent Cards]({API_BASE_URL}/.well-known/agent.json)")
    
    # Tabs for different features
    tab_gen, tab_upload = st.tabs(["📝 Generate Content", "📤 Upload Resources"])
    
    # Tab 1: Content Generation
    with tab_gen:
        st.header("📝 Content Generation Form")
        
        with st.form("content_generation_form"):
            # Basic Information
            st.subheader("📚 Basic Information")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                grade = st.selectbox(
                    "Grade/Class:",
                    [f"Grade {i}" for i in range(1, 13)],
                    index=9,  # Default to Grade 10
                    help="Select the target grade level"
                )
            
            with col2:
                subject = st.selectbox(
                    "Subject:",
                    ["Mathematics", "Science", "Physics", "Chemistry", "Biology", 
                     "English", "History", "Geography", "Computer Science"],
                    index=0,  # Default to Mathematics
                    help="Select the subject"
                )
            
            with col3:
                content_type = st.selectbox(
                    "Content Type:",
                    ["Notes", "Material", "Exercise", "Examples"],
                    index=0,  # Default to Notes
                    help="Select the type of content to generate"
                )
            
            st.markdown("---")
            
            # Chapter and Topic
            st.subheader("📑 Chapter & Topic")
            col4, col5 = st.columns(2)
            
            with col4:
                chapter = st.text_input(
                    "Chapter Name:",
                    placeholder="e.g., Number Systems, Algebra, Cell Biology",
                    help="Enter the chapter name"
                )
            
            with col5:
                topic = st.text_input(
                    "Main Topic:",
                    placeholder="e.g., Introduction to Real Numbers",
                    help="Enter the main topic within the chapter"
                )
            
            st.markdown("---")
            
            # Additional Options
            st.subheader("⚙️ Additional Options")
            col6, col7 = st.columns(2)
            
            with col6:
                prep_level = st.selectbox(
                    "Preparation Level:",
                    ["Basic", "Intermediate", "Advanced"],
                    index=1,  # Default to Intermediate
                    help="Select the difficulty level"
                )
            
            with col7:
                additional_requirements = st.text_area(
                    "Additional Requirements (Optional):",
                    placeholder="e.g., Include visual examples, focus on problem-solving",
                    height=100,
                    help="Any specific requirements for the content"
                )
            
            # Submit Button
            st.markdown("---")
            submitted = st.form_submit_button(
                "🚀 Generate Content",
                type="primary",
                use_container_width=True
            )
        
        # Process Form Submission
        if submitted:
            # Validation
            if not chapter.strip():
                st.error("❌ Please enter a chapter name")
                st.stop()
            
            if not topic.strip():
                st.error("❌ Please enter a main topic")
                st.stop()
            
            # Prepare request data
            request_data = {
                "subject": subject,
                "grade": grade,
                "chapter": chapter.strip(),
                "topic": topic.strip(),
                "content_type": content_type,
                "prep_level": prep_level
            }
            
            if additional_requirements.strip():
                request_data["additional_requirements"] = additional_requirements.strip()
            
            # Show progress
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            status_text.info("🔄 Generating content... This may take a few moments.")
            progress_bar.progress(20)
            
            # Generate content
            with st.spinner("Generating content using AI agents..."):
                result = generate_content(request_data)
                progress_bar.progress(80)
            
            progress_bar.progress(100)
            progress_bar.empty()
            status_text.empty()
            
            # Display results
            if result.get("status") == "completed" or result.get("status") == "success":
                st.success("✅ **Content Generated Successfully!**")
                
                # Create tabs for different views
                tab1, tab2, tab3, tab4 = st.tabs([
                    "📄 Content", 
                    "📝 LaTeX", 
                    "✅ Validation", 
                    "📊 Details"
                ])
                
                # Tab 1: Generated Content
                with tab1:
                    st.subheader("📄 Generated Content")
                    
                    # Metadata
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Subject", result.get("content", {}).get("metadata", {}).get("subject", subject))
                    with col2:
                        st.metric("Grade", result.get("content", {}).get("metadata", {}).get("grade", grade))
                    with col3:
                        st.metric("Chapter", chapter)
                    with col4:
                        st.metric("Topic", topic)
                    
                    st.markdown("---")
                    
                    # Main Content - try multiple possible locations
                    content_data = result.get("content", {})
                    main_content = content_data.get("main_content", "")
                    
                    # Also check sections if main_content is empty
                    if not main_content:
                        sections = content_data.get("sections", [])
                        if sections:
                            main_content_parts = []
                            for section in sections:
                                if isinstance(section, dict):
                                    subtopic = section.get("subtopic", "")
                                    content = section.get("content", "")
                                    if subtopic:
                                        main_content_parts.append(f"## {subtopic}\n\n{content}")
                                    elif content:
                                        main_content_parts.append(content)
                            main_content = "\n\n".join(main_content_parts)
                    
                    # Display main content prominently
                    if main_content:
                        st.markdown("### 📝 Content Preview")
                        # Use a container with better styling
                        with st.container():
                            st.markdown(main_content)
                            st.markdown("---")
                    else:
                        st.warning("⚠️ Content preview not available")
                        # Show raw content data for debugging
                        with st.expander("🔍 Debug: View Content Data"):
                            st.json(content_data)
                    
                    # Subtopics
                    subtopics = content_data.get("subtopics", [])
                    if subtopics:
                        st.markdown("### 📋 Generated Subtopics")
                        subtopics_text = "\n".join([f"{i}. **{subtopic}**" for i, subtopic in enumerate(subtopics, 1)])
                        st.markdown(subtopics_text)
                        st.markdown("---")
                    
                    # Sections - Display prominently
                    sections = content_data.get("sections", [])
                    if sections:
                        st.markdown("### 📚 Generated Sections")
                        st.info(f"**Total Sections Generated:** {len(sections)}")
                        
                        for i, section in enumerate(sections, 1):
                            if isinstance(section, dict):
                                subtopic = section.get("subtopic", f"Section {i}")
                                content = section.get("content", "")
                                word_count = section.get("word_count", 0)
                                
                                # Create an expandable section with better styling
                                with st.expander(f"📖 **Section {i}: {subtopic}** ({word_count} words)", expanded=(i == 1)):
                                    if content:
                                        st.markdown(content)
                                    else:
                                        st.info("No content for this section")
                        
                        st.markdown("---")
                    
                    # Summary if available
                    summary = content_data.get("summary")
                    if summary:
                        st.markdown("### 📊 Summary")
                        st.info(summary)
                
                # Tab 2: LaTeX Code
                with tab2:
                    st.subheader("📝 LaTeX Output")
                    
                    latex_data = result.get("latex_output", {})
                    latex_content = latex_data.get("latex_content", "")
                    
                    if latex_content:
                        # Show LaTeX info
                        latex_length = len(latex_content)
                        st.info(f"**LaTeX Code Generated:** {latex_length:,} characters")
                        
                        # Display LaTeX code prominently in a scrollable container
                        st.markdown("### LaTeX Source Code")
                        st.code(latex_content, language="latex")
                        
                        st.markdown("---")
                        
                        # Download option (secondary, less prominent)
                        col1, col2 = st.columns([3, 1])
                        with col1:
                            st.info("💡 **Tip:** Copy the LaTeX code above or download it as a `.tex` file to compile with a LaTeX processor.")
                        with col2:
                            st.download_button(
                                label="📥 Download .tex",
                                data=latex_content,
                                file_name=f"{subject}_{topic.replace(' ', '_')}.tex",
                                mime="text/plain",
                                use_container_width=True
                            )
                        
                        # Show LaTeX preview info
                        st.markdown("---")
                        st.markdown("### 📄 LaTeX Preview")
                        st.info("""
                        **To view the rendered LaTeX document:**
                        1. Download the `.tex` file above
                        2. Compile it using a LaTeX processor (e.g., Overleaf, TeX Live, MiKTeX)
                        3. Or use an online LaTeX editor like [Overleaf](https://www.overleaf.com)
                        """)
                    else:
                        st.warning("⚠️ LaTeX content not available")
                        st.info("The LaTeX converter agent may not have generated output. Check the workflow details tab for more information.")
                
                # Tab 3: Validation
                with tab3:
                    st.subheader("✅ Content Validation")
                    
                    validation = result.get("validation", {})
                    
                    if validation:
                        score = validation.get("score", 0)
                        feedback = validation.get("feedback", "No feedback available")
                        age_appropriate = validation.get("age_appropriate", False)
                        
                        # Score display with visual indicators
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            # Color code the score
                            if score >= 8:
                                st.metric("Quality Score", f"{score}/10", delta="Excellent", delta_color="normal")
                            elif score >= 6:
                                st.metric("Quality Score", f"{score}/10", delta="Good", delta_color="normal")
                            else:
                                st.metric("Quality Score", f"{score}/10", delta="Needs Improvement", delta_color="inverse")
                        
                        with col2:
                            status = "✅ Yes" if age_appropriate else "❌ No"
                            delta = "Appropriate" if age_appropriate else "Review Needed"
                            st.metric("Age Appropriate", status, delta=delta, delta_color="normal" if age_appropriate else "inverse")
                        
                        with col3:
                            # Calculate word count if available
                            content_data = result.get("content", {})
                            sections = content_data.get("sections", [])
                            total_words = sum(s.get("word_count", 0) for s in sections if isinstance(s, dict))
                            if total_words > 0:
                                st.metric("Total Words", f"{total_words:,}")
                        
                        st.markdown("---")
                        
                        # Feedback - Display prominently
                        st.markdown("### 📝 Validation Feedback")
                        # Use a container with better styling
                        with st.container():
                            st.markdown(feedback)
                    else:
                        st.warning("⚠️ Validation results not available")
                        st.info("The RLHF validator agent may not have processed the content. Check the workflow details tab for more information.")
                
                # Tab 4: Workflow Details
                with tab4:
                    st.subheader("📊 Workflow Details")
                    
                    workflow_id = result.get("workflow_id", "N/A")
                    execution_time = result.get("execution_time", 0)
                    steps_completed = result.get("steps_completed", [])
                    
                    # Metrics
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Workflow ID", workflow_id)
                    with col2:
                        st.metric("Execution Time", f"{execution_time:.2f} seconds")
                    
                    st.markdown("---")
                    
                    # Steps completed
                    if steps_completed:
                        st.markdown("### ✅ Steps Completed")
                        for i, step in enumerate(steps_completed, 1):
                            st.success(f"{i}. {step}")
                    else:
                        st.info("No steps recorded in the workflow")
                    
                    st.markdown("---")
                    
                    # Agent information
                    st.markdown("### 🤖 Agent Information")
                    agents_used = result.get("agents_used", [])
                    if agents_used:
                        for agent in agents_used:
                            st.write(f"• **{agent}**")
                    else:
                        st.info("Agent information not available")
                    
                    st.markdown("---")
                    
                    # Full JSON response (expandable)
                    with st.expander("📋 View Full JSON Response (Debug)"):
                        st.json(result)
        
            elif result.get("status") == "error":
                st.error(f"❌ **Error:** {result.get('error', 'Unknown error occurred')}")
                if "detail" in result:
                    st.error(f"**Details:** {result['detail']}")
                if "full_error" in result:
                    with st.expander("🔍 View Full Error Details"):
                        st.json(result['full_error'])
            else:
                st.warning("⚠️ **Unexpected response format**")
                with st.expander("View Response"):
                    st.json(result)
    
    # Tab 2: Upload Resources
    with tab_upload:
        st.header("📤 Upload Educational Resources")
        st.markdown("Upload files to enhance content generation")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose a file to upload",
            type=['pdf', 'docx', 'txt', 'md'],
            help="Upload educational resources to be used as context for content generation"
        )
        
        if uploaded_file is not None:
            st.info(f"📄 **File selected:** {uploaded_file.name}")
            st.info(f"📊 **File size:** {uploaded_file.size} bytes")
            st.info(f"📋 **File type:** {uploaded_file.type}")
            
            # Display file content preview
            if uploaded_file.type == "text/plain" or uploaded_file.name.endswith('.txt'):
                content = uploaded_file.read().decode("utf-8")
                st.text_area("File Preview:", content[:1000], height=200, disabled=True)
                uploaded_file.seek(0)  # Reset file pointer
            elif uploaded_file.name.endswith('.md'):
                content = uploaded_file.read().decode("utf-8")
                st.markdown("**File Preview:**")
                st.markdown(content[:1000])
                uploaded_file.seek(0)  # Reset file pointer
            
            # Upload button
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🚀 Upload File", type="primary"):
                    with st.spinner("Uploading file..."):
                        file_data = uploaded_file.read()
                        result = upload_file(file_data, uploaded_file.name)
                        
                        if result.get("status") == "success":
                            st.success(f"✅ File uploaded successfully!")
                            st.json(result)
                        else:
                            st.error(f"❌ Upload failed: {result.get('error', 'Unknown error')}")
            
            with col2:
                if st.button("📋 List Uploads"):
                    uploads = list_uploads()
                    if uploads.get("uploads"):
                        st.markdown("### Uploaded Files")
                        for upload in uploads["uploads"]:
                            st.write(f"📄 **{upload['filename']}** ({upload['size']} bytes)")
                    else:
                        st.info("No files uploaded yet")
        
        # List existing uploads
        st.markdown("---")
        st.subheader("📁 Existing Uploads")
        if st.button("🔄 Refresh File List"):
            uploads = list_uploads()
            if uploads.get("uploads"):
                for upload in uploads["uploads"]:
                    with st.expander(f"📄 {upload['filename']}"):
                        st.write(f"**Size:** {upload['size']} bytes")
                        st.write(f"**Type:** {upload['extension']}")
                        st.write(f"**Modified:** {upload['modified']}")
            else:
                st.info("No files uploaded yet")

if __name__ == "__main__":
    main()
