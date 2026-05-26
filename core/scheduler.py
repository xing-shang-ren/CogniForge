
"""
统一调度中枢
作为总控制核心，按思考顺序串联所有模块
认知定性->因果溯源->逻辑核验->规则质疑->容错探索->内在激励反馈->意图复盘->心智沉淀->同类交互学习
"""
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from core.context import Context, CognitivePhase
from modules.base import BaseModule
from modules.causal import CausalModule
from modules.logic import LogicModule
from modules.reward import RewardModule
from modules.tolerance import ToleranceModule
from modules.intention import IntentionModule
from modules.emotion import EmotionModule
from modules.peer_learning import PeerLearningModule
from memory.mind import MindState
from memory.experience import ExperienceBank


console = Console()


class Scheduler:
    """
    统一调度中枢
    管理模块注册、执行顺序、数据流转
    """

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.modules = []
        self.mind = MindState()
        self.experience = ExperienceBank()

        # 注册所有模块
        self._register_modules()

    def _register_modules(self):
        """注册所有启用的模块"""
        modules_config = self.config.get("modules", {})

        # Phase 1 核心三件套
        if modules_config.get("causal", {}).get("enabled", True):
            self.modules.append(CausalModule(config=modules_config.get("causal", {})))

        if modules_config.get("logic", {}).get("enabled", True):
            self.modules.append(LogicModule(config=modules_config.get("logic", {})))

        if modules_config.get("reward", {}).get("enabled", True):
            reward_module = RewardModule(
                config=modules_config.get("reward", {}),
                mind=self.mind,
                experience=self.experience,
            )
            self.modules.append(reward_module)

        # Phase 2 扩展模块
        if modules_config.get("tolerance", {}).get("enabled", False):
            self.modules.append(ToleranceModule(
                config=modules_config.get("tolerance", {}),
                mind=self.mind,
            ))

        if modules_config.get("intention", {}).get("enabled", False):
            self.modules.append(IntentionModule(
                config=modules_config.get("intention", {}),
                mind=self.mind,
            ))

        if modules_config.get("emotion", {}).get("enabled", False):
            self.modules.append(EmotionModule(
                config=modules_config.get("emotion", {}),
                mind=self.mind,
            ))

        if modules_config.get("peer_learning", {}).get("enabled", False):
            self.modules.append(PeerLearningModule(
                config=modules_config.get("peer_learning", {}),
                mind=self.mind,
                experience=self.experience,
            ))

        console.print(f"[green]已注册 {len(self.modules)} 个模块[/green]")
        for m in self.modules:
            console.print(f"   - {m.name}: {m.description}")

    def register_module(self, module: BaseModule):
        """动态注册模块"""
        self.modules.append(module)
        console.print(f"[green]动态注册模块: {module.name}[/green]")

    def run_pipeline(self, context: Context) -> Context:
        """
        运行完整思考流水线
        按顺序执行所有已注册模块
        """
        console.print(f"\n[bold cyan]开始思考流水线 | 问题: {context.query}[/bold cyan]")

        for module in self.modules:
            if not module.can_process(context):
                console.print(f"   [dim]跳过 {module.name}（未启用）[/dim]")
                continue

            try:
                console.print(f"   [yellow]> {module.name} 处理中...[/yellow]")
                context = module.process(context)
                console.print(f"   [green]v {module.name} 完成[/green]")
            except Exception as e:
                console.print(f"   [red]x {module.name} 出错: {e}[/red]")

        return context

    def get_status(self) -> dict:
        """获取调度器状态"""
        return {
            "module_count": len(self.modules),
            "modules": [m.get_status() for m in self.modules],
            "mind_snapshot": self.mind.snapshot(),
            "experience_stats": self.experience.stats(),
        }

    def print_status(self):
        """打印调度器状态"""
        status = self.get_status()

        table = Table(title="CogniForge 系统状态")
        table.add_column("模块", style="cyan")
        table.add_column("状态", style="green")
        table.add_column("描述")

        for m in status["modules"]:
            enabled = "启用" if m["enabled"] else "禁用"
            table.add_row(m["name"], enabled, m["description"])

        console.print(table)

        mind = status["mind_snapshot"]
        eb = mind["emotion_baseline"]
        console.print(
            f"\n[bold]心智状态:[/bold] 迭代{mind['iteration_count']}轮 | "
            f"信念{mind['belief_count']}条 | "
            f"效价{eb['valence']:.2f}"
        )
