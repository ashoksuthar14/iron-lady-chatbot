import os
import streamlit as st
from dotenv import load_dotenv
from typing import Optional

from pdf_utils import preprocess_text, chunk_text, extract_contact_numbers, extract_urls
from retriever import SimpleRetriever
from gemini_client import GeminiClient
from rules import check_program_link_rule, format_out_of_scope, check_greeting_rule, check_join_intent_rule


load_dotenv()

st.set_page_config(page_title="Iron Lady Chatbot", page_icon="🤖", layout="wide")

# ---------- Caching & singletons ----------
@st.cache_resource(show_spinner=False)
def get_client() -> GeminiClient:
	return GeminiClient()

@st.cache_data(show_spinner=False)
def get_image_text(image_path: str) -> str:
	client = get_client()
	return client.extract_text_from_image(image_path)

@st.cache_resource(show_spinner=False)
def get_retriever(chunks: tuple) -> SimpleRetriever:
	return SimpleRetriever(list(chunks))

# ---------- Session state ----------
if "pdf_text" not in st.session_state:
	st.session_state.pdf_text = ""
if "chunks" not in st.session_state:
	st.session_state.chunks = []
if "retriever" not in st.session_state:
	st.session_state.retriever = None
if "chat" not in st.session_state:
	st.session_state.chat = []
if "program_url" not in st.session_state:
	st.session_state.program_url = None
if "contact_number" not in st.session_state:
	st.session_state.contact_number = None
if "gemini_ready" not in st.session_state:
	st.session_state.gemini_ready = False

# ---------- Header / UI ----------


st.title("Iron Lady Chatbot — Leadership Essentials Program")
st.caption("Fast answers about dates, eligibility, fees, curriculum, schedule, and how to join.")

# Quick actions
cols = st.columns(5)
quick_prompts = [
	"Give me a quick overview",
	"What are the fees?",
	"Who is eligible?",
	"What is the schedule?",
	"How to join?",
]
for i, label in enumerate(quick_prompts):
	if cols[i].button(label, use_container_width=True):
		st.session_state.chat.append(("user", label))

# ---------- Preload and parse material ----------
script_dir = os.path.dirname(os.path.abspath(__file__))
image_path = os.path.join(script_dir, "iron lady.png")

with st.sidebar:
	st.subheader("Environment")
	api_ok = bool(os.getenv("GEMINI_API_KEY"))
	st.session_state.gemini_ready = api_ok
	st.write("Gemini API key:", "✅ Found" if api_ok else "❌ Missing (set GEMINI_API_KEY)")
	if st.button("Clear chat"):
		st.session_state.chat = []

# Load material once
if os.path.exists(image_path) and not st.session_state.pdf_text:
	with st.spinner("Preparing program material..."):
		try:
			img_text = get_image_text(image_path)
		except Exception:
			img_text = ""
		clean = preprocess_text(img_text)
		chunks = [c for c in chunk_text(clean) if c.strip()]
		if not clean.strip() or not chunks:
			st.warning("Program material has no readable text. Please provide a clear image.")
		else:
			st.session_state.pdf_text = clean
			st.session_state.chunks = chunks
			st.session_state.retriever = get_retriever(tuple(chunks))
			numbers = extract_contact_numbers(clean)
			urls = extract_urls(clean)
			st.session_state.contact_number = numbers[0] if numbers else None
			st.session_state.program_url = urls[0] if urls else None
			st.success("Material ready.")

st.markdown("---")

# Render chat history
for role, message in st.session_state.chat:
	if role == "user":
		st.chat_message("user").markdown(message)
	else:
		st.chat_message("assistant").markdown(message)

# Chat input or quick action dispatch
prompt = st.chat_input("Ask about the Leadership Essentials Program")
if prompt:
	st.session_state.chat.append(("user", prompt))
	st.chat_message("user").markdown(prompt)

# Process new turn if any user message was appended via quick action or input
if st.session_state.chat and st.session_state.chat[-1][0] == "user":
	latest_user = st.session_state.chat[-1][1]

	# Join intent rule
	join_msg = check_join_intent_rule(latest_user)
	if join_msg:
		st.session_state.chat.append(("assistant", join_msg))
		st.chat_message("assistant").markdown(join_msg)
		st.stop()

	# Program link rule
	link_answer = check_program_link_rule(latest_user, st.session_state.program_url)
	if link_answer:
		st.session_state.chat.append(("assistant", link_answer))
		st.chat_message("assistant").markdown(link_answer)
		st.stop()

	# Guards
	if not st.session_state.chunks or not st.session_state.retriever or not st.session_state.gemini_ready:
		answer = format_out_of_scope(st.session_state.contact_number)
		st.session_state.chat.append(("assistant", answer))
		st.chat_message("assistant").markdown(answer)
		st.stop()

	# Retrieve grounding
	retriever: SimpleRetriever = st.session_state.retriever
	top = retriever.top_k(latest_user, k=5)
	context = "\n\n".join(chunk for _, score, chunk in top) if top else ""

	# Gemini agent reply (cached client)
	client = get_client()
	fallback_contact = st.session_state.contact_number or "6360829123"
	is_first_turn = len([r for r, _ in st.session_state.chat if r == "user"]) == 1
	agent_answer = client.generate_agent_reply(st.session_state.chat, context, fallback_contact, is_first_turn)
	if agent_answer.strip().lower() == "insufficient_context":
		agent_answer = format_out_of_scope(st.session_state.contact_number)

	st.session_state.chat.append(("assistant", agent_answer))
	st.chat_message("assistant").markdown(agent_answer)
