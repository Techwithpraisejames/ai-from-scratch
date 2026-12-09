import os
import re
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from ingest import load_model
from rag import load_index, answer

load_dotenv()
st.set_page_config(page_title="Company Knowledge Assistant")
st.title("Company Knowledge Assistant")
st.caption("Ask about the fictional company handbook.")

@st.cache_resource
def resources():
    chunks, vectors = load_index()
    return load_model(), chunks, vectors

def format_passage(text):
    """Display retrieved Markdown as readable text without broken local links."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"(?<!\S)#{1,6}\s+", "", text)
    return text

try:
    model, chunks, vectors = resources()
except Exception as exc:
    st.error(f"Could not load index. Run python ingest.py first. {exc}")
    st.stop()

if not os.getenv("OPENAI_API_KEY") or not os.getenv("OPENAI_MODEL"):
    st.error("Set OPENAI_API_KEY and OPENAI_MODEL in .env.")
    st.stop()

st.caption(f"{len(set(c['source'] for c in chunks))} documents indexed")
if "messages" not in st.session_state:
    st.session_state.messages = []

def show(message):
    with st.chat_message(message["role"]):
        st.markdown(message["text"])
        if message.get("hits"):
            with st.expander("Retrieved passages"):
                for i, hit in enumerate(message["hits"], 1):
                    st.caption(f"[{i}] {hit['source']}")
                    st.markdown(format_passage(hit["text"]))

for message in st.session_state.messages:
    show(message)

if question := st.chat_input("Ask a question about company policies"):
    user = {"role": "user", "text": question}
    st.session_state.messages.append(user)
    show(user)
    try:
        with st.spinner("Searching the handbook..."):
            text, hits = answer(question, model, chunks, vectors, OpenAI(), os.environ["OPENAI_MODEL"])
        message = {"role": "assistant", "text": text, "hits": hits}
        st.session_state.messages.append(message)
        show(message)
    except Exception as exc:
        st.error(f"Could not answer: {exc}")
