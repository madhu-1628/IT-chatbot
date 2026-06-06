/* ═════════════════════════════════════════
   TechSupport AI – script.js
   Groq-powered IT chatbot frontend logic
   ═════════════════════════════════════════ */

const API_URL = 'http://localhost:5000';

// ── DOM refs ──────────────────────────────
const chatMessages    = document.getElementById('chatMessages');
const messageInput    = document.getElementById('messageInput');
const sendButton      = document.getElementById('sendButton');
const typingIndicator = document.getElementById('typingIndicator');
// const quickSuggestions = document.getElementById('quickSuggestions'); // Removed in new UI

// ── Marked.js config (safe markdown) ──────
if (typeof marked !== 'undefined') {
    marked.setOptions({
        breaks: true,
        gfm: true,
        sanitize: false
    });
}

// ── Init ──────────────────────────────────
document.addEventListener('DOMContentLoaded', function () {
    setupEventListeners();
    checkBackendHealth();
    loadChatHistory();
});

function setupEventListeners() {
    sendButton.addEventListener('click', sendMessage);
    messageInput.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // Voice input button removed in new layout
}

// ── Health check ──────────────────────────
async function checkBackendHealth() {
    try {
        const res = await fetch(`${API_URL}/health`, { signal: AbortSignal.timeout(4000) });
        if (res.ok) {
            const data = await res.json();
            const badge = document.getElementById('groqStatus');
            if (badge) badge.textContent = data.model_loaded ? 'Active' : 'Fallback';
        }
    } catch {
        addSystemNote('⚠️ Backend offline – start the server with <code>python run.py</code>');
    }
}

// ── Send Message ──────────────────────────
async function sendMessage() {
    const message = messageInput.value.trim();
    if (!message) return;

    addMessage(message, 'user');
    messageInput.value = '';
    showTypingIndicator(true);

    try {
        const response = await fetch(`${API_URL}/chat`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message }),
            signal: AbortSignal.timeout(20000)
        });

        const data = await response.json();
        showTypingIndicator(false);

        if (data.response) {
            setTimeout(() => {
                addMessage(data.response, 'bot', data.intent);
                saveToHistory(message, data.response);
                // updateQuickSuggestions(message); // Removed
            }, 300);
        } else {
            addMessage("I'm having trouble. Please try again.", 'bot');
        }

    } catch (err) {
        showTypingIndicator(false);
        if (err.name === 'TimeoutError') {
            addMessage("⏱️ The request timed out. Please check if the backend is running.", 'bot');
        } else {
            addMessage("⚠️ Connection error. Make sure the backend server is running on port 5000.", 'bot');
        }
    }
}

// ── Render Message ────────────────────────
function addMessage(text, sender, intent) {
    const wrap = document.createElement('div');
    wrap.className = `message ${sender}-message`;

    const time = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

    let avatarIcon  = sender === 'bot' ? 'fa-robot' : 'fa-user';
    let senderLabel = sender === 'bot' ? 'IT Assistant' : getEmployeeId();

    // Render markdown only for bot messages
    let bodyHTML;
    if (sender === 'bot') {
        bodyHTML = typeof marked !== 'undefined'
            ? marked.parse(escapeForPrompt(text))
            : plainToHtml(text);
    } else {
        bodyHTML = `<p>${escapeHtml(text)}</p>`;
    }

    // Optional intent badge
    let intentBadge = '';
    if (sender === 'bot' && intent && intent !== 'groq_llm' && intent !== 'fallback' && intent !== 'error') {
        intentBadge = `<span class="intent-badge"><i class="fas fa-tag"></i>${intent}</span>`;
    }

    wrap.innerHTML = `
        <div class="msg-avatar"><i class="fas ${avatarIcon}"></i></div>
        <div class="message-bubble">
            <div class="sender-name">${escapeHtml(senderLabel)}</div>
            <div class="message-body">
                ${bodyHTML}
            </div>
            <div class="msg-time">${time}</div>
        </div>
    `;

    chatMessages.appendChild(wrap);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

function addSystemNote(html) {
    const note = document.createElement('div');
    note.style.cssText = 'text-align:center;font-size:.78rem;color:#8892b0;padding:8px 24px;';
    note.innerHTML = html;
    chatMessages.appendChild(note);
    chatMessages.scrollTop = chatMessages.scrollHeight;
}

// ── Helpers ───────────────────────────────
function escapeHtml(str) {
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
}

// Light pre-process: avoid double-escaping in marked
function escapeForPrompt(text) {
    return text; // trust marked to sanitize
}

// Fallback formatter when marked.js is unavailable
function plainToHtml(text) {
    // Convert URLs
    text = text.replace(/(https?:\/\/[^\s]+)/g, '<a href="$1" target="_blank">$1</a>');
    // Bold **text**
    text = text.replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>');
    // Bullets
    text = text.replace(/^[\-\*•]\s+(.+)$/gm, '<li>$1</li>');
    text = text.replace(/(<li>.*<\/li>)/s, '<ul class="help-list">$1</ul>');
    // Newlines
    text = text.replace(/\n/g, '<br>');
    return `<p>${text}</p>`;
}

function getEmployeeId() {
    const info = JSON.parse(localStorage.getItem('employeeInfo') || '{"id":"You"}');
    return info.id || 'You';
}

// ── Typing indicator ──────────────────────
function showTypingIndicator(show) {
    typingIndicator.style.display = show ? 'flex' : 'none';
    if (show) chatMessages.scrollTop = chatMessages.scrollHeight;
}

// ── Quick Suggestions (Disabled for new UI) ────────
/*
function updateQuickSuggestions(userText) {
   // ...
}
*/

// ── Quick send (from HTML buttons) ────────
function sendQuickMessage(message) {
    messageInput.value = message;
    sendMessage();
}

// ── Clear Chat ────────────────────────────
function clearChat() {
    if (!confirm('Clear all chat messages?')) return;
    chatMessages.innerHTML = '';
    localStorage.removeItem('chatHistory');

    // Re-add welcome
    addMessage(
        `Hey 👋 Chat cleared. I'm ready to help with any IT issue. What can I do for you?`,
        'bot'
    );
}

// ── Chat History ──────────────────────────
function saveToHistory(userMsg, botMsg) {
    let history = JSON.parse(localStorage.getItem('chatHistory') || '[]');
    history.push({ user: userMsg, bot: botMsg, ts: new Date().toISOString() });
    if (history.length > 40) history = history.slice(-40);
    localStorage.setItem('chatHistory', JSON.stringify(history));
}

function loadChatHistory() {
    const history = JSON.parse(localStorage.getItem('chatHistory') || '[]');
    if (history.length === 0) return;

    addSystemNote('— Previous session —');
    history.slice(-10).forEach(item => {
        addMessage(item.user, 'user');
        addMessage(item.bot, 'bot');
    });
    addSystemNote('— Current session —');
}