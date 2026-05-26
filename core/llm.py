
"""
大语言模型接入
支持多种 LLM 后端，提供统一的推理接口
当 LLM 不可用时自动降级到模板推理

支持后端:
1. OpenAI API (GPT-3.5/4)
2. 本地模型 (通过 transformers)
3. Ollama 本地部署
4. 模板降级 (默认)
"""
import json
import os
from typing import Optional


class LLMBackend:
    """LLM 后端基类"""

    def __init__(self, config: dict = None):
        self.config = config or {}

    def generate(self, prompt: str, max_tokens: int = 512) -> str:
        raise NotImplementedError

    def is_available(self) -> bool:
        return False


class OpenAIBackend(LLMBackend):
    """OpenAI API 后端"""

    def __init__(self, config: dict = None):
        super().__init__(config)
        self.api_key = self.config.get("api_key") or os.environ.get("OPENAI_API_KEY")
        self.model = self.config.get("model", "gpt-3.5-turbo")
        self.base_url = self.config.get("base_url", "https://api.openai.com/v1")

    def generate(self, prompt: str, max_tokens: int = 512) -> str:
        try:
            import openai
            client = openai.OpenAI(api_key=self.api_key, base_url=self.base_url)
            response = client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens,
                temperature=0.7,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            return ""

    def is_available(self) -> bool:
        return bool(self.api_key)


class OllamaBackend(LLMBackend):
    """Ollama 本地部署后端"""

    def __init__(self, config: dict = None):
        super().__init__(config)
        self.host = self.config.get("host", "http://localhost:11434")
        self.model = self.config.get("model", "qwen2")

    def generate(self, prompt: str, max_tokens: int = 512) -> str:
        try:
            import urllib.request
            data = json.dumps({
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {"num_predict": max_tokens}
            }).encode("utf-8")
            req = urllib.request.Request(
                "{}/api/generate".format(self.host),
                data=data,
                headers={"Content-Type": "application/json"}
            )
            with urllib.request.urlopen(req, timeout=60) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                return result.get("response", "").strip()
        except Exception:
            return ""

    def is_available(self) -> bool:
        try:
            import urllib.request
            req = urllib.request.Request("{}/api/tags".format(self.host))
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status == 200
        except Exception:
            return False


class TransformersBackend(LLMBackend):
    """本地 transformers 模型后端"""

    def __init__(self, config: dict = None):
        super().__init__(config)
        self.model_name = self.config.get("model_name", "Qwen/Qwen2-0.5B-Instruct")
        self._model = None
        self._tokenizer = None

    def _load_model(self):
        if self._model is not None:
            return
        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            self._tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self._model = AutoModelForCausalLM.from_pretrained(
                self.model_name, device_map="auto"
            )
        except Exception:
            self._model = None
            self._tokenizer = None

    def generate(self, prompt: str, max_tokens: int = 512) -> str:
        self._load_model()
        if self._model is None:
            return ""
        try:
            inputs = self._tokenizer(prompt, return_tensors="pt")
            outputs = self._model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=0.7,
                do_sample=True,
            )
            response = self._tokenizer.decode(outputs[0], skip_special_tokens=True)
            # 去掉 prompt 部分
            if response.startswith(prompt):
                response = response[len(prompt):].strip()
            return response
        except Exception:
            return ""

    def is_available(self) -> bool:
        try:
            import transformers  # noqa
            return True
        except ImportError:
            return False


class TemplateBackend(LLMBackend):
    """模板降级后端（默认，无需外部依赖）"""

    def __init__(self, config: dict = None):
        super().__init__(config)

    def generate(self, prompt: str, max_tokens: int = 512) -> str:
        # 模板后端不生成，返回空让模块使用自身模板逻辑
        return ""

    def is_available(self) -> bool:
        return True


