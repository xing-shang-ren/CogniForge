
"""
可视化模块
思考链和心智变化曲线的可视化展示
支持终端图表和 HTML 输出
"""
import time
from typing import List, Optional
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.tree import Tree

from core.context import Context, CognitivePhase


console = Console()


# 阶段图标映射
PHASE_ICONS = {
    CognitivePhase.IDENTIFY: "1",
    CognitivePhase.CAUSAL_TRACE: "2",
    CognitivePhase.LOGIC_VERIFY: "3",
    CognitivePhase.RULE_QUESTION: "3",
    CognitivePhase.TOLERANCE_EXPLORE: "4",
    CognitivePhase.REWARD_FEEDBACK: "5",
    CognitivePhase.INTENTION_REVIEW: "6",
    CognitivePhase.MIND_DEPOSIT: "7",
    CognitivePhase.PEER_LEARN: "8",
}


class Visualizer:
    """可视化引擎"""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.confidence_history = []
        self.valence_history = []
        self.arousal_history = []
        self.curiosity_history = []

    def record_iteration(self, context: Context, mind_snapshot: dict):
        """记录一轮迭代的数据"""
        self.confidence_history.append(context.final_confidence)
        eb = mind_snapshot.get("emotion_baseline", {})
        self.valence_history.append(eb.get("valence", 0))
        self.arousal_history.append(eb.get("arousal", 0))
        self.curiosity_history.append(eb.get("curiosity", 0))

    def render_thought_chain(self, context: Context):
        """渲染思考链为树形结构"""
        tree = Tree("[bold cyan]思考链[/bold cyan]")

        # 根节点：问题
        query_node = tree.add("[bold]问题: {}[/bold]".format(context.query[:60]))

        for i, thought in enumerate(context.thought_chain):
            phase_icon = PHASE_ICONS.get(thought.phase, "?")
            conf_color = "green" if thought.confidence > 0.7 else (
                "yellow" if thought.confidence > 0.4 else "red")

            node_text = "[{}] {} {} | 置信度: {:.2f}[/{}]".format(
                conf_color,
                phase_icon,
                thought.phase.value,
                thought.confidence,
                conf_color,
            )
            thought_node = query_node.add(node_text)

            # 输入
            thought_node.add("[dim]输入: {}[/dim]".format(thought.input_summary[:50]))
            # 输出
            thought_node.add("[dim]输出: {}[/dim]".format(thought.output_summary[:50]))

        console.print(tree)

    def render_confidence_curve(self):
        """渲染置信度变化曲线（终端版）"""
        if not self.confidence_history:
            console.print("[dim]暂无数据[/dim]")
            return

        console.print("\n[bold cyan]置信度变化曲线[/bold cyan]")
        self._render_sparkline(self.confidence_history, "置信度", 0, 1)

    def render_emotion_curve(self):
        """渲染情绪变化曲线"""
        if not self.valence_history:
            console.print("[dim]暂无数据[/dim]")
            return

        console.print("\n[bold cyan]情绪变化曲线[/bold cyan]")
        self._render_sparkline(self.valence_history, "效价", -1, 1)
        self._render_sparkline(self.arousal_history, "唤醒", 0, 1)
        self._render_sparkline(self.curiosity_history, "好奇", 0, 1)

    def render_module_summary(self, context: Context):
        """渲染模块摘要表"""
        table = Table(title="模块推理摘要")
        table.add_column("阶段", style="cyan")
        table.add_column("输入", style="yellow")
        table.add_column("输出", style="green")
        table.add_column("置信度", style="magenta")

        for thought in context.thought_chain:
            table.add_row(
                thought.phase.value,
                thought.input_summary[:40],
                thought.output_summary[:40],
                "{:.2f}".format(thought.confidence),
            )

        console.print(table)

    def render_mind_dashboard(self, mind_snapshot: dict):
        """渲染心智仪表盘"""
        eb = mind_snapshot.get("emotion_baseline", {})

        # 信念分布
        belief_total = mind_snapshot.get("belief_count", 0)
        strong = mind_snapshot.get("strong_beliefs", 0)
        weak = mind_snapshot.get("weak_beliefs", 0)
        medium = belief_total - strong - weak

        dashboard = (
            "[bold]心智仪表盘[/bold]\n"
            "\n"
            "[bold]信念分布:[/bold]\n"
            "  强信念: {} {}\n"
            "  中信念: {} {}\n"
            "  弱信念: {} {}\n"
            "\n"
            "[bold]情绪基线:[/bold]\n"
            "  效价: {} {}\n"
            "  唤醒: {} {}\n"
            "  好奇: {} {}\n"
            "\n"
            "[bold]认知领域:[/bold]\n"
            "  已知: {}\n"
            "  未知: {}\n"
            "\n"
            "[bold]成长记录:[/bold]\n"
            "  迭代次数: {}"
        ).format(
            strong, self._bar(strong / max(belief_total, 1), 20),
            medium, self._bar(medium / max(belief_total, 1), 20),
            weak, self._bar(weak / max(belief_total, 1), 20),
            "{:.2f}".format(eb.get("valence", 0)),
            self._bar((eb.get("valence", 0) + 1) / 2, 20),
            "{:.2f}".format(eb.get("arousal", 0)),
            self._bar(eb.get("arousal", 0), 20),
            "{:.2f}".format(eb.get("curiosity", 0)),
            self._bar(eb.get("curiosity", 0), 20),
            ", ".join(mind_snapshot.get("known_domains", [])) or "无",
            ", ".join(mind_snapshot.get("unknown_domains", [])) or "无",
            mind_snapshot.get("iteration_count", 0),
        )

        console.print(Panel.fit(dashboard, border_style="cyan"))

    def render_html_report(self, context: Context, mind_snapshot: dict,
                           output_path: str = "data/report.html"):
        """生成 HTML 可视化报告"""
        import os
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

        # 构建思考链 HTML
        thought_rows = ""
        for i, thought in enumerate(context.thought_chain):
            conf_pct = int(thought.confidence * 100)
            conf_color = "#4caf50" if thought.confidence > 0.7 else (
                "#ff9800" if thought.confidence > 0.4 else "#f44336")
            thought_rows += (
                "<tr>"
                "<td>{}</td>"
                "<td>{}</td>"
                "<td>{}</td>"
                "<td>{}</td>"
                "<td style='color:{}'>{}%</td>"
                "</tr>"
            ).format(
                i + 1,
                thought.phase.value,
                thought.input_summary[:50],
                thought.output_summary[:50],
                conf_color, conf_pct,
            )

        # 构建置信度曲线数据
        conf_data = ", ".join(str(c) for c in self.confidence_history)

        # 构建情绪曲线数据
        val_data = ", ".join(str(v) for v in self.valence_history)
        aro_data = ", ".join(str(a) for a in self.arousal_history)
        cur_data = ", ".join(str(c) for c in self.curiosity_history)

        eb = mind_snapshot.get("emotion_baseline", {})

        html = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>CogniForge 思考报告</title>
