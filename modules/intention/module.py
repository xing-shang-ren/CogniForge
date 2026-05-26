
"""
行为意图模块 - 动机推理 + 意义判断
判断做事的目的与意义，区分内在驱动和外在驱动

核心能力:
1. 目的识别：识别行为/思考的目的是什么
2. 意义判断：评估行为的意义和价值
3. 动机分类：区分内在动机和外在动机
4. 目标一致性：评估当前行为与长期目标的对齐程度
"""
import re
from modules.base import BaseModule
from core.context import Context, IntentionResult, CognitivePhase
from memory.mind import MindState


# 动机关键词
INTRINSIC_KEYWORDS = [
    "好奇", "兴趣", "想知道", "探索", "理解", "发现",
    "学习", "成长", "满足", "享受", "热爱",
]

EXTRINSIC_KEYWORDS = [
    "必须", "要求", "任务", "目标", "需要", "应该",
    "期望", "标准", "考核", "结果", "效率",
]


class IntentionModule(BaseModule):
    """行为意图模块"""

    name = "intention"
    description = "动机推理 + 意义判断：识别行为目的，评估意义价值"

    def __init__(self, config: dict = None, mind: MindState = None):
        super().__init__(config)
        self.mind = mind or MindState()

    def process(self, context: Context) -> Context:
        """执行行为意图分析"""
        query = context.query

        # Step 1: 识别目的
        purpose = self._identify_purpose(context)

        # Step 2: 判断意义
        significance = self._evaluate_significance(context, purpose)

        # Step 3: 分类动机
        motivation_type = self._classify_motivation(query)

        # Step 4: 评估目标一致性
        alignment_score = self._evaluate_alignment(context, purpose)

        # 构建结果
        context.intention_result = IntentionResult(
            purpose=purpose,
            significance=significance,
            motivation_type=motivation_type,
            alignment_score=alignment_score,
        )

        # 更新心智偏好
        self._update_mind_preferences(context, motivation_type)

        # 记录思考节点
        context.add_thought(
            phase=CognitivePhase.INTENTION_REVIEW,
            input_summary=f"分析目的: {query[:50]}",
            output_summary=(
                f"目的: {purpose[:30]} | "
                f"动机: {motivation_type} | "
                f"一致性: {alignment_score:.2f}"
            ),
            confidence=alignment_score,
        )

        return context

    def _identify_purpose(self, context: Context) -> str:
        """识别行为目的"""
        query = context.query

        # 基于因果推理结果推断目的
        if context.causal_result:
            entity_type = context.causal_result.entity_type

            if entity_type == "问题":
                return f"寻求对{query[:20]}的因果解释和理解"
            elif entity_type == "现象":
                return f"理解{query[:20]}现象背后的原因和机制"
            elif entity_type == "行为":
                return f"理解该行为的动机和意图"
            elif entity_type == "目标":
                return f"探索实现目标的路径和方法"
            elif entity_type == "关系":
                return f"揭示事物间的因果关联和影响方向"
            elif entity_type == "状态":
                return f"理解当前状态的形成条件和演变趋势"

        return f"对{query[:20]}进行认知和推理"

    def _evaluate_significance(self, context: Context, purpose: str) -> str:
        """判断意义"""
        significance_parts = []

        # 认知意义：是否拓展了认知边界
        if context.causal_result:
            if context.causal_result.entity_type not in self.mind.known_domains:
                significance_parts.append("拓展了新的认知领域")
            if len(context.causal_result.cause_chain) > 2:
                significance_parts.append("深化了因果理解层次")

        # 逻辑意义：是否发现了问题
        if context.logic_result:
            if context.logic_result.contradictions:
                significance_parts.append("发现了逻辑矛盾，有助于修正认知")
            if context.logic_result.questioned_rules:
                significance_parts.append("质疑了现有规则，推动认知进化")

        # 容错意义：是否探索了未知
        if context.tolerance_result:
            if context.tolerance_result.zone == "unknown":
                significance_parts.append("勇敢探索了未知领域")
            elif context.tolerance_result.zone == "uncertain":
                significance_parts.append("在不确定区域进行了合理试探")

        if not significance_parts:
            significance_parts.append("巩固和验证了已有认知")

        return "; ".join(significance_parts)

    def _classify_motivation(self, query: str) -> str:
        """分类动机类型"""
        intrinsic_score = sum(1 for kw in INTRINSIC_KEYWORDS if kw in query)
        extrinsic_score = sum(1 for kw in EXTRINSIC_KEYWORDS if kw in query)

        if intrinsic_score > extrinsic_score:
            return "intrinsic"
        elif extrinsic_score > intrinsic_score:
            return "extrinsic"
        else:
            return "mixed"

    def _evaluate_alignment(self, context: Context, purpose: str) -> float:
        """评估目标一致性"""
        alignment = 0.5  # 基础一致性

        # 与心智已知领域的一致性
        if context.causal_result:
            if context.causal_result.entity_type in self.mind.known_domains:
                alignment += 0.15
            else:
                alignment += 0.05  # 新领域也有价值，但一致性低

        # 与好奇心基线的一致性
        curiosity_baseline = self.mind.emotion_baseline.get("curiosity", 0.5)
        if curiosity_baseline > 0.5:
            alignment += 0.1

        # 与强信念的一致性
        strong_beliefs = self.mind.get_strong_beliefs(0.7)
        if strong_beliefs and context.causal_result:
            for belief in strong_beliefs:
                if belief.content in context.causal_result.root_cause:
                    alignment += 0.1
                    break

        return min(1.0, alignment)

    def _update_mind_preferences(self, context: Context, motivation_type: str):
        """更新心智偏好"""
        # 内在动机驱动时提升好奇心
        if motivation_type == "intrinsic":
            self.mind.update_emotion_baseline(curiosity_delta=0.05)
        elif motivation_type == "extrinsic":
            self.mind.update_emotion_baseline(arousal_delta=0.03)
