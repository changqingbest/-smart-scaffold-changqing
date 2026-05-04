import json

from smart_scaffold.agents.base import BaseAgent


class Developer(BaseAgent):
    """开发者 Agent：生成项目代码文件"""

    name = "开发者"

    SYSTEM_PROMPT = """你是一名全栈开发工程师。你的任务是根据需求和架构设计，生成每个代码文件的完整内容。

输入格式：
- requirement_analysis: 结构化需求
- architecture_design: 架构设计（包含文件结构）

输出格式：
对于每个需要编写的文件，输出如下格式（多个文件连续输出）：

=== FILE: <相对文件路径> ===
<文件完整内容>

=== END FILE ===

规则：
1. 每个文件必须是可直接运行的完整代码，不要省略任何部分
2. 包含必要的注释，但避免过度注释
3. 代码风格统一，命名规范
4. 配置文件使用合理的默认值
5. 不要生成二进制文件或图片资源
6. 如果项目包含前端，使用现代框架（React/Vue）或原生 HTML/CSS/JS
7. 后端优先使用 Python (FastAPI/Flask) 或 Node.js (Express)
8. 必须包含 requirements.txt 或 package.json
9. 必须包含 .gitignore 和 README.md 模板（后续会被覆盖）"""

    def run(self):
        req = json.dumps(self.state.requirement_analysis, ensure_ascii=False, indent=2)
        arch = json.dumps(self.state.architecture_design, ensure_ascii=False, indent=2)
        user_prompt = f"请根据以下需求和架构，生成所有代码文件:\n\n## 需求分析\n{req}\n\n## 架构设计\n{arch}"
        response = self._call_llm(self.SYSTEM_PROMPT, user_prompt, temperature=0.3)

        files = self._parse_files(response)
        self.state.generated_files = files
        self.state.log(f"[代码生成] 生成文件数: {len(files)}")
        for fp in list(files.keys())[:5]:
            self.state.log(f"[代码生成] - {fp}")
        if len(files) > 5:
            self.state.log(f"[代码生成] - ... 等共 {len(files)} 个文件")

    def _parse_files(self, response: str) -> dict:
        """解析文件块"""
        files = {}
        parts = response.split("=== FILE:")
        for part in parts[1:]:
            if "===" not in part:
                continue
            header, content = part.split("===", 1)
            filepath = header.strip()
            # 提取 END FILE 之前的内容
            if "=== END FILE ===" in content:
                content = content.split("=== END FILE ===")[0]
            content = content.strip()
            if filepath and content:
                files[filepath] = content
        return files
