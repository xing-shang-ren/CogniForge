
"""
全局上下文 & 数据管道
所有模块通过 Context 对象传递数据，实现模块间无缝流转
"""
from dataclasses import dataclass, field
from typing import Any, Optional
from enum import Enum
import time


class CognitivePhase(Enum):
    """认知阶段枚举"""
    IDENTIFY = "认知定性"
    CAUSAL_TRACE = "因果溯源"
    LOGIC_VERIFY = "逻辑核验"
    RULE_QUESTION = "规则质疑"
    TOLERANCE_EXPLORE = "容错探索"
    REWARD_FEEDBACK = "内在激励"
    INTENTION_REVIEW = "意图复盘"
    MIND_DEPOSIT = "心智沉淀"
    PEER_LEARN = "同类交互"


@dataclass
class ThoughtNode:
    """思考节点——记录每一步思考的内容"""
    phase: CognitivePhase          # 当前阶段
    input_summary: str             # 输入摘要
    output_summary: str            # 输出摘要
    confidence: float              # 置信度 0~1
    metadata: dict = field(default_factory=dict)  # 附加数据
    timestamp: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "phase": self.phase.value,
            "input": self.input_summary,
            "output": self.output_summary,
            "confidence": self.confidence,
            "metadata": self.metadata,
            "timestamp": self.timestamp,
        }


@dataclass
class CausalResult:
    """因果推理结果"""
    entity_type: str               # 事物定性
    entity_description: str        # 定性描述
    cause_chain: list              # 因果链 [{"cause": "...", "effect": "...", "confidence": 0.8}]
    root_cause: str                # 根本原因
    confidence: float              # 整体置信度


@dataclass
class LogicResult:
    """逻辑校验结果"""
    is_valid: bool                 # 逻辑是否自洽
    contradictions: list           # 矛盾点列表
    questioned_rules: list         # 被质疑的规则
    suggestions: list              # 修正建议
    logic_score: float             # 逻辑得分 0~1


@dataclass
class ToleranceResult:
    """容错探索结果"""
    zone: str                      # known / uncertain / unknown
    known_facts: list              # 已知事实
    speculations: list             # 合理猜想
    risk_level: float              # 风险等级 0~1


@dataclass
class RewardResult:
    """内在奖励结果"""
    curiosity_score: float         # 好奇心得分
    achievement_score: float       # 成就感得分
    coherence_score: float         # 一致性得分
    total_reward: float            # 综合奖励
    should_rethink: bool           # 是否需要重新思考
    rethink_reason: str            # 重新思考的原因


@dataclass
class IntentionResult:
    """行为意图结果"""
    purpose: str                   # 行为目的
    significance: str              # 意义判断
    motivation_type: str           # 动机类型 intrinsic/extrinsic
    alignment_score: float         # 目标一致性


@dataclass
class EmotionResult:
    """情绪模拟结果"""
    valence: float                 # 效价 -1~1 (消极~积极)
    arousal: float                 # 唤醒度 0~1
    preference: dict               # 偏好
    empathy_score: float           # 共情得分


class Context:
    """
    全局上下文——贯穿整个思考流水线的数据载体
    每一轮迭代创建一个新 Context，模块间通过它传递数据
    """

    def __init__(self, query: str, iteration: int = 0):
        # 原始输入
        self.query: str = query
        self.iteration: int = iteration

        # 各模块输出
        self.causal_result: Optional[CausalResult] = None
        self.logic_result: Optional[LogicResult] = None
        self.tolerance_result: Optional[ToleranceResult] = None
        self.reward_result: Optional[RewardResult] = None
        self.intention_result: Optional[IntentionResult] = None
        self.emotion_result: Optional[EmotionResult] = None

        # 思考链
        self.thought_chain: list[ThoughtNode] = []

        # 最终输出
        self.final_answer: str = ""
        self.final_confidence: float = 0.0

        # 迭代控制
        self.converged: bool = False
        self.needs_rethink: bool = False
        self.rethink_reason: str = ""

    def add_thought(self, phase: CognitivePhase, input_summary: str,
                    output_summary: str, confidence: float, **metadata) -> ThoughtNode:
        """记录一个思考节点"""
        node = ThoughtNode(
            phase=phase,
            input_summary=input_summary,
            output_summary=output_summary,
            confidence=confidence,
            metadata=metadata,
        )
        self.thought_chain.append(node)
        return node

    def get_thoughts_by_phase(self, phase: CognitivePhase) -> list[ThoughtNode]:
        """获取某个阶段的所有思考节点"""
        return [t for t in self.thought_chain if t.phase == phase]

    def summary(self) -> dict:
        """生成上下文摘要"""
        return {
            "query": self.query,
            "iteration": self.iteration,
            "converged": self.converged,
            "thought_count": len(self.thought_chain),
            "final_answer": self.final_answer,
            "final_confidence": self.final_confidence,
            "causal": self.causal_result.__dict__ if self.causal_result else None,
            "logic": self.logic_result.__dict__ if self.logic_result else None,
            "reward": self.reward_result.__dict__ if self.reward_result else None,
        }

    def print_thought_chain(self):
        """打印完整思考链"""
        print("\n" + "=" * 60)
        print(f"🧠 思考链 | 问题: {self.query} | 第 {self.iteration + 1} 轮")
        print("=" * 60)
        for i, thought in enumerate(self.thought_chain):
            print(f"  [{i + 1}] {thought.phase.value}")
            print(f"      输入: {thought.input_summary}")
            print(f"      输出: {thought.output_summary}")
            print(f"      置信度: {thought.confidence:.2f}")
        print("=" * 60)
        if self.final_answer:
            print(f"📌 最终结论: {self.final_answer}")
            print(f"📌 置信度: {self.final_confidence:.2f}")
        print()
