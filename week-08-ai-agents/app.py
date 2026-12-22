"""A compact expense dashboard, chat and optional voice input."""
import hashlib
import os
from datetime import date
from decimal import Decimal

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

from agent import run_agent
from expense_tools import DATA, CATEGORIES, ExpenseStore
from voice import transcribe_audio, voice_ready

load_dotenv()
st.set_page_config(page_title="Expense Tracker", page_icon="💳", layout="wide",
                   initial_sidebar_state="collapsed")

# Limit cosmetic overrides to the page framing; native widgets remain accessible.
st.markdown("""
<style>
.block-container { max-width: 1040px; padding-top: 2rem; padding-bottom: 2rem; }
[data-testid="stMetric"] { background: #FFFFFF; border: 1px solid #E5E1E5;
  border-radius: 12px; padding: 0.85rem 1rem; }
[data-testid="stMetricValue"] { font-size: clamp(1.5rem, 3vw, 2rem); }
h1 { font-size: 2rem !important; letter-spacing: -0.04em; }
h2, h3 { letter-spacing: -0.025em; }
</style>
""", unsafe_allow_html=True)

header, controls = st.columns([3, 1], vertical_alignment="center")
with header:
    st.title("Expense Tracker")
with controls:
    workspace = st.selectbox("Workspace", ["Demo", "My expenses"])

is_demo = workspace == "Demo"
store = ExpenseStore(DATA / ("demo-usd.sqlite3" if is_demo else "personal-usd.sqlite3"),
                     seed_demo=is_demo)
history_key = f"history_{workspace}"
voice_key = f"voice_version_{workspace}"
if history_key not in st.session_state:
    st.session_state[history_key] = []
if voice_key not in st.session_state:
    st.session_state[voice_key] = 0
messages = st.session_state[history_key]

nav, period = st.columns([3, 1], vertical_alignment="center")
with nav:
    page = st.segmented_control("View", ["Chat", "Overview", "Transactions"],
                               default="Chat", selection_mode="single",
                               label_visibility="collapsed", key="navigation") or "Chat"
current_month = date.today().strftime("%Y-%m")
months = sorted(set(store.available_months() + [current_month]), reverse=True)
with period:
    month = st.selectbox("Report month", months, key=f"month_{workspace}",
                         format_func=lambda value: date.fromisoformat(value + "-01").strftime("%b %Y"))


def money(amount):
    return f"${Decimal(amount):,.2f}"


summary = store.get_spending_summary(month, None)
budgets = store.get_budget_status(month, None)["categories"]
transactions = store.get_transactions(month, None)["transactions"]

spent, count, over = st.columns(3)
spent.metric("Total spending", money(summary["total_usd"]))
count.metric("Transactions", summary["transaction_count"])
over.metric("Over-budget categories", sum(Decimal(row["remaining_usd"]) < 0 for row in budgets))


def show_trace(trace):
    if not trace:
        return
    with st.expander(f"View tool calls ({len(trace)})"):
        for step, event in enumerate(trace, 1):
            st.markdown(f"**{step}. `{event['tool']}`**")
            if event.get("reused"):
                st.caption("Result reused; no duplicate write.")
            st.code(event["arguments"], language="json")
            st.json(event["result"])


def show_message(message):
    """Render a conversation turn and keep implementation details optional."""
    avatar = ":material/receipt_long:" if message["role"] == "assistant" else None
    with st.chat_message(message["role"], avatar=avatar):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            show_trace(message.get("trace", []))


def submit_message(question):
    """Text and voice share this exact agent path."""
    history = list(messages)
    messages.append({"role": "user", "content": question})
    if not os.getenv("OPENAI_API_KEY"):
        answer, trace = "Add your OpenAI API key to the .env file and restart the app.", []
    else:
        try:
            with st.spinner("Working on it..."):
                answer, trace = run_agent(
                    question, OpenAI(), os.getenv("OPENAI_MODEL", "gpt-6.2-sol"),
                    store, history,
                )
        except Exception:
            answer, trace = "I couldn't complete that request. Check your API key and connection.", []
    messages.append({"role": "assistant", "content": answer, "trace": trace})
    # Refresh the summary after a completed database write.
    st.rerun()


