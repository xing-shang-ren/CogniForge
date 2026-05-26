
"""
模块基类
所有认知模块继承此类，统一接口规范
"""
from abc import ABC, abstractmethod
from typing import Any
from core.context import Context


class BaseModule(ABC):
    """认知模块基类"""

    # 模块名称（子类覆盖）
    name: str = "base"
    # 模块描述
    description: str = ""

    def __init__(self, config: dict = None):
        self.config = config or {}
        self.enabled = self.config.get("enabled", True)

    @abstractmethod
    def process(self, context: Context) -> Context:
        """
        处理上下文，执行模块逻辑

        Args:
            context: 当前思考上下文

        Returns:
            更新后的上下文
        """
        pass

    def can_process(self, context: Context) -> bool:
        """判断当前上下文是否可以处理"""
        return self.enabled

    def get_status(self) -> dict:
        """获取模块状态"""
        return {
            "name": self.name,
            "description": self.description,
            "enabled": self.enabled,
        }

    def __repr__(self):
        return f"<{self.__class__.__name__}(name={self.name}, enabled={self.enabled})>"
