from typing import List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class SimpleRetriever:
	def __init__(self, chunks: List[str]):
		# Filter empty/whitespace-only chunks
		self.chunks = [c for c in chunks if isinstance(c, str) and c.strip()]
		if not self.chunks:
			self.vectorizer = None
			self.matrix = None
			return
		# Try with English stop words; if empty-vocab occurs, retry without stop words
		try:
			self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, stop_words='english')
			self.matrix = self.vectorizer.fit_transform(self.chunks)
		except ValueError:
			self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, stop_words=None)
			self.matrix = self.vectorizer.fit_transform(self.chunks)

	def top_k(self, query: str, k: int = 5) -> List[Tuple[int, float, str]]:
		if not self.chunks or self.vectorizer is None or self.matrix is None:
			return []
		query_vec = self.vectorizer.transform([query])
		sims = cosine_similarity(query_vec, self.matrix).flatten()
		ranked = sorted(enumerate(sims), key=lambda x: x[1], reverse=True)
		results: List[Tuple[int, float, str]] = []
		for idx, score in ranked[:k]:
			results.append((idx, float(score), self.chunks[idx]))
		return results
