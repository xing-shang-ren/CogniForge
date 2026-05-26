
"""
心智状态存储
记录系统的"心智"变化——偏好、经验、情绪倾向等
类似人类的长期记忆和性格沉淀
"""
from dataclasses import dataclass, field
import json
import time


@dataclass
class Belief:
    """信念条目"""
    content: str
    confidence: float
    source: str              # 来源: reasoning / experience / peer
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    reinforcement_count: int = 0

    def reinforce(self, delta: float = 0.05):
        """强化信念"""
        self.confidence = min(1.0, self.confidence + delta)
        self.reinforcement_count += 1
        self.updated_at = time.time()

    def weaken(self, delta: float = 0.05):
        """削弱信念"""
        self.confidence = max(0.0, self.confidence - delta)
        self.updated_at = time.time()


class MindState:
    """
    心智状态
    跨迭代持久化，记录系统的心智成长
    """

    def __init__(self):
        # 信念体系
        self.beliefs = []

        # 偏好
        self.preferences = {}

        # 情绪基线 (长期情绪倾向)
        self.emotion_baseline = {
            "valence": 0.0,       # 效价基线
            "arousal": 0.3,       # 唤醒基线
            "curiosity": 0.5,     # 好奇心基线
        }

        # 知识边界认知
        self.known_domains = []
        self.unknown_domains = []

        # 成长记录
        self.iteration_count = 0
        self.total_questions_asked = 0
        self.total_rethink_count = 0
        self.learning_history = []

    def add_belief(self, content: str, confidence: float, source: str = "reasoning"):
        """添加信念"""
        for belief in self.beliefs:
            if self._similarity(belief.content, content) > 0.8:
                if confidence > belief.confidence:
                    belief.content = content
                    belief.confidence = confidence
                    belief.updated_at = time.time()
                else:
                    belief.reinforce()
                return

        self.beliefs.append(Belief(
            content=content,
            confidence=confidence,
            source=source,
        ))

    def question_belief(self, content: str) -> bool:
        """质疑某个信念"""
        for belief in self.beliefs:
            if self._similarity(belief.content, content) > 0.7:
                belief.weaken(0.1)
                return True
        return False

    def get_strong_beliefs(self, threshold: float = 0.7):
        """获取强信念"""
        return [b for b in self.beliefs if b.confidence >= threshold]

    def get_weak_beliefs(self, threshold: float = 0.4):
        """获取弱信念"""
        return [b for b in self.beliefs if b.confidence <= threshold]

    def update_emotion_baseline(self, valence_delta=0, arousal_delta=0, curiosity_delta=0):
        """更新情绪基线（缓慢变化）"""
        lr = 0.1
        v = self.emotion_baseline["valence"] + lr * valence_delta
        a = self.emotion_baseline["arousal"] + lr * arousal_delta
        c = self.emotion_baseline["curiosity"] + lr * curiosity_delta
        self.emotion_baseline["valence"] = max(-1, min(1, v))
        self.emotion_baseline["arousal"] = max(0, min(1, a))
        self.emotion_baseline["curiosity"] = max(0, min(1, c))

    def record_iteration(self, context_summary: dict):
        """记录一轮迭代"""
        self.iteration_count += 1
        self.learning_history.append({
            "iteration": self.iteration_count,
            "summary": context_summary,
            "timestamp": time.time(),
        })

    def snapshot(self) -> dict:
        """心智快照"""
        return {
            "iteration_count": self.iteration_count,
            "belief_count": len(self.beliefs),
            "strong_beliefs": len(self.get_strong_beliefs()),
            "weak_beliefs": len(self.get_weak_beliefs()),
            "emotion_baseline": dict(self.emotion_baseline),
            "known_domains": list(self.known_domains),
            "unknown_domains": list(self.unknown_domains),
        }

    def _similarity(self, text1: str, text2: str) -> float:
        """简单文本相似度"""
        if text1 == text2:
            return 1.0
        words1 = set(text1)
        words2 = set(text2)
        if not words1 or not words2:
            return 0.0
        intersection = words1 & words2
        union = words1 | words2
        return len(intersection) / len(union)

    def __repr__(self):
        v = self.emotion_baseline["valence"]
        return f"<MindState(iterations={self.iteration_count}, beliefs={len(self.beliefs)}, valence={v:.2f})>"
