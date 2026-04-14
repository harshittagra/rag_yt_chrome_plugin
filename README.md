# 🎬 YouTube RAG Chrome Extension

A Chrome Extension that lets you **ask questions about any YouTube video** while watching it — powered by RAG (Retrieval-Augmented Generation).

![Chrome Extension](https://img.shields.io/badge/Chrome-Extension-green?logo=googlechrome) ![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python) ![FastAPI](https://img.shields.io/badge/FastAPI-Backend-teal?logo=fastapi)

## ✨ Features

- 🔍 **Ask anything** about the video you're watching
- 🧠 **RAG-powered** — answers come from the actual transcript, not hallucinations
- 🇮🇳 **Hindi + English** transcript support
- ⚡ **Smart caching** — load a video once, it's cached in Pinecone forever
- 🎨 **Premium dark UI** with glassmorphism and micro-animations
- 📊 **Performance logging** — see timing metrics in the terminal
- 📺 **Video title display** — shows what video is loaded

## 🏗️ Architecture

```
┌──────────────────────┐       ┌──────────────────────────┐
│   Chrome Extension   │──────▶│   FastAPI Backend (Local) │
│   (popup.html/js)    │◀──────│   localhost:8000          │
└──────────────────────┘       └──────────┬───────────────┘
                                          │
                          ┌───────────────┼───────────────┐
                          ▼               ▼               ▼
                    YouTube API     Pinecone DB      Groq LLM
                   (Transcript)    (Vectors)     (llama-3.1-8b)
```

## 🚀 Setup

### 1. Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/rag_yt_chrome_plugin.git
cd rag_yt_chrome_plugin/backend

python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure API Keys

Create a `.env` file in the `backend/` directory:

```env
GROQ_API_KEY=your_groq_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_INDEX_NAME=yt
```

- Get a free **Groq API key** at [console.groq.com](https://console.groq.com)
- Get a free **Pinecone API key** at [pinecone.io](https://www.pinecone.io/) — create an index named `yt` with **384 dimensions** and **cosine** metric

### 3. Start the Backend

```bash
cd backend
source venv/bin/activate
python server.py
```

Server runs at `http://127.0.0.1:8000`

### 4. Load the Chrome Extension

1. Open Chrome → `chrome://extensions/`
2. Enable **Developer mode** (top-right toggle)
3. Click **Load unpacked** → select the `extension/` folder
4. Pin the extension from the puzzle piece icon

### 5. Use It!

1. Go to any YouTube video
2. Click the extension icon
3. Click **Load Video**
4. Ask questions!

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| **Backend** | FastAPI + Uvicorn |
| **LLM** | Groq (llama-3.1-8b-instant) |
| **Embeddings** | HuggingFace (all-MiniLM-L6-v2) |
| **Vector DB** | Pinecone (free tier) |
| **Transcripts** | youtube-transcript-api |
| **Frontend** | Chrome Extension (Manifest V3) |

## 📁 Project Structure

```
rag_yt_chrome_plugin/
├── backend/
│   ├── server.py              # FastAPI server
│   ├── config.py              # Configuration & env vars
│   ├── transcript_loader.py   # YouTube transcript fetching
│   ├── pinecone_store.py      # Pinecone vector store
│   ├── rag_chain.py           # LLM chain with RAG
│   ├── utils.py               # URL parsing utilities
│   ├── requirements.txt       # Python dependencies
│   └── .env                   # API keys (not committed)
├── extension/
│   ├── manifest.json          # Chrome extension config
│   ├── popup.html             # Extension UI
│   ├── popup.js               # Extension logic
│   ├── styles.css             # Premium dark theme
│   └── icon.png               # Extension icon
└── .gitignore
```

## 📄 License

MIT
