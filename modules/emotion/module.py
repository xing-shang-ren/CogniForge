
"""
类情绪模拟模块 - 偏好/得失感/共情
基于思考经历、交互反馈，生成偏好、得失感、共情类心智表现

核心能力:
1. 效价计算：评估当前思考体验的积极/消极程度
2. 唤醒度评估：评估当前状态的兴奋/平静程度
3. 偏好形成：基于历史形成稳定偏好
4. 共情计算：评估对问题主体的理解深度
"""
from modules.base import BaseModule
from core.context import Context, EmotionResult, CognitivePhase
from memory.mind import MindState


class EmotionModule(BaseModule):
    """类情绪模拟模块"""

    name = "emotion"
    description = "偏好/得失感/共情：生成偏好、得失感、共情类心智表现"

    def __init__(self, config: dict = None, mind: MindState = None):
        super().__init__(config)
        self.mind = mind or MindState()

    def process(self, context: Context) -> Context:
        """执行情绪模拟"""
        # Step 1: 计算效价（积极/消极）
        valence = self._compute_valence(context)

        # Step 2: 计算唤醒度（兴奋/平静）
        arousal = self._compute_arousal(context)

        # Step 3: 形成偏好
        preference = self._form_preference(context)

        # Step 4: 计算共情
        empathy_score = self._compute_empathy(context)

        # 构建结果
        context.emotion_result = EmotionResult(
            valence=valence,
            arousal=arousal,
            preference=preference,
            empathy_score=empathy_score,
        )

        # 更新心智情绪基线
        valence_delta = (valence - self.mind.emotion_baseline["valence"]) * 0.2
        arousal_delta = (arousal - self.mind.emotion_baseline["arousal"]) * 0.2
        self.mind.update_emotion_baseline(
            valence_delta=valence_delta,
            arousal_delta=arousal_delta,
        )

        # 记录思考节点
        valence_label = "积极" if valence > 0.2 else ("消极" if valence < -0.2 else "中性")
        arousal_label = "兴奋" if arousal > 0.6 else ("平静" if arousal < 0.3 else "适度")
        context.add_thought(
            phase=CognitivePhase.MIND_DEPOSIT,
            input_summary="情绪评估",
            output_summary=(
                f"效价: {valence_label}({valence:.2f}) | "
                f"唤醒: {arousal_label}({arousal:.2f}) | "
                f"共情: {empathy_score:.2f}"
            ),
            confidence=abs(valence) * 0.5 + 0.5,
        )

        return context

    def _compute_valence(self, context: Context) -> float:
        """计算效价"""
        valence = self.mind.emotion_baseline["valence"] * 0.3  # 基线影响

        # 因果推理成功 -> 积极
        if context.causal_result:
            if context.causal_result.confidence > 0.7:
                valence += 0.2
            elif context.causal_result.confidence < 0.4:
                valence -= 0.15

        # 逻辑自洽 -> 积极
        if context.logic_result:
            if context.logic_result.is_valid:
                valence += 0.15
            else:
                valence -= 0.1
            # 发现矛盾 -> 轻微消极（但也可能有发现的新鲜感）
            if context.logic_result.contradictions:
                valence -= 0.05 * len(context.logic_result.contradictions)

        # 奖励高 -> 积极
        if context.reward_result:
            if context.reward_result.total_reward > 0.6:
                valence += 0.2
            elif context.reward_result.total_reward < 0.3:
                valence -= 0.15

        # 容错在已知区 -> 安全感 -> 积极
        if context.tolerance_result:
            if context.tolerance_result.zone == "known":
                valence += 0.1
            elif context.tolerance_result.zone == "unknown":
                valence -= 0.05  # 未知带来轻微不安

        return max(-1.0, min(1.0, valence))

    def _compute_arousal(self, context: Context) -> float:
        """计算唤醒度"""
        arousal = self.mind.emotion_baseline["arousal"] * 0.3

        # 好奇心高 -> 高唤醒
        if context.reward_result:
            arousal += context.reward_result.curiosity_score * 0.3

        # 发现矛盾 -> 高唤醒
        if context.logic_result and context.logic_result.contradictions:
            arousal += 0.15

        # 需要重新思考 -> 高唤醒
        if context.reward_result and context.reward_result.should_rethink:
            arousal += 0.2

        # 探索未知 -> 高唤醒
        if context.tolerance_result and context.tolerance_result.zone == "unknown":
            arousal += 0.15

        # 意图明确 -> 适度唤醒
        if context.intention_result:
            if context.intention_result.motivation_type == "intrinsic":
                arousal += 0.1

        return max(0.0, min(1.0, arousal))

    def _form_preference(self, context: Context) -> dict:
        """形成偏好"""
        preference = {}

        # 偏好高置信度推理
        if context.causal_result:
            preference["high_confidence_reasoning"] = context.causal_result.confidence > 0.6

        # 偏好逻辑自洽
        if context.logic_result:
            preference["logical_consistency"] = context.logic_result.is_valid

        # 偏好探索新领域
        if context.reward_result:
            preference["novelty_seeking"] = context.reward_result.curiosity_score > 0.5

        # 偏好内在驱动
        if context.intention_result:
            preference["intrinsic_motivation"] = context.intention_result.motivation_type == "intrinsic"

        # 更新心智偏好
        for key, value in preference.items():
            if value:
                current = self.mind.preferences.get(key, 0.5)
                self.mind.preferences[key] = min(1.0, current + 0.05)
            else:
                current = self.mind.preferences.get(key, 0.5)
                self.mind.preferences[key] = max(0.0, current - 0.03)

        return preference

    def _compute_empathy(self, context: Context) -> float:
        """计算共情得分"""
        empathy = 0.3  # 基础共情

        # 对行为类问题共情更高
        if context.causal_result and context.causal_result.entity_type == "行为":
            empathy += 0.2

        # 对涉及目标/意义的问题共情更高
        if context.intention_result:
            if context.intention_result.motivation_type == "intrinsic":
                empathy += 0.15
            empathy += context.intention_result.alignment_score * 0.1

        # 情绪基线积极时共情更高
        if self.mind.emotion_baseline["valence"] > 0:
            empathy += 0.1

        return min(1.0, empathy)
