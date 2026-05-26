
"""
语义引擎
提供语义相似度计算和文本嵌入能力
优先使用本地模型，降级到简单算法
"""
import math
import hashlib
import re
from typing import List, Optional

# 中文标点 unicode 范围
_PUNCT_RE = re.compile(
    r"[\u3000-\u303f\uff00-\uffef\u2000-\u206f\s,.!?;:\"\'\-]+")


class SemanticEngine:
    """语义引擎"""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.mode = "jaccard"
        self.model = None
        self._init_engine()

    def _init_engine(self):
        if self.config.get("use_embedding", True):
            try:
                from sentence_transformers import SentenceTransformer
                model_name = self.config.get(
                    "model_name", "paraphrase-multilingual-MiniLM-L12-v2")
                self.model = SentenceTransformer(model_name)
                self.mode = "embedding"
                return
            except ImportError:
                pass
            except Exception:
                pass

        try:
            import numpy  # noqa
            self.mode = "tfidf"
        except ImportError:
            self.mode = "jaccard"

    def similarity(self, text1: str, text2: str) -> float:
        if not text1 or not text2:
            return 0.0
        if self.mode == "embedding" and self.model:
            return self._embedding_similarity(text1, text2)
        elif self.mode == "tfidf":
            return self._tfidf_similarity(text1, text2)
        else:
            return self._jaccard_similarity(text1, text2)

    def embed(self, text: str) -> list:
        if self.mode == "embedding" and self.model:
            return self.model.encode(text).tolist()
        return self._simple_hash_embed(text)

    def batch_similarity(self, query: str, candidates: List[str]) -> List[float]:
        if self.mode == "embedding" and self.model:
            import numpy as np
            query_emb = self.model.encode(query)
            candidate_embs = self.model.encode(candidates)
            scores = []
            for c_emb in candidate_embs:
                denom = np.linalg.norm(query_emb) * np.linalg.norm(c_emb) + 1e-8
                score = float(query_emb @ c_emb / denom)
                scores.append(max(0.0, min(1.0, (score + 1) / 2)))
            return scores
        return [self.similarity(query, c) for c in candidates]

    def _embedding_similarity(self, text1: str, text2: str) -> float:
        import numpy as np
        emb1 = self.model.encode(text1)
        emb2 = self.model.encode(text2)
        denom = np.linalg.norm(emb1) * np.linalg.norm(emb2) + 1e-8
        score = float(emb1 @ emb2 / denom)
        return max(0.0, min(1.0, (score + 1) / 2))

    def _tfidf_similarity(self, text1: str, text2: str) -> float:
        import numpy as np
        tokens1 = self._tokenize(text1)
        tokens2 = self._tokenize(text2)
        if not tokens1 or not tokens2:
            return 0.0
        all_tokens = set(tokens1 + tokens2)
        tf1 = self._compute_tf(tokens1, all_tokens)
        tf2 = self._compute_tf(tokens2, all_tokens)
        vec1 = np.array([tf1.get(t, 0) for t in all_tokens])
        vec2 = np.array([tf2.get(t, 0) for t in all_tokens])
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        if norm1 == 0 or norm2 == 0:
            return 0.0
        return float(np.dot(vec1, vec2) / (norm1 * norm2))

    def _jaccard_similarity(self, text1: str, text2: str) -> float:
        if text1 == text2:
            return 1.0
        set1 = set(self._bigrams(text1))
        set2 = set(self._bigrams(text2))
        if not set1 or not set2:
            return 0.0
        intersection = set1 & set2
        union = set1 | set2
        return len(intersection) / len(union)

    def _tokenize(self, text: str) -> list:
        tokens = []
        segments = _PUNCT_RE.split(text)
        for seg in segments:
            seg = seg.strip()
            if not seg:
                continue
            if len(seg) <= 2:
                tokens.append(seg)
            else:
                for i in range(len(seg) - 1):
                    tokens.append(seg[i:i+2])
                tokens.append(seg)
        return tokens

    def _compute_tf(self, tokens: list, vocab: set) -> dict:
        tf = {}
        total = len(tokens) if tokens else 1
        for t in tokens:
            if t in vocab:
                tf[t] = tf.get(t, 0) + 1
        for k in tf:
            tf[k] /= total
        return tf

    def _bigrams(self, text: str) -> list:
        return [text[i:i+2] for i in range(len(text) - 1)]

    def _simple_hash_embed(self, text: str, dim: int = 64) -> list:
        embed = [0.0] * dim
        for i in range(dim):
            h = hashlib.md5("{}_{}".format(text, i).encode()).hexdigest()
            embed[i] = int(h[:8], 16) / 0xFFFFFFFF
        return embed

    def get_status(self) -> dict:
        return {"mode": self.mode, "model_loaded": self.model is not None}
