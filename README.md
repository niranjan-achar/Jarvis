# 🤖 Jarvis – Enterprise AI Assistant

## Project Description

Jarvis is a self-hosted, LLM-powered enterprise AI assistant designed for SaaS product demonstrations. It combines semantic search capabilities with a locally-hosted large language model to provide contextual, intelligent responses to user queries. The system uses Pinecone as a vector database to store and retrieve enterprise knowledge embeddings, enabling accurate and relevant answers based on your organization's documentation. Built with FastAPI for the backend and Streamlit for the frontend, Jarvis demonstrates a production-ready RAG (Retrieval-Augmented Generation) architecture that runs entirely on local infrastructure. The assistant maintains professional response quality while ensuring data privacy by processing all queries through a self-hosted LLaMA model via Ollama.

---

## 🏗️ Architecture Overview

```
┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐     ┌─────────────────┐
│   Streamlit     │────▶│    FastAPI      │────▶│    Pinecone     │     │     Ollama      │
│   Frontend      │◀────│    Backend      │◀────│   Vector DB     │     │   (LLaMA 3)     │
│   (Chat UI)     │     │   (REST API)    │     │  (Embeddings)   │     │   (Local LLM)   │
└─────────────────┘     └────────┬────────┘     └─────────────────┘     └─────────────────┘
                                 │                                               ▲
                                 └───────────────────────────────────────────────┘
```

**Flow:**
1. User submits question via Streamlit UI
2. FastAPI backend embeds the query using SentenceTransformers
3. Pinecone returns top 2 semantically similar knowledge entries
4. Context + query sent to Ollama LLaMA 3 model
5. Generated response returned to user

---

## ⚙️ Prerequisites

- Python 3.9+
- Pinecone account (free tier works)
- Ollama installed locally

---

## 🚀 Setup Instructions

### Step 1: Clone and Install Dependencies

```bash
cd jarvis-ai
pip install -r requirements.txt
```

### Step 2: Configure Environment Variables

Create a `.env` file in the project root:

```env
PINECONE_API_KEY=your_pinecone_api_key_here
```

### Step 3: Set Up Pinecone Index

1. Go to [Pinecone Console](https://app.pinecone.io/)
2. Create a new project (if needed)
3. The `ingest.py` script will auto-create the index named `jarvis-knowledge`
4. Settings:
   - **Dimensions:** 384
   - **Metric:** Cosine
   - **Cloud:** AWS
   - **Region:** us-east-1

### Step 4: Install and Run Ollama

**Windows:**
1. Download from [ollama.com](https://ollama.com/download)
2. Install and run the application
3. Pull the LLaMA 3 model:

```bash
ollama pull llama3
```

4. Verify Ollama is running:

```bash
ollama list
```

**macOS/Linux:**
```bash
curl -fsSL https://ollama.com/install.sh | sh
ollama pull llama3
ollama serve
```

---

## ▶️ Running the System

### Terminal 1: Ingest Knowledge Base

```bash
python ingest.py
```

Expected output:
```
==================================================
Jarvis Knowledge Ingestion Pipeline
==================================================
Loading embedding model...
Model loaded: all-MiniLM-L6-v2
Connecting to Pinecone...
Index 'jarvis-knowledge' already exists.
Embedding knowledge entries...
  ✓ Embedded: kb-001 (pricing)
  ✓ Embedded: kb-002 (support)
  ...
Ingestion complete! Knowledge base is ready.
==================================================
```

### Terminal 2: Start Backend Server

```bash
uvicorn backend:app --reload
```

Backend runs at: `http://localhost:8000`

API docs available at: `http://localhost:8000/docs`

### Terminal 3: Launch Frontend

```bash
streamlit run frontend.py
```

Frontend opens at: `http://localhost:8501`

---

## 📁 Project Structure

```
jarvis-ai/
├── ingest.py          # Knowledge ingestion to Pinecone
├── backend.py         # FastAPI REST API server
├── frontend.py        # Streamlit chat interface
├── requirements.txt   # Python dependencies
├── .env               # Environment variables (create this)
└── README.md          # Documentation
```

---

## 🧪 Test Queries

Try these questions to test the system:

1. "What are your pricing plans?"
2. "How do I reset my password?"
3. "What integrations do you support?"
4. "Is my data secure?"
5. "What is your refund policy?"
6. "How do I invite team members?"

---

## 🔧 API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Health check |
| `/health` | GET | Detailed system status |
| `/chat` | POST | Submit chat query |

### Chat Request Example

```bash
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"query": "What are your pricing plans?"}'
```

---

## 🐛 Troubleshooting

### Ollama Connection Error
```
Ensure Ollama is running: ollama serve
Verify model is pulled: ollama list
```

### Pinecone Authentication Error
```
Check PINECONE_API_KEY in .env file
Verify API key at app.pinecone.io
```

### Slow First Response
```
First query loads models into memory (~10-30 seconds)
Subsequent queries are much faster
```

---

## 📝 License

MIT License - Free for educational and demonstration purposes.
