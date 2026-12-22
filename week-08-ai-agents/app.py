"""Streamlit chat and a dashboard backed by the same SQLite ledger."""
import os
from datetime import date
from decimal import Decimal

import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI

from agent import run_agent
from expense_tools import DATA, ExpenseStore

load_dotenv()
st.set_page_config(page_title="Expense Agent", page_icon="💳", layout="wide")

workspace = st.sidebar.radio("Workspace", ["Demo", "My expenses"])
is_demo = workspace == "Demo"
store = ExpenseStore(DATA / ("demo.sqlite3" if is_demo else "personal.sqlite3"), seed_demo=is_demo)
history_key = f"history_{workspace}"
if history_key not in st.session_state:
    st.session_state[history_key] = []
messages = st.session_state[history_key]

st.sidebar.caption("Workspaces have separate local databases.")
if st.sidebar.button("Clear conversation"):
    messages.clear()
    st.rerun()

st.title("Expense Agent")
st.caption("Record expenses, review spending and manage budgets through conversation. All amounts in NGN.")

current_month = date.today().strftime("%Y-%m")
months = sorted(set(store.available_months() + [current_month]), reverse=True)
month = st.selectbox("Report month", months, key=f"month_{workspace}")

summary = store.get_spending_summary(month, None)
budgets = store.get_budget_status(month, None)["categories"]
transactions = store.get_transactions(month, None)["transactions"]

spent, count, over = st.columns(3)
spent.metric("Recorded spending", f"₦{Decimal(summary['total_ngn']):,.2f}")
count.metric("Transactions", summary["transaction_count"])
over.metric("Budgets exceeded", sum(Decimal(row["remaining_ngn"]) < 0 for row in budgets))

left, right = st.columns(2)
with left:
    st.subheader("Spending by category")
    if summary["by_category_ngn"]:
        st.bar_chart({
            "Category": list(summary["by_category_ngn"]),
            "NGN": [float(amount) for amount in summary["by_category_ngn"].values()],
        }, x="Category", y="NGN", horizontal=True)
    else:
        st.info("No expenses recorded for this month.")
with right:
    st.subheader("Monthly budgets")
    if budgets:
        for row in budgets:
            used = Decimal(row["spent_ngn"])
            limit = Decimal(row["budget_ngn"])
            remaining = Decimal(row["remaining_ngn"])
            st.write(f"**{row['category'].title()}** · ₦{used:,.2f} / ₦{limit:,.2f}")
            st.progress(float(min(used / limit, 1)))
            st.caption(f"₦{abs(remaining):,.2f} {'over budget' if remaining < 0 else 'remaining'}")
    else:
        st.info("No budgets set for this month.")

with st.expander("Recent transactions"):
    if transactions:
        st.dataframe(
            [{"Date": row["date"], "Category": row["category"],
              "Description": row["description"], "Amount (NGN)": row["amount_ngn"]}
             for row in transactions[:10]],
            hide_index=True,
        )
    else:
        st.caption("No transactions yet.")

st.divider()
st.subheader("Chat with your expense agent")


def show_trace(trace):
    with st.expander(f"Tool calls ({len(trace)})"):
        if not trace:
            st.caption("No tools were called.")
        for step, event in enumerate(trace, 1):
            st.markdown(f"**{step}. `{event['tool']}`**")
            if event.get("reused"):
                st.caption("Result reused; no duplicate write.")
            st.code(event["arguments"], language="json")
            st.json(event["result"])


for message in messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant":
            show_trace(message["trace"])

if question := st.chat_input("I spent ₦3,500 on lunch and ₦1,500 on transport today."):
    history = list(messages)
    messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        if not os.getenv("OPENAI_API_KEY"):
            answer, trace = "Add OPENAI_API_KEY to your .env file and restart the app.", []
        else:
            try:
                with st.spinner("Working on your request..."):
                    answer, trace = run_agent(
                        question, OpenAI(), os.getenv("OPENAI_MODEL", "gpt-6.2-sol"), store, history
                    )
            except Exception:
                answer, trace = "The request failed. Check your API key, model access and connection.", []
        messages.append({"role": "assistant", "content": answer, "trace": trace})
    # The dashboard is rendered again from the database after any write.
    st.rerun()
