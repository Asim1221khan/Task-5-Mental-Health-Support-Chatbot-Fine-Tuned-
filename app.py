"""
app.py
------
Main Streamlit entry-point for SerenitAI — Mental Health Support Chatbot.

Run with:
    streamlit run app.py

Architecture:
    app.py  →  chatbot/prompt_engine.py   (prompt construction)
            →  chatbot/safety_filter.py   (input/output safety)
            →  model/inference.py         (LM generation)
            →  ui/ui_design.py            (component rendering)
            →  utils/helpers.py           (sanitisation, timestamps)
"""

import sys
import os

# ── Ensure project root is on PYTHONPATH ─────────────────────────────────────
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import streamlit as st

from chatbot.prompt_engine import PromptEngine
from chatbot.safety_filter import SafetyFilter
from config.settings import APP_TITLE, BOT_NAME
from model.inference import get_engine
from ui.ui_design import (
    load_css,
    render_header,
    render_message,
    render_sidebar,
    render_typing_indicator,
    render_welcome_card,
)
from utils.helpers import format_timestamp, sanitise_input


# ─── Page configuration ───────────────────────────────────────────────────────
st.set_page_config(
    page_title=f"{APP_TITLE} · Mental Wellness",
    page_icon="🌿",
    layout="centered",
    initial_sidebar_state="expanded",
    menu_items={
        "About": f"**{APP_TITLE}** — An AI-powered mental wellness companion.\n\n"
                 "This is not a substitute for professional mental health care.",
        "Get Help": "https://www.befrienders.org",
    },
)

# ─── Inject custom CSS ────────────────────────────────────────────────────────
load_css()


# ─── Session state initialisation ─────────────────────────────────────────────
def _init_session():
    """Initialise all session state keys on first run."""
    defaults = {
        "messages":   [],   # list of {"role": str, "content": str, "timestamp": str, "is_crisis": bool}
        "history":    [],   # list of {"role": str, "content": str}  (for PromptEngine)
        "turn_count": 0,
        "model_ready": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


_init_session()


# ─── Load singletons (cached across Streamlit reruns) ─────────────────────────
@st.cache_resource(show_spinner="Loading Serenity…")
def _load_engine():
    return get_engine()


@st.cache_resource
def _load_helpers():
    return PromptEngine(), SafetyFilter()


engine                       = _load_engine()
prompt_engine, safety_filter = _load_helpers()


# ─── Sidebar ──────────────────────────────────────────────────────────────────
render_sidebar(turn_count=st.session_state.turn_count)


# ─── Header ───────────────────────────────────────────────────────────────────
render_header()


# ─── Chat history ─────────────────────────────────────────────────────────────
if not st.session_state.messages:
    render_welcome_card()
else:
    for msg in st.session_state.messages:
        render_message(
            role=msg["role"],
            content=msg["content"],
            timestamp=msg.get("timestamp", ""),
            is_crisis=msg.get("is_crisis", False),
        )


# ─── Input area ───────────────────────────────────────────────────────────────
st.markdown("<div style='height: 80px'></div>", unsafe_allow_html=True)

col_input, col_send = st.columns([5, 1])

with col_input:
    user_input = st.text_area(
        label="Message",
        placeholder=f"Share what's on your mind…",
        height=68,
        max_chars=1000,
        label_visibility="collapsed",
        key="chat_input",
    )

with col_send:
    send_clicked = st.button("Send ↑", use_container_width=True)

# Keyboard shortcut hint
st.caption("Press **Send** to chat · This is a safe, private space.")


# ─── Message processing ───────────────────────────────────────────────────────
def process_message(raw_input: str) -> None:
    """Handle a complete request-response cycle."""

    # 1. Sanitise
    text = sanitise_input(raw_input)
    if not text:
        return

    ts = format_timestamp()

    # 2. Append user message to display history
    st.session_state.messages.append({
        "role": "user",
        "content": text,
        "timestamp": ts,
        "is_crisis": False,
    })

    # 3. Safety filter (pre-inference)
    safety_result = safety_filter.check(text)

    if safety_result.flagged:
        bot_response  = safety_result.override_response
        is_crisis_msg = safety_result.risk_level.value == "crisis"
    else:
        # 4. Build prompt
        prompt = prompt_engine.build(text, st.session_state.history)

        # 5. Generate response
        raw_response = engine.generate(prompt)

        # 6. Safety filter (post-inference)
        bot_response  = safety_filter.post_check(raw_response)
        is_crisis_msg = False

    # 7. Append bot response
    st.session_state.messages.append({
        "role": "assistant",
        "content": bot_response,
        "timestamp": format_timestamp(),
        "is_crisis": is_crisis_msg,
    })

    # 8. Update PromptEngine history (only non-crisis turns feed back in)
    st.session_state.history.append({"role": "user",      "content": text})
    st.session_state.history.append({"role": "assistant", "content": bot_response})

    # 9. Increment turn counter
    st.session_state.turn_count += 1


# ─── Trigger on send ──────────────────────────────────────────────────────────
if send_clicked and user_input and user_input.strip():
    process_message(user_input)
    st.rerun()
