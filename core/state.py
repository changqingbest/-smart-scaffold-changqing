from typing import Any, Dict, List
from dataclasses import dataclass, field


@dataclass
class ProjectState:
    """多Agent共享的项目状态"""

    user_input: str = ""
    requirement_analysis: Dict[str, Any] = field(default_factory=dict)
    architecture_design: Dict[str, Any] = field(default_factory=dict)
    generated_files: Dict[str, str] = field(default_factory=dict)
    review_report: Dict[str, Any] = field(default_factory=dict)
    final_documentation: str = ""
    logs: List[str] = field(default_factory=list)

    def log(self, message: str):
        self.logs.append(message)
        print(message)
