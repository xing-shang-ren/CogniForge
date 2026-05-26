
"""
AI互教传承模块 - 知识蒸馏 + 经验传递
模型之间传递知识、思考方法、犯错经验，互相迭代进步

核心能力:
1. 经验提取：从当前思考中提取可传授的经验
2. 知识蒸馏：将复杂推理提炼为简洁规则
3. 错误模式传递：将犯过的错误模式化，避免重复
4. 互学建议：基于历史经验给出改进建议
5. 智能体画像：维护参与互教的智能体特征
"""
from modules.base import BaseModule
from core.context import Context, CognitivePhase
from memory.mind import MindState
from memory.experience import ExperienceBank


class AgentProfile:
    """智能体画像"""

    def __init__(self, agent_id: str, name: str = None):
        self.agent_id = agent_id
        self.name = name or f"Agent-{agent_id}"
        self.specialties = []        # 擅长领域
        self.mistakes_avoided = []   # 已避免的错误
        self.knowledge_shared = []   # 已分享的知识
        self.teaching_count = 0      # 教学次数
        self.learning_count = 0      # 学习次数

    def add_specialty(self, domain: str):
        if domain not in self.specialties:
            self.specialties.append(domain)

    def add_mistake_avoided(self, mistake: str):
        if mistake not in self.mistakes_avoided:
            self.mistakes_avoided.append(mistake)

    def snapshot(self) -> dict:
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "specialties": self.specialties,
            "mistakes_avoided": len(self.mistakes_avoided),
            "knowledge_shared": len(self.knowledge_shared),
            "teaching_count": self.teaching_count,
            "learning_count": self.learning_count,
        }


