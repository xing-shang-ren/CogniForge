
"""
CogniForge - 融合认知智能原型 v0.2.0
主入口 - 集成持久化、LLM、多智能体、可视化
"""
import yaml
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from core.scheduler import Scheduler
from core.loop import IterationLoop
from core.persistence import Persistence
from core.llm import LLMEngine
from core.multi_agent import MultiAgentSystem
from core.visualizer import Visualizer

console = Console()


def load_config(config_path: str = "config.yaml") -> dict:
    """加载配置"""
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        console.print("[yellow]配置文件未找到，使用默认配置[/yellow]")
        return {}
    except Exception as e:
        console.print("[red]配置加载失败: {}[/red]".format(e))
        return {}


class CogniForgeApp:
    """CogniForge 应用主类"""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.scheduler = Scheduler(config=self.config)
        self.persistence = Persistence(
            data_dir=self.config.get("system", {}).get("data_dir", "data")
        )
        self.llm = LLMEngine(config=self.config)
        self.visualizer = Visualizer(config=self.config)
        self.multi_agent = None

        self._load_state()
        self._print_startup_info()

    def _load_state(self):
        """加载持久化状态"""
        result = self.persistence.load_all(
            self.scheduler.mind, self.scheduler.experience)
        if result["mind_loaded"]:
            console.print("[green]已恢复心智状态({}条信念)[/green]".format(
                len(self.scheduler.mind.beliefs)))
        if result["experience_loaded"]:
            console.print("[green]已恢复经验库({}条经验)[/green]".format(
                len(self.scheduler.experience.experiences)))

    def _save_state(self):
        """保存状态"""
        self.persistence.save_all(
            self.scheduler.mind, self.scheduler.experience)
        console.print("[green]状态已保存[/green]")

    def _print_startup_info(self):
        """打印启动信息"""
        llm_status = self.llm.get_status()
        llm_info = "LLM: {} ({})".format(
            llm_status["active_backend"],
            "可用" if llm_status["llm_available"] else "模板模式")

        welcome = (
            "[bold magenta]CogniForge v0.2.0[/bold magenta]\n\n"
            "输入问题开始思考，或使用命令:\n"
            "  [cyan]status[/cyan]  - 系统状态\n"
            "  [cyan]mind[/cyan]    - 心智仪表盘\n"
            "  [cyan]multi[/cyan]   - 多智能体思考\n"
            "  [cyan]visual[/cyan]  - 可视化曲线\n"
            "  [cyan]report[/cyan]  - HTML报告\n"
            "  [cyan]save[/cyan]    - 保存状态\n"
            "  [cyan]reset[/cyan]   - 重置心智\n"
            "  [cyan]llm[/cyan]     - LLM状态\n"
            "  [cyan]quit[/cyan]    - 退出\n\n"
            "{}"
        ).format(llm_info)
        console.print(Panel.fit(welcome, border_style="magenta"))

    def think(self, query: str):
        """单智能体思考"""
        loop = IterationLoop(scheduler=self.scheduler, config=self.config)
        result = loop.run(query)
        self.visualizer.record_iteration(result, self.scheduler.mind.snapshot())
        return result

    def multi_think(self, query: str):
        """多智能体并行思考"""
        if self.multi_agent is None:
            self.multi_agent = MultiAgentSystem(config=self.config)
        return self.multi_agent.parallel_think(query)

    def show_status(self):
        self.scheduler.print_status()
        llm_status = self.llm.get_status()
        console.print("\n[bold]LLM:[/bold] {} ({})".format(
            llm_status["active_backend"],
            "可用" if llm_status["llm_available"] else "模板模式"))

    def show_mind(self):
        snap = self.scheduler.mind.snapshot()
        self.visualizer.render_mind_dashboard(snap)

    def show_visual(self):
        self.visualizer.render_confidence_curve()
        self.visualizer.render_emotion_curve()

    def generate_report(self, context=None):
        if context is None:
            console.print("[yellow]请先思考一个问题再生成报告[/yellow]")
            return
        self.visualizer.render_html_report(
            context, self.scheduler.mind.snapshot(),
            output_path="data/report.html")

    def show_llm_status(self):
        status = self.llm.get_status()
        table = Table(title="LLM引擎状态")
        table.add_column("项目", style="cyan")
        table.add_column("值", style="green")
        table.add_row("活跃后端", status["active_backend"])
        table.add_row("LLM可用", "是" if status["llm_available"] else "否")
        table.add_row("可用后端", ", ".join(status["available_backends"]))
        console.print(table)

    def reset_mind(self):
        from memory.mind import MindState
        from memory.experience import ExperienceBank
        self.scheduler.mind = MindState()
        self.scheduler.experience = ExperienceBank()
        self.persistence.clear()
        console.print("[yellow]心智状态已重置[/yellow]")

    def run_interactive(self):
        """交互模式"""
        last_context = None

        while True:
            try:
                user_input = console.input(
                    "\n[bold green]请输入问题> [/bold green]").strip()

                if not user_input:
                    continue

                cmd = user_input.lower()

                if cmd == "quit":
                    self._save_state()
                    console.print("[yellow]再见！[/yellow]")
                    break
                elif cmd == "status":
                    self.show_status()
                elif cmd == "mind":
                    self.show_mind()
                elif cmd == "multi":
                    query = console.input("[cyan]问题> [/cyan]").strip()
                    if query:
                        self.multi_think(query)
                elif cmd == "visual":
                    self.show_visual()
                elif cmd == "report":
                    self.generate_report(last_context)
                elif cmd == "save":
                    self._save_state()
                elif cmd == "reset":
                    self.reset_mind()
                elif cmd == "llm":
                    self.show_llm_status()
                else:
                    last_context = self.think(user_input)

            except KeyboardInterrupt:
                self._save_state()
                console.print("\n[yellow]再见！[/yellow]")
                break
            except Exception as e:
                console.print("[red]错误: {}[/red]".format(e))


def main():
    config = load_config()
    system_config = config.get("system", {})
    modules_config = config.get("modules", {})

    full_config = {
        "system": system_config,
        "modules": modules_config,
        "llm": config.get("llm", {}),
        "agents": config.get("agents", []),
        "max_iterations": system_config.get("max_iterations", 2),
        "iteration_threshold": system_config.get("iteration_threshold", 0.85),
    }

    app = CogniForgeApp(config=full_config)
    app.run_interactive()


if __name__ == "__main__":
    main()
