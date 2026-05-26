
"""
持久化存储
支持跨会话保存和恢复心智状态、经验库、智能体画像
使用 JSON 文件存储，简单可靠
"""
import json
import os
import time
from typing import Optional

from memory.mind import MindState, Belief
from memory.experience import ExperienceBank, Experience


class Persistence:
    """持久化存储管理器"""

    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.mind_file = os.path.join(data_dir, "mind.json")
        self.experience_file = os.path.join(data_dir, "experience.json")
        self.agents_file = os.path.join(data_dir, "agents.json")
        self.history_file = os.path.join(data_dir, "history.json")

    def save_mind(self, mind: MindState):
        """保存心智状态"""
        data = {
            "saved_at": time.time(),
            "beliefs": [
                {
                    "content": b.content,
                    "confidence": b.confidence,
                    "source": b.source,
                    "created_at": b.created_at,
                    "updated_at": b.updated_at,
                    "reinforcement_count": b.reinforcement_count,
                }
                for b in mind.beliefs
            ],
            "preferences": mind.preferences,
            "emotion_baseline": mind.emotion_baseline,
            "known_domains": mind.known_domains,
            "unknown_domains": mind.unknown_domains,
            "iteration_count": mind.iteration_count,
            "total_questions_asked": mind.total_questions_asked,
            "total_rethink_count": mind.total_rethink_count,
        }
        self._write_json(self.mind_file, data)

    def load_mind(self, mind: MindState) -> bool:
        """加载心智状态"""
        data = self._read_json(self.mind_file)
        if not data:
            return False

        # 恢复信念
        mind.beliefs = []
        for b_data in data.get("beliefs", []):
            belief = Belief(
                content=b_data["content"],
                confidence=b_data["confidence"],
                source=b_data.get("source", "reasoning"),
            )
            belief.created_at = b_data.get("created_at", time.time())
            belief.updated_at = b_data.get("updated_at", time.time())
            belief.reinforcement_count = b_data.get("reinforcement_count", 0)
            mind.beliefs.append(belief)

        # 恢复其他状态
        mind.preferences = data.get("preferences", {})
        mind.emotion_baseline = data.get("emotion_baseline", {
            "valence": 0.0, "arousal": 0.3, "curiosity": 0.5
        })
        mind.known_domains = data.get("known_domains", [])
        mind.unknown_domains = data.get("unknown_domains", [])
        mind.iteration_count = data.get("iteration_count", 0)
        mind.total_questions_asked = data.get("total_questions_asked", 0)
        mind.total_rethink_count = data.get("total_rethink_count", 0)

        return True

    def save_experience(self, bank: ExperienceBank):
        """保存经验库"""
        data = {
            "saved_at": time.time(),
            "experiences": [
                {
                    "query": e.query,
                    "conclusion": e.conclusion,
                    "thought_chain_summary": e.thought_chain_summary,
                    "mistakes": e.mistakes,
                    "insights": e.insights,
                    "confidence": e.confidence,
                    "iteration_count": e.iteration_count,
                    "created_at": e.created_at,
                }
                for e in bank.experiences
            ],
            "error_patterns": bank.error_patterns,
            "insight_pool": bank.insight_pool,
        }
        self._write_json(self.experience_file, data)

    def load_experience(self, bank: ExperienceBank) -> bool:
        """加载经验库"""
        data = self._read_json(self.experience_file)
        if not data:
            return False

        bank.experiences = []
        for e_data in data.get("experiences", []):
            exp = Experience(
                query=e_data["query"],
                conclusion=e_data["conclusion"],
                thought_chain_summary=e_data.get("thought_chain_summary", ""),
                mistakes=e_data.get("mistakes", []),
                insights=e_data.get("insights", []),
                confidence=e_data.get("confidence", 0.5),
                iteration_count=e_data.get("iteration_count", 1),
            )
            exp.created_at = e_data.get("created_at", time.time())
            bank.experiences.append(exp)

        bank.error_patterns = data.get("error_patterns", [])
        bank.insight_pool = data.get("insight_pool", [])

        # 控制容量
        max_size = bank.max_size
        if len(bank.experiences) > max_size:
            bank.experiences = bank.experiences[-max_size:]

        return True

    def save_agents(self, agents_data: dict):
        """保存智能体画像"""
        self._write_json(self.agents_file, {
            "saved_at": time.time(),
            "agents": agents_data,
        })

    def load_agents(self) -> dict:
        """加载智能体画像"""
        data = self._read_json(self.agents_file)
        if not data:
            return {}
        return data.get("agents", {})

    def save_history(self, history: list):
        """保存迭代历史"""
        self._write_json(self.history_file, {
            "saved_at": time.time(),
            "history": history,
        })

    def load_history(self) -> list:
        """加载迭代历史"""
        data = self._read_json(self.history_file)
        if not data:
            return []
        return data.get("history", [])

    def save_all(self, mind: MindState, experience: ExperienceBank,
                 agents_data: dict = None, history: list = None):
        """一键保存所有状态"""
        self.save_mind(mind)
        self.save_experience(experience)
        if agents_data:
            self.save_agents(agents_data)
        if history:
            self.save_history(history)

    def load_all(self, mind: MindState, experience: ExperienceBank) -> dict:
        """一键加载所有状态"""
        mind_loaded = self.load_mind(mind)
        exp_loaded = self.load_experience(experience)
        agents_data = self.load_agents()
        history = self.load_history()
        return {
            "mind_loaded": mind_loaded,
            "experience_loaded": exp_loaded,
            "agents": agents_data,
            "history": history,
        }

    def _write_json(self, filepath: str, data: dict):
        """写入 JSON 文件"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _read_json(self, filepath: str) -> Optional[dict]:
        """读取 JSON 文件"""
        if not os.path.exists(filepath):
            return None
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return None

    def clear(self):
        """清除所有持久化数据"""
        for filepath in [self.mind_file, self.experience_file,
                         self.agents_file, self.history_file]:
            if os.path.exists(filepath):
                os.remove(filepath)
