# Iron Lady Chatbot — Leadership Essentials Program (MVP)

A conversational assistant that answers program-related questions for Iron Lady's Leadership Essentials Program. The bot extracts content from a preloaded image and uses Google Gemini to respond with friendly, motivating, and context-grounded answers.

## Tech Stack
- Streamlit (UI)
- Google Gemini `gemini-2.5-flash` (LLM + vision for image text extraction)
- pdfplumber (utilities kept if you switch back to PDF later)
- scikit-learn (TF‑IDF retriever)
- python-dotenv (environment variables)

## Features Implemented
- Preloads and parses `iron lady.png` at startup using Gemini vision
- Conversational agent persona (greets, briefly explains, asks clarifying questions)
- Answers strictly from extracted material; avoids speculation
- TF‑IDF retrieval to ground answers on the most relevant chunks
- Rule-based overrides:
  - Program link queries return the page URL (if present in material)
  - Join intent (e.g., “I want to join”, “enroll”, “register”) returns the registration link immediately
  - If info is missing in the material, provides the official contact number (6360829123)
- Simple, clean UI with quick-action buttons for common questions
- Caching for faster startup and responses (client, extraction, retriever)

## Prerequisites
- Python 3.9+
- A valid Google Gemini API key

## Setup and Run
1. Create `.env` in the project root:
```
GEMINI_API_KEY=your_gemini_key_here
```
2. Install dependencies (activate your virtualenv if needed):
```
pip install -r requirements.txt
```
3. Ensure `iron lady.png` is in the same folder as `app.py`.
4. Start the app:
```
streamlit run app.py
```

## Usage
- The app preloads the material at startup. Just start chatting.
- Try quick actions (overview, fees, eligibility, schedule, join) or type your question.
- If you say “I want to join”, you’ll get the official registration link immediately.

## Notes and Customization
- Model: default is `gemini-2.5-flash` (set in `gemini_client.py`).
- Registration link is hardcoded in `rules.py` (`REGISTRATION_LINK`).
- Fallback contact number is enforced at 6360829123 via `format_out_of_scope`.
- If you later want to use a PDF, `pdf_utils.py` includes helpers for extraction and chunking.

## Registration Link
- Leadership Essentials Program Registration: `https://forms.iamironlady.com/ironlady/form/LEPRegistration/formperma/IePe6jN2HGEnNmbfO6PiiigRY5OVw8OhUQ21PkZmiW0`