class LLMEngine:
    """
    LLM 引擎
    统一管理多个后端，自动选择最佳可用后端
    """

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.backends = []
        self.active_backend = None
        self._init_backends()

    def _init_backends(self):
        """初始化后端，按优先级尝试"""
        llm_config = self.config.get("llm", {})

        # 按优先级注册后端
        backend_configs = [
            ("openai", OpenAIBackend),
            ("ollama", OllamaBackend),
            ("transformers", TransformersBackend),
        ]

        for name, backend_cls in backend_configs:
            cfg = llm_config.get(name, {})
            if cfg.get("enabled", False):
                backend = backend_cls(config=cfg)
                self.backends.append((name, backend))

        # 始终添加模板降级
        self.backends.append(("template", TemplateBackend()))

        # 选择第一个可用的后端
        for name, backend in self.backends:
            if backend.is_available():
                self.active_backend = (name, backend)
                break

    def generate(self, prompt: str, max_tokens: int = 512) -> str:
        """生成文本"""
        if self.active_backend:
            return self.active_backend[1].generate(prompt, max_tokens)
        return ""

    def is_llm_available(self) -> bool:
        """是否有真正的 LLM 可用（非模板降级）"""
        if self.active_backend:
            return self.active_backend[0] != "template"
        return False

    def get_status(self) -> dict:
        """获取状态"""
        active_name = self.active_backend[0] if self.active_backend else "none"
        return {
            "active_backend": active_name,
            "llm_available": self.is_llm_available(),
            "available_backends": [name for name, b in self.backends if b.is_available()],
        }


# ============ 推理提示词模板 ============

class PromptTemplates:
    """LLM 推理提示词模板"""

    @staticmethod
    def causal_identify(query: str) -> str:
        return (
            "请分析以下问题，判断它属于什么类型的事物/现象，并说明原因。\n\n"
            "类型选项: 现象、行为、问题、关系、状态、目标\n\n"
            "问题: {}\n\n"
            "请用以下格式回答:\n"
            "类型: [类型]\n"
            "描述: [一句话描述]\n"
            "置信度: [0-1]"
        ).format(query)

    @staticmethod
    def causal_trace(query: str, entity_type: str, entity_desc: str) -> str:
        return (
            "请对以下{}进行因果溯源，找出根本原因。\n\n"
            "{}\n\n"
            "问题: {}\n\n"
            "请按因果链深度列出，每层包含原因、结果、置信度(0-1)。\n"
            "格式:\n"
            "第1层: 原因 -> 结果 (置信度)\n"
            "第2层: ...\n"
            "根本原因: [最深层原因]"
        ).format(entity_type, entity_desc, query)

    @staticmethod
    def logic_verify(reasoning_text: str) -> str:
        return (
            "请检查以下推理是否存在逻辑矛盾或不自洽之处。\n\n"
            "推理内容:\n{}\n\n"
            "请回答:\n"
            "1. 是否自洽: [是/否]\n"
            "2. 矛盾点: [如有，列出]\n"
            "3. 质疑的规则: [如有，列出]\n"
            "4. 修正建议: [如有，列出]\n"
            "5. 逻辑得分: [0-1]"
        ).format(reasoning_text)

    @staticmethod
    def tolerance_speculate(query: str, known_facts: list, zone: str) -> str:
        facts_str = "\n".join("- {}".format(f) for f in known_facts) if known_facts else "暂无"
        return (
            "已知以下事实:\n{}\n\n"
            "当前认知分区: {}区\n\n"
            "问题: {}\n\n"
            "请在已知事实基础上，提出合理的探索性假设。\n"
            "每个假设需包含: 假设内容、合理性(0-1)、是否可验证"
        ).format(facts_str, zone, query)

    @staticmethod
    def intention_analyze(query: str, purpose: str) -> str:
        return (
            "请分析以下行为的意图和意义。\n\n"
            "问题: {}\n"
            "初步判断的目的: {}\n\n"
            "请回答:\n"
            "1. 真实目的: [更精确的描述]\n"
            "2. 意义: [价值判断]\n"
            "3. 动机类型: [内在/外在/混合]\n"
            "4. 目标一致性: [0-1]"
        ).format(query, purpose)

    @staticmethod
    def emotion_assess(query: str, reasoning_summary: str) -> str:
        return (
            "基于以下思考过程，评估当前的情绪状态。\n\n"
            "问题: {}\n"
            "思考摘要: {}\n\n"
            "请回答:\n"
            "1. 效价(积极/消极): [-1到1]\n"
            "2. 唤醒度(兴奋/平静): [0到1]\n"
            "3. 共情程度: [0到1]"
        ).format(query, reasoning_summary[:200])

    @staticmethod
    def peer_teach(query: str, experience_summary: str) -> str:
        return (
            "请将以下思考经验提炼为可传授给他人的简洁规则。\n\n"
            "问题: {}\n"
            "经验摘要: {}\n\n"
            "请输出:\n"
            "1. 可传授经验(每条一句话)\n"
            "2. 蒸馏规则(IF-THEN格式)\n"
            "3. 需避免的错误模式"
        ).format(query, experience_summary[:300])
