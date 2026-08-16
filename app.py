"""
Streamlit UI for Dell XPS 13 Troubleshooting Assistant
Run with: streamlit run app.py
"""

import streamlit as st
from load_docs import prepare_documents
from rag_pipeline import initialize_rag_system
import os


# Page configuration
st.set_page_config(
    page_title="Dell XPS Troubleshooting Assistant",
    page_icon="🔧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        background-color: #f5f5f5;
    }
    .stTabs [data-baseweb="tab-list"] button {
        font-size: 16px;
    }
    .source-box {
        background-color: #e8f4f8;
        border-left: 4px solid #2196F3;
        padding: 12px;
        margin: 8px 0;
        border-radius: 4px;
    }
    .answer-box {
        background-color: #f9f9f9;
        border: 1px solid #ddd;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 12px;
        margin: 8px 0;
        border-radius: 4px;
    }
    </style>
""", unsafe_allow_html=True)


@st.cache_resource(show_spinner=False)
def load_rag_instance():
    """Load and cache RAG instance so vector DB is preserved across page reloads."""
    chunks = prepare_documents()
    return initialize_rag_system(chunks, use_saved_db=True)


# Sidebar
with st.sidebar:
    st.markdown("## 🛠️ Assistant Settings")
    st.markdown("---")

    st.markdown("""
    ### About This Tool
    This is a **Fast RAG System** for Dell laptop troubleshooting.

    **What it can help with:**
    - WiFi connectivity issues
    - Battery & charging problems
    - Display/screen troubleshooting
    - Audio & microphone issues
    - Basic maintenance

    **What it's NOT for:**
    - Hardware repairs or upgrades
    - OS installation/modification
    - Advanced technical support
    - Physical damage assessment

    ### How It Works
    1. You describe your problem in natural language
    2. The system searches official documentation (vector matrix)
    3. You get step-by-step troubleshooting guidance
    4. Every answer cites its source

    ### Technology Stack
    - **LLM:** Ollama (Qwen 2.5 3B)
    - **Embeddings:** Ollama (nomic-embed-text)
    - **Vector DB:** NumPy Matrix (Pre-normalized Cosine Sim)
    - **Framework:** Pure Python (No LangChain / Chroma)
    - **UI:** Streamlit

    ### ⚠️ Important Notice
    This is a **proof-of-concept using synthetic documentation**.

    For real Dell XPS issues, always consult:
    - Official Dell Support: dell.com/support
    - Your device manual
    - Authorized Dell service centers
    """)

    st.markdown("---")

    # Reinitialize button
    if st.button("🔄 Clear Cache & Rebuild Index", key="reinit"):
        st.cache_resource.clear()
        if "chat_history" in st.session_state:
            st.session_state.chat_history = []
        st.success("Cache cleared! Reloading...")
        st.rerun()


# Main content
st.title("🔧 Dell XPS 13 Troubleshooting Assistant")
st.markdown("**Powered by Naive RAG + Ollama + Fast NumPy Matrix Search**")
st.markdown("---")

# Initialize RAG system with fast caching
with st.spinner("🚀 Loading RAG system..."):
    try:
        rag = load_rag_instance()
    except Exception as e:
        st.error(f"Error initializing system: {e}")
        st.stop()

# Initialize session state for chat history
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Main chat interface
st.markdown("### Describe your problem:")

# User input
user_question = st.text_area(
    "What issue are you experiencing with your Dell laptop?",
    placeholder="Example: My WiFi isn't showing any networks, or my battery isn't charging...",
    height=100,
    label_visibility="collapsed"
)

# Submit button
col1, col2, col3 = st.columns([1, 1, 2])
with col1:
    submit_button = st.button("🔍 Get Help", type="primary", use_container_width=True)
with col2:
    clear_button = st.button("🗑️ Clear", use_container_width=True)

if clear_button:
    st.session_state.chat_history = []
    st.rerun()

# Process query
if submit_button and user_question:
    # Add user message first
    st.session_state.chat_history.append({
        "role": "user",
        "content": user_question
    })

    # Retrieval step (fast — just embedding + numpy search)
    with st.spinner("🔍 Searching documentation..."):
        try:
            result = rag.answer_question(user_question, stream=True)
        except Exception as e:
            st.error(f"Error processing query: {e}")
            st.stop()

    # Stream the answer token-by-token (user sees text appearing immediately)
    with st.chat_message("assistant"):
        st.markdown("**Answer:**")
        full_answer = st.write_stream(result["answer_stream"])

        if result.get("sources"):
            st.markdown("---")
            st.markdown(f"**📄 Sources ({result['num_sources']}):**")
            for source in result["sources"]:
                st.markdown(f"<div class='source-box'>{source}</div>", unsafe_allow_html=True)

        st.markdown("""
        <div class='warning-box'>
        <strong>⚠️ Important:</strong> This is a PoC system using synthetic documentation.
        For complex issues, contact Dell Support at dell.com/support
        </div>
        """, unsafe_allow_html=True)

    # Store completed answer in history for persistence across reruns
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": {
            "answer": full_answer,
            "sources": result["sources"],
            "num_sources": result["num_sources"],
        }
    })
    st.rerun()

# Display chat history
if st.session_state.chat_history:
    st.markdown("---")
    st.markdown("### Conversation History")

    for message in st.session_state.chat_history:
        if message["role"] == "user":
            with st.chat_message("user"):
                st.markdown(f"**Q:** {message['content']}")
        else:
            with st.chat_message("assistant"):
                result = message["content"]

                # Display answer
                st.markdown(f"**Answer:**")
                st.markdown(result["answer"], unsafe_allow_html=True)

                # Display sources
                if result.get("sources"):
                    st.markdown("---")
                    st.markdown(f"**📄 Sources ({result['num_sources']}):**")
                    for source in result["sources"]:
                        st.markdown(f"<div class='source-box'>{source}</div>", unsafe_allow_html=True)

                # Display warning
                st.markdown("""
                <div class='warning-box'>
                <strong>⚠️ Important:</strong> This is a PoC system using synthetic documentation.
                For complex issues, contact Dell Support at dell.com/support
                </div>
                """, unsafe_allow_html=True)

        st.markdown("---")


# Footer
st.markdown("""
---
### About This Project
This is an **optimized proof-of-concept Naive RAG system** demonstrating:
- Fast multi-threaded document embedding
- Pre-normalized NumPy matrix cosine similarity search
- Grounded LLM responses with citations
- Pure Python execution (No LangChain/Chroma overhead)

**Limitations:**
- Uses synthetic documentation (not real Dell manuals)
- Ollama must be running locally
""")
