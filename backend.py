"""
backend.py - FastAPI Backend Service
Handles chat requests, vector search, and LLM integration.
"""

import os
from typing import Optional

import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pinecone import Pinecone
from pydantic import BaseModel
from sentence_transformers import SentenceTransformer

# Load environment variables
load_dotenv()

# Configuration
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = "jarvis-knowledge"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
OLLAMA_URL = "http://localhost:11434/api/generate"
LLM_MODEL = "llama3"
TOP_K_RESULTS = 2

# Initialize FastAPI app
app = FastAPI(
    title="Jarvis AI Backend",
    description="Enterprise AI Assistant API",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances (loaded on startup)
embedding_model = None
pinecone_index = None


class ChatRequest(BaseModel):
    """Chat request schema."""
    query: str


class ChatResponse(BaseModel):
    """Chat response schema."""
    answer: str
    sources: list
    context_used: bool


@app.on_event("startup")
async def startup_event():
    """Initialize models and connections on startup."""
    global embedding_model, pinecone_index
    
    print("Loading embedding model...")
    embedding_model = SentenceTransformer(EMBEDDING_MODEL)
    
    print("Connecting to Pinecone...")
    pc = Pinecone(api_key=PINECONE_API_KEY)
    pinecone_index = pc.Index(PINECONE_INDEX_NAME)
    
    print("Backend initialized successfully!")


def search_knowledge(query: str) -> list:
    """Search Pinecone for relevant knowledge."""
    # Embed the query
    query_embedding = embedding_model.encode(query).tolist()
    
    # Search Pinecone
    results = pinecone_index.query(
        vector=query_embedding,
        top_k=TOP_K_RESULTS,
        include_metadata=True
    )
    
    # Extract relevant matches
    matches = []
    for match in results.matches:
        if match.score > 0.3:  # Relevance threshold
            matches.append({
                "text": match.metadata.get("text", ""),
                "category": match.metadata.get("category", ""),
                "score": round(match.score, 3)
            })
    
    return matches


def build_prompt(query: str, context: list) -> str:
    """Build the prompt for the LLM."""
    if context:
        context_text = "\n\n".join([f"- {item['text']}" for item in context])
        prompt = f"""You are Jarvis, a professional enterprise AI assistant. Answer the user's question based on the provided context. Be concise, helpful, and professional.

CONTEXT:
{context_text}

USER QUESTION: {query}

INSTRUCTIONS:
- Use the context above to answer the question accurately
- If the context doesn't fully answer the question, supplement with general knowledge
- Keep responses clear and professional
- If you're unsure, acknowledge it

ANSWER:"""
    else:
        prompt = f"""You are Jarvis, a professional enterprise AI assistant. Answer the user's question helpfully and professionally.

USER QUESTION: {query}

INSTRUCTIONS:
- Provide a helpful, accurate response
- Be concise and professional
- If you're unsure about something, acknowledge it

ANSWER:"""
    
    return prompt


def call_ollama(prompt: str) -> str:
    """Call Ollama API to generate response."""
    payload = {
        "model": LLM_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.7,
            "top_p": 0.9,
            "num_predict": 500
        }
    }
    
    try:
        response = requests.post(OLLAMA_URL, json=payload, timeout=60)
        response.raise_for_status()
        return response.json().get("response", "").strip()
    except requests.exceptions.ConnectionError:
        raise HTTPException(
            status_code=503,
            detail="Ollama service unavailable. Ensure Ollama is running with 'ollama serve'"
        )
    except requests.exceptions.Timeout:
        raise HTTPException(
            status_code=504,
            detail="LLM request timed out. Please try again."
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"LLM error: {str(e)}"
        )


@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "online", "service": "Jarvis AI Backend"}


@app.get("/health")
async def health_check():
    """Detailed health check."""
    ollama_status = "unknown"
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=5)
        ollama_status = "online" if response.status_code == 200 else "error"
    except:
        ollama_status = "offline"
    
    return {
        "status": "healthy",
        "embedding_model": EMBEDDING_MODEL,
        "llm_model": LLM_MODEL,
        "ollama_status": ollama_status,
        "pinecone_index": PINECONE_INDEX_NAME
    }


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint."""
    query = request.query.strip()
    
    if not query:
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    # Search for relevant knowledge
    context = search_knowledge(query)
    context_used = len(context) > 0
    
    # Build prompt and get LLM response
    prompt = build_prompt(query, context)
    answer = call_ollama(prompt)
    
    # Extract source categories
    sources = [item["category"] for item in context] if context else []
    
    return ChatResponse(
        answer=answer,
        sources=sources,
        context_used=context_used
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
