# Thoughtful AI - Technical Screen

Submission for the AI Support Agent challenge. This is a conversational bot that answers hardcoded questions about Thoughtful AI's agents (EVA, CAM, PHIL) and falls back to general LLM knowledge for other inputs.

## Architecture Decisions

Given the constraint of a static, small dataset (5 items) and a 30-minute implementation window, I opted for a **Context Injection** approach rather than a full RAG pipeline with vector databases.

*   **Logic:** The hardcoded JSON data is injected directly into the System Prompt. This ensures the model prioritizes these definitions over its general training data without the overhead of an embedding model.
*   **Stack:** 
    *   **Streamlit:** For rapid UI development and state management.
    *   **OpenAI (`gpt-3.5-turbo`):** Selected for speed and low cost, with `temperature=0.3` to minimize hallucinations on the factual data.
*   **Robustness:** Implemented input validation (length/empty checks) and try/except blocks for API failures to prevent the app from crashing on edge cases.

## Local Setup

Requires Python 3.10+ and an OpenAI API Key.

1. **Clone and Install**
   ```bash
   git clone https://github.com/blueoctopusai/thoughtful-ai-agent.git
   cd thoughtful-ai-agent
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Run the App**
   ```bash
   streamlit run main.py
   ```

3. **Usage**
   *   The app will launch at `http://localhost:8501`.
   *   Enter your OpenAI API Key in the sidebar (keys are not stored/logged).

## Project Structure

*   `main.py`: Contains the UI, the prompt logic, and the hardcoded dataset.
*   `requirements.txt`: Project dependencies.

---
**Author:** Jason Shannon
```