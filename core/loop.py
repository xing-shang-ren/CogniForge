
"""
循环迭代引擎
完成一轮思考学习后，自动开启新一轮迭代更新规则
实现思考->反馈->修正->再思考的螺旋上升
"""
from typing import Optional
from rich.console import Console
from rich.panel import Panel

from core.context import Context, CognitivePhase
from core.scheduler import Scheduler
from memory.mind import MindState
from memory.experience import ExperienceBank, Experience


console = Console()


class IterationLoop:
    """循环迭代引擎"""

    def __init__(self, scheduler: Scheduler, config: dict = None):
        self.scheduler = scheduler
        self.config = config or {}
        self.max_iterations = self.config.get("max_iterations", 2)
        self.convergence_threshold = self.config.get("iteration_threshold", 0.85)
        self.iteration_history = []

    def run(self, query: str) -> Context:
        """运行完整迭代循环"""
        start_text = (
            "[bold magenta]CogniForge 启动[/bold magenta]\n"
            "问题: {}\n"
            "最大迭代: {} | 收敛阈值: {}"
        ).format(query, self.max_iterations, self.convergence_threshold)
        console.print(Panel.fit(start_text, border_style="magenta"))

        best_context = None
        best_confidence = 0
        prev_context = None

        for iteration in range(self.max_iterations):
            sep = "=" * 50
            console.print("\n[bold yellow]{}[/bold yellow]".format(sep))
            console.print("[bold yellow]第 {}/{} 轮迭代[/bold yellow]".format(
                iteration + 1, self.max_iterations))
            console.print("[bold yellow]{}[/bold yellow]".format(sep))

            context = Context(query=query, iteration=iteration)

            # 注入前轮反思
            if prev_context is not None:
                context = self._inject_previous_insights(context, prev_context)

            # 运行思考流水线
            context = self.scheduler.run_pipeline(context)

            # 心智沉淀
            context = self._mind_deposit(context)

            # 生成最终答案
            context = self._generate_answer(context)

            # 记录迭代历史
            self.iteration_history.append(context.summary())

            # 更新心智
            self.scheduler.mind.record_iteration(context.summary())
            self.scheduler.mind.iteration_count = iteration + 1

            # 检查是否收敛
            if context.final_confidence >= self.convergence_threshold:
                console.print(
                    "\n[bold green]收敛! 置信度 {:.2f} >= {}[/bold green]".format(
                        context.final_confidence, self.convergence_threshold))
                context.converged = True
                best_context = context
                break

            # 检查是否需要重新思考
            if context.reward_result and context.reward_result.should_rethink:
                console.print(
                    "\n[yellow]需要重新思考: {}[/yellow]".format(
                        context.reward_result.rethink_reason))

            console.print(
                "\n[blue]当前置信度: {:.2f}[/blue]".format(context.final_confidence))

            if context.final_confidence > best_confidence:
                best_confidence = context.final_confidence
                best_context = context

            prev_context = context

        if not best_context:
            best_context = context

        if not best_context.converged:
            console.print(
                "\n[yellow]达到最大迭代次数({})，使用最佳结果[/yellow]".format(
                    self.max_iterations))

        self._store_experience(best_context)
        self._print_final_result(best_context)

        return best_context

    def _inject_previous_insights(self, context: Context, prev: Context) -> Context:
        """将前轮反思结果注入本轮，限制长度防止膨胀"""
        insights = []

        if prev.causal_result:
            insights.append(
                "前轮定性:{},根因:{}".format(
                    prev.causal_result.entity_type,
                    prev.causal_result.root_cause[:30]))

        if prev.logic_result and prev.logic_result.contradictions:
            for c in prev.logic_result.contradictions[:1]:
                insights.append("逻辑矛盾:{}".format(c["description"][:30]))

        if prev.logic_result and prev.logic_result.questioned_rules:
            for qr in prev.logic_result.questioned_rules[:1]:
                insights.append("质疑规则:{}".format(qr["rule"][:30]))

        if prev.reward_result and prev.reward_result.should_rethink:
            insights.append("建议:{}".format(prev.reward_result.rethink_reason[:30]))

        if prev.tolerance_result:
            zone_map = {"known": "已知", "uncertain": "不确定", "unknown": "未知"}
            zone = zone_map.get(prev.tolerance_result.zone, prev.tolerance_result.zone)
            insights.append("认知分区:{}区".format(zone))

        # 关键：截断每条到50字符，最多3条
        insights = [ins[:50] for ins in insights]
        insights = insights[:3]

        if insights:
            context.query = "{} [反思: {}]".format(
                context.query, " | ".join(insights))

        console.print("[dim]  注入{}条反思信息[/dim]".format(len(insights)))
        return context

    def _mind_deposit(self, context: Context) -> Context:
        """心智沉淀"""
        mind = self.scheduler.mind

        if context.causal_result:
            entity_type = context.causal_result.entity_type
            if entity_type != "未知" and entity_type not in mind.known_domains:
                mind.known_domains.append(entity_type)
            elif entity_type == "未知" and "未分类领域" not in mind.unknown_domains:
                mind.unknown_domains.append("未分类领域")

            if context.causal_result.confidence > 0.7:
                mind.add_belief(
                    content=context.causal_result.root_cause,
                    confidence=context.causal_result.confidence,
                    source="reasoning",
                )

        if context.logic_result:
            for c in context.logic_result.contradictions:
                if c["severity"] > 0.7:
                    mind.update_emotion_baseline(valence_delta=-0.05)

        if context.intention_result:
            if context.intention_result.motivation_type == "intrinsic":
                mind.update_emotion_baseline(curiosity_delta=0.03)

        if context.emotion_result:
            valence_shift = context.emotion_result.valence * 0.05
            mind.update_emotion_baseline(valence_delta=valence_shift)

        context.add_thought(
            phase=CognitivePhase.MIND_DEPOSIT,
            input_summary="本轮思考成果",
            output_summary="信念{}条|领域{}个".format(
                len(mind.beliefs), len(mind.known_domains)),
            confidence=0.8,
        )
        return context

    def _generate_answer(self, context: Context) -> Context:
        """生成最终答案"""
        parts = []

        if context.causal_result:
            parts.append("定性: {} - {}".format(
                context.causal_result.entity_type,
                context.causal_result.entity_description))
            parts.append("根因: {}".format(context.causal_result.root_cause))

        if context.logic_result:
            logic_status = "自洽" if context.logic_result.is_valid else "存在矛盾"
            parts.append("逻辑: {}(得分{:.2f})".format(
                logic_status, context.logic_result.logic_score))
            if context.logic_result.suggestions:
                parts.append("建议: {}".format(
                    "; ".join(context.logic_result.suggestions[:2])))

        if context.tolerance_result:
            zone_map = {"known": "已知", "uncertain": "不确定", "unknown": "未知"}
            zone = zone_map.get(context.tolerance_result.zone,
                                context.tolerance_result.zone)
            parts.append("认知分区: {}区(风险{:.2f})".format(
                zone, context.tolerance_result.risk_level))
            if context.tolerance_result.speculations:
                parts.append("遐想: {}".format(
                    context.tolerance_result.speculations[0]["hypothesis"][:50]))

        if context.intention_result:
            motivation = "内在" if context.intention_result.motivation_type == "intrinsic" else "外在"
            parts.append("动机: {}驱动|意义: {}".format(
                motivation, context.intention_result.significance[:40]))

        if context.emotion_result:
            valence_label = "积极" if context.emotion_result.valence > 0.2 else (
                "消极" if context.emotion_result.valence < -0.2 else "中性")
            parts.append("情绪: {}({:.2f}) 唤醒:{:.2f} 共情:{:.2f}".format(
                valence_label,
                context.emotion_result.valence,
                context.emotion_result.arousal,
                context.emotion_result.empathy_score))

        if context.reward_result:
            parts.append("评价: 好奇{:.2f} 成就{:.2f} 一致{:.2f}".format(
                context.reward_result.curiosity_score,
                context.reward_result.achievement_score,
                context.reward_result.coherence_score))

        context.final_answer = "\n".join(parts)

        # 计算最终置信度
        confidences = []
        if context.causal_result:
            confidences.append(context.causal_result.confidence)
        if context.logic_result:
            confidences.append(context.logic_result.logic_score)
        if context.reward_result:
            confidences.append(context.reward_result.total_reward)
        if context.tolerance_result:
            if context.tolerance_result.zone == "known":
                confidences.append(1.0 - context.tolerance_result.risk_level)
            elif context.tolerance_result.zone == "uncertain":
                confidences.append(0.6)
            else:
                confidences.append(0.3)
        if context.intention_result:
            confidences.append(context.intention_result.alignment_score)
        if context.emotion_result:
            emotion_conf = 0.5 + context.emotion_result.valence * 0.2
            confidences.append(max(0.1, min(1.0, emotion_conf)))

        context.final_confidence = sum(confidences) / len(confidences) if confidences else 0.3

        # 迭代递进奖励
        iteration_bonus = context.iteration * 0.03
        context.final_confidence = min(1.0, context.final_confidence + iteration_bonus)

        return context

    def _store_experience(self, context: Context):
        """存入经验库"""
        mistakes = []
        insights = []

        if context.logic_result:
            mistakes = [c["description"] for c in context.logic_result.contradictions
                        if c["severity"] > 0.5]
            insights = context.logic_result.suggestions

        if context.tolerance_result and context.tolerance_result.speculations:
            for s in context.tolerance_result.speculations:
                insights.append(s["hypothesis"])

        if context.intention_result:
            insights.append("意义: {}".format(context.intention_result.significance[:50]))

        experience = Experience(
            query=context.query,
            conclusion=context.final_answer,
            thought_chain_summary=str([t.to_dict() for t in context.thought_chain]),
            mistakes=mistakes,
            insights=insights,
            confidence=context.final_confidence,
            iteration_count=context.iteration + 1,
        )
        self.scheduler.experience.add(experience)

    def _print_final_result(self, context: Context):
        """打印最终结果"""
        converged_text = "是" if context.converged else "否"
        result_text = (
            "[bold green]最终结论[/bold green]\n"
            "{}\n\n"
            "[bold]置信度:[/bold] {:.2f}\n"
            "[bold]迭代轮次:[/bold] {}\n"
            "[bold]收敛:[/bold] {}"
        ).format(context.final_answer, context.final_confidence,
                 context.iteration + 1, converged_text)
        console.print(Panel.fit(result_text, title="CogniForge 输出", border_style="green"))

        mind_snap = self.scheduler.mind.snapshot()
        eb = mind_snap["emotion_baseline"]
        mind_text = (
            "[bold]迭代次数:[/bold] {}\n"
            "[bold]信念数量:[/bold] {} (强{} / 弱{})\n"
            "[bold]情绪基线:[/bold] 效价{:.2f} 唤醒{:.2f} 好奇{:.2f}\n"
            "[bold]已知领域:[/bold] {}"
        ).format(
            mind_snap["iteration_count"],
            mind_snap["belief_count"],
            mind_snap["strong_beliefs"],
            mind_snap["weak_beliefs"],
            eb["valence"], eb["arousal"], eb["curiosity"],
            ", ".join(mind_snap["known_domains"]) or "无"
        )
        console.print(Panel.fit(mind_text, title="心智快照", border_style="cyan"))
