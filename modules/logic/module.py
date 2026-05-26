
"""
逻辑校验模块 —— 逻辑核验 + 规则质疑
守住逻辑底线，允许对现有规则提出校验、质疑，排查漏洞

核心能力:
1. 逻辑自洽性检测：检查推理链是否存在内部矛盾
2. 矛盾检测：发现因果链中的逻辑冲突
3. 规则边界探测：质疑现有规则的适用范围
4. 修正建议：针对发现的问题提出改进方向
"""
import re
from typing import Optional

from modules.base import BaseModule
from core.context import Context, LogicResult, CognitivePhase


# 逻辑矛盾模式
CONTRADICTION_PATTERNS = [
    {"pattern": r"增加.*减少|减少.*增加", "type": "数量矛盾", "severity": 0.8},
    {"pattern": r"必然.*可能|可能.*必然", "type": "模态矛盾", "severity": 0.6},
    {"pattern": r"因为.*所以.*但.*相反", "type": "因果矛盾", "severity": 0.9},
    {"pattern": r"所有.*有些不|有些不.*所有", "type": "量词矛盾", "severity": 0.7},
    {"pattern": r"导致.*阻止|阻止.*导致", "type": "因果方向矛盾", "severity": 0.85},
]

# 规则质疑模板
RULE_QUESTION_TEMPLATES = [
    "该规则在极端情况下是否仍然适用？",
    "该规则是否忽略了某些边界条件？",
    "该规则的假设前提是否成立？",
    "是否存在反例可以推翻该规则？",
    "该规则与其他已知规则是否冲突？",
    "该规则的时间适用性如何？是否过时？",
]


