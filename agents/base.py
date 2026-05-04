from abc import ABC, abstractmethod

from smart_scaffold.core.llm_client import DeepSeekClient
from smart_scaffold.core.state import ProjectState


class BaseAgent(ABC):
    """Agent 基类"""

    name: str = "BaseAgent"

    def __init__(self, llm: DeepSeekClient, state: ProjectState):
        self.llm = llm
        self.state = state

    @abstractmethod
    def run(self):
        """执行Agent逻辑"""
        pass

    def _call_llm(self, system: str, user: str, temperature: float = 0.7) -> str:
        """调用 LLM 并记录日志"""
        self.state.log(f"[LLM] 调用中... (system={len(system)} chars, user={len(user)} chars)")
        result = self.llm.chat(system, user, temperature=temperature)
        self.state.log(f"[LLM] 返回 {len(result)} 字符")
        return result
