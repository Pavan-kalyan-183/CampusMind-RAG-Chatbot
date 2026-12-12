"""CampusMind: a Streamlit interface for the university FAQ RAG chatbot."""

import streamlit as st

try:
    # All answers continue through the existing retrieval and grounding pipeline.
    from src.grounding import answer_question
except Exception:
    # Do not show internal import errors or tracebacks in the interface.
    answer_question = None


st.set_page_config(
    page_title="CampusMind",
    page_icon="\U0001F9E0",
    layout="wide",
)


CUSTOM_CSS = """
<style>
:root {
    --cm-bg: #080F1D;
    --cm-sidebar: #101B2D;
    --cm-card: #142238;
    --cm-card-raised: #182a43;
    --cm-accent: #38BDF8;
    --cm-blue: #3B82F6;
    --cm-text: #F8FAFC;
    --cm-muted: #94A3B8;
    --cm-border: rgba(148, 163, 184, 0.16);
}

html, body, [data-testid="stAppViewContainer"], .stApp {
    background-color: var(--cm-bg) !important;
    color: var(--cm-text);
    font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont,
        "Segoe UI", sans-serif;
}

[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse at 56% -18%, rgba(59, 130, 246, 0.16), transparent 48%),
        var(--cm-bg) !important;
}

[data-testid="stHeader"] {
    background: rgba(8, 15, 29, 0.86);
}

[data-testid="stToolbar"] {
    right: 1rem;
}

.block-container {
    max-width: 1140px;
    padding: 2.1rem 2rem 7.5rem;
}

[data-testid="stSidebar"] {
    background: var(--cm-sidebar) !important;
    border-right: 1px solid var(--cm-border);
}

[data-testid="stSidebar"] > div:first-child {
    background: var(--cm-sidebar) !important;
    padding: 1.4rem 1.15rem;
}

[data-testid="stSidebar"] * {
    color: var(--cm-text);
}

h1, h2, h3, h4, p, li, label {
    color: var(--cm-text);
}

.brand-header {
    display: flex;
    align-items: center;
    gap: 1rem;
    margin: 0.25rem 0 0.45rem;
}

.brand-icon {
    display: flex;
    width: 3.55rem;
    height: 3.55rem;
    flex: 0 0 3.55rem;
    align-items: center;
    justify-content: center;
    border: 1px solid rgba(56, 189, 248, 0.34);
    border-radius: 1.15rem;
    background: linear-gradient(145deg, rgba(56, 189, 248, 0.18), rgba(59, 130, 246, 0.13));
    box-shadow: 0 10px 34px rgba(56, 189, 248, 0.10);
    font-size: 1.75rem;
}

.brand-copy h1 {
    margin: 0;
    color: var(--cm-text);
    font-size: clamp(1.8rem, 3vw, 2.35rem);
    font-weight: 720;
    letter-spacing: -0.05em;
    line-height: 1.12;
}

.brand-tagline {
    margin-top: 0.34rem;
    color: var(--cm-accent);
    font-size: 0.9rem;
    font-weight: 620;
    letter-spacing: 0.015em;
}

.brand-status {
    display: inline-flex;
    align-items: center;
    gap: 0.55rem;
    margin-left: auto;
    padding: 0.58rem 0.82rem;
    border: 1px solid rgba(74, 222, 128, 0.22);
    border-radius: 999px;
    background: rgba(20, 83, 45, 0.20);
    color: #bbf7d0;
    font-size: 0.78rem;
    white-space: nowrap;
}

.status-light {
    width: 0.48rem;
    height: 0.48rem;
    border-radius: 50%;
    background: #4ade80;
    box-shadow: 0 0 12px rgba(74, 222, 128, 0.6);
}

.brand-description {
    margin: 0.25rem 0 1.7rem 4.55rem;
    color: var(--cm-muted);
    font-size: 1rem;
    line-height: 1.55;
}

.welcome-panel {
    margin: 2.2rem 0 1.55rem;
    padding: clamp(1.4rem, 4vw, 2.5rem);
    border: 1px solid var(--cm-border);
    border-radius: 1.35rem;
    background:
        radial-gradient(ellipse at 95% 0%, rgba(56, 189, 248, 0.09), transparent 42%),
        linear-gradient(145deg, #142238, #101b2d);
    box-shadow: 0 24px 65px rgba(0, 0, 0, 0.23);
}

.welcome-kicker {
    margin-bottom: 0.65rem;
    color: var(--cm-accent);
    font-size: 0.73rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
}

.welcome-panel h2 {
    margin: 0;
    color: var(--cm-text);
    font-size: clamp(1.5rem, 3.3vw, 2.15rem);
    font-weight: 680;
    letter-spacing: -0.04em;
}

.welcome-panel p {
    max-width: 720px;
    margin: 0.75rem 0 0;
    color: var(--cm-muted);
    font-size: 1rem;
    line-height: 1.75;
}

.suggestion-heading {
    margin: 1.5rem 0 0.7rem;
    color: #cbd5e1;
    font-size: 0.84rem;
    font-weight: 620;
}

div[data-testid="stButton"] > button {
    min-height: 3.25rem;
    padding: 0.72rem 0.9rem;
    border: 1px solid var(--cm-border);
    border-radius: 0.95rem;
    background: var(--cm-card);
    color: #e2e8f0;
    text-align: left;
    white-space: normal;
    transition: border-color 160ms ease, background 160ms ease, transform 160ms ease;
}

div[data-testid="stButton"] > button:hover {
    border-color: rgba(56, 189, 248, 0.48);
    background: var(--cm-card-raised);
    color: #ffffff;
    transform: translateY(-1px);
}

div[data-testid="stButton"] > button[kind="primary"] {
    border-color: transparent;
    background: linear-gradient(110deg, #2563eb, #0284c7);
    color: white;
    text-align: center;
    font-weight: 680;
}

div[data-testid="stChatMessage"] {
    gap: 0.85rem;
    margin: 1rem 0;
    padding: 0.35rem 0.15rem;
    border: 0;
    background: transparent;
}

div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
    max-width: 94%;
    padding: 1rem 1.2rem;
    border: 1px solid var(--cm-border);
    border-radius: 1.1rem;
    background: var(--cm-card);
    color: var(--cm-text);
    line-height: 1.78;
    overflow-wrap: anywhere;
}

div[data-testid="stChatMessage"][aria-label="user"] [data-testid="stMarkdownContainer"] {
    border-color: rgba(59, 130, 246, 0.34);
    background: linear-gradient(135deg, rgba(30, 64, 122, 0.84), rgba(20, 44, 78, 0.96));
}

div[data-testid="stChatMessage"][aria-label="assistant"] [data-testid="stMarkdownContainer"] {
    border-color: rgba(56, 189, 248, 0.17);
    background: linear-gradient(145deg, #142238, #111d30);
}

div[data-testid="stChatMessage"] p {
    margin-bottom: 0.62rem;
}

div[data-testid="stChatMessage"] p:last-child {
    margin-bottom: 0;
}

div[data-testid="stChatMessage"] ul,
div[data-testid="stChatMessage"] ol {
    margin: 0.45rem 0 0.8rem;
    padding-left: 1.35rem;
}

div[data-testid="stChatMessage"] li {
    margin: 0.28rem 0;
    color: #e2e8f0;
}

div[data-testid="stChatMessage"] pre {
    overflow-x: auto;
    border: 1px solid var(--cm-border);
    border-radius: 0.75rem;
    background: #080f1d;
}

/* Keep both the chat composer and its sticky bottom region on the dark palette. */
[data-testid="stBottom"] {
    background: linear-gradient(180deg, rgba(8, 15, 29, 0), #080f1d 28%);
}

[data-testid="stBottomBlockContainer"] {
    background: transparent;
    padding-top: 1rem;
}

div[data-testid="stChatInput"] {
    border: 1px solid rgba(148, 163, 184, 0.24);
    border-radius: 1.05rem;
    background: #101b2d;
    box-shadow: 0 14px 40px rgba(0, 0, 0, 0.32);
}

div[data-testid="stChatInput"] textarea {
    color: var(--cm-text);
    caret-color: var(--cm-accent);
}

div[data-testid="stChatInput"] textarea::placeholder {
    color: #7f91aa;
}

div[data-testid="stChatInput"] button {
    border: 0;
    border-radius: 0.72rem;
    background: linear-gradient(135deg, #3b82f6, #0284c7);
    color: white;
}

div[data-testid="stChatInput"] button:hover {
    background: linear-gradient(135deg, #60a5fa, #38bdf8);
}

[data-testid="stSpinner"] p {
    color: #cbd5e1;
}

[data-testid="stAlert"] {
    border-radius: 0.9rem;
}

@media (max-width: 760px) {
    .block-container {
        padding: 1.35rem 1rem 6.5rem;
    }
    .brand-header {
        align-items: flex-start;
        gap: 0.75rem;
    }
    .brand-icon {
        width: 3rem;
        height: 3rem;
        flex-basis: 3rem;
        border-radius: 0.95rem;
        font-size: 1.5rem;
    }
    .brand-copy h1 {
        font-size: 1.75rem;
    }
    .brand-status {
        margin: 0.85rem 0 0 3.75rem;
    }
    .brand-description {
        margin: 0.75rem 0 1.4rem;
    }
    div[data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] {
        max-width: 100%;
        padding: 0.82rem 0.95rem;
    }
}
</style>
"""


