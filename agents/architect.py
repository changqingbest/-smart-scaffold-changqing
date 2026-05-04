import json

from smart_scaffold.agents.base import BaseAgent


class Architect(BaseAgent):
    """架构师 Agent：基于需求设计项目结构和架构"""

    name = "架构师"

    SYSTEM_PROMPT = """你是一名资深软件架构师。你的任务是基于已分析的需求，设计项目的详细架构和文件结构。

你必须以 JSON 格式输出，包含以下字段：
- "project_structure": 文件树对象，键为文件路径，值为简要说明
- "architecture_pattern": 架构模式描述（如 MVC、微服务、Clean Architecture 等）
- "data_models": 核心数据模型列表，每个包含 "name" 和 "fields"
- "dependencies": 项目依赖列表（包名）
- "deployment": 部署建议（简短描述）

注意：
1. 只输出纯 JSON，不要包含 markdown 代码块标记或额外解释
2. 文件结构应包含必要的配置文件（README、.gitignore、Dockerfile 等）
3. 设计要务实，避免过度工程化"""

    def run(self):
        req = json.dumps(self.state.requirement_analysis, ensure_ascii=False, indent=2)
        user_prompt = f"基于以下需求分析，设计项目架构和文件结构:\n\n{req}"
        response = self._call_llm(self.SYSTEM_PROMPT, user_prompt, temperature=0.4)

        cleaned = response.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

        try:
            design = json.loads(cleaned)
        except json.JSONDecodeError as e:
            self.state.log(f"[警告] JSON 解析失败，尝试修复: {e}")
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start != -1 and end != -1:
                design = json.loads(cleaned[start : end + 1])
            else:
                raise

        self.state.architecture_design = design
        files = list(design.get("project_structure", {}).keys())
        self.state.log(f"[架构设计] 架构模式: {design.get('architecture_pattern', 'unknown')}")
        self.state.log(f"[架构设计] 设计文件数: {len(files)}")
        self.state.log(f"[架构设计] 核心文件: {', '.join(files[:5])}...")
