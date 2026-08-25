"""
Streamlit UI for Dell Laptop Troubleshooting Assistant
Run with: streamlit run app.py
"""

import os
import streamlit as st
from load_docs import prepare_documents, LAPTOP_MODELS
from rag_pipeline import initialize_rag_system, RELEVANCE_THRESHOLD, TOP_K


# Page configuration
st.set_page_config(
    page_title="Dell Laptop Troubleshooting Assistant",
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
    .safety-safe {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
        padding: 10px 12px;
        margin: 8px 0;
        border-radius: 4px;
    }
    .safety-caution {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 10px 12px;
        margin: 8px 0;
        border-radius: 4px;
    }
    .safety-contact {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
        padding: 10px 12px;
        margin: 8px 0;
        border-radius: 4px;
    }
    </style>
""", unsafe_allow_html=True)


SAFETY_BOX = {
    "safe": ("safety-safe", "Safe to try the steps below from the official manual."),
    "caution": ("safety-caution", "Caution: follow the manual steps carefully. Stop if anything looks unsafe."),
    "contact-support": ("safety-contact", "Contact Dell Support — do not attempt this yourself."),
}


def _turns_newest_first(chat_history):
    """Group each question with the answer below it, newest pair first."""
    turns = []
    i = 0
    while i < len(chat_history):
        msg = chat_history[i]
        if msg["role"] == "user":
            assistant = None
            if i + 1 < len(chat_history) and chat_history[i + 1]["role"] == "assistant":
                assistant = chat_history[i + 1]
                i += 2
            else:
                i += 1
            turns.append((msg, assistant))
        else:
            turns.append((None, msg))
            i += 1
    turns.reverse()
    return turns


def _history_for_llm(chat_history):
    """Last two completed Q/A turns, for multi-turn conversational memory."""
    pairs = []
    pending_q = None
    for message in chat_history:
        if message["role"] == "user":
            pending_q = message["content"]
        elif message["role"] == "assistant" and pending_q:
            answer = message["content"].get("answer", "") if isinstance(message["content"], dict) else str(message["content"])
            pairs.append({"question": pending_q, "answer": answer})
            pending_q = None
    return pairs[-2:]


def render_safety(level):
    css_class, text = SAFETY_BOX.get(level, SAFETY_BOX["caution"])
    label = level.replace("-", " ").title()
    st.markdown(
        f"<div class='{css_class}'><strong>Safety: {label}.</strong> {text}</div>",
        unsafe_allow_html=True,
    )


def render_assistant_result(result):
    st.markdown("**Answer:**")
    st.markdown(result["answer"])
    render_safety(result.get("safety_level", "safe"))
    score = result.get("confidence_score")
    if score is not None:
        st.caption(
            f"Best match score: {score:.3f}  |  threshold: {RELEVANCE_THRESHOLD}  |  top_k: {TOP_K}"
        )
    if result.get("sources"):
        st.markdown("---")
        st.markdown(f"**Sources ({result['num_sources']}):**")
        for source in result["sources"]:
            st.markdown(f"<div class='source-box'>{source}</div>", unsafe_allow_html=True)
    retrieval_log = result.get("retrieval_log") or {}
    if retrieval_log.get("retrieved"):
        with st.expander("Retrieval log"):
            st.json(retrieval_log)
    st.markdown("""
    <div class='warning-box'>
    <strong>Important:</strong> Grounded in official Dell manuals for this PoC.
    For complex or safety-sensitive issues, contact Dell Support at dell.com/support.
    </div>
    """, unsafe_allow_html=True)


@st.cache_resource(show_spinner=False)
def load_rag_instance():
    """Load and cache RAG instance so vector DB is preserved across page reloads."""
    chunks = prepare_documents()
    return initialize_rag_system(chunks, use_saved_db=True)


# Sidebar
with st.sidebar:
    st.markdown("## Assistant Settings")
    st.markdown("---")

    selected_model = st.selectbox(
        "Laptop model",
        LAPTOP_MODELS,
        index=0,
        help="Retrieval is filtered so only this model's manual is searched.",
    )

    st.markdown("---")

    st.markdown("""
    ### About This Tool
    This is a **RAG system** for Dell laptop troubleshooting.

    **Supported models:**
    - Dell XPS 13 9350
    - Dell Inspiron 15 3520

    **What it can help with:**
    - WiFi connectivity issues
    - Battery & charging problems
    - Display/screen troubleshooting
    - Audio & microphone issues

    **What it's NOT for:**
    - Hardware repairs or upgrades
    - OS installation/modification
    - Advanced technical support
    - Physical damage assessment

    ### How It Works
    1. Select your laptop model
    2. Describe your problem in natural language
    3. The system searches that model's official manual
    4. You get step-by-step guidance with citations

    ### Technology Stack
    - **LLM:** Ollama (Qwen 2.5 3B)
    - **Embeddings:** Ollama (nomic-embed-text)
    - **Vector DB:** NumPy Matrix (Pre-normalized Cosine Sim)
    - **Framework:** Pure Python (No LangChain / Chroma)
    - **UI:** Streamlit

    ### Important Notice
    Grounded in official Dell Owner's / Service manuals.

    For real issues, also consult:
    - Official Dell Support: dell.com/support
    - Your device manual
    - Authorized Dell service centers
    """)

    st.markdown("---")

    if st.button("Clear Cache & Rebuild Index", key="reinit"):
        # Delete persisted files so the next load cannot reuse a stale index.
        persist_dir = "./chroma_db"
        if os.path.isdir(persist_dir):
            for name in ("vectors.npy", "docs.json", "index_meta.json", "vector_store.pkl"):
                path = os.path.join(persist_dir, name)
                if os.path.isfile(path):
                    os.remove(path)
        st.cache_resource.clear()
        if "chat_history" in st.session_state:
            st.session_state.chat_history = []
        st.success("Index deleted. Rebuilding on reload...")
        st.rerun()


# Main content
st.title("Dell Laptop Troubleshooting Assistant")
st.markdown("**Powered by Naive RAG + Ollama + Fast NumPy Matrix Search**")
st.markdown("---")

with st.spinner("Loading RAG system..."):
    try:
        rag = load_rag_instance()
    except Exception as e:
        st.error(f"Error initializing system: {e}")
        st.stop()

# Apply the selected model on every rerun so retrieval stays filtered
rag.build_qa_chain(model_filter=selected_model)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.markdown(f"### Describe your problem ({selected_model}):")

user_question = st.text_area(
    "What issue are you experiencing with your Dell laptop?",
    placeholder="Example: My WiFi isn't showing any networks, or my battery isn't charging...",
    height=100,
    label_visibility="collapsed"
)

col1, col2, col3 = st.columns([1, 1, 2])
with col1:
    submit_button = st.button("Get Help", type="primary", use_container_width=True)
with col2:
    clear_button = st.button("Clear", use_container_width=True)

if clear_button:
    st.session_state.chat_history = []
    st.rerun()

if submit_button and user_question:
    history_for_llm = _history_for_llm(st.session_state.chat_history)

    with st.spinner("Searching documentation..."):
        try:
            prepared = rag.prepare_answer(user_question, chat_history=history_for_llm)
        except Exception as e:
            st.error(f"Error processing query: {e}")
            st.stop()

    if prepared["refused"]:
        full_answer = prepared["answer"]
    else:
        with st.chat_message("assistant"):
            st.markdown("**Answer:**")
            placeholder = st.empty()
            full_answer = ""
            try:
                for token in rag.stream_tokens(prepared["prompt"]):
                    full_answer += token
                    placeholder.markdown(full_answer)
            except Exception as e:
                st.error(f"Error generating answer: {e}")
                st.stop()

    st.session_state.chat_history.append({
        "role": "user",
        "content": user_question,
        "model": selected_model,
    })
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": {
            "answer": full_answer,
            "sources": prepared["sources"],
            "num_sources": prepared["num_sources"],
            "safety_level": prepared["safety_level"],
            "confidence_score": prepared.get("confidence_score"),
            "retrieval_log": prepared.get("retrieval_log"),
            "model": selected_model,
        }
    })
    st.rerun()

if st.session_state.chat_history:
    st.markdown("---")
    st.markdown("### Conversation")

    # Newest Q&A first. Do not use reversed(history[::-1]) — that double-reverses
    # back to oldest-first. Reverse whole turns so the answer stays under its question.
    for user_msg, assistant_msg in _turns_newest_first(st.session_state.chat_history):
        if user_msg:
            with st.chat_message("user"):
                model_note = user_msg.get("model")
                prefix = f"**Q ({model_note}):**" if model_note else "**Q:**"
                st.markdown(f"{prefix} {user_msg['content']}")
        if assistant_msg:
            with st.chat_message("assistant"):
                render_assistant_result(assistant_msg["content"])
        st.markdown("---")


st.markdown("""
---
### About This Project
This is a **proof-of-concept Naive RAG system** demonstrating:
- Fast multi-threaded document embedding
- Pre-normalized NumPy matrix cosine similarity search
- Model-filtered retrieval (XPS 13 9350 vs Inspiron 15 3520)
- Grounded LLM responses with citations and a safety layer
- Pure Python execution (No LangChain/Chroma overhead)

**Limitations:**
- Covers WiFi, battery, display, and audio for two Dell models
- Ollama must be running locally
""")
