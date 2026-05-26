
"""
分级容错模块 - 不确定度评估 + 可控遐想
已知事实严谨输出，未知范围允许合理猜想，区分有效试错和胡乱编造

核心能力:
1. 认知分区：将知识分为已知/不确定/未知三个区域
2. 不确定度评估：量化每个结论的不确定性
3. 可控遐想生成：在未知区域生成合理的探索性假设
4. 风险评估：评估猜想的风险等级
"""
from modules.base import BaseModule
from core.context import Context, ToleranceResult, CognitivePhase
from memory.mind import MindState


# 认知分区阈值
ZONE_THRESHOLDS = {
    "known": 0.8,       # 置信度 >= 0.8 为已知区
    "uncertain": 0.4,   # 0.4 <= 置信度 < 0.8 为不确定区
    "unknown": 0.0,     # 置信度 < 0.4 为未知区
}


class ToleranceModule(BaseModule):
    """分级容错模块"""

    name = "tolerance"
    description = "不确定度评估 + 可控遐想：已知严谨，未知允许合理猜想"

    def __init__(self, config: dict = None, mind: MindState = None):
        super().__init__(config)
        self.known_confidence = self.config.get("known_confidence", 0.8)
        self.unknown_threshold = self.config.get("unknown_threshold", 0.4)
        self.mind = mind or MindState()

    def process(self, context: Context) -> Context:
        """执行分级容错分析"""
        # Step 1: 评估当前推理的置信度分区
        confidence = self._assess_overall_confidence(context)
        zone = self._classify_zone(confidence)

        # Step 2: 提取已知事实
        known_facts = self._extract_known_facts(context)

        # Step 3: 在不确定/未知区域生成可控遐想
        speculations = []
        if zone != "known":
            speculations = self._generate_speculations(context, zone)

        # Step 4: 评估风险等级
        risk_level = self._assess_risk(zone, speculations)

        # 构建结果
        context.tolerance_result = ToleranceResult(
            zone=zone,
            known_facts=known_facts,
            speculations=speculations,
            risk_level=risk_level,
        )

        # 更新心智的认知边界
        self._update_mind_zones(context, zone)

        # 记录思考节点
        zone_label = {"known": "已知区", "uncertain": "不确定区", "unknown": "未知区"}
        context.add_thought(
            phase=CognitivePhase.TOLERANCE_EXPLORE,
            input_summary=f"整体置信度: {confidence:.2f}",
            output_summary=(
                f"分区: {zone_label.get(zone, zone)} | "
                f"已知事实{len(known_facts)}条 | "
                f"遐想{len(speculations)}条 | "
                f"风险{risk_level:.2f}"
            ),
            confidence=confidence,
        )

        return context

    def _assess_overall_confidence(self, context: Context) -> float:
        """评估整体置信度"""
        confidences = []
        if context.causal_result:
            confidences.append(context.causal_result.confidence)
        if context.logic_result:
            confidences.append(context.logic_result.logic_score)
        if context.reward_result:
            confidences.append(context.reward_result.total_reward)

        return sum(confidences) / len(confidences) if confidences else 0.3

    def _classify_zone(self, confidence: float) -> str:
        """分类认知分区"""
        if confidence >= self.known_confidence:
            return "known"
        elif confidence >= self.unknown_threshold:
            return "uncertain"
        else:
            return "unknown"

    def _extract_known_facts(self, context: Context) -> list:
        """提取已知事实"""
        facts = []

        # 从因果推理中提取高置信度结论
        if context.causal_result:
            if context.causal_result.confidence >= self.known_confidence:
                facts.append({
                    "content": f"定性: {context.causal_result.entity_type}",
                    "confidence": context.causal_result.confidence,
                    "source": "causal",
                })
            for link in context.causal_result.cause_chain:
                if link["confidence"] >= self.known_confidence:
                    facts.append({
                        "content": f"{link['cause']} -> {link['effect']}",
                        "confidence": link["confidence"],
                        "source": "causal_chain",
                    })

        # 从逻辑校验中提取确认的规则
        if context.logic_result and context.logic_result.is_valid:
            facts.append({
                "content": "推理逻辑自洽",
                "confidence": context.logic_result.logic_score,
                "source": "logic",
            })

        # 从心智信念中提取强信念
        strong_beliefs = self.mind.get_strong_beliefs(self.known_confidence)
        for belief in strong_beliefs:
            facts.append({
                "content": belief.content,
                "confidence": belief.confidence,
                "source": "belief",
            })

        return facts

    def _generate_speculations(self, context: Context, zone: str) -> list:
        """在不确定/未知区域生成可控遐想"""
        speculations = []

        if zone == "uncertain":
            speculations = self._speculate_uncertain(context)
        elif zone == "unknown":
            speculations = self._speculate_unknown(context)

        return speculations

    def _speculate_uncertain(self, context: Context) -> list:
        """不确定区的合理猜想"""
        speculations = []

        if context.causal_result:
            # 对低置信度因果链提出替代假设
            for link in context.causal_result.cause_chain:
                if link["confidence"] < self.known_confidence:
                    speculations.append({
                        "hypothesis": f"{link['cause']}可能并非唯一原因，存在替代路径",
                        "plausibility": 0.5 + link["confidence"] * 0.3,
                        "type": "替代因果",
                        "testable": True,
                    })

        if context.logic_result and context.logic_result.contradictions:
            # 对逻辑矛盾提出解释假设
            for c in context.logic_result.contradictions:
                if c["severity"] < 0.7:
                    speculations.append({
                        "hypothesis": f"矛盾可能源于隐含假设: {c['type']}",
                        "plausibility": 0.4,
                        "type": "矛盾解释",
                        "testable": True,
                    })

        return speculations

    def _speculate_unknown(self, context: Context) -> list:
        """未知区的探索性遐想"""
        speculations = []

        # 基于问题类型生成探索方向
        if context.causal_result:
            entity_type = context.causal_result.entity_type
            speculations.append({
                "hypothesis": f"关于{entity_type}类问题，可能存在未被识别的深层结构",
                "plausibility": 0.3,
                "type": "深层结构探索",
                "testable": False,
            })
            speculations.append({
                "hypothesis": "当前认知框架可能不适用，需要跨领域类比",
                "plausibility": 0.25,
                "type": "跨域类比",
                "testable": True,
            })

        # 从心智未知领域生成探索方向
        for domain in self.mind.unknown_domains[:2]:
            speculations.append({
                "hypothesis": f"在{domain}中可能存在相关线索",
                "plausibility": 0.2,
                "type": "领域拓展",
                "testable": True,
            })

        return speculations

    def _assess_risk(self, zone: str, speculations: list) -> float:
        """评估风险等级"""
        if zone == "known":
            return 0.1
        elif zone == "uncertain":
            base_risk = 0.4
            # 可测试的猜想降低风险
            testable_count = sum(1 for s in speculations if s.get("testable", False))
            if speculations:
                testable_ratio = testable_count / len(speculations)
                base_risk -= testable_ratio * 0.15
            return base_risk
        else:  # unknown
            base_risk = 0.7
            # 不可测试的遐想增加风险
            untestable_count = sum(1 for s in speculations if not s.get("testable", True))
            if speculations:
                untestable_ratio = untestable_count / len(speculations)
                base_risk += untestable_ratio * 0.15
            return min(1.0, base_risk)

    def _update_mind_zones(self, context: Context, zone: str):
        """更新心智的认知分区"""
        if context.causal_result:
            entity_type = context.causal_result.entity_type
            if zone == "known" and entity_type not in self.mind.known_domains:
                self.mind.known_domains.append(entity_type)
            elif zone == "unknown" and entity_type not in self.mind.unknown_domains:
                self.mind.unknown_domains.append(entity_type)
