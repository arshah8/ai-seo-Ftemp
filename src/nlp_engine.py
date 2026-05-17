"""
NLP engine: Flair NER (lazy load) with optional spaCy fallback.
"""

import gc
import logging
import os
import re
from collections import Counter
from typing import Dict, List, Optional

logger = logging.getLogger(__name__)

CHUNK_SIZE = 4000


class NLPEngine:
    """Entity extraction and TF-IDF gap analysis."""

    def __init__(self, backend: Optional[str] = None):
        self.backend = (backend or os.getenv("NLP_BACKEND", "flair")).lower()
        self._ner_tagger = None
        self._spacy_nlp = None

    def _load_ner(self) -> None:
        if self.backend == "spacy":
            if self._spacy_nlp is None:
                import spacy

                try:
                    self._spacy_nlp = spacy.load("en_core_web_sm")
                except OSError:
                    logger.warning("spaCy en_core_web_sm not installed; NER disabled")
            return

        if self._ner_tagger is None:
            from flair.nn import Classifier

            self._ner_tagger = Classifier.load("ner-fast")
            logger.info("Loaded Flair ner-fast model")

    def unload(self) -> None:
        """Release NLP models from memory before LLM calls."""
        if self._ner_tagger is not None:
            del self._ner_tagger
            self._ner_tagger = None
        if self._spacy_nlp is not None:
            del self._spacy_nlp
            self._spacy_nlp = None
        gc.collect()

    def _chunks(self, text: str) -> List[str]:
        text = text.strip()
        if len(text) <= CHUNK_SIZE:
            return [text]
        parts = []
        for i in range(0, len(text), CHUNK_SIZE):
            parts.append(text[i : i + CHUNK_SIZE])
        return parts

    def extract_entities(self, text: str) -> List[dict]:
        """Extract named entities from text."""
        if not text.strip():
            return []

        self._load_ner()
        entities: List[dict] = []

        if self.backend == "spacy" and self._spacy_nlp:
            for chunk in self._chunks(text):
                doc = self._spacy_nlp(chunk)
                for ent in doc.ents:
                    if ent.label_ in ("ORG", "PERSON", "GPE", "LOC", "PRODUCT", "EVENT"):
                        entities.append(
                            {
                                "text": ent.text,
                                "type": ent.label_,
                                "score": 1.0,
                            }
                        )
            return entities

        if self._ner_tagger is None:
            return []

        from flair.data import Sentence

        for chunk in self._chunks(text):
            sentence = Sentence(chunk)
            self._ner_tagger.predict(sentence)
            for span in sentence.get_spans("ner"):
                entities.append(
                    {
                        "text": span.text,
                        "type": span.tag,
                        "score": float(span.score),
                    }
                )

        return entities

    def extract_topical_entities(self, texts: List[str], top_n: int = 25) -> List[str]:
        """Rank entities by frequency across competitor content."""
        counter: Counter = Counter()
        for text in texts:
            if isinstance(text, list):
                text = " ".join(str(p) for p in text)
            if not text:
                continue
            for ent in self.extract_entities(str(text)):
                name = ent["text"].strip()
                if len(name) > 2 and name.lower() not in ("the", "and", "for"):
                    counter[name] += 1

        return [name for name, _ in counter.most_common(top_n)]

    def score_content_coverage(self, content: str, required_entities: List[str]) -> float:
        """Score entity coverage 0-100."""
        if not required_entities:
            return 100.0
        content_lower = content.lower()
        found = sum(1 for e in required_entities if e.lower() in content_lower)
        return round(100.0 * found / len(required_entities), 1)

    def calculate_tfidf_keywords(
        self, content: str, competitor_contents: List[str], top_n: int = 15
    ) -> List[str]:
        """Terms high in competitors but missing/weak in our content."""
        try:
            from sklearn.feature_extraction.text import TfidfVectorizer
        except ImportError:
            return []

        docs = [content] + [c for c in competitor_contents if c]
        if len(docs) < 2:
            return []

        vectorizer = TfidfVectorizer(
            max_features=500,
            stop_words="english",
            ngram_range=(1, 2),
            min_df=1,
        )
        try:
            matrix = vectorizer.fit_transform(docs)
        except ValueError:
            return []

        features = vectorizer.get_feature_names_out()
        our_scores = matrix[0].toarray()[0]
        comp_avg = matrix[1:].mean(axis=0).A1 if matrix.shape[0] > 1 else matrix[0].toarray()[0]

        gaps = []
        for i, term in enumerate(features):
            if comp_avg[i] > 0.05 and our_scores[i] < comp_avg[i] * 0.5:
                gaps.append((term, comp_avg[i] - our_scores[i]))

        gaps.sort(key=lambda x: x[1], reverse=True)
        return [t for t, _ in gaps[:top_n]]

    def suggest_link_paragraphs(
        self, paragraphs: List[str], anchor: str, top_k: int = 3
    ) -> List[int]:
        """Return paragraph indices most relevant for placing an external link."""
        anchor_terms = set(re.findall(r"\w+", anchor.lower()))
        scores = []
        for i, para in enumerate(paragraphs):
            words = set(re.findall(r"\w+", para.lower()))
            overlap = len(anchor_terms & words)
            scores.append((i, overlap))
        scores.sort(key=lambda x: x[1], reverse=True)
        return [i for i, s in scores[:top_k] if s > 0]
