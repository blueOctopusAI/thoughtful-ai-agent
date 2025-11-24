import streamlit as st
import json
from typing import List, Dict
from openai import OpenAI

# --- CONFIGURATION ---
PAGE_TITLE = "Thoughtful AI Support"
PAGE_ICON = "🤖"

st.set_page_config(page_title=PAGE_TITLE, page_icon=PAGE_ICON)

# --- CONSTANTS ---
# Hardcoded knowledge base per requirements. 
# In a larger system, this would be fetched from a DB or vector store.
FAQ_DATA = {
    "questions": [
        {
            "question": "What does the eligibility verification agent (EVA) do?",
            "answer": "EVA automates the process of verifying a patient’s eligibility and benefits information in real-time, eliminating manual data entry errors and reducing claim rejections."
        },
        {
            "question": "What does the claims processing agent (CAM) do?",
            "answer": "CAM streamlines the submission and management of claims, improving accuracy, reducing manual intervention, and accelerating reimbursements."
        },
        {
            "question": "How does the payment posting agent (PHIL) work?",
            "answer": "PHIL automates the posting of payments to patient accounts, ensuring fast, accurate reconciliation of payments and reducing administrative burden."
        },
        {
            "question": "Tell me about Thoughtful AI's Agents.",
            "answer": "Thoughtful AI provides a suite of AI-powered automation agents designed to streamline healthcare processes. These include Eligibility Verification (EVA), Claims Processing (CAM), and Payment Posting (PHIL), among others."
        },
        {
            "question": "What are the benefits of using Thoughtful AI's agents?",
            "answer": "Using Thoughtful AI's Agents can significantly reduce administrative costs, improve operational efficiency, and reduce errors in critical processes like claims management and payment posting."
        }
    ]
}

SYSTEM_PROMPT_TEMPLATE = """
You are a helpful customer support agent for Thoughtful AI.

Here is your internal knowledge base in JSON format:
{context_data}

INSTRUCTIONS:
1. Priority: If the user's question is answered by the knowledge base, strictly use that information.
2. Fallback: If the question is NOT in the knowledge base, answer politely using your general knowledge.
3. Tone: Maintain a professional, helpful, and conversational tone.
4. If asked about EVA, CAM, or PHIL specifically, use the exact descriptions provided.
"""

# --- LOGIC ---

def construct_system_prompt() -> str:
    """Injects the FAQ data into the system prompt for RAG-Lite functionality."""
    context_str = json.dumps(FAQ_DATA, indent=2)
    return SYSTEM_PROMPT_TEMPLATE.format(context_data=context_str)

def get_agent_response(client: OpenAI, user_input: str, message_history: List[Dict]) -> str:
    """
    Calls the OpenAI API.
    
    Args:
        client: Authenticated OpenAI client
        user_input: The current user query
        message_history: List of previous chat messages for context
    """
    # Prepend system prompt to the history
    messages = [{"role": "system", "content": construct_system_prompt()}] + message_history

    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            temperature=0.3  # Low temperature to stick to facts
        )
        return response.choices[0].message.content
    except Exception as e:
        # In a real app, we'd log this error to a monitoring service
        print(f"API Error: {e}") 
        return "I apologize, but I'm having trouble connecting to the server right now. Please check your API key and try again."

# --- UI ---

def main():
    st.title(f"{PAGE_TITLE}")
    st.caption("Powered by Jason Shannon")
    st.markdown("I can answer questions about **EVA**, **CAM**, and **PHIL**.")
    
    # Sidebar Configuration
    with st.sidebar:
        st.header("Configuration")
        api_key = st.text_input("OpenAI API Key", type="password")
        if not api_key:
            st.info("Please enter your OpenAI API Key to activate the chat.")
        
        # Reset button for easier testing
        if st.button("Clear Chat History", type="primary"):
            st.session_state.messages = []
            st.rerun()

    # State Management
    if "messages" not in st.session_state:
        st.session_state.messages = []

    # Render History
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat Input
    if prompt := st.chat_input("Ask me about EVA, CAM, or PHIL..."):
        
        # ROBUSTNESS CHECK 1: Missing API Key
        if not api_key:
            st.error("⚠️ API Key required. Please check the sidebar.")
            return

        # ROBUSTNESS CHECK 2: Invalid/Excessive Input
        if len(prompt) > 500:
            st.warning("⚠️ Your question is too long. Please keep it under 500 characters.")
            return
            
        # ROBUSTNESS CHECK 3: Empty input
        if not prompt.strip():
            st.warning("⚠️ Please enter a valid question.")
            return

        # 1. User Message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # 2. Assistant Response
        with st.chat_message("assistant"):
            client = OpenAI(api_key=api_key)
            with st.spinner("Thinking..."):
                response = get_agent_response(client, prompt, st.session_state.messages)
                st.markdown(response)
        
        # 3. Save to History
        st.session_state.messages.append({"role": "assistant", "content": response})

if __name__ == "__main__":
    main()