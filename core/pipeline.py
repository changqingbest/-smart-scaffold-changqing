import json
import os
from datetime import datetime
from typing import Type

from colorama import Fore, Style, init

from smart_scaffold.core.state import ProjectState
from smart_scaffold.core.llm_client import DeepSeekClient

init(autoreset=True)


class Pipeline:
    """多Agent流水线编排引擎"""

    def __init__(self, llm_client: DeepSeekClient):
        self.llm = llm_client
        self.agents: list = []
        self.state = ProjectState()

    def register(self, agent_class: Type):
        """注册Agent到流水线"""
        agent = agent_class(self.llm, self.state)
        self.agents.append(agent)
        return self

    def run(self, user_input: str, output_dir: str = "output") -> ProjectState:
        """执行完整流水线"""
        self.state.user_input = user_input
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        project_output = os.path.join(output_dir, f"project_{timestamp}")
        os.makedirs(project_output, exist_ok=True)

        self._print_banner()
        self.state.log(f"{Fore.CYAN}[Pipeline] 用户输入: {user_input}{Style.RESET_ALL}")
        self.state.log(f"{Fore.CYAN}[Pipeline] 输出目录: {project_output}{Style.RESET_ALL}\n")

        for idx, agent in enumerate(self.agents, 1):
            self.state.log(
                f"{Fore.YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{Style.RESET_ALL}"
            )
            self.state.log(
                f"{Fore.YELLOW} 步骤 {idx}/{len(self.agents)}: {agent.name}{Style.RESET_ALL}"
            )
            self.state.log(
                f"{Fore.YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{Style.RESET_ALL}"
            )
            try:
                agent.run()
            except Exception as e:
                self.state.log(f"{Fore.RED}[错误] Agent {agent.name} 执行失败: {e}{Style.RESET_ALL}")
                raise

        self._save_outputs(project_output)
        self.state.log(
            f"\n{Fore.GREEN}✅ 项目生成完成！输出目录: {project_output}{Style.RESET_ALL}"
        )
        return self.state

    def _print_banner(self):
        banner = rf"""
{Fore.MAGENTA}
   _____                      __      __
  / ___/____  ____ ___  _____/ /___ _/ /____  _____
  \__ \/ __ \/ __ `/ / / / _  / __ `/ __/ _ \/ ___/
 ___/ / /_/ / /_/ / /_/ / /_/ / /_/ / /_/  __/ /
/____/ .___/\__,_/\__, /\__,_/\__,_/\__/\___/_/
    /_/          /____/
{Style.RESET_ALL}
{Fore.CYAN}       SmartScaffold — 多Agent智能项目生成器 v1.0
{Style.RESET_ALL}
"""
        print(banner)

    def _save_outputs(self, project_output: str):
        """保存所有生成物到文件"""
        # 保存需求分析
        req_path = os.path.join(project_output, "01_requirement_analysis.json")
        with open(req_path, "w", encoding="utf-8") as f:
            json.dump(self.state.requirement_analysis, f, ensure_ascii=False, indent=2)

        # 保存架构设计
        arch_path = os.path.join(project_output, "02_architecture_design.json")
        with open(arch_path, "w", encoding="utf-8") as f:
            json.dump(self.state.architecture_design, f, ensure_ascii=False, indent=2)

        # 保存生成的代码文件
        code_dir = os.path.join(project_output, "03_generated_code")
        os.makedirs(code_dir, exist_ok=True)
        for filepath, content in self.state.generated_files.items():
            safe_path = filepath.lstrip("/\\")
            full_path = os.path.join(code_dir, safe_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            with open(full_path, "w", encoding="utf-8") as f:
                f.write(content)

        # 保存审查报告
        review_path = os.path.join(project_output, "04_review_report.json")
        with open(review_path, "w", encoding="utf-8") as f:
            json.dump(self.state.review_report, f, ensure_ascii=False, indent=2)

        # 保存最终文档
        doc_path = os.path.join(project_output, "05_README.md")
        with open(doc_path, "w", encoding="utf-8") as f:
            f.write(self.state.final_documentation)

        # 保存完整日志
        log_path = os.path.join(project_output, "pipeline.log")
        with open(log_path, "w", encoding="utf-8") as f:
            f.write("\n".join(self.state.logs))
