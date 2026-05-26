
"""
内在奖励模块 —— 好奇心驱动 + 成就感打分
模仿人类兴趣快乐，驱动AI主动探索思考，不被动等待指令

核心能力:
1. 好奇心评估：衡量问题的新颖度和信息增益
2. 成就感打分：评估推理完成度和质量
3. 一致性奖励：奖励逻辑自洽的推理
4. 重新思考决策：判断是否需要继续深入思考
"""
import math
from typing import Optional

from modules.base import BaseModule
from core.context import Context, RewardResult, CognitivePhase
from memory.mind import MindState
from memory.experience import ExperienceBank


class RewardModule(BaseModule):
    """内在奖励模块"""

    name = "reward"
    description = "好奇心驱动 + 成就感打分：评估思考质量，驱动主动探索"

    def __init__(self, config: dict = None, mind: MindState = None, experience: ExperienceBank = None):
        super().__init__(config)
        self.curiosity_weight = self.config.get("curiosity_weight", 0.4)
        self.achievement_weight = self.config.get("achievement_weight", 0.3)
        self.coherence_weight = self.config.get("coherence_weight", 0.3)
        self.reward_threshold = self.config.get("reward_threshold", 0.5)
        self.mind = mind or MindState()
        self.experience = experience or ExperienceBank()

    def process(self, context: Context) -> Context:
        """计算内在奖励"""
        # Step 1: 好奇心得分 —— 这个问题有多新颖？
        curiosity_score = self._evaluate_curiosity(context)

        # Step 2: 成就感得分 —— 推理完成度如何？
        achievement_score = self._evaluate_achievement(context)

        # Step 3: 一致性得分 —— 推理是否自洽？
        coherence_score = self._evaluate_coherence(context)

        # Step 4: 综合奖励
        total_reward = (
            self.curiosity_weight * curiosity_score +
            self.achievement_weight * achievement_score +
            self.coherence_weight * coherence_score
        )

        # Step 5: 判断是否需要重新思考
        should_rethink, rethink_reason = self._decide_rethink(
            total_reward, curiosity_score, achievement_score, coherence_score, context
        )

        # 构建结果
        context.reward_result = RewardResult(
            curiosity_score=curiosity_score,
            achievement_score=achievement_score,
            coherence_score=coherence_score,
            total_reward=total_reward,
            should_rethink=should_rethink,
            rethink_reason=rethink_reason,
        )

        # 更新心智状态
        self._update_mind(context, curiosity_score, total_reward)

        # 记录思考节点
        context.add_thought(
            phase=CognitivePhase.REWARD_FEEDBACK,
            input_summary=f"好奇:{curiosity_score:.2f} 成就:{achievement_score:.2f} 一致:{coherence_score:.2f}",
            output_summary=f"综合奖励:{total_reward:.2f} {'→需要重新思考' if should_rethink else '→满意'}",
            confidence=total_reward,
        )

        return context

    def _evaluate_curiosity(self, context: Context) -> float:
        """
        好奇心评估
        - 问题越新颖 → 好奇心越高
        - 与已知经验越不同 → 好奇心越高
        - 信息增益越大 → 好奇心越高
        """
        novelty = self._assess_novelty(context.query)
        info_gain = self._assess_info_gain(context)
        exploration_drive = self.mind.emotion_baseline.get("curiosity", 0.5)

        curiosity = 0.4 * novelty + 0.3 * info_gain + 0.3 * exploration_drive
        return min(1.0, max(0.0, curiosity))

    def _assess_novelty(self, query: str) -> float:
        """评估问题新颖度"""
        # 与历史经验比较
        similar_experiences = self.experience.search_similar(query, top_k=3)
        if not similar_experiences:
            return 1.0  # 全新问题，最高新颖度

        # 经验越少越新颖
        max_similarity = 0.5  # 简化：默认中等相似度
        novelty = 1.0 - max_similarity
        return max(0.0, novelty)

    def _assess_info_gain(self, context: Context) -> float:
        """评估信息增益"""
        gain = 0.5  # 基础增益

        if context.causal_result:
            # 因果链越长，信息增益越大
            chain_len = len(context.causal_result.cause_chain)
            gain += min(0.3, chain_len * 0.1)

            # 发现了根因，增益大
            if context.causal_result.root_cause:
                gain += 0.1

        if context.logic_result:
            # 发现矛盾 = 发现了新信息
            if context.logic_result.contradictions:
                gain += 0.1
            # 质疑了规则 = 拓展了认知边界
            if context.logic_result.questioned_rules:
                gain += 0.1

        return min(1.0, gain)

    def _evaluate_achievement(self, context: Context) -> float:
        """
        成就感评估
        - 推理完成度
        - 置信度水平
        - 是否找到了根因
        """
        achievement = 0.3  # 基础成就感（至少开始了思考）

        if context.causal_result:
            # 成功定性
            if context.causal_result.entity_type != "未知":
                achievement += 0.15
            # 找到根因
            if context.causal_result.root_cause and "待验证" not in context.causal_result.root_cause:
                achievement += 0.2
            # 置信度
            achievement += context.causal_result.confidence * 0.15

        if context.logic_result:
            # 逻辑校验通过
            if context.logic_result.is_valid:
                achievement += 0.1
            # 发现并修正了问题
            if context.logic_result.suggestions:
                achievement += 0.05

        return min(1.0, max(0.0, achievement))

    def _evaluate_coherence(self, context: Context) -> float:
        """
        一致性评估
        - 逻辑自洽程度
        - 因果链连贯性
        """
        coherence = 0.5  # 基础一致性

        if context.logic_result:
            coherence = context.logic_result.logic_score

        if context.causal_result:
            # 因果链连贯性
            chain = context.causal_result.cause_chain
            if chain:
                avg_conf = sum(c["confidence"] for c in chain) / len(chain)
                coherence = (coherence + avg_conf) / 2

        return min(1.0, max(0.0, coherence))

    def _decide_rethink(self, total_reward: float, curiosity: float,
                        achievement: float, coherence: float,
                        context: Context) -> tuple[bool, str]:
        """决定是否需要重新思考"""
        reasons = []

        # 综合奖励过低
        if total_reward < self.reward_threshold:
            reasons.append(f"综合奖励偏低({total_reward:.2f}<{self.reward_threshold})")

        # 好奇心高但成就感低 → 还没想够
        if curiosity > 0.6 and achievement < 0.4:
            reasons.append("好奇心强但成就感不足，值得继续深挖")

        # 一致性差
        if coherence < 0.4:
            reasons.append("推理一致性较差，需要修正逻辑")

        # 逻辑校验不通过
        if context.logic_result and not context.logic_result.is_valid:
            reasons.append("逻辑校验未通过")

        should_rethink = len(reasons) > 0
        rethink_reason = "; ".join(reasons) if reasons else "思考质量达标"

        return should_rethink, rethink_reason

    def _update_mind(self, context: Context, curiosity: float, total_reward: float):
        """更新心智状态"""
        # 好奇心高 → 提升好奇心基线
        if curiosity > 0.6:
            self.mind.update_emotion_baseline(curiosity_delta=0.05)

        # 奖励高 → 正向情绪
        if total_reward > 0.7:
            self.mind.update_emotion_baseline(valence_delta=0.1)
        elif total_reward < 0.3:
            self.mind.update_emotion_baseline(valence_delta=-0.05)

        # 将高置信度结论加入信念
        if context.causal_result and context.causal_result.confidence > 0.7:
            self.mind.add_belief(
                content=context.causal_result.root_cause,
                confidence=context.causal_result.confidence,
                source="reasoning",
            )
