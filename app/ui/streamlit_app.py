
import uuid

import streamlit as st

from app.agent.agent_service import run_tripmate
from app.ui.chat_helpers import (
    format_trace,
    get_status_icon,
    get_tool_label,
)


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="TripMate AI",
    page_icon="✈️",
    layout="wide",
)

st.title("✈️ TripMate — AI Travel Assistant")
st.caption(
    "Your AI-powered travel companion for destination information "
    "and weather-aware travel planning."
)


# --------------------------------------------------
# Session state initialization
# --------------------------------------------------

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())

if "messages" not in st.session_state:
    st.session_state.messages = []

if "execution_traces" not in st.session_state:
    st.session_state.execution_traces = {}


# --------------------------------------------------
# Sidebar
# --------------------------------------------------

with st.sidebar:
    st.header("TripMate")

    st.markdown(
        """
        **What I can help with**

        - Destination information
        - Travel guides and recommendations
        - Weather forecasts
        - Weather-aware packing suggestions

        **Currently unsupported**

        - Flight bookings
        - Hotel reservations
        - Ticket purchases
        """
    )

    st.divider()

    if st.button("🗑️ Clear conversation", use_container_width=True):
        st.session_state.thread_id = str(uuid.uuid4())
        st.session_state.messages = []
        st.session_state.execution_traces = {}
        st.rerun()

    st.caption("Powered by Gemini, LangGraph, ChromaDB and Open-Meteo.")


# --------------------------------------------------
# Display previous messages
# --------------------------------------------------

for index, message in enumerate(st.session_state.messages):

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        # Display the execution trace for assistant messages
        trace = st.session_state.execution_traces.get(index, [])

        if trace:
            with st.expander("🔍 View execution trace"):
                for item in trace:
                    label = get_tool_label(item["tool"])
                    icon = get_status_icon(item["status"])

                    st.markdown(f"**{icon} {label}**")

                    if item["arguments"]:
                        st.json(item["arguments"])

                    if item["error"]:
                        st.error(item["error"])


# --------------------------------------------------
# Chat input
# --------------------------------------------------

user_query = st.chat_input(
    "Ask TripMate about a destination, weather, or packing..."
)


# --------------------------------------------------
# Process a new question
# --------------------------------------------------

if user_query:

    # Save and display the user's message
    st.session_state.messages.append({
        "role": "user",
        "content": user_query,
    })

    with st.chat_message("user"):
        st.markdown(user_query)

    # Call the existing LangGraph agent
    with st.chat_message("assistant"):

        with st.spinner("TripMate is planning your answer..."):

            try:
                response = run_tripmate(
                    query=user_query,
                    thread_id=st.session_state.thread_id,
                )

                answer = response.get(
                    "answer",
                    "I could not generate an answer. Please try again.",
                )

                trace = format_trace(response.get("trace", []))

                st.markdown(answer)

                # Save the assistant's answer
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                })

                # The assistant message is the latest item
                assistant_index = len(st.session_state.messages) - 1

                st.session_state.execution_traces[assistant_index] = trace

                # Show execution details
                if trace:
                    with st.expander("🔍 View execution trace"):
                        for item in trace:
                            label = get_tool_label(item["tool"])
                            icon = get_status_icon(item["status"])

                            st.markdown(f"**{icon} {label}**")

                            if item["arguments"]:
                                st.json(item["arguments"])

                            if item["error"]:
                                st.error(item["error"])

                st.caption(
                    f"Status: {response.get('status', 'unknown')} · "
                    f"Duration: {response.get('duration_ms', 0)} ms"
                )

            except Exception as exc:
                error_message = (
                    "Sorry, TripMate encountered an error. "
                    "Please try again."
                )

                st.error(error_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message,
                })

                # Detailed exception information stays in backend logs
                # rather than being exposed to the user.
