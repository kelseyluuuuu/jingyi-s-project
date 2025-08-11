import re
import string
from dataclasses import dataclass
from typing import Tuple
from haystack import Document


@dataclass
class QualityThresholds:
    min_chars_per_chunk: int = 150
    min_alpha_ratio: float = 0.35
    max_punct_ratio: float = 0.35
    max_digit_ratio: float = 0.5
    # Note: unique_char_ratio is computed per-character; typical natural language has ~50-120 unique
    # characters over thousands of characters of text, so the ratio is usually around 0.01–0.05.
    # A 0.2 threshold was overly strict and filtered out nearly all chunks. Relax to 0.02.
    min_unique_char_ratio: float = 0.02
    # Chinese-specific
    min_cjk_ratio: float = 0.30


class ChunkQualityFilter:
    def __init__(self, thresholds: QualityThresholds | None = None):
        self.thresholds = thresholds or QualityThresholds()
        # Fallback punctuation char set (ASCII + common CJK punct)
        self._punct_chars = set(string.punctuation + '，。！？；：“”‘’—…（）【】《》、·')

    def _punct_ratio(self, text: str) -> float:
        # Try Unicode property categories via the 'regex' package semantics; fallback to char-set
        try:
            punct = re.findall(r"\p{P}|\p{S}", text)
            return len(punct) / max(1, len(text))
        except re.error:
            punct = sum(1 for ch in text if ch in self._punct_chars)
            return punct / max(1, len(text))

    def _alpha_ratio(self, text: str) -> float:
        alpha = sum(ch.isalpha() for ch in text)
        return alpha / max(1, len(text))

    def _digit_ratio(self, text: str) -> float:
        digits = sum(ch.isdigit() for ch in text)
        return digits / max(1, len(text))

    def _unique_char_ratio(self, text: str) -> float:
        return len(set(text)) / max(1, len(text))

    def _cjk_ratio(self, text: str) -> float:
        cjk = sum(1 for ch in text if re.match(r"[\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF]", ch))
        return cjk / max(1, len(text))

    def score(self, doc: Document) -> Tuple[float, dict]:
        text = doc.content or ""
        n = len(text)
        if n == 0:
            return 0.0, {"reason": "empty"}
        features = {
            "length": n,
            "alpha_ratio": self._alpha_ratio(text),
            "punct_ratio": self._punct_ratio(text),
            "digit_ratio": self._digit_ratio(text),
            "unique_char_ratio": self._unique_char_ratio(text),
            "cjk_ratio": self._cjk_ratio(text),
        }
        # Simple linear score: higher is better
        score = (
            0.40 * features["alpha_ratio"]
            + 0.15 * (1 - features["punct_ratio"]) 
            + 0.10 * (1 - features["digit_ratio"]) 
            + 0.25 * features["unique_char_ratio"]
            + 0.10 * features["cjk_ratio"]
        )
        return score, features

    def is_acceptable(self, doc: Document) -> Tuple[bool, dict]:
        text = doc.content or ""
        t = self.thresholds
        score, feats = self.score(doc)
        # Base checks
        if len(text) < t.min_chars_per_chunk:
            return False, {"reason": "too_short", **feats}
        if feats["punct_ratio"] > t.max_punct_ratio:
            return False, {"reason": "too_much_punct", **feats}
        if feats["digit_ratio"] > t.max_digit_ratio:
            return False, {"reason": "too_many_digits", **feats}
        if feats["unique_char_ratio"] < t.min_unique_char_ratio:
            return False, {"reason": "low_unique_chars", **feats}
        # Language-specific: if chunk tagged Chinese, require some CJK content
        is_chinese = doc.meta.get("language") == "chinese"
        if is_chinese and feats["cjk_ratio"] < t.min_cjk_ratio:
            return False, {"reason": "low_cjk_ratio", **feats}
        return True, {"reason": "ok", **feats}
