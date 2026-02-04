"""
frontend.py - Streamlit Chat Interface
Simple, clean chatbot UI for Jarvis AI Assistant.
"""

import requests
import streamlit as st

# Configuration
BACKEND_URL = "http://localhost:8000"

# Page configuration
st.set_page_config(
    page_title="Jarvis – Enterprise AI Assistant",
    page_icon="🤖",
    layout="centered"
)

# Custom CSS for clean UI
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 1rem 0;
        border-bottom: 2px solid #4A90A4;
        margin-bottom: 2rem;
    }
    .main-header h1 {
        color: #2C3E50;
        margin-bottom: 0.5rem;
    }
    .main-header p {
        color: #7F8C8D;
        font-size: 1rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 1rem;
    }
    .user-message {
        background-color: #E8F4F8;
        border-left: 4px solid #4A90A4;
    }
    .assistant-message {
        background-color: #F8F9FA;
        border-left: 4px solid #27AE60;
    }
    .source-tag {
        display: inline-block;
        background-color: #EBF5FB;
        color: #2980B9;
        padding: 0.2rem 0.5rem;
        border-radius: 4px;
        font-size: 0.8rem;
        margin-right: 0.5rem;
    }
    .status-indicator {
        font-size: 0.85rem;
        padding: 0.5rem;
        border-radius: 5px;
        margin-bottom: 1rem;
    }
    .status-online {
        background-color: #D5F4E6;
        color: #27AE60;
    }
    .status-offline {
        background-color: #FADBD8;
        color: #E74C3C;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🤖 Jarvis</h1>
    <p>Enterprise AI Assistant</p>
</div>
""", unsafe_allow_html=True)


def check_backend_status():
    """Check if backend is available."""
    try:
        response = requests.get(f"{BACKEND_URL}/health", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None


def send_query(query: str):
    """Send query to backend and get response."""
    try:
        response = requests.post(
            f"{BACKEND_URL}/chat",
            json={"query": query},
            timeout=120
        )
        if response.status_code == 200:
            return response.json()
        else:
            error_detail = response.json().get("detail", "Unknown error")
            return {"error": error_detail}
    except requests.exceptions.ConnectionError:
        return {"error": "Cannot connect to backend. Ensure the server is running."}
    except requests.exceptions.Timeout:
        return {"error": "Request timed out. The LLM may be processing a complex query."}
    except Exception as e:
        return {"error": str(e)}


# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Sidebar with status
with st.sidebar:
    st.header("⚙️ System Status")
    
    status = check_backend_status()
    if status:
        st.markdown('<div class="status-indicator status-online">✅ Backend Online</div>', unsafe_allow_html=True)
        st.write(f"**LLM Model:** {status.get('llm_model', 'N/A')}")
        st.write(f"**Ollama:** {status.get('ollama_status', 'N/A')}")
        st.write(f"**Embeddings:** {status.get('embedding_model', 'N/A')}")
    else:
        st.markdown('<div class="status-indicator status-offline">❌ Backend Offline</div>', unsafe_allow_html=True)
        st.write("Start the backend with:")
        st.code("uvicorn backend:app --reload")
    
    st.divider()
    
    # st.header("📖 Quick Help")
    # st.write("Ask questions about:")
    # st.write("• Pricing & subscriptions")
    # st.write("• Password reset")
    # st.write("• Integrations & API")
    # st.write("• Security & compliance")
    # st.write("• Billing & refunds")
    # st.write("• Team management")
    
    st.divider()
    
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()

# Display chat history
for message in st.session_state.messages:
    if message["role"] == "user":
        st.markdown(f"""
        <div class="chat-message user-message">
            <strong>You:</strong><br>{message["content"]}
        </div>
        """, unsafe_allow_html=True)
    else:
        sources_html = ""
        if message.get("sources"):
            sources_html = "<br><br><strong>Sources:</strong> "
            sources_html += " ".join([f'<span class="source-tag">{s}</span>' for s in message["sources"]])
        
        st.markdown(f"""
        <div class="chat-message assistant-message">
            <strong>Jarvis:</strong><br>{message["content"]}{sources_html}
        </div>
        """, unsafe_allow_html=True)

# Chat input
st.divider()
col1, col2 = st.columns([5, 1])

with col1:
    user_input = st.text_input(
        "Your question:",
        placeholder="Ask me anything about our services...",
        key="user_input",
        label_visibility="collapsed"
    )

with col2:
    ask_button = st.button("Ask 🚀", type="primary", use_container_width=True)

# Handle submission
if ask_button and user_input:
    # Add user message to history
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })
    
    # Show spinner while processing
    with st.spinner("Thinking..."):
        response = send_query(user_input)
    
    if "error" in response:
        st.error(f"Error: {response['error']}")
    else:
        # Add assistant response to history
        st.session_state.messages.append({
            "role": "assistant",
            "content": response["answer"],
            "sources": response.get("sources", [])
        })
    
    # Rerun to update chat display
    st.rerun()

# Footer
st.markdown("---")
st.markdown(
    "<center><small>Jarvis AI Assistant • Powered by LLaMA & Pinecone</small></center>",
    unsafe_allow_html=True
)
