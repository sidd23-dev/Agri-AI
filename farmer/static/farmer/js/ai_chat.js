
const messageInput = document.getElementById("messageInput");
const sendBtn = document.getElementById("sendBtn");
const messagesContainer = document.getElementById("messagesContainer");
const welcomeScreen = document.getElementById("welcomeScreen");
const chatArea = document.getElementById("chatArea");
const newChatBtn = document.getElementById("newChatBtn");
const historyList = document.getElementById("historyList");
const menuBtn = document.getElementById("menuBtn");
const sidebar = document.getElementById("sidebar");

let conversations = [];
let currentConversation = null;
let isSending = false;

// Create a new conversation
function createNewChat() {
    currentConversation = {
        id: Date.now(),
        title: "New conversation",
        messages: []
    };

    conversations.unshift(currentConversation);

    messagesContainer.innerHTML = "";
    messagesContainer.style.display = "none";
    welcomeScreen.style.display = "block";

    messageInput.value = "";
    messageInput.focus();

    renderHistory();
}

// Display conversation history
function renderHistory() {
    historyList.innerHTML = "";

    if (conversations.length === 0) {
        historyList.innerHTML = `
            <div class="empty-history">
                <i class="fa-regular fa-comments"></i>
                <p>Your conversations will appear here.</p>
            </div>
        `;
        return;
    }

    conversations.forEach((conversation) => {
        const item = document.createElement("div");
        item.className = "history-item";

        if (currentConversation &&
            currentConversation.id === conversation.id) {
            item.classList.add("active");
        }

        const icon = document.createElement("i");
        icon.className = "fa-regular fa-message";

        const title = document.createElement("span");
        title.textContent = conversation.title;

        item.appendChild(icon);
        item.appendChild(title);

        item.addEventListener("click", () => {
            openConversation(conversation.id);
        });

        historyList.appendChild(item);
    });
}

// Open an existing conversation
function openConversation(id) {
    const conversation = conversations.find(item => item.id === id);

    if (!conversation) return;

    currentConversation = conversation;

    welcomeScreen.style.display = "none";
    messagesContainer.style.display = "block";
    messagesContainer.innerHTML = "";

    conversation.messages.forEach(message => {
        addMessageToScreen(message.role, message.content);
    });

    renderHistory();

    sidebar.classList.remove("open");
    chatArea.scrollTop = chatArea.scrollHeight;
}

// Add a message to the chat screen
function addMessageToScreen(role, content) {
    const row = document.createElement("div");
    row.className = `message-row ${role === "user" ? "user" : "assistant"}`;

    const avatar = document.createElement("div");
    avatar.className = "message-avatar";

    const avatarIcon = document.createElement("i");
    avatarIcon.className = role === "user"
        ? "fa-solid fa-user"
        : "fa-solid fa-leaf";

    avatar.appendChild(avatarIcon);

    const messageContent = document.createElement("div");
    messageContent.className = "message-content";

    const name = document.createElement("div");
    name.className = "message-name";
    name.textContent = role === "user" ? "You" : "AgriAI Assistant";

    const bubble = document.createElement("div");
    bubble.className = "message-bubble";

    // textContent prevents user messages from being treated as HTML
    bubble.textContent = content;

    messageContent.appendChild(name);
    messageContent.appendChild(bubble);

    if (role === "user") {
        row.appendChild(messageContent);
        row.appendChild(avatar);
    } else {
        row.appendChild(avatar);
        row.appendChild(messageContent);
    }

    messagesContainer.appendChild(row);
}

// Show typing animation
function showTyping() {
    const row = document.createElement("div");
    row.className = "message-row";
    row.id = "typingIndicator";

    row.innerHTML = `
        <div class="message-avatar">
            <i class="fa-solid fa-leaf"></i>
        </div>

        <div class="message-content">
            <div class="message-name">AgriAI Assistant</div>
            <div class="message-bubble">
                <div class="typing-dots">
                    <span></span>
                    <span></span>
                    <span></span>
                </div>
            </div>
        </div>
    `;

    messagesContainer.appendChild(row);
    chatArea.scrollTop = chatArea.scrollHeight;
}

// Remove typing animation
function removeTyping() {
    const indicator = document.getElementById("typingIndicator");

    if (indicator) {
        indicator.remove();
    }
}

// Send message
function sendMessage() {
    const message = messageInput.value.trim();

    if (!message || isSending) return;

    if (!currentConversation) {
        createNewChat();
    }

    isSending = true;
    sendBtn.disabled = true;

    welcomeScreen.style.display = "none";
    messagesContainer.style.display = "block";

    // Save first question as conversation title
    if (currentConversation.messages.length === 0) {
        currentConversation.title =
            message.length > 28
                ? message.substring(0, 28) + "..."
                : message;
    }

    // Add user message
    currentConversation.messages.push({
        role: "user",
        content: message
    });

    addMessageToScreen("user", message);

    messageInput.value = "";
    messageInput.style.height = "25px";

    renderHistory();
    showTyping();

    chatArea.scrollTop = chatArea.scrollHeight;

    // Frontend-only notice: actual AI integration comes later
    setTimeout(() => {
        removeTyping();

        const reply =
            "Your message has been received by the AgriAI chat interface.\n\n" +
            "The AI model is not connected yet. Once we integrate the Django backend " +
            "and agricultural knowledge system, I will be able to answer your farming " +
            "and government scheme questions.";

        currentConversation.messages.push({
            role: "assistant",
            content: reply
        });

        addMessageToScreen("assistant", reply);

        isSending = false;
        sendBtn.disabled = false;

        chatArea.scrollTop = chatArea.scrollHeight;
        messageInput.focus();

    }, 900);
}

// Send button
sendBtn.addEventListener("click", sendMessage);

// Enter to send, Shift + Enter for a new line
messageInput.addEventListener("keydown", function(event) {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
});

// Automatically increase textarea height
messageInput.addEventListener("input", function() {
    this.style.height = "25px";
    this.style.height = Math.min(this.scrollHeight, 130) + "px";
});

// Suggested questions
document.querySelectorAll(".suggestion-card").forEach(card => {
    card.addEventListener("click", () => {
        messageInput.value = card.dataset.question;
        sendMessage();
    });
});

// New chat button
newChatBtn.addEventListener("click", () => {
    createNewChat();
    sidebar.classList.remove("open");
});

// Mobile sidebar
menuBtn.addEventListener("click", () => {
    sidebar.classList.toggle("open");
});

// Start with a clean chat screen
createNewChat();