document.addEventListener("DOMContentLoaded", () => {
    const statusText = document.getElementById("status-text");
    const videoTitle = document.getElementById("video-title");
    const loadBtn = document.getElementById("load-btn");
    const questionInput = document.getElementById("question-input");
    const sendBtn = document.getElementById("send-btn");
    const chatHistory = document.getElementById("chat-history");

    let currentVideoUrl = "";
    
    // Server Configuration
    const API_BASE_URL = "http://127.0.0.1:8000";

    // ---- Detect YouTube Video ----
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
        let activeTab = tabs[0];
        if (activeTab.url && activeTab.url.includes("youtube.com/watch")) {
            currentVideoUrl = activeTab.url;
            statusText.textContent = "YouTube video detected!";
            statusText.className = "status success";
            loadBtn.disabled = false;
        } else {
            statusText.textContent = "Please open a YouTube video.";
            statusText.className = "status error";
            loadBtn.disabled = true;
        }
    });

    // ---- Markdown-lite Renderer ----
    function renderMarkdownLite(text) {
        let html = text
            // Bold: **text** or __text__
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/__(.*?)__/g, '<strong>$1</strong>')
            // Italic: *text* or _text_
            .replace(/(?<!\*)\*(?!\*)(.*?)(?<!\*)\*(?!\*)/g, '<em>$1</em>')
            // Newlines to <br>
            .replace(/\n/g, '<br>');

        // Bullet lists: lines starting with "- " or "• "
        html = html.replace(/((?:(?:^|<br>)\s*[-•]\s+.+)+)/g, (match) => {
            const items = match
                .split(/<br>/)
                .filter(line => line.trim().match(/^[-•]\s+/))
                .map(line => `<li>${line.trim().replace(/^[-•]\s+/, '')}</li>`)
                .join('');
            return `<ul>${items}</ul>`;
        });

        // Numbered lists: lines starting with "1. ", "2. ", etc.
        html = html.replace(/((?:(?:^|<br>)\s*\d+\.\s+.+)+)/g, (match) => {
            const items = match
                .split(/<br>/)
                .filter(line => line.trim().match(/^\d+\.\s+/))
                .map(line => `<li>${line.trim().replace(/^\d+\.\s+/, '')}</li>`)
                .join('');
            return `<ol>${items}</ol>`;
        });

        return html;
    }

    // ---- Chat Helpers ----
    function appendMessage(text, sender) {
        // Remove typing indicator if present
        hideTypingIndicator();

        const msgDiv = document.createElement("div");
        msgDiv.className = `message ${sender}`;
        const p = document.createElement("p");

        if (sender === "bot") {
            p.innerHTML = renderMarkdownLite(text);
        } else {
            p.textContent = text;
        }

        msgDiv.appendChild(p);
        chatHistory.appendChild(msgDiv);
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    function showTypingIndicator() {
        // Only add if not already showing
        if (document.getElementById("typing-indicator")) return;
        const indicator = document.createElement("div");
        indicator.className = "typing-indicator visible";
        indicator.id = "typing-indicator";
        indicator.innerHTML = '<div class="dot"></div><div class="dot"></div><div class="dot"></div>';
        chatHistory.appendChild(indicator);
        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    function hideTypingIndicator() {
        const indicator = document.getElementById("typing-indicator");
        if (indicator) indicator.remove();
    }

    // ---- LOAD VIDEO ACTION ----
    loadBtn.addEventListener("click", async () => {
        if (!currentVideoUrl) return;

        loadBtn.disabled = true;
        loadBtn.textContent = "⏳ Loading...";
        loadBtn.classList.add("loading");
        statusText.textContent = "Processing transcript...";
        statusText.className = "status warning";
        videoTitle.className = "video-title";
        videoTitle.textContent = "";

        try {
            const response = await fetch(`${API_BASE_URL}/load`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ url: currentVideoUrl })
            });

            const data = await response.json();

            if (response.ok) {
                statusText.textContent = "✅ Ready!";
                statusText.className = "status success";
                
                // Show video title
                if (data.video_title) {
                    videoTitle.textContent = `📺 ${data.video_title}`;
                    videoTitle.classList.add("visible");
                }

                appendMessage(`Video loaded! **${data.chunks} chunks** indexed. Ask me anything about this video! 🎯`, "bot");
                
                // Enable inputs
                questionInput.disabled = false;
                sendBtn.disabled = false;
                questionInput.focus();
            } else {
                throw new Error(data.detail || "Failed to load video.");
            }
        } catch (error) {
            if (error.message.includes("Failed to fetch") || error.message.includes("NetworkError")) {
                statusText.textContent = "❌ Backend not running!";
                appendMessage("Cannot connect to the local server. Make sure you run `python server.py` in your terminal first!", "error");
            } else {
                statusText.textContent = "❌ Error";
                appendMessage(error.message, "error");
            }
            statusText.className = "status error";
        } finally {
            loadBtn.textContent = "🔄 Reload Video";
            loadBtn.classList.remove("loading");
            loadBtn.disabled = false;
        }
    });

    // ---- SEND QUESTION ACTION ----
    async function sendQuestion() {
        const question = questionInput.value.trim();
        if (!question || !currentVideoUrl) return;

        // Show user message
        appendMessage(question, "user");
        questionInput.value = "";
        
        // Disable inputs while waiting
        questionInput.disabled = true;
        sendBtn.disabled = true;
        sendBtn.textContent = "...";

        // Show typing indicator
        showTypingIndicator();

        try {
            const response = await fetch(`${API_BASE_URL}/ask`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ url: currentVideoUrl, question: question })
            });

            const data = await response.json();

            if (response.ok) {
                appendMessage(data.answer, "bot");
            } else {
                throw new Error(data.detail || "Failed to get answer.");
            }
        } catch (error) {
            hideTypingIndicator();
            if (error.message.includes("Failed to fetch")) {
                appendMessage("Lost connection to the backend server. Is it still running?", "error");
            } else {
                appendMessage(`Error: ${error.message}`, "error");
            }
        } finally {
            questionInput.disabled = false;
            sendBtn.disabled = false;
            sendBtn.textContent = "Send";
            questionInput.focus();
        }
    }

    sendBtn.addEventListener("click", sendQuestion);
    questionInput.addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
            sendQuestion();
        }
    });
});
