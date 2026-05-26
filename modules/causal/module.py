
"""
因果推理模块 —— 认知定性 + 因果溯源
遇事先定性事物本质，再反向推导成因，建立基础思考逻辑

核心能力:
1. 概念识别：判断输入属于什么类型的事物/现象
2. 因果图构建：建立因果关系网络
3. 根因追溯：沿因果链回溯根本原因
4. 置信度评估：对每一步因果推断给出可信度
"""
import re
from typing import Optional
import networkx as nx

from modules.base import BaseModule
from core.context import Context, CausalResult, CognitivePhase


# 预定义概念分类体系
CONCEPT_TAXONOMY = {
    "现象": ["发生", "出现", "变化", "增长", "下降", "消失", "爆发", "蔓延"],
    "行为": ["做", "选择", "决定", "执行", "实施", "推动", "阻止", "放弃"],
    "问题": ["为什么", "原因", "导致", "造成", "引起", "根源", "因素"],
    "关系": ["影响", "关联", "依赖", "因果", "相关", "决定", "制约"],
    "状态": ["是", "处于", "属于", "表现为", "呈现"],
    "目标": ["为了", "目的", "目标", "追求", "实现", "达成"],
}

# 因果关键词
CAUSAL_KEYWORDS = {
    "strong": ["导致", "造成", "引起", "使得", "促使"],      # 强因果
    "medium": ["影响", "关联", "相关", "有助于", "妨碍"],     # 中因果
    "weak": ["可能", "也许", "或许", "似乎", "暗示"],         # 弱因果
}


