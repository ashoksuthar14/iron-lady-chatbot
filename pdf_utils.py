import re
from typing import List
import pdfplumber


def extract_text_from_pdf(file_path: str) -> str:
	"""Extract raw text from a PDF using pdfplumber with simple fallbacks."""
	texts: List[str] = []
	with pdfplumber.open(file_path) as pdf:
		for page in pdf.pages:
			# 1) default extraction
			txt = page.extract_text() or ""
			# 2) try tweaked tolerances if empty/very short
			if len((txt or "").strip()) < 10:
				try:
					txt2 = page.extract_text(x_tolerance=1.5, y_tolerance=2.0) or ""
					if len(txt2.strip()) > len(txt.strip()):
						txt = txt2
				except Exception:
					pass
			# 3) words-based fallback
			if len((txt or "").strip()) < 10:
				try:
					words = page.extract_words() or []
					if words:
						ordered = sorted(words, key=lambda w: (round(w.get('top', 0), 1), w.get('x0', 0)))
						txt3 = " ".join(w.get("text", "") for w in ordered if w.get("text"))
						if len(txt3.strip()) > len(txt.strip()):
							txt = txt3
				except Exception:
					pass
			if txt:
				texts.append(txt)
	return "\n".join(texts)


def preprocess_text(text: str) -> str:
	"""Basic cleanup: normalize spaces and remove excessive newlines."""
	text = re.sub(r"\r\n|\r", "\n", text)
	text = re.sub(r"\n{3,}", "\n\n", text)
	text = re.sub(r"[\t\u00A0]", " ", text)
	text = re.sub(r"\s{2,}", " ", text)
	return text.strip()


def chunk_text(text: str, chunk_size: int = 1200, overlap: int = 200) -> List[str]:
	"""Split text into overlapping chunks by characters. Keeps words intact where possible."""
	words = text.split()
	chunks: List[str] = []
	current: List[str] = []
	current_len = 0

	for word in words:
		if current_len + len(word) + 1 <= chunk_size:
			current.append(word)
			current_len += len(word) + 1
		else:
			if current:
				chunks.append(" ".join(current))
			# overlap: keep last tokens from previous chunk
			overlap_tokens = []
			acc = 0
			for w in reversed(current):
				if acc + len(w) + 1 <= overlap:
					overlap_tokens.append(w)
					acc += len(w) + 1
				else:
					break
			current = list(reversed(overlap_tokens)) + [word]
			current_len = sum(len(w) + 1 for w in current)

	if current:
		chunks.append(" ".join(current))

	# Final filter of empty chunks
	return [c for c in chunks if c.strip()]


def extract_contact_numbers(text: str) -> List[str]:
	"""Extract likely contact numbers from text (India formats + generic)."""
	patterns = [
		r"\b(?:\+91[- ]?)?[6-9]\d{9}\b",  # India mobile
		r"\b\+?\d[\d\- ]{7,}\d\b",      # generic international
	]
	found: List[str] = []
	for pat in patterns:
		found.extend(re.findall(pat, text))
	# Deduplicate preserving order
	seen = set()
	unique: List[str] = []
	for num in found:
		if num not in seen:
			seen.add(num)
			unique.append(num)
	return unique


def extract_urls(text: str) -> List[str]:
	url_pattern = r"https?://[^\s)]+"
	return re.findall(url_pattern, text)
