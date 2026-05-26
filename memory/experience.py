
"""
经验库
存储历史思考经验，支持相似场景检索
让系统能"记住"过去怎么想的、犯了什么错、学到了什么
"""
from dataclasses import dataclass, field
import time


@dataclass
class Experience:
    """一条经验记录"""
    query: str                      # 原始问题
    conclusion: str                 # 最终结论
    thought_chain_summary: str      # 思考链摘要
    mistakes: list                  # 犯过的错误
    insights: list                  # 获得的洞察
    confidence: float               # 最终置信度
    iteration_count: int            # 迭代次数
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "query": self.query,
            "conclusion": self.conclusion,
            "mistakes": self.mistakes,
            "insights": self.insights,
            "confidence": self.confidence,
            "iterations": self.iteration_count,
        }


class ExperienceBank:
    """经验库"""

    def __init__(self, max_size: int = 1000):
        self.experiences: list[Experience] = []
        self.max_size = max_size

        # 错误模式库（从经验中提取的常见错误模式）
        self.error_patterns: list[dict] = []

        # 洞察库（从经验中提取的通用洞察）
        self.insight_pool: list[str] = []

    def add(self, experience: Experience):
        """添加经验"""
        self.experiences.append(experience)

        # 提取错误模式和洞察
        for mistake in experience.mistakes:
            self._add_error_pattern(mistake)
        for insight in experience.insights:
            if insight not in self.insight_pool:
                self.insight_pool.append(insight)

        # 控制容量
        if len(self.experiences) > self.max_size:
            self.experiences = self.experiences[-self.max_size:]

    def search_similar(self, query: str, top_k: int = 3) -> list[Experience]:
        """检索相似经验"""
        scored = []
        for exp in self.experiences:
            score = self._relevance(query, exp.query)
            scored.append((score, exp))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [exp for _, exp in scored[:top_k]]

    def get_common_mistakes(self, limit: int = 5) -> list[dict]:
        """获取常见错误模式"""
        return sorted(self.error_patterns, key=lambda x: x["count"], reverse=True)[:limit]

    def get_relevant_insights(self, query: str, limit: int = 3) -> list[str]:
        """获取与当前问题相关的洞察"""
        # 简单实现：返回最近的洞察
        # 后续可替换为语义检索
        return self.insight_pool[-limit:]

    def _add_error_pattern(self, mistake: str):
        """添加错误模式"""
        for pattern in self.error_patterns:
            if pattern["pattern"] == mistake:
                pattern["count"] += 1
                return
        self.error_patterns.append({"pattern": mistake, "count": 1})

    def _relevance(self, query1: str, query2: str) -> float:
        """简单相关性计算"""
        words1 = set(query1)
        words2 = set(query2)
        if not words1 or not words2:
            return 0.0
        intersection = words1 & words2
        union = words1 | words2
        return len(intersection) / len(union)

    def stats(self) -> dict:
        """经验库统计"""
        return {
            "total_experiences": len(self.experiences),
            "total_error_patterns": len(self.error_patterns),
            "total_insights": len(self.insight_pool),
            "avg_confidence": (
                sum(e.confidence for e in self.experiences) / len(self.experiences)
                if self.experiences else 0
            ),
        }

    def __repr__(self):
        return f"<ExperienceBank(experiences={len(self.experiences)}, insights={len(self.insight_pool)})>"
