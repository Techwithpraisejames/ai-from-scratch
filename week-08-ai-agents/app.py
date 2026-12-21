"""A simple interface for the expense agent and its tool-call trace."""
import os

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

from agent import run_agent

load_dotenv()
st.set_page_config(page_title="Expense Agent", page_icon="💳")
st.title("Expense Agent")
st.caption("Review your expenses, compare spending and check your budget. All amounts are in NGN.")
st.caption("Available records: October 1–December 21, 2026. Each question is handled independently.")

if "messages" not in st.session_state:
    st.session_state.messages = []

if st.button("Clear chat"):
    st.session_state.messages = []


def show_trace(trace):
    with st.expander(f"Tool calls ({len(trace)})"):
        if not trace:
            st.caption("No tools were called.")
        for step, event in enumerate(trace, 1):
            st.markdown(f"**{step}. `{event['tool']}`**")
            st.code(event["arguments"], language="json")
            st.json(event["result"])


for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            show_trace(message["trace"])

if question := st.chat_input("How much did I spend on food in November 2026?"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        if not os.getenv("OPENAI_API_KEY"):
            st.error("Add OPENAI_API_KEY to your .env file and restart the app.")
        else:
            try:
                with st.spinner("Checking the ledger..."):
                    answer, trace = run_agent(
                        question, OpenAI(), os.getenv("OPENAI_MODEL", "gpt-6.2-sol")
                    )
            except Exception:
                st.error("The request failed. Check your API key, model access, and connection.")
            else:
                st.markdown(answer)
                show_trace(trace)
                st.session_state.messages.append({
                    "role": "assistant", "content": answer, "trace": trace
                })
