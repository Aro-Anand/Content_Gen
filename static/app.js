// Content Generation System - Frontend JavaScript

const API_BASE = 'http://localhost:8000';
let currentResult = null;

// Initialize app
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    checkAgentStatus();
});

function initializeApp() {
    console.log('Content Generation System initialized');
    
    // Check API health
    checkApiHealth();
    
    // Setup drag and drop for upload
    setupDragAndDrop();
}

function setupEventListeners() {
    // Content generation form
    document.getElementById('contentForm').addEventListener('submit', handleContentGeneration);
    
    // Upload area click
    document.getElementById('uploadArea').addEventListener('click', () => {
        document.getElementById('fileInput').click();
    });
    
    // File input change
    document.getElementById('fileInput').addEventListener('change', handleFileUpload);
    
    // List uploads button
    document.getElementById('listUploads').addEventListener('click', listUploads);
    
    // Download LaTeX button
    document.getElementById('downloadLatex').addEventListener('click', downloadLatex);
    
    // Refresh logs button
    document.getElementById('refreshLogs').addEventListener('click', refreshSystemLogs);
}

async function checkApiHealth() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        if (response.ok) {
            showStatus('✅ API Server is running', 'success');
        } else {
            showStatus('❌ API Server is not responding', 'error');
        }
    } catch (error) {
        showStatus('❌ API Server is not running. Please start it with: python start.py', 'error');
    }
}

async function checkAgentStatus() {
    try {
        const response = await fetch(`${API_BASE}/api/v1/agents/`);
        if (response.ok) {
            const data = await response.json();
            displayAgentStatus(data.agents || []);
        }
    } catch (error) {
        console.error('Failed to check agent status:', error);
    }
}

function displayAgentStatus(agents) {
    const container = document.getElementById('agentStatus');
    container.innerHTML = '';
    
    // Handle both array and object formats
    const agentList = Array.isArray(agents) ? agents : Object.values(agents || {});
    
    if (agentList.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: #666;">No agents discovered yet</p>';
        return;
    }
    
    agentList.forEach(agent => {
        const isOnline = agent.status === 'online' || agent.online;
        const card = document.createElement('div');
        card.className = `agent-card ${isOnline ? 'agent-online' : 'agent-offline'}`;
        card.innerHTML = `
            <strong>${agent.name || agent.agent_id || 'Unknown Agent'}</strong><br>
            <span style="color: ${isOnline ? '#28a745' : '#dc3545'};">
                ${isOnline ? '🟢 Online' : '🔴 Offline'}
            </span>
        `;
        container.appendChild(card);
    });
}

