

<div align="center">

# 🔥 CogniForge

**A Cognitive Architecture AI with Curiosity, Emotion & Reflection**

[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Version](https://img.shields.io/badge/Version-0.2.0-green.svg)]()

**融合认知智能原型 — 基于人类认知模式的多模块融合智能系统**

[English](#english) · [中文](#中文)

</div>

---

## 中文

> 整合7大核心能力 + 5大进化特性，实现自主追问、试错反思、主动学习、群体智慧的仿人类思考闭环。

### 🧠 7大核心模块

| 模块 | 能力 | 它在做什么 |
|------|------|----------|
| 🔗 **因果推理** | 认知定性 + 因果溯源 | "这是什么？为什么？" |
| ✅ **逻辑校验** | 逻辑核验 + 规则质疑 | "对不对？有没有漏洞？" |
| 🎯 **内在奖励** | 好奇心 + 成就感 + 一致性 | "想够了吗？值得继续吗？" |
| 🌫️ **分级容错** | 认知分区 + 可控遐想 | "已知严谨，未知合理猜想" |
| 💡 **行为意图** | 动机推理 + 意义判断 | "为了什么？有意义吗？" |
| 💜 **类情绪模拟** | 效价 + 唤醒 + 偏好 + 共情 | "感受如何？" |
| 🤝 **AI互教传承** | 经验提取 + 知识蒸馏 + 错误传递 | "能教给谁？" |

### ✨ 核心特性

```
输入问题
  │
  ▼
┌─────────────────────────────────────────┐
│  7大模块流水线处理                        │
│  causal → logic → reward → tolerance    │
│  → intention → emotion → peer_learning  │
└─────────────────────────────────────────┘
  │
  ▼
心智沉淀 → 信念更新 / 偏好调整 / 情绪基线变化
  │
  ▼
收敛判断 → 满意则输出，不满意则反思后重新迭代
```

- **🔄 迭代反思** — 多轮迭代，每轮注入反思信息深化思考
- **🧠 心智模型** — 信念、情绪、好奇心持续积累成长
- **👥 多智能体** — 分析师/逻辑师/探索者并行思考 + 群体共识
- **💾 持久化** — 心智状态和经验库跨会话保存恢复
- **📊 可视化** — 终端思考链树 / 情绪曲线 / HTML报告

### 🚀 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 启动
python main.py
```

零配置即可运行！默认使用模板模式，无需任何 API Key。

### 🎮 交互命令

| 命令 | 说明 |
|------|------|
| 输入任何问题 | 启动思考循环 |
| `mind` | 心智仪表盘 |
| `multi` | 多智能体并行思考 |
| `visual` | 可视化曲线 |
| `report` | 生成HTML报告 |
| `status` | 系统状态 |
| `save` | 保存当前状态 |
| `reset` | 重置心智状态 |
| `llm` | LLM引擎状态 |
| `quit` | 退出（自动保存） |

### 🤖 接入 LLM（可选）

编辑 `config.yaml` 启用真正的 AI 推理：

```yaml
llm:
  openai:
    enabled: true
    api_key: "sk-xxx"
    model: "gpt-3.5-turbo"
  ollama:
    enabled: true
    host: "http://localhost:11434"
    model: "qwen2"
```

支持 OpenAI / Ollama / Transformers 三种后端，自动降级到模板模式。

### 👥 多智能体模式

输入 `multi` 启动多智能体思考：

1. 🧑‍💼 **分析师** — 因果推理专家
2. 🧑‍🔬 **逻辑师** — 逻辑校验专家
3. 🧑‍🚀 **探索者** — 创新遐想专家

→ 互相分享知识 → 互相纠错 → 二次思考 → 加权投票共识

### 📁 项目结构

```
CogniForge/
├── main.py                    # 主入口
├── config.yaml                # 全局配置
├── core/
│   ├── context.py             # 上下文数据管道
│   ├── scheduler.py           # 统一调度中枢
│   ├── loop.py                # 循环迭代引擎
│   ├── semantic.py            # 语义引擎
│   ├── persistence.py         # 持久化存储
│   ├── llm.py                 # LLM接入
│   ├── multi_agent.py         # 多智能体系统
│   └── visualizer.py          # 可视化引擎
├── modules/
│   ├── causal/                # 因果推理
│   ├── logic/                 # 逻辑校验
│   ├── reward/                # 内在奖励
│   ├── tolerance/             # 分级容错
│   ├── intention/             # 行为意图
│   ├── emotion/               # 类情绪模拟
│   └── peer_learning/         # AI互教传承
├── memory/
│   ├── mind.py                # 心智状态
│   └── experience.py          # 经验库
└── data/                      # 持久化数据（自动创建）
```

### 🔄 迭代递进机制

每轮迭代将前轮反思注入新一轮思考：
- 前轮因果发现 → 指导下轮推理方向
- 前轮逻辑矛盾 → 下轮重点校验
- 前轮质疑规则 → 下轮拓展边界
- 心智信念积累 → 跨轮次持续成长
- 持久化存储 → 跨会话成长

---

## English

> A multi-module cognitive intelligence system based on human cognitive patterns, integrating 7 core capabilities + 5 evolutionary features for autonomous questioning, trial-and-error reflection, active learning, and collective wisdom.

### 🧠 7 Core Modules

| Module | Capability | What it asks |
|--------|-----------|-------------|
| 🔗 **Causal Reasoning** | Identification + Root Cause Tracing | "What is it? Why?" |
| ✅ **Logic Validation** | Verification + Rule Questioning | "Is it correct? Any flaws?" |
| 🎯 **Intrinsic Reward** | Curiosity + Achievement + Consistency | "Is it enough? Worth continuing?" |
| 🌫️ **Graded Tolerance** | Cognitive Zoning + Controlled Speculation | "Rigorous in known, reasonable in unknown" |
| 💡 **Intention Analysis** | Motivation + Meaning Assessment | "For what? Is it meaningful?" |
| 💜 **Emotion Simulation** | Valence + Arousal + Preference + Empathy | "How does it feel?" |
| 🤝 **Peer Learning** | Experience Extraction + Knowledge Distillation | "Who can I teach?" |

### ✨ Key Features

- **🔄 Iterative Reflection** — Multi-round thinking with reflection injection
- **🧠 Mind Model** — Beliefs, emotions, curiosity accumulate and grow
- **👥 Multi-Agent** — Analyst/Logician/Explorer think in parallel + consensus
- **💾 Persistence** — Mind state & experience saved across sessions
- **📊 Visualization** — Terminal thinking chain / emotion curves / HTML reports

### 🚀 Quick Start

```bash
pip install -r requirements.txt
python main.py
```

Works out of the box! Default template mode requires no API key.

### 🤖 LLM Integration (Optional)

Edit `config.yaml` to enable real AI reasoning:

```yaml
llm:
  openai:
    enabled: true
    api_key: "sk-xxx"
  ollama:
    enabled: true
    model: "qwen2"
```

Supports OpenAI / Ollama / Transformers backends with automatic fallback.

### 📄 License

MIT License — feel free to use, modify, and distribute.

---

<div align="center">

**If you find CogniForge interesting, consider giving it a ⭐!**

</div>