class PeerLearningModule(BaseModule):
    """AI互教传承模块"""

    name = "peer_learning"
    description = "知识蒸馏 + 经验传递：智能体间传递知识和经验"

    def __init__(self, config: dict = None, mind: MindState = None, experience: ExperienceBank = None):
        super().__init__(config)
        self.mind = mind or MindState()
        self.experience = experience or ExperienceBank()
        self.self_agent = AgentProfile(agent_id="self", name="CogniForge-Self")
        self.peer_agents = {}  # agent_id -> AgentProfile

    def process(self, context: Context) -> Context:
        """执行互教传承分析"""
        # Step 1: 提取可传授经验
        teachable_experiences = self._extract_teachable(context)

        # Step 2: 知识蒸馏 - 提炼简洁规则
        distilled_rules = self._distill_knowledge(context)

        # Step 3: 错误模式传递
        error_patterns = self._extract_error_patterns(context)

        # Step 4: 互学建议
        learning_suggestions = self._generate_learning_suggestions(context)

        # Step 5: 更新自身画像
        self._update_self_profile(context)

        # 记录思考节点
        context.add_thought(
            phase=CognitivePhase.PEER_LEARN,
            input_summary="互教传承分析",
            output_summary=(
                f"可传授经验{len(teachable_experiences)}条 | "
                f"蒸馏规则{len(distilled_rules)}条 | "
                f"错误模式{len(error_patterns)}条 | "
                f"学习建议{len(learning_suggestions)}条"
            ),
            confidence=0.7,
        )

        # 将互教结果存入上下文元数据
        if not hasattr(context, 'peer_learning_result'):
            context.peer_learning_result = None
        context.peer_learning_result = {
            "teachable_experiences": teachable_experiences,
            "distilled_rules": distilled_rules,
            "error_patterns": error_patterns,
            "learning_suggestions": learning_suggestions,
        }

        return context

    def _extract_teachable(self, context: Context) -> list:
        """提取可传授经验"""
        teachable = []

        # 高置信度因果推理可传授
        if context.causal_result and context.causal_result.confidence > 0.6:
            teachable.append({
                "type": "causal_insight",
                "content": f"关于{context.causal_result.entity_type}的因果推理: {context.causal_result.root_cause}",
                "confidence": context.causal_result.confidence,
                "domain": context.causal_result.entity_type,
            })

        # 逻辑校验发现可传授
        if context.logic_result and context.logic_result.contradictions:
            for c in context.logic_result.contradictions:
                teachable.append({
                    "type": "logic_warning",
                    "content": f"注意{c['type']}: {c['description']}",
                    "confidence": c["severity"],
                    "domain": "logic",
                })

        # 容错探索经验可传授
        if context.tolerance_result and context.tolerance_result.speculations:
            for s in context.tolerance_result.speculations[:2]:
                teachable.append({
                    "type": "exploration_insight",
                    "content": s["hypothesis"],
                    "confidence": s["plausibility"],
                    "domain": "exploration",
                })

        return teachable

    def _distill_knowledge(self, context: Context) -> list:
        """知识蒸馏 - 提炼简洁规则"""
        rules = []

        # 从因果链中蒸馏规则
        if context.causal_result:
            for link in context.causal_result.cause_chain:
                if link["confidence"] > 0.6:
                    rules.append({
                        "rule": f"IF {link['cause']} THEN {link['effect']}",
                        "confidence": link["confidence"],
                        "source": "causal_chain",
                    })

        # 从逻辑校验中蒸馏
        if context.logic_result and context.logic_result.is_valid:
            rules.append({
                "rule": "当前推理逻辑自洽，可作为参考模板",
                "confidence": context.logic_result.logic_score,
                "source": "logic_validation",
            })

        # 从意图分析中蒸馏
        if context.intention_result:
            if context.intention_result.motivation_type == "intrinsic":
                rules.append({
                    "rule": "内在动机驱动的探索通常产生更深的理解",
                    "confidence": 0.7,
                    "source": "intention_analysis",
                })

        return rules

    def _extract_error_patterns(self, context: Context) -> list:
        """提取错误模式"""
        patterns = []

        # 从逻辑矛盾中提取
        if context.logic_result:
            for c in context.logic_result.contradictions:
                patterns.append({
                    "pattern": c["type"],
                    "description": c["description"],
                    "severity": c["severity"],
                    "avoidance": f"推理时注意检查{c['type']}",
                })

        # 从经验库中提取常见错误
        common_mistakes = self.experience.get_common_mistakes(limit=3)
        for mistake in common_mistakes:
            patterns.append({
                "pattern": mistake["pattern"],
                "description": f"历史常见错误(出现{mistake['count']}次)",
                "severity": 0.5,
                "avoidance": f"警惕重复: {mistake['pattern']}",
            })

        # 更新自身画像
        for p in patterns:
            self.self_agent.add_mistake_avoided(p["pattern"])

        return patterns

    def _generate_learning_suggestions(self, context: Context) -> list:
        """生成互学建议"""
        suggestions = []

        # 基于心智状态给出建议
        weak_beliefs = self.mind.get_weak_beliefs(0.4)
        if weak_beliefs:
            suggestions.append({
                "suggestion": f"有{len(weak_beliefs)}个弱信念需要通过学习强化",
                "priority": "high",
                "domain": "belief_reinforcement",
            })

        # 基于未知领域给出建议
        if self.mind.unknown_domains:
            suggestions.append({
                "suggestion": f"需要学习{', '.join(self.mind.unknown_domains[:3])}领域的知识",
                "priority": "medium",
                "domain": "knowledge_expansion",
            })

        # 基于情绪基线给出建议
        if self.mind.emotion_baseline["curiosity"] < 0.3:
            suggestions.append({
                "suggestion": "好奇心偏低，建议接触新领域刺激探索欲",
                "priority": "low",
                "domain": "curiosity_stimulation",
            })

        # 基于经验库给出建议
        exp_stats = self.experience.stats()
        if exp_stats["total_experiences"] < 5:
            suggestions.append({
                "suggestion": "经验积累不足，建议多进行不同类型的问题思考",
                "priority": "medium",
                "domain": "experience_diversity",
            })

        # 基于容错分析给出建议
        if context.tolerance_result and context.tolerance_result.zone == "unknown":
            suggestions.append({
                "suggestion": "当前处于未知区域，建议寻找同类智能体的相关经验",
                "priority": "high",
                "domain": "peer_consultation",
            })

        return suggestions

    def _update_self_profile(self, context: Context):
        """更新自身画像"""
        if context.causal_result:
            self.self_agent.add_specialty(context.causal_result.entity_type)

        if context.reward_result and context.reward_result.total_reward > 0.6:
            self.self_agent.teaching_count += 1
        else:
            self.self_agent.learning_count += 1

    def register_peer(self, agent_id: str, name: str = None) -> AgentProfile:
        """注册同伴智能体"""
        profile = AgentProfile(agent_id=agent_id, name=name)
        self.peer_agents[agent_id] = profile
        return profile

    def share_knowledge_to_peer(self, peer_id: str, knowledge: dict) -> bool:
        """向同伴分享知识"""
        if peer_id not in self.peer_agents:
            return False
        peer = self.peer_agents[peer_id]
        peer.knowledge_shared.append(knowledge)
        self.self_agent.teaching_count += 1
        return True

    def learn_from_peer(self, peer_id: str, knowledge: dict) -> bool:
        """从同伴学习"""
        if peer_id not in self.peer_agents:
            return False
        self.self_agent.learning_count += 1
        # 将学到的知识加入信念
        if "content" in knowledge and "confidence" in knowledge:
            self.mind.add_belief(
                content=knowledge["content"],
                confidence=knowledge["confidence"] * 0.8,  # 传递过程有损耗
                source="peer",
            )
        return True