<style>
body {{ font-family: -apple-system, sans-serif; margin: 40px; background: #1a1a2e; color: #eee; }}
h1 {{ color: #e94560; }}
h2 {{ color: #0f3460; background: #16213e; padding: 10px; border-radius: 5px; }}
table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
th, td {{ border: 1px solid #333; padding: 8px 12px; text-align: left; }}
th {{ background: #0f3460; color: #eee; }}
tr:nth-child(even) {{ background: #16213e; }}
.metric {{ display: inline-block; margin: 10px 20px; padding: 15px; background: #16213e; border-radius: 8px; min-width: 120px; text-align: center; }}
.metric .value {{ font-size: 24px; font-weight: bold; color: #e94560; }}
.metric .label {{ font-size: 12px; color: #999; }}
canvas {{ background: #16213e; border-radius: 8px; }}
</style>
</head>
<body>
<h1>CogniForge 思考报告</h1>

<h2>问题</h2>
<p>{query}</p>

<h2>最终结论</h2>
<p>{answer}</p>

<div>
<div class="metric"><div class="value">{conf:.0%}</div><div class="label">置信度</div></div>
<div class="metric"><div class="value">{iterations}</div><div class="label">迭代轮次</div></div>
<div class="metric"><div class="value">{converged}</div><div class="label">是否收敛</div></div>
<div class="metric"><div class="value">{beliefs}</div><div class="label">信念数量</div></div>
</div>

<h2>思考链</h2>
<table>
<tr><th>#</th><th>阶段</th><th>输入</th><th>输出</th><th>置信度</th></tr>
{thought_rows}
</table>

<h2>置信度变化</h2>
<canvas id="confChart" width="600" height="200"></canvas>

<h2>情绪变化</h2>
<canvas id="emotionChart" width="600" height="200"></canvas>

<script>
// 简易图表绘制
function drawLineChart(canvasId, datasets, labels, minY, maxY) {{
    var canvas = document.getElementById(canvasId);
    var ctx = canvas.getContext("2d");
    var w = canvas.width, h = canvas.height;
    var padding = 40;
    var colors = ["#e94560", "#4caf50", "#2196f3"];

    ctx.clearRect(0, 0, w, h);

    // 坐标轴
    ctx.strokeStyle = "#333";
    ctx.beginPath();
    ctx.moveTo(padding, padding);
    ctx.lineTo(padding, h - padding);
    ctx.lineTo(w - padding, h - padding);
    ctx.stroke();

    // Y轴标签
    ctx.fillStyle = "#999";
    ctx.font = "10px sans-serif";
    for (var i = 0; i <= 4; i++) {{
        var y = padding + (h - 2*padding) * i / 4;
        var val = maxY - (maxY - minY) * i / 4;
        ctx.fillText(val.toFixed(1), 5, y + 3);
        ctx.strokeStyle = "#222";
        ctx.beginPath();
        ctx.moveTo(padding, y);
        ctx.lineTo(w - padding, y);
        ctx.stroke();
    }}

    // 数据线
    datasets.forEach(function(data, di) {{
        if (data.length === 0) return;
        ctx.strokeStyle = colors[di % colors.length];
        ctx.lineWidth = 2;
        ctx.beginPath();
        data.forEach(function(val, i) {{
            var x = padding + (w - 2*padding) * i / Math.max(data.length - 1, 1);
            var y = padding + (h - 2*padding) * (1 - (val - minY) / (maxY - minY));
            if (i === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
        }});
        ctx.stroke();

        // 数据点
        data.forEach(function(val, i) {{
            var x = padding + (w - 2*padding) * i / Math.max(data.length - 1, 1);
            var y = padding + (h - 2*padding) * (1 - (val - minY) / (maxY - minY));
            ctx.fillStyle = colors[di % colors.length];
            ctx.beginPath();
            ctx.arc(x, y, 3, 0, Math.PI * 2);
            ctx.fill();
        }});
    }});
}}

var confData = [{conf_data}];
var valData = [{val_data}];
var aroData = [{aro_data}];
var curData = [{cur_data}];

drawLineChart("confChart", [confData], [], 0, 1);
drawLineChart("emotionChart", [valData, aroData, curData], [], -1, 1);
</script>
</body>
</html>""".format(
            query=context.query[:100],
            answer=context.final_answer.replace("\n", "<br>"),
            conf=context.final_confidence,
            iterations=context.iteration + 1,
            converged="是" if context.converged else "否",
            beliefs=mind_snapshot.get("belief_count", 0),
            thought_rows=thought_rows,
            conf_data=conf_data,
            val_data=val_data,
            aro_data=aro_data,
            cur_data=cur_data,
        )

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(html)

        console.print("[green]HTML报告已生成: {}[/green]".format(output_path))
        return output_path

    def _render_sparkline(self, data: list, label: str, min_val: float, max_val: float):
        """渲染终端迷你图"""
        if not data:
            return

        width = 40
        chars = " _.-~=+*#%@"

        line = "  {}: ".format(label)
        for val in data:
            normalized = (val - min_val) / (max_val - min_val + 1e-8)
            idx = int(normalized * (len(chars) - 1))
            idx = max(0, min(len(chars) - 1, idx))
            line += chars[idx]

        line += " ({:.2f})".format(data[-1])
        console.print(line)

    def _bar(self, ratio: float, width: int = 20) -> str:
        """生成进度条"""
        filled = int(ratio * width)
        return "[" + "=" * filled + " " * (width - filled) + "]"
