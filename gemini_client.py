import os
from typing import Optional, List, Tuple
import google.generativeai as genai


DEFAULT_MODEL = "gemini-2.5-flash"


class GeminiClient:
	def __init__(self, api_key: Optional[str] = None, model_name: str = DEFAULT_MODEL):
		self.api_key = api_key or os.getenv("GEMINI_API_KEY", "")
		if not self.api_key:
			raise ValueError("GEMINI_API_KEY not set. Provide it via env or parameter.")
		genai.configure(api_key=self.api_key)
		self.model = genai.GenerativeModel(model_name)

	def generate(self, question: str, context: str, contact_fallback: str) -> str:
		system_rules = (
			"You are an assistant that answers strictly from the provided context. "
			"If the answer is not found in the context, reply with the single token INSUFFICIENT_CONTEXT. "
			"Be concise and factual, avoid speculation."
		)
		prompt = (
			f"SYSTEM RULES:\n{system_rules}\n\n"
			f"CONTEXT FROM MATERIAL (verbatim, may include multiple chunks):\n{context}\n\n"
			f"QUESTION:\n{question}\n\n"
			f"RESPONSE:"
		)
		resp = self.model.generate_content(prompt)
		text = (resp.text or "").strip()
		normalized = text.lower().replace(" ", "")
		if "insufficient_context" in normalized:
			return f"For more details, please contact us at: {contact_fallback}"
		return text

	def generate_agent_reply(self, history: List[Tuple[str, str]], context: str, contact_fallback: str, is_first_turn: bool) -> str:
		persona = (
			"You are a warm, motivating human-like agent for Iron Lady's Leadership Essentials Program. "
			"Behaviors: 1) Greet naturally, 2) Ask what they are looking for, 3) Briefly explain the program on the first turn only, "
			"4) Answer questions strictly using the provided context, 5) Encourage and motivate them to join with a concise, positive nudge, "
			"6) If information is not in context, reply with INSUFFICIENT_CONTEXT."
		)
		# Build a simple chat transcript
		lines: List[str] = [
			f"SYSTEM:\n{persona}",
			"CONTEXT:\n" + context,
			"CHAT HISTORY:",
		]
		for role, msg in history:
			role_name = "User" if role == "user" else "Assistant"
			lines.append(f"{role_name}: {msg}")
		lines.append("Assistant:")
		if is_first_turn:
			lines.append("(Start with a friendly greeting, one-line program overview, and one question to understand their need.)")
		prompt = "\n".join(lines)
		resp = self.model.generate_content(prompt)
		text = (resp.text or "").strip()
		normalized = text.lower().replace(" ", "")
		if "insufficient_context" in normalized:
			return f"For more details, please contact us at: {contact_fallback}"
		return text

	def extract_text_from_image(self, image_path: str) -> str:
		# Infer mime type from extension
		ext = os.path.splitext(image_path)[1].lower()
		mime = "image/png" if ext == ".png" else "image/jpeg"
		with open(image_path, "rb") as f:
			image_bytes = f.read()
		prompt = (
			"Extract all readable text from this program material. "
			"Preserve headings, bullet points, and formatting as plain text. "
			"Return plain text only."
		)
		resp = self.model.generate_content([
			{"mime_type": mime, "data": image_bytes},
			prompt,
		])
		return (resp.text or "").strip()