class CausalModule(BaseModule):
    """因果推理模块"""

    name = "causal"
    description = "认知定性 + 因果溯源：判断事物本质，追溯根本原因"

    def __init__(self, config: dict = None):
        super().__init__(config)
        self.max_cause_depth = self.config.get("max_cause_depth", 5)
        self.confidence_threshold = self.config.get("confidence_threshold", 0.6)
        self.causal_graph = nx.DiGraph()  # 全局因果图

    def process(self, context: Context) -> Context:
        """执行因果推理"""
        query = context.query

        # Step 1: 认知定性 —— 这是什么？
        entity_type, entity_desc = self._identify(query)

        # Step 2: 因果溯源 —— 为什么？
        cause_chain = self._trace_causes(query, entity_type)

        # Step 3: 找到根因
        root_cause = self._find_root_cause(cause_chain)

        # Step 4: 评估整体置信度
        confidence = self._evaluate_confidence(entity_type, cause_chain)

        # 构建结果
        context.causal_result = CausalResult(
            entity_type=entity_type,
            entity_description=entity_desc,
            cause_chain=cause_chain,
            root_cause=root_cause,
            confidence=confidence,
        )

        # 更新因果图
        self._update_causal_graph(cause_chain)

        # 记录思考节点
        context.add_thought(
            phase=CognitivePhase.IDENTIFY,
            input_summary=query,
            output_summary=f"定性为[{entity_type}]: {entity_desc}",
            confidence=confidence,
        )
        context.add_thought(
            phase=CognitivePhase.CAUSAL_TRACE,
            input_summary=entity_desc,
            output_summary=f"根因: {root_cause} (因果链深度:{len(cause_chain)})",
            confidence=confidence,
        )

        return context

    def _identify(self, query: str) -> tuple[str, str]:
        """认知定性：判断事物类型和本质"""
        best_type = "未知"
        best_score = 0

        for concept_type, keywords in CONCEPT_TAXONOMY.items():
            score = sum(1 for kw in keywords if kw in query)
            if score > best_score:
                best_score = score
                best_type = concept_type

        # 生成定性描述
        if best_type == "现象":
            desc = f"这是一个可观察的现象，需要追溯其发生的原因"
        elif best_type == "行为":
            desc = f"这是一个主动行为，需要理解其背后的动机和目的"
        elif best_type == "问题":
            desc = f"这是一个探究性问题，需要建立因果解释链"
        elif best_type == "关系":
            desc = f"这涉及事物间的关联，需要分析因果方向和强度"
        elif best_type == "状态":
            desc = f"这是一个状态描述，需要理解其形成条件"
        elif best_type == "目标":
            desc = f"这是一个目标导向的表述，需要分析实现路径"
        else:
            desc = f"无法明确归类，需要进一步分析"

        return best_type, desc

    def _trace_causes(self, query: str, entity_type: str) -> list[dict]:
        """因果溯源：构建因果链"""
        cause_chain = []

        # 检测因果关键词强度
        causal_strength = self._detect_causal_strength(query)

        # 基于问题类型生成因果假设
        if entity_type == "现象":
            causes = self._hypothesize_phenomenon_causes(query)
        elif entity_type == "行为":
            causes = self._hypothesize_behavior_causes(query)
        elif entity_type == "问题":
            causes = self._hypothesize_problem_causes(query)
        else:
            causes = self._hypothesize_general_causes(query)

        # 构建因果链
        for i, (cause, conf) in enumerate(causes[:self.max_cause_depth]):
            effect = causes[i + 1][0] if i + 1 < len(causes) else query
            cause_chain.append({
                "cause": cause,
                "effect": effect,
                "confidence": conf * causal_strength,
                "depth": i + 1,
            })

        # 如果因果链为空，生成基本因果假设
        if not cause_chain:
            cause_chain.append({
                "cause": f"[待验证] {query}的直接前因",
                "effect": query,
                "confidence": 0.3,
                "depth": 1,
            })

        return cause_chain

    def _detect_causal_strength(self, text: str) -> float:
        """检测因果关键词强度"""
        for strength, keywords in CAUSAL_KEYWORDS.items():
            for kw in keywords:
                if kw in text:
                    if strength == "strong":
                        return 0.9
                    elif strength == "medium":
                        return 0.7
                    elif strength == "weak":
                        return 0.4
        return 0.5  # 默认中等强度

    def _hypothesize_phenomenon_causes(self, query: str) -> list[tuple[str, float]]:
        """现象类因果假设"""
        causes = [
            (f"触发条件: {query}发生的直接触发因素", 0.7),
            (f"环境因素: 导致{query}的外部环境条件", 0.6),
            (f"内在机制: {query}背后的运行机制", 0.5),
            (f"深层结构: 造成此现象的系统性根源", 0.4),
        ]
        return causes

    def _hypothesize_behavior_causes(self, query: str) -> list[tuple[str, float]]:
        """行为类因果假设"""
        causes = [
            (f"直接动机: 该行为的即时驱动力", 0.7),
            (f"需求层面: 行为背后的需求诉求", 0.6),
            (f"价值判断: 驱动行为的价值取向", 0.5),
            (f"深层信念: 支撑行为的核心信念", 0.4),
        ]
        return causes

    def _hypothesize_problem_causes(self, query: str) -> list[tuple[str, float]]:
        """问题类因果假设"""
        causes = [
            (f"直接原因: 最表层的原因", 0.7),
            (f"间接因素: 促成直接原因的条件", 0.6),
            (f"系统性原因: 结构性/制度性因素", 0.5),
            (f"根本原因: 最深层的根源", 0.4),
        ]
        return causes

    def _hypothesize_general_causes(self, query: str) -> list[tuple[str, float]]:
        """通用因果假设"""
        causes = [
            (f"近因: 与{query}最直接相关的因素", 0.6),
            (f"远因: 间接影响{query}的背景因素", 0.5),
            (f"根因: 深层结构性原因", 0.4),
        ]
        return causes

    def _find_root_cause(self, cause_chain: list[dict]) -> str:
        """找到根因"""
        if not cause_chain:
            return "未能确定根因"
        # 根因是因果链最深处的原因
        return cause_chain[-1]["cause"]

    def _evaluate_confidence(self, entity_type: str, cause_chain: list[dict]) -> float:
        """评估整体置信度"""
        if not cause_chain:
            return 0.2

        # 基于因果链的平均置信度
        avg_conf = sum(c["confidence"] for c in cause_chain) / len(cause_chain)

        # 因果链越长，远端置信度衰减
        depth_penalty = 0.95 ** len(cause_chain)

        # 定性越明确，置信度越高
        type_bonus = 0.1 if entity_type != "未知" else 0

        return min(1.0, avg_conf * depth_penalty + type_bonus)

    def _update_causal_graph(self, cause_chain: list[dict]):
        """更新全局因果图"""
        for link in cause_chain:
            self.causal_graph.add_edge(
                link["cause"],
                link["effect"],
                confidence=link["confidence"],
            )

    def get_causal_graph_info(self) -> dict:
        """获取因果图信息"""
        return {
            "nodes": self.causal_graph.number_of_nodes(),
            "edges": self.causal_graph.number_of_edges(),
        }