class LogicModule(BaseModule):
    """逻辑校验模块"""

    name = "logic"
    description = "逻辑核验 + 规则质疑：检查推理自洽性，质疑规则边界"

    def __init__(self, config: dict = None):
        super().__init__(config)
        self.strict_mode = self.config.get("strict_mode", False)
        self.contradiction_tolerance = self.config.get("contradiction_tolerance", 0.3)

    def process(self, context: Context) -> Context:
        """执行逻辑校验"""
        contradictions = []
        questioned_rules = []
        suggestions = []

        # Step 1: 提取待校验的推理内容
        reasoning_text = self._extract_reasoning(context)

        # Step 2: 逻辑自洽性检测
        is_self_consistent, self_contradictions = self._check_self_consistency(reasoning_text)
        contradictions.extend(self_contradictions)

        # Step 3: 因果链逻辑检测
        if context.causal_result:
            causal_contradictions = self._check_causal_logic(context.causal_result)
            contradictions.extend(causal_contradictions)

        # Step 4: 规则质疑
        rules_to_question = self._extract_rules(reasoning_text, context)
        for rule in rules_to_question:
            questions = self._question_rule(rule)
            questioned_rules.append({
                "rule": rule,
                "questions": questions,
            })

        # Step 5: 生成修正建议
        suggestions = self._generate_suggestions(contradictions, questioned_rules)

        # Step 6: 计算逻辑得分
        logic_score = self._calculate_logic_score(contradictions, is_self_consistent)

        # 判断逻辑是否有效
        is_valid = logic_score >= (0.7 if self.strict_mode else 0.4)

        # 构建结果
        context.logic_result = LogicResult(
            is_valid=is_valid,
            contradictions=contradictions,
            questioned_rules=questioned_rules,
            suggestions=suggestions,
            logic_score=logic_score,
        )

        # 记录思考节点
        context.add_thought(
            phase=CognitivePhase.LOGIC_VERIFY,
            input_summary=f"校验推理: {reasoning_text[:50]}...",
            output_summary=f"逻辑得分:{logic_score:.2f} 矛盾:{len(contradictions)} 质疑:{len(questioned_rules)}",
            confidence=logic_score,
        )

        if questioned_rules:
            context.add_thought(
                phase=CognitivePhase.RULE_QUESTION,
                input_summary=f"质疑 {len(questioned_rules)} 条规则",
                output_summary=f"提出 {sum(len(q['questions']) for q in questioned_rules)} 个质疑点",
                confidence=0.6,
            )

        return context

    def _extract_reasoning(self, context: Context) -> str:
        """提取待校验的推理文本"""
        parts = [context.query]

        if context.causal_result:
            parts.append(context.causal_result.entity_description)
            for link in context.causal_result.cause_chain:
                parts.append(f"{link['cause']} -> {link['effect']}")

        return " ".join(parts)

    def _check_self_consistency(self, text: str) -> tuple[bool, list[dict]]:
        """检查自洽性"""
        contradictions = []

        for pattern_def in CONTRADICTION_PATTERNS:
            matches = re.findall(pattern_def["pattern"], text)
            if matches:
                contradictions.append({
                    "type": pattern_def["type"],
                    "severity": pattern_def["severity"],
                    "matches": matches,
                    "description": f"检测到{pattern_def['type']}: {matches}",
                })

        is_consistent = len(contradictions) == 0 or             all(c["severity"] <= self.contradiction_tolerance for c in contradictions)

        return is_consistent, contradictions

    def _check_causal_logic(self, causal_result) -> list[dict]:
        """检查因果链逻辑"""
        contradictions = []
        chain = causal_result.cause_chain

        # 检查因果链中是否有循环
        causes = [link["cause"] for link in chain]
        effects = [link["effect"] for link in chain]

        # 检查置信度骤降
        for i in range(1, len(chain)):
            conf_drop = chain[i - 1]["confidence"] - chain[i]["confidence"]
            if conf_drop > 0.3:
                contradictions.append({
                    "type": "因果置信度骤降",
                    "severity": 0.5,
                    "description": f"因果链第{i}步置信度骤降{conf_drop:.2f}，推理可能不可靠",
                })

        # 检查因果方向一致性
        for i in range(1, len(chain)):
            if chain[i]["effect"] == chain[i - 1]["cause"]:
                # 正常的因果传递
                pass
            elif chain[i]["cause"] == chain[i - 1]["effect"]:
                # 可能的因果循环
                contradictions.append({
                    "type": "因果循环嫌疑",
                    "severity": 0.7,
                    "description": f"因果链可能存在循环: {chain[i]['cause']} <-> {chain[i]['effect']}",
                })

        return contradictions

    def _extract_rules(self, text: str, context: Context) -> list[str]:
        """提取可质疑的规则"""
        rules = []

        # 从因果链中提取隐含规则
        if context.causal_result:
            for link in context.causal_result.cause_chain:
                if link["confidence"] > 0.5:
                    rule = f"若{link['cause']}，则{link['effect']}"
                    rules.append(rule)

        # 从文本中提取显式规则
        rule_patterns = [
            r"如果.*那么.*",
            r"只要.*就.*",
            r"只有.*才.*",
            r"必然.*",
            r"一定.*",
        ]
        for pattern in rule_patterns:
            matches = re.findall(pattern, text)
            rules.extend(matches)

        return rules[:5]  # 限制数量

    def _question_rule(self, rule: str) -> list[str]:
        """对规则提出质疑"""
        questions = []

        # 基于模板生成质疑
        for template in RULE_QUESTION_TEMPLATES[:3]:
            questions.append(f"关于「{rule}」: {template}")

        return questions

    def _generate_suggestions(self, contradictions: list, questioned_rules: list) -> list[str]:
        """生成修正建议"""
        suggestions = []

        for c in contradictions:
            if c["severity"] > 0.7:
                suggestions.append(f"⚠️ 严重{c['type']}需要修正: {c['description']}")
            elif c["severity"] > 0.5:
                suggestions.append(f"💡 建议{c['type']}关注: {c['description']}")

        for qr in questioned_rules:
            suggestions.append(f"🔍 建议验证规则「{qr['rule']}」的适用边界")

        if not contradictions and not questioned_rules:
            suggestions.append("✅ 当前推理逻辑自洽，未发现明显问题")

        return suggestions

    def _calculate_logic_score(self, contradictions: list, is_consistent: bool) -> float:
        """计算逻辑得分"""
        base_score = 1.0

        # 根据矛盾严重程度扣分
        for c in contradictions:
            base_score -= c["severity"] * 0.15

        # 自洽性加分
        if is_consistent:
            base_score = min(1.0, base_score + 0.1)

        return max(0.0, min(1.0, base_score))
