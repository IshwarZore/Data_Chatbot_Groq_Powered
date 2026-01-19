"""
Streamlit Chatbot Application
Conversational Data Analyzer Chatbot - Intelligent Q&A for CSV data
"""

from __future__ import annotations

import sys
from pathlib import Path

# Add current directory to path
sys.path.insert(0, str(Path(__file__).parent))

import streamlit as st
from data_loader import DataLoader
from query_engine import QueryEngine


# Page configuration
st.set_page_config(
    page_title="Conversational Data Analyzer Chatbot",
    page_icon="💬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Custom CSS for better styling (works in both light and dark themes)
st.markdown(
    """
    <style>
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .user-message {
        background-color: rgba(30, 144, 255, 0.2);
        color: inherit;
        align-items: flex-end;
        border-left: 4px solid #1e90ff;
    }
    .bot-message {
        background-color: rgba(100, 120, 130, 0.15);
        color: inherit;
        align-items: flex-start;
        border-left: 4px solid #4a7c8b;
    }
    .message-content {
        max-width: 80%;
        word-wrap: break-word;
        padding: 0.5rem;
    }
    </style>
""",
    unsafe_allow_html=True,
)


@st.cache_resource
def load_data():
    """Load CSV data (cached for performance)"""
    try:
        loader = DataLoader(data_dir=".")
        trades_df, holdings_df = loader.load_data()
        return loader, trades_df, holdings_df
    except Exception as e:
        st.error(f"Error loading data: {str(e)}")
        st.stop()


def process_question(question: str, loader: DataLoader, trades_df, holdings_df) -> str:
    """Process user question by having LLM generate pandas queries."""
    if not question.strip():
        return "Please ask a question about the trades or holdings data."

    try:
        # Create query engine and execute
        # The engine will use LLM to generate pandas code and format the answer
        engine = QueryEngine(trades_df, holdings_df)
        answer = engine.execute(question)

        return answer
    except Exception as e:
        # Log full traceback to console and return exact refusal message
        import traceback

        traceback.print_exc()
        return "Sorry can not find the answer"


def main():
    """Main Streamlit app"""

    # Title and description
    st.title("💬 Conversational Data Analyzer Chatbot")
    st.markdown("""
    Ask questions about your trades and holdings data.
    
    The chatbot uses AI to understand your questions and query the data directly.
    """)

    # Load data
    loader, trades_df, holdings_df = load_data()

    # Initialize chat history in session state
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "input_key" not in st.session_state:
        st.session_state.input_key = 0

    # Display chat history
    chat_container = st.container()

    with chat_container:
        for message in st.session_state.messages:
            role = message["role"]
            content = message["content"]

            if role == "user":
                st.markdown(
                    f'<div class="chat-message user-message"><div class="message-content"><b>You:</b> {content}</div></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="chat-message bot-message"><div class="message-content"><b>Bot:</b> {content}</div></div>',
                    unsafe_allow_html=True,
                )

    # Input area
    st.markdown("---")

    # Create two columns for input and button
    col1, col2 = st.columns([5, 1])

    with col1:
        user_input = st.text_input(
            "Ask your question:",
            placeholder="e.g., How many trades does HoldCo 1 have?",
            label_visibility="collapsed",
            key=f"user_input_{st.session_state.input_key}",
        )

    with col2:
        submit_button = st.button("Send", use_container_width=True)

    # Process input
    if submit_button and user_input:
        # Add user message to history
        st.session_state.messages.append({"role": "user", "content": user_input})

        # Get bot response
        with st.spinner("Processing your question..."):
            response = process_question(user_input, loader, trades_df, holdings_df)

        # Add bot message to history
        st.session_state.messages.append({"role": "bot", "content": response})

        # Increment key to clear the input field for next question
        st.session_state.input_key += 1

        # Rerun to display new messages
        st.rerun()

    # Sidebar with info
    with st.sidebar:
        st.subheader("📊 Data Summary")

        available_funds = loader.get_fund_names()
        available_years = loader.get_available_years()

        st.write(f"**Total Funds:** {len(available_funds)}")
        st.write(f"**Total Trades:** {len(trades_df)}")
        st.write(f"**Total Holdings:** {len(holdings_df)}")
        st.write(f"**Years Available:** {', '.join(map(str, available_years))}")

        st.write("**Available Funds:**")
        for fund in available_funds:
            st.write(f"  • {fund}")

        st.markdown("---")
        st.caption("Conversational Data Analyzer Chatbot")
        st.caption("Local • Offline • Data-driven")


if __name__ == "__main__":
    main()