SUGGESTED_QUESTIONS = [
    "Where can I find the SMU Academic Calendar?",
    "How can I apply to SMU?",
    "What scholarships are available?",
    "How do I apply for student residence?",
]


def show_sidebar():
    """Show CampusMind details, the disclaimer, and conversation reset control."""
    with st.sidebar:
        st.markdown("### \U0001F9E0 CampusMind")
        st.caption("Think Smart. Explore Campus.")
        st.divider()

        st.markdown("**Project Information**")
        st.markdown("**Dataset:** SMU FAQ Dataset")
        st.markdown("**FAQ Records:** 250")
        st.markdown("**Architecture:** Retrieval-Augmented Generation")

        st.markdown("**Technologies**")
        for technology in [
            "Python",
            "Pandas",
            "Sentence Transformers",
            "FAISS",
            "Groq",
            "Streamlit",
        ]:
            st.markdown(f"- {technology}")

        st.divider()
        if st.button(
            "Clear Conversation",
            type="primary",
            use_container_width=True,
        ):
            st.session_state.messages = []
            st.session_state.pop("pending_question", None)
            st.session_state.pop("chat_input", None)
            st.rerun()

        st.divider()
        st.caption(
            "Answers are generated using the provided FAQ dataset. "
            "Information outside the dataset may not be available."
        )


