import json

from smart_scaffold.agents.base import BaseAgent


class RequirementAnalyst(BaseAgent):
    """需求分析师 Agent：解析用户输入，提取结构化需求"""

    name = "需求分析师"

    SYSTEM_PROMPT = """你是一名资深软件需求分析师。你的任务是将用户的自然语言需求转换为结构化的项目需求文档。

你必须以 JSON 格式输出，包含以下字段：
- "project_name": 项目名称（英文，用于目录名）
- "description": 项目一句话描述
- "features": 功能模块列表（字符串数组）
- "tech_stack": 推荐技术栈对象，包含 "frontend", "backend", "database" 等
- "target_users": 目标用户群体
- "constraints": 约束条件列表（性能、安全、兼容等）
- "api_endpoints": 预估的核心 API 端点列表，每个元素包含 "method", "path", "description"

注意：
1. 只输出纯 JSON，不要包含 markdown 代码块标记或额外解释
2. 如果用户描述模糊，请合理推测并补充
3. 技术栈选择要符合当前主流实践"""

    def run(self):
        user_prompt = f"请分析以下项目需求并输出结构化 JSON:\n\n{self.state.user_input}"
        response = self._call_llm(self.SYSTEM_PROMPT, user_prompt, temperature=0.5)

        # 尝试清理并解析 JSON
        cleaned = response.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

        try:
            analysis = json.loads(cleaned)
        except json.JSONDecodeError as e:
            self.state.log(f"[警告] JSON 解析失败，尝试修复: {e}")
            # 简单修复：尝试提取第一个 { 到最后一个 }
            start = cleaned.find("{")
            end = cleaned.rfind("}")
            if start != -1 and end != -1:
                analysis = json.loads(cleaned[start : end + 1])
            else:
                raise

        self.state.requirement_analysis = analysis
        self.state.log(f"[需求分析] 项目: {analysis.get('project_name', 'unknown')}")
        self.state.log(f"[需求分析] 功能模块: {', '.join(analysis.get('features', []))}")