if page == "Overview":
    left, right = st.columns([1, 1], gap="large")
    with left:
        st.subheader("Spending by category")
        if summary["by_category_usd"]:
            ranked = sorted(summary["by_category_usd"].items(), key=lambda item: Decimal(item[1]), reverse=True)
            st.bar_chart({"Category": [category.title() for category, _ in ranked],
                          "USD": [float(amount) for _, amount in ranked]},
                         x="Category", y="USD", horizontal=True, color="#292329", height=270)
        else:
            st.info("No expenses recorded for this month.")
    with right:
        st.subheader("Monthly budgets")
        if budgets:
            st.dataframe([
                {"Category": row["category"].title(), "Spent": money(row["spent_usd"]),
                 "Budget": money(row["budget_usd"]),
                 "Balance": ("−" if Decimal(row["remaining_usd"]) < 0 else "") +
                 money(abs(Decimal(row["remaining_usd"])))}
                for row in budgets
            ], hide_index=True, width="stretch")
            st.caption("Negative balance means spending has exceeded the budget.")
        else:
            st.info("No budgets set for this month.")

elif page == "Transactions":
    st.subheader("Transactions")
    category = st.selectbox("Category", ["All"] + [item.title() for item in CATEGORIES])
    rows = transactions if category == "All" else [
        row for row in transactions if row["category"] == category.lower()
    ]
    if rows:
        st.dataframe([{"Date": row["date"], "Category": row["category"].title(),
                       "Description": row["description"], "Amount": money(row["amount_usd"])}
                      for row in rows], hide_index=True, width="stretch")
    else:
        st.info("No matching transactions.")

else:
    st.subheader("What did you spend today?")
    # Nest the input so Streamlit renders it right below the heading, not
    # in a pinned footer or an empty conversation panel.
    with st.container():
        if question := st.chat_input("Type an expense or ask about your spending...",
                                     key=f"message_{workspace}"):
            submit_message(question)
        if not messages:
            st.caption('Try: “I spent $12 on lunch today.”')

    # A recorded clip is never sent directly to the agent: review the transcript first.
    with st.expander("Use your voice", icon=":material/mic:"):
        st.caption("Powered by VoxNexus · Local English speech recognition")
        if not voice_ready():
            st.caption("Install the optional voice requirements and download the VoxNexus model. See the README.")
        else:
            version = st.session_state[voice_key]
            transcript_key = f"transcript_{workspace}_{version}"
            processed_key = f"processed_audio_{workspace}_{version}"
            error_key = f"voice_error_{workspace}_{version}"
            recording = st.audio_input(
                "Record a message", sample_rate=16000, key=f"audio_{workspace}_{version}",
            )
            if recording is None:
                # Clearing a clip also clears its draft and retry state.
                for key in (transcript_key, processed_key, error_key):
                    st.session_state.pop(key, None)
            else:
                audio_bytes = recording.getvalue()
                fingerprint = hashlib.sha256(audio_bytes).hexdigest()
                # A completed recording triggers a rerun. Decode it once, not
                # again on every edit or unrelated widget interaction.
                if st.session_state.get(processed_key) != fingerprint:
                    st.session_state[processed_key] = fingerprint
                    st.session_state.pop(transcript_key, None)
                    st.session_state.pop(error_key, None)
                    try:
                        with st.spinner("Transcribing your recording..."):
                            st.session_state[transcript_key] = transcribe_audio(audio_bytes)
                    except ValueError as error:
                        st.session_state[error_key] = str(error)
                    except Exception:
                        st.session_state[error_key] = (
                            "Couldn't transcribe the recording. Check the local model setup and try again."
                        )
                if error_key in st.session_state:
                    st.error(st.session_state[error_key])
                    st.button(
                        "Retry transcription", key=f"retry_{workspace}_{version}",
                        on_click=lambda: st.session_state.pop(processed_key, None),
                    )
            if transcript_key in st.session_state:
                spoken = st.text_area("Review your message", key=transcript_key,
                                      help="Check the amounts and edit the text before sending.")
                if st.button("Send message", key=f"send_{workspace}_{version}", disabled=not spoken.strip()):
                    st.session_state[voice_key] += 1
                    submit_message(spoken)

    # The first visit needs no large, empty output area. Show the latest
    # exchange after submission and keep earlier turns available on demand.
    if messages:
        st.divider()
        heading, clear = st.columns([3, 1], vertical_alignment="center")
        with heading:
            st.subheader("Latest response")
        with clear:
            if st.button("Clear chat", key="clear_chat", width="stretch"):
                messages.clear()
                st.rerun()
        for message in messages[-2:]:
            show_message(message)

        if len(messages) > 2 and st.toggle("Show earlier messages",
                                           key=f"show_history_{workspace}"):
            for message in messages[:-2]:
                show_message(message)
