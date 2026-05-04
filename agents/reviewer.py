import json

from smart_scaffold.agents.base import BaseAgent


class Reviewer(BaseAgent):
    """审查与文档 Agent：代码审查 + 生成最终文档"""

    name = "审查与文档生成"

    REVIEW_SYSTEM_PROMPT = """你是一名资深代码审查专家和安全工程师。请对以下代码进行全面审查。

输出 JSON 格式：
- "security_issues": 安全问题列表（严重级别 + 描述 + 修复建议）
- "code_quality": 代码质量评分（1-10）及改进建议
- "best_practices": 不符合最佳实践的项列表
- "missing_files": 缺失的关键文件列表
- "overall_score": 综合评分（1-10）
- "summary": 审查总结（50字以内）

注意：只输出纯 JSON，不要包含 markdown 代码块标记。"""

    DOC_SYSTEM_PROMPT = """你是一名技术文档工程师。请基于项目需求和生成的代码，撰写一份专业的 README.md 文档。

文档应包含：
1. 项目名称和简介
2. 功能特性
3. 技术栈
4. 快速开始（安装和运行步骤）
5. API 文档（如果有后端）
6. 项目结构说明
7. 贡献指南（简要）

要求：
- 使用标准 Markdown 格式
- 包含代码块示例
- 语气专业且友好
- 适合开源项目展示"""

    def run(self):
        req = json.dumps(self.state.requirement_analysis, ensure_ascii=False, indent=2)
        files_summary = "\n".join(
            [f"{fp} ({len(content)} chars)" for fp, content in self.state.generated_files.items()]
        )
        # 取前几个文件的完整内容作为审查样本
        sample_files = dict(list(self.state.generated_files.items())[:3])
        sample_content = "\n\n".join(
            [f"=== {fp} ===\n{content}" for fp, content in sample_files.items()]
        )

        # 审查
        review_prompt = (
            f"## 需求\n{req}\n\n"
            f"## 所有文件列表\n{files_summary}\n\n"
            f"## 代码样本（前3个文件）\n{sample_content}\n\n"
            f"请进行代码审查。"
        )
        review_response = self._call_llm(self.REVIEW_SYSTEM_PROMPT, review_prompt, temperature=0.3)

        cleaned = review_response.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()

        try:
            review = json.loads(cleaned)
        except json.JSONDecodeError as e:
            self.state.log(f"[警告] 审查报告 JSON 解析失败: {e}")
            review = {"raw_response": review_response, "overall_score": 0}

        self.state.review_report = review
        self.state.log(
            f"[代码审查] 综合评分: {review.get('overall_score', 'N/A')}/10"
        )
        issues = review.get("security_issues", [])
        if issues:
            self.state.log(f"[代码审查] 发现 {len(issues)} 个安全问题")
        else:
            self.state.log("[代码审查] 未发现明显安全问题")

        # 生成文档
        doc_prompt = (
            f"## 需求分析\n{req}\n\n"
            f"## 文件列表\n{files_summary}\n\n"
            f"## 审查报告\n{json.dumps(review, ensure_ascii=False, indent=2)}\n\n"
            f"请撰写 README.md。"
        )
        doc_response = self._call_llm(self.DOC_SYSTEM_PROMPT, doc_prompt, temperature=0.6)
        self.state.final_documentation = doc_response
        self.state.log("[文档生成] README.md 已生成")