def show_header():
    """Render the CampusMind brand, product description, and connection status."""
    st.markdown(
        """
        <div class="brand-header">
            <div class="brand-icon">\U0001F9E0</div>
            <div class="brand-copy">
                <h1>CampusMind</h1>
                <div class="brand-tagline">Think Smart. Explore Campus.</div>
            </div>
            <div class="brand-status">
                <span class="status-light"></span>
                Knowledge Base Connected
            </div>
        </div>
        <p class="brand-description">
            Your AI-powered university knowledge assistant.
        </p>
        """,
        unsafe_allow_html=True,
    )


def show_welcome():
    """Show the welcome panel and four clickable FAQ question cards."""
    st.markdown(
        """
        <section class="welcome-panel">
            <div class="welcome-kicker">Your campus knowledge, in one place</div>
            <h2>Welcome to CampusMind</h2>
            <p>
                Your intelligent guide to Saint Mary's University. Ask questions
                about admissions, academics, scholarships, residence, and campus
                services.
            </p>
            <div class="suggestion-heading">Explore popular questions</div>
        </section>
        """,
        unsafe_allow_html=True,
    )

    # Native buttons make each suggestion submit through the same chat handler.
    for row_start in range(0, len(SUGGESTED_QUESTIONS), 2):
        columns = st.columns(2, gap="medium")
        for column, question in zip(
            columns, SUGGESTED_QUESTIONS[row_start : row_start + 2]
        ):
            with column:
                if st.button(
                    question,
                    key=f"suggestion_{row_start}_{question}",
                    use_container_width=True,
                ):
                    st.session_state.pending_question = question


def show_chat_history():
    """Render saved user and assistant messages with different avatars."""
    for message in st.session_state.messages:
        if message["role"] == "user":
            avatar = "\U0001F464"
        else:
            avatar = "\U0001F9E0"
        with st.chat_message(message["role"], avatar=avatar):
            # Markdown preserves generated bullet lists and numbered steps.
            st.markdown(message["content"])


def handle_question(question):
    """Run a question through the existing grounded RAG pipeline."""
    st.session_state.messages.append({"role": "user", "content": question})

    with st.chat_message("user", avatar="\U0001F464"):
        st.markdown(question)

    with st.chat_message("assistant", avatar="\U0001F9E0"):
        with st.spinner("Searching the FAQ knowledge base..."):
            try:
                if answer_question is None:
                    raise RuntimeError("The CampusMind pipeline is unavailable.")
                # Do not override the threshold or bypass grounding validation.
                answer = answer_question(question)
                if not isinstance(answer, str):
                    raise RuntimeError("The chatbot returned an invalid response.")
            except Exception:
                # Keep secrets, stack traces, and provider details out of the UI.
                answer = (
                    "Sorry, I couldn't process that question right now. "
                    "Please try again in a moment."
                )
                st.error(answer)
            else:
                # Display and store the exact answer_question() return value.
                st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})


def main():
    """Build the CampusMind page and process typed or suggested questions."""
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

    if "messages" not in st.session_state:
        st.session_state.messages = []

    show_sidebar()
    show_header()

    if not st.session_state.messages:
        show_welcome()
    else:
        show_chat_history()

    typed_question = st.chat_input(
        "Ask anything about Saint Mary's University...",
        key="chat_input",
    )
    suggested_question = st.session_state.pop("pending_question", None)
    question = suggested_question or typed_question
    if question:
        handle_question(question)


if __name__ == "__main__":
    main()
