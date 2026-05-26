
"""
多智能体并行互教系统
多个智能体并行思考，互相传授知识、分享经验、纠错
实现真正的群体智慧

核心机制:
1. 智能体池：管理多个独立思考的智能体
2. 并行思考：多个智能体同时对同一问题思考
3. 知识交换：智能体间分享高置信度结论
4. 错误纠正：互相指出逻辑矛盾
5. 共识形成：通过投票/加权形成群体共识
6. 专长分工：不同智能体侧重不同领域
"""
import time
from typing import List, Optional
from rich.console import Console
from rich.table import Table

from core.context import Context, CognitivePhase
from core.scheduler import Scheduler
from memory.mind import MindState
from memory.experience import ExperienceBank, Experience


console = Console()


class Agent:
    """独立智能体"""

    def __init__(self, agent_id: str, name: str = None,
                 specialty: str = None, config: dict = None):
        self.agent_id = agent_id
        self.name = name or "Agent-{}".format(agent_id)
        self.specialty = specialty  # 专长领域
        self.config = config or {}

        # 独立的心智和经验
        self.mind = MindState()
        self.experience = ExperienceBank()

        # 独立的调度器
        self.scheduler = Scheduler(config=config)

        # 交互记录
        self.knowledge_received = []  # 从其他智能体接收的知识
        self.knowledge_shared = []    # 分享给其他智能体的知识
        self.corrections_made = []    # 对其他智能体的纠错
        self.corrections_received = []  # 收到的纠错

    def think(self, query: str, max_iterations: int = 2) -> Context:
        """独立思考"""
        from core.loop import IterationLoop

        loop_config = dict(self.config)
        loop_config["max_iterations"] = max_iterations
        loop = IterationLoop(scheduler=self.scheduler, config=loop_config)

        # 静默模式运行（减少输出）
        result = loop.run(query)
        return result

    def share_knowledge(self) -> list:
        """分享高置信度知识"""
        shared = []

        # 分享强信念
        for belief in self.mind.get_strong_beliefs(0.7):
            item = {
                "from": self.agent_id,
                "type": "belief",
                "content": belief.content,
                "confidence": belief.confidence,
                "source": belief.source,
                "specialty": self.specialty,
            }
            shared.append(item)
            self.knowledge_shared.append(item)

        # 分享经验洞察
        for insight in self.experience.insight_pool[:5]:
            item = {
                "from": self.agent_id,
                "type": "insight",
                "content": insight,
                "confidence": 0.6,
                "specialty": self.specialty,
            }
            shared.append(item)

        # 分享错误模式
        for pattern in self.experience.get_common_mistakes(3):
            item = {
                "from": self.agent_id,
                "type": "error_pattern",
                "content": pattern["pattern"],
                "count": pattern["count"],
                "specialty": self.specialty,
            }
            shared.append(item)

        return shared

    def receive_knowledge(self, knowledge: list):
        """接收其他智能体的知识"""
        for item in knowledge:
            if item["from"] == self.agent_id:
                continue  # 不接收自己的知识

            self.knowledge_received.append(item)

            if item["type"] == "belief":
                # 以略低置信度加入信念
                self.mind.add_belief(
                    content=item["content"],
                    confidence=item["confidence"] * 0.85,  # 传递损耗
                    source="peer",
                )

            elif item["type"] == "insight":
                if item["content"] not in self.experience.insight_pool:
                    self.experience.insight_pool.append(item["content"])

            elif item["type"] == "error_pattern":
                self.corrections_received.append(item["content"])

    def correct_others(self, other_context: Context) -> list:
        """对其他智能体的推理进行纠错"""
        corrections = []

        if other_context.logic_result and not other_context.logic_result.is_valid:
            for c in other_context.logic_result.contradictions:
                if c["severity"] > 0.6:
                    correction = {
                        "from": self.agent_id,
                        "type": "correction",
                        "target": other_context.query[:50],
                        "issue": c["description"],
                        "severity": c["severity"],
                    }
                    corrections.append(correction)
                    self.corrections_made.append(correction)

        return corrections

    def get_profile(self) -> dict:
        """获取智能体画像"""
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "specialty": self.specialty,
            "beliefs": len(self.mind.beliefs),
            "strong_beliefs": len(self.mind.get_strong_beliefs()),
            "experience_count": len(self.experience.experiences),
            "knowledge_shared": len(self.knowledge_shared),
            "knowledge_received": len(self.knowledge_received),
            "corrections_made": len(self.corrections_made),
            "corrections_received": len(self.corrections_received),
        }


