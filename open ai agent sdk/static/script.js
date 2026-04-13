const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const uploadedFiles = document.getElementById('uploadedFiles');
const chatForm = document.getElementById('chatForm');
const userInput = document.getElementById('userInput');
const chatBox = document.getElementById('chatBox');
const statusIndicator = document.querySelector('.status-indicator');
const statusText = document.querySelector('.status-indicator').lastChild;

let isLoading = false;

// --- Drag & Drop logic ---
uploadArea.addEventListener('click', () => fileInput.click());

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('dragover');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('dragover');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
    if (e.dataTransfer.files.length) {
        handleFileUpload(e.dataTransfer.files[0]);
    }
});

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length) {
        handleFileUpload(e.target.files[0]);
    }
});

async function handleFileUpload(file) {
    appendFileUI(file.name, true);
    
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const res = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        const data = await res.json();
        
        if(res.ok) {
            updateFileUI(file.name, 'Success');
            addMessage('system', `Successfully uploaded and processed **${file.name}**. You can now ask me questions about it!`);
        } else {
            updateFileUI(file.name, 'Error');
            addMessage('system', `Error uploading file: ${data.detail}`);
        }
    } catch (e) {
        updateFileUI(file.name, 'Error');
        addMessage('system', 'Network error occurred during upload.');
    }
}

function appendFileUI(filename, isUploading) {
    const el = document.createElement('div');
    el.className = 'file-item';
    el.id = `file-${filename.replace(/[^a-zA-Z0-9]/g, '')}`;
    el.innerHTML = `
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9z"></path><polyline points="13 2 13 9 20 9"></polyline></svg>
        <span style="flex:1; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${filename}</span>
        <span class="status-badge" style="color: ${isUploading ? '#fbbf24' : '#10b981'}; font-size: 0.75rem;">
           ${isUploading ? 'Uploading...' : 'Done'}
        </span>
    `;
    uploadedFiles.prepend(el);
}

function updateFileUI(filename, status) {
    const id = `file-${filename.replace(/[^a-zA-Z0-9]/g, '')}`;
    const el = document.getElementById(id);
    if(el) {
        const badge = el.querySelector('.status-badge');
        badge.textContent = status;
        badge.style.color = status === 'Error' ? '#ef4444' : '#10b981';
    }
}

// --- Chat Logic ---
chatForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const text = userInput.value.trim();
    if (!text || isLoading) return;
    
    // UI Updates
    addMessage('user', text);
    userInput.value = '';
    setLoading(true);
    
    try {
        const res = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text })
        });
        
        const data = await res.json();
        
        if (res.ok) {
            addMessage('system', data.response);
        } else {
            addMessage('system', `Error: ${data.detail || 'Failed to get answer'}`);
        }
    } catch (err) {
        addMessage('system', 'Network error. Make sure the backend is running.');
    } finally {
        setLoading(false);
    }
});

function addMessage(role, text) {
    const msgDiv = document.createElement('div');
    msgDiv.className = `message ${role} animate-in`;
    
    // Parse markdown for system messages
    const parsedText = role === 'system' ? marked.parse(text) : escapeHTML(text);
    
    msgDiv.innerHTML = `
        <div class="avatar">${role === 'user' ? 'U' : 'AI'}</div>
        <div class="content">${parsedText}</div>
    `;
    
    chatBox.appendChild(msgDiv);
    chatBox.scrollTop = chatBox.scrollHeight;
}

function escapeHTML(str) {
    return str.replace(/[&<>'"]/g, 
        tag => ({
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            "'": '&#39;',
            '"': '&quot;'
        }[tag])
    );
}

function setLoading(state) {
    isLoading = state;
    if (state) {
        statusIndicator.classList.add('loading');
        statusIndicator.lastChild.textContent = ' Thinking...';
    } else {
        statusIndicator.classList.remove('loading');
        statusIndicator.lastChild.textContent = ' Ready';
    }
}