async function handleContentGeneration(event) {
    event.preventDefault();
    
    const formData = {
        subject: document.getElementById('subject').value,
        grade: document.getElementById('grade').value,
        chapter: document.getElementById('chapter').value,
        topic: document.getElementById('topic').value,
        content_type: document.getElementById('contentType').value,
        prep_level: document.getElementById('prepLevel').value
    };
    
    const requirements = document.getElementById('requirements').value;
    if (requirements) {
        formData.additional_requirements = requirements;
    }
    
    // Show progress
    showProgress(0);
    document.getElementById('generateBtn').disabled = true;
    
    try {
        showProgress(20);
        updateProgressText('🔄 Sending request to agents...');
        
        const response = await fetch(`${API_BASE}/api/v1/content/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(formData)
        });
        
        showProgress(80);
        updateProgressText('🔄 Processing response...');
        
        const result = await response.json();
        
        showProgress(100);
        hideProgress();
        
        if (response.ok && (result.status === 'completed' || result.status === 'success')) {
            currentResult = result;
            displayResults(result);
            showStatus('✅ Content generated successfully!', 'success');
        } else {
            showStatus(`❌ Error: ${result.error || result.detail || 'Unknown error'}`, 'error');
            console.error('Generation error:', result);
        }
        
    } catch (error) {
        hideProgress();
        showStatus(`❌ Network error: ${error.message}`, 'error');
        console.error('Network error:', error);
    } finally {
        document.getElementById('generateBtn').disabled = false;
    }
}

function displayResults(result) {
    const resultsSection = document.getElementById('results');
    resultsSection.classList.add('show');
    
    // Display content
    displayContent(result);
    
    // Display LaTeX
    displayLatex(result);
    
    // Display validation
    displayValidation(result);
    
    // Display details
    displayDetails(result);
}

function displayContent(result) {
    const contentData = result.content || {};
    const mainContent = contentData.main_content || '';
    const sections = contentData.sections || [];
    
    // Main content preview
    const preview = document.getElementById('contentPreview');
    if (mainContent) {
        preview.innerHTML = formatMarkdown(mainContent);
    } else if (sections.length > 0) {
        // Combine sections
        let combinedContent = '';
        sections.forEach((section, index) => {
            if (section.subtopic && section.content) {
                combinedContent += `<h3>${section.subtopic}</h3>${formatMarkdown(section.content)}<hr>`;
            }
        });
        preview.innerHTML = combinedContent || '<p>No content available</p>';
    } else {
        preview.innerHTML = '<p>No content preview available</p>';
    }
    
    // Sections preview
    const sectionsPreview = document.getElementById('sectionsPreview');
    if (sections.length > 0) {
        let sectionsHtml = '<h3 style="margin-top: 20px;">Generated Sections:</h3>';
        sections.forEach((section, index) => {
            sectionsHtml += `
                <details style="margin-bottom: 10px; border: 1px solid #e0e0e0; border-radius: 5px; padding: 10px;">
                    <summary style="cursor: pointer; font-weight: bold;">Section ${index + 1}: ${section.subtopic || 'Untitled'}</summary>
                    <div style="padding: 15px; background: white; margin-top: 10px; border-radius: 5px;">
                        ${formatMarkdown(section.content || 'No content')}
                    </div>
                </details>
            `;
        });
        sectionsPreview.innerHTML = sectionsHtml;
    }
}

function formatMarkdown(text) {
    if (!text) return '';
    
    // Simple markdown-to-HTML conversion
    let html = text;
    
    // Headers
    html = html.replace(/^### (.+)$/gm, '<h4>$1</h4>');
    html = html.replace(/^## (.+)$/gm, '<h3>$1</h3>');
    html = html.replace(/^# (.+)$/gm, '<h2>$1</h2>');
    
    // Bold
    html = html.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
    
    // Italic
    html = html.replace(/\*(.+?)\*/g, '<em>$1</em>');
    
    // Code
    html = html.replace(/`(.+?)`/g, '<code>$1</code>');
    
    // Line breaks
    html = html.replace(/\n\n/g, '</p><p>');
    html = html.replace(/\n/g, '<br>');
    
    // Wrap in paragraph
    html = '<p>' + html + '</p>';
    
    // Clean up empty paragraphs
    html = html.replace(/<p><\/p>/g, '');
    html = html.replace(/<p><br><\/p>/g, '');
    
    return html;
}

function displayLatex(result) {
    const latexData = result.latex_output || {};
    const latexContent = latexData.latex_content || '';
    
    const latexCode = document.getElementById('latexCode');
    if (latexContent) {
        latexCode.textContent = latexContent;
        document.getElementById('downloadLatex').style.display = 'block';
    } else {
        latexCode.innerHTML = '<p>LaTeX content not available</p>';
        document.getElementById('downloadLatex').style.display = 'none';
    }
}

function displayValidation(result) {
    const validation = result.validation || {};
    const validationContent = document.getElementById('validationContent');
    
    if (validation.score !== undefined) {
        validationContent.innerHTML = `
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px;">
                <div>
                    <strong>Quality Score:</strong> ${validation.score}/10
                </div>
                <div>
                    <strong>Age Appropriate:</strong> ${validation.age_appropriate ? '✅ Yes' : '❌ No'}
                </div>
            </div>
            <div>
                <strong>Feedback:</strong>
                <div style="background: white; padding: 15px; border-radius: 5px; margin-top: 10px;">
                    ${validation.feedback || 'No feedback available'}
                </div>
            </div>
        `;
    } else {
        validationContent.innerHTML = '<p>Validation results not available</p>';
    }
}

function displayDetails(result) {
    const details = document.getElementById('workflowDetails');
    details.innerHTML = `
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px;">
            <div>
                <strong>Workflow ID:</strong> ${result.workflow_id || 'N/A'}
            </div>
            <div>
                <strong>Execution Time:</strong> ${result.execution_time ? result.execution_time.toFixed(2) + 's' : 'N/A'}
            </div>
        </div>
        
        ${result.steps_completed ? `
            <div style="margin-bottom: 20px;">
                <strong>Steps Completed:</strong>
                <ul style="margin-top: 10px;">
                    ${result.steps_completed.map((step, i) => `<li>✅ ${step}</li>`).join('')}
                </ul>
            </div>
        ` : ''}
        
        <details>
            <summary><strong>Full JSON Response</strong></summary>
            <pre style="background: #f8f9fa; padding: 15px; border-radius: 5px; overflow-x: auto; margin-top: 10px;">
${JSON.stringify(result, null, 2)}
            </pre>
        </details>
    `;
}

function setupDragAndDrop() {
    const uploadArea = document.getElementById('uploadArea');
    
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, preventDefaults, false);
    });
    
    ['dragenter', 'dragover'].forEach(eventName => {
        uploadArea.addEventListener(eventName, () => uploadArea.classList.add('dragover'), false);
    });
    
    ['dragleave', 'drop'].forEach(eventName => {
        uploadArea.addEventListener(eventName, () => uploadArea.classList.remove('dragover'), false);
    });
    
    uploadArea.addEventListener('drop', handleDrop, false);
}

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

function handleDrop(e) {
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        uploadFile(files[0]);
    }
}

function handleFileUpload(e) {
    const file = e.target.files[0];
    if (file) {
        uploadFile(file);
    }
}

async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    showUploadProgress(0);
    
    try {
        const response = await fetch(`${API_BASE}/api/v1/content/upload`, {
            method: 'POST',
            body: formData
        });
        
        showUploadProgress(100);
        
        const result = await response.json();
        
        if (response.ok && result.status === 'success') {
            document.getElementById('uploadStatus').className = 'status success';
            document.getElementById('uploadStatus').textContent = '✅ File uploaded successfully!';
            
            // Show upload results
            const resultsDiv = document.getElementById('uploadResults');
            resultsDiv.innerHTML = `
                <div style="background: white; padding: 20px; border-radius: 8px; margin-top: 20px;">
                    <h4>Upload Details:</h4>
                    <p><strong>Original Name:</strong> ${result.original_filename}</p>
                    <p><strong>Saved As:</strong> ${result.filename}</p>
                    <p><strong>Size:</strong> ${(result.file_size / 1024).toFixed(2)} KB</p>
                    <p><strong>Type:</strong> ${result.file_type}</p>
                    ${result.preview ? `
                        <details style="margin-top: 15px;">
                            <summary><strong>File Preview</strong></summary>
                            <pre style="background: #f8f9fa; padding: 10px; margin-top: 10px; white-space: pre-wrap;">${result.preview}</pre>
                        </details>
                    ` : ''}
                </div>
            `;
        } else {
            document.getElementById('uploadStatus').className = 'status error';
            document.getElementById('uploadStatus').textContent = `❌ Upload failed: ${result.error || 'Unknown error'}`;
        }
    } catch (error) {
        document.getElementById('uploadStatus').className = 'status error';
        document.getElementById('uploadStatus').textContent = `❌ Network error: ${error.message}`;
    }
    
    setTimeout(hideUploadProgress, 3000);
}

async function listUploads() {
    try {
        const response = await fetch(`${API_BASE}/api/v1/content/uploads`);
        const result = await response.json();
        
        const listDiv = document.getElementById('uploadsList');
        
        if (result.uploads && result.uploads.length > 0) {
            let html = '<h4>Uploaded Files:</h4>';
            result.uploads.forEach(upload => {
                html += `
                    <div style="background: white; padding: 15px; margin: 10px 0; border-radius: 8px; border: 1px solid #e0e0e0;">
                        <strong>📄 ${upload.filename}</strong><br>
                        <small>Size: ${(upload.size / 1024).toFixed(2)} KB | Modified: ${new Date(upload.modified).toLocaleString()}</small>
                    </div>
                `;
            });
            listDiv.innerHTML = html;
        } else {
            listDiv.innerHTML = '<p>No files uploaded yet</p>';
        }
    } catch (error) {
        document.getElementById('uploadsList').innerHTML = `<p style="color: red;">Error loading uploads: ${error.message}</p>`;
    }
}

async function refreshSystemLogs() {
    // This would need a backend endpoint to serve logs
    document.getElementById('systemLogs').textContent = 'System logs endpoint not yet implemented. Check terminal outputs for now.';
}

function downloadLatex() {
    if (currentResult && currentResult.latex_output && currentResult.latex_output.latex_content) {
        const content = currentResult.latex_output.latex_content;
        const subject = currentResult.content?.metadata?.subject || 'content';
        const topic = currentResult.content?.metadata?.topic || 'material';
        const filename = `${subject}_${topic.replace(/\s+/g, '_')}.tex`;
        
        const blob = new Blob([content], { type: 'text/plain' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
    }
}

function showTab(tabName) {
    // Hide all tab contents
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active class from all tabs
    document.querySelectorAll('.tabs .tab').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Show selected tab
    document.getElementById(tabName + 'Tab').classList.add('active');
    
    // Add active class to clicked tab
    event.target.classList.add('active');
}

function showResultTab(tabName) {
    // Hide all result tab contents
    document.querySelectorAll('#results .tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Remove active class from result tabs
    document.querySelectorAll('#results .tabs .tab').forEach(tab => {
        tab.classList.remove('active');
    });
    
    // Show selected result tab
    document.getElementById(tabName + 'Result').classList.add('active');
    
    // Add active class to clicked tab
    event.target.classList.add('active');
}

function showProgress(percent) {
    document.getElementById('progressContainer').classList.remove('hidden');
    document.getElementById('progressFill').style.width = percent + '%';
}

function hideProgress() {
    document.getElementById('progressContainer').classList.add('hidden');
}

function updateProgressText(text) {
    document.getElementById('progressText').textContent = text;
}

function showUploadProgress(percent) {
    document.getElementById('uploadProgress').classList.remove('hidden');
    document.getElementById('uploadProgressFill').style.width = percent + '%';
}

function hideUploadProgress() {
    document.getElementById('uploadProgress').classList.add('hidden');
}

function showStatus(message, type) {
    const statusDiv = document.getElementById('resultStatus');
    if (statusDiv) {
        statusDiv.className = `status ${type}`;
        statusDiv.textContent = message;
        
        // Auto-hide success messages after 5 seconds
        if (type === 'success') {
            setTimeout(() => {
                statusDiv.textContent = '';
                statusDiv.className = 'status';
            }, 5000);
        }
    }
}

// Simple markdown formatting - no external dependencies needed