class MultiAgentSystem:
    """
    多智能体并行互教系统
    """

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.agents = {}
        self.consensus_history = []

        # 创建默认智能体
        self._create_default_agents()

    def _create_default_agents(self):
        """创建默认智能体团队"""
        agent_configs = self.config.get("agents", [
            {"id": "analyst", "name": "分析师", "specialty": "现象"},
            {"id": "logician", "name": "逻辑师", "specialty": "逻辑"},
            {"id": "explorer", "name": "探索者", "specialty": "未知"},
        ])

        for acfg in agent_configs:
            agent = Agent(
                agent_id=acfg["id"],
                name=acfg.get("name"),
                specialty=acfg.get("specialty"),
                config=self.config,
            )
            self.agents[acfg["id"]] = agent

    def parallel_think(self, query: str, max_iterations: int = 2) -> dict:
        """
        多智能体并行思考
        每个智能体独立思考，然后交换知识、互相纠错，形成共识
        """
        console.print("\n[bold cyan]===== 多智能体并行思考 =====[/bold cyan]")
        console.print("[cyan]问题: {}[/cyan]".format(query))

        # Phase 1: 各智能体独立思考
        console.print("\n[yellow]Phase 1: 独立思考[/yellow]")
        results = {}
        for aid, agent in self.agents.items():
            console.print("  {} 思考中...".format(agent.name))
            context = agent.think(query, max_iterations=max_iterations)
            results[aid] = context
            console.print("  {} 完成 (置信度: {:.2f})".format(
                agent.name, context.final_confidence))

        # Phase 2: 知识交换
        console.print("\n[yellow]Phase 2: 知识交换[/yellow]")
        all_knowledge = []
        for aid, agent in self.agents.items():
            knowledge = agent.share_knowledge()
            all_knowledge.extend(knowledge)
            console.print("  {} 分享了{}条知识".format(agent.name, len(knowledge)))

        for aid, agent in self.agents.items():
            received = [k for k in all_knowledge if k["from"] != aid]
            agent.receive_knowledge(received)

        # Phase 3: 互相纠错
        console.print("\n[yellow]Phase 3: 互相纠错[/yellow]")
        all_corrections = []
        agent_ids = list(self.agents.keys())
        for i, aid1 in enumerate(agent_ids):
            for aid2 in agent_ids:
                if aid1 != aid2:
                    corrections = self.agents[aid1].correct_others(results[aid2])
                    all_corrections.extend(corrections)

        if all_corrections:
            console.print("  发现{}个纠错点".format(len(all_corrections)))
            for c in all_corrections[:3]:
                console.print("    - {}".format(c["issue"][:60]))
        else:
            console.print("  未发现需要纠错的问题")

        # Phase 4: 二次思考（基于新知识）
        console.print("\n[yellow]Phase 4: 基于新知识二次思考[/yellow]")
        refined_results = {}
        for aid, agent in self.agents.items():
            context = agent.think(query, max_iterations=1)
            refined_results[aid] = context
            console.print("  {} 二次思考完成 (置信度: {:.2f})".format(
                agent.name, context.final_confidence))

        # Phase 5: 形成共识
        console.print("\n[yellow]Phase 5: 形成共识[/yellow]")
        consensus = self._form_consensus(refined_results, all_corrections)

        return consensus

    def _form_consensus(self, results: dict, corrections: list = None) -> dict:
        """形成群体共识"""
        # 收集所有置信度
        confidences = {}
        answers = {}
        for aid, context in results.items():
            confidences[aid] = context.final_confidence
            answers[aid] = context.final_answer

        # 加权共识：置信度越高权重越大
        total_weight = sum(confidences.values()) or 1.0
        consensus_confidence = sum(confidences.values()) / len(confidences)

        # 一致性评估：各智能体结论的差异程度
        agreement = self._evaluate_agreement(results)

        # 最终共识置信度 = 平均置信度 * 一致性
        final_confidence = consensus_confidence * (0.5 + agreement * 0.5)

        # 选择最佳答案
        best_aid = max(confidences, key=confidences.get)
        best_answer = answers[best_aid]

        consensus = {
            "query": results[best_aid].query,
            "best_answer": best_answer,
            "best_agent": self.agents[best_aid].name,
            "consensus_confidence": final_confidence,
            "agreement": agreement,
            "agent_confidences": confidences,
            "agent_count": len(results),
            "corrections_count": len(corrections) if corrections else 0,
        }

        self.consensus_history.append(consensus)

        # 打印共识结果
        console.print("\n[bold green]===== 群体共识 =====[/bold green]")
        console.print("最佳答案来自: {} (置信度: {:.2f})".format(
            consensus["best_agent"], confidences[best_aid]))
        console.print("共识置信度: {:.2f}".format(consensus_confidence))
        console.print("一致性: {:.2f}".format(agreement))

        table = Table(title="各智能体置信度")
        table.add_column("智能体", style="cyan")
        table.add_column("专长", style="yellow")
        table.add_column("置信度", style="green")
        for aid, conf in confidences.items():
            agent = self.agents[aid]
            table.add_row(agent.name, agent.specialty or "通用", "{:.2f}".format(conf))
        console.print(table)

        return consensus

    def _evaluate_agreement(self, results: dict) -> float:
        """评估智能体间的一致性"""
        if len(results) <= 1:
            return 1.0

        confidences = list(results.values())
        if not confidences:
            return 0.5

        # 基于置信度方差评估一致性
        mean_conf = sum(c.final_confidence for c in confidences) / len(confidences)
        variance = sum((c.final_confidence - mean_conf) ** 2 for c in confidences) / len(confidences)

        # 方差越小，一致性越高
        agreement = max(0.0, 1.0 - variance * 10)
        return min(1.0, agreement)

    def get_system_status(self) -> dict:
        """获取系统状态"""
        return {
            "agent_count": len(self.agents),
            "agents": [agent.get_profile() for agent in self.agents.values()],
            "consensus_count": len(self.consensus_history),
        }

    def print_status(self):
        """打印系统状态"""
        table = Table(title="多智能体系统状态")
        table.add_column("智能体", style="cyan")
        table.add_column("专长", style="yellow")
        table.add_column("信念", style="green")
        table.add_column("分享", style="blue")
        table.add_column("接收", style="magenta")
        table.add_column("纠错", style="red")

        for agent in self.agents.values():
            profile = agent.get_profile()
            table.add_row(
                profile["name"],
                profile["specialty"] or "通用",
                str(profile["strong_beliefs"]),
                str(profile["knowledge_shared"]),
                str(profile["knowledge_received"]),
                str(profile["corrections_made"]),
            )
        console.print(table)
