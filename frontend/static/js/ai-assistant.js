let chatHistory = [];

function initChat() {
    const page = document.getElementById('ai-assistant-page');
    page.innerHTML = `
        <div class="chat-container">
            <div class="chat-header">
                <div class="chat-header-content">
                    <i class="fas fa-robot"></i>
                    <div>
                        <h2>AI Business Assistant</h2>
                        <p>Ask me anything about your business, accounting, or inventory management</p>
                    </div>
                </div>
                <button class="btn btn-secondary" onclick="clearChat()">
                    <i class="fas fa-trash"></i> Clear Chat
                </button>
            </div>
            
            <div class="chat-messages" id="chat-messages">
                <div class="chat-message assistant">
                    <div class="message-avatar">
                        <i class="fas fa-robot"></i>
                    </div>
                    <div class="message-content">
                        <p>Hello! I'm your AI business assistant. I can help you with:</p>
                        <ul>
                            <li>Financial analysis and insights</li>
                            <li>Inventory management advice</li>
                            <li>Business strategy recommendations</li>
                            <li>Accounting best practices</li>
                            <li>General business queries</li>
                        </ul>
                        <p>How can I assist you today?</p>
                    </div>
                </div>
            </div>
            
            <div class="chat-input-container">
                <form id="chat-form">
                    <div class="chat-input-wrapper">
                        <input type="text" id="chat-input" placeholder="Type your message..." autocomplete="off" required>
                        <button type="submit" class="btn btn-primary">
                            <i class="fas fa-paper-plane"></i> Send
                        </button>
                    </div>
                    <div class="chat-options">
                        <label>
                            <input type="checkbox" id="include-context" checked>
                            Include business context (recommended)
                        </label>
                    </div>
                </form>
            </div>
        </div>
    `;

    document.getElementById('chat-form').addEventListener('submit', handleChatSubmit);
}

async function handleChatSubmit(e) {
    e.preventDefault();
    
    const input = document.getElementById('chat-input');
    const message = input.value.trim();
    const includeContext = document.getElementById('include-context').checked;
    
    if (!message) return;
    
    addUserMessage(message);
    input.value = '';
    
    addTypingIndicator();
    
    try {
        const response = await apiRequest('/ai/chat', {
            method: 'POST',
            body: JSON.stringify({
                message: message,
                include_context: includeContext
            })
        });
        
        removeTypingIndicator();
        addAssistantMessage(response.response);
        
    } catch (error) {
        removeTypingIndicator();
        addAssistantMessage(`I apologize, but I encountered an error: ${error.message}. Please try again.`);
    }
}

function addUserMessage(message) {
    const messagesContainer = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'chat-message user';
    messageDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-user"></i>
        </div>
        <div class="message-content">
            <p>${escapeHtml(message)}</p>
        </div>
    `;
    messagesContainer.appendChild(messageDiv);
    scrollToBottom();
}

function addAssistantMessage(message) {
    const messagesContainer = document.getElementById('chat-messages');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'chat-message assistant';
    messageDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-robot"></i>
        </div>
        <div class="message-content">
            <p>${formatMessage(message)}</p>
        </div>
    `;
    messagesContainer.appendChild(messageDiv);
    scrollToBottom();
}

function addTypingIndicator() {
    const messagesContainer = document.getElementById('chat-messages');
    const typingDiv = document.createElement('div');
    typingDiv.className = 'chat-message assistant typing-indicator';
    typingDiv.id = 'typing-indicator';
    typingDiv.innerHTML = `
        <div class="message-avatar">
            <i class="fas fa-robot"></i>
        </div>
        <div class="message-content">
            <div class="typing-dots">
                <span></span>
                <span></span>
                <span></span>
            </div>
        </div>
    `;
    messagesContainer.appendChild(typingDiv);
    scrollToBottom();
}

function removeTypingIndicator() {
    const indicator = document.getElementById('typing-indicator');
    if (indicator) {
        indicator.remove();
    }
}

function scrollToBottom() {
    const messagesContainer = document.getElementById('chat-messages');
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function clearChat() {
    if (confirm('Are you sure you want to clear the chat history?')) {
        chatHistory = [];
        const messagesContainer = document.getElementById('chat-messages');
        messagesContainer.innerHTML = `
            <div class="chat-message assistant">
                <div class="message-avatar">
                    <i class="fas fa-robot"></i>
                </div>
                <div class="message-content">
                    <p>Chat cleared. How can I assist you today?</p>
                </div>
            </div>
        `;
    }
}

function formatMessage(message) {
    message = escapeHtml(message);
    message = message.replace(/\n/g, '<br>');
    message = message.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    message = message.replace(/\*(.*?)\*/g, '<em>$1</em>');
    return message;
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
