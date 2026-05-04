#!/usr/bin/env python3
"""
SmartScaffold — 多Agent智能项目生成器
基于 DeepSeek API 的多Agent协作系统
"""

import argparse
import os
import sys

# 处理直接在 smart_scaffold 目录内运行的情况
_current_dir = os.path.dirname(os.path.abspath(__file__))
if os.path.basename(_current_dir) == "smart_scaffold":
    _parent_dir = os.path.dirname(_current_dir)
    if _parent_dir not in sys.path:
        sys.path.insert(0, _parent_dir)

from dotenv import load_dotenv

from smart_scaffold.agents.architect import Architect
from smart_scaffold.agents.developer import Developer
from smart_scaffold.agents.requirement_analyst import RequirementAnalyst
from smart_scaffold.agents.reviewer import Reviewer
from smart_scaffold.core.llm_client import DeepSeekClient
from smart_scaffold.core.pipeline import Pipeline


def main():
    load_dotenv()

    parser = argparse.ArgumentParser(
        description="SmartScaffold — 多Agent智能项目生成器",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py --prompt "创建一个任务管理系统，支持用户注册登录、任务CRUD、分类标签、优先级排序"
  python main.py --prompt "生成一个个人博客系统" --api-key sk-xxx
  python main.py --prompt "创建一个电商后台管理" --output ./my_projects
        """,
    )
    parser.add_argument(
        "--prompt",
        "-p",
        type=str,
        required=True,
        help="用自然语言描述你的项目需求",
    )
    parser.add_argument(
        "--api-key",
        "-k",
        type=str,
        default=None,
        help="DeepSeek API Key（也可通过 .env 文件或环境变量 DEEPSEEK_API_KEY 设置）",
    )
    parser.add_argument(
        "--base-url",
        "-u",
        type=str,
        default=None,
        help="DeepSeek API Base URL（默认: https://api.deepseek.com/v1）",
    )
    parser.add_argument(
        "--model",
        "-m",
        type=str,
        default=None,
        help="模型名称（默认: deepseek-chat）",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default="output",
        help="输出目录（默认: output）",
    )
    args = parser.parse_args()

    # 优先使用命令行传入的 API Key
    api_key = args.api_key or os.getenv("DEEPSEEK_API_KEY")

    if not api_key or api_key == "your_deepseek_api_key_here":
        print("❌ 错误：未配置 DeepSeek API Key")
        print()
        print("请通过以下任一方式配置：")
        print("  1. 命令行参数: --api-key sk-xxxxxxxx")
        print("  2. 环境变量:   set DEEPSEEK_API_KEY=sk-xxxxxxxx")
        print("  3. .env 文件:  复制 .env.example 为 .env 并填写密钥")
        print()
        print("获取密钥: https://platform.deepseek.com/api_keys")
        sys.exit(1)

    try:
        llm = DeepSeekClient(
            api_key=api_key,
            base_url=args.base_url,
            model=args.model,
        )
    except ValueError as e:
        print(f"❌ 配置错误: {e}")
        sys.exit(1)

    pipeline = Pipeline(llm)
    pipeline.register(RequirementAnalyst)
    pipeline.register(Architect)
    pipeline.register(Developer)
    pipeline.register(Reviewer)

    pipeline.run(args.prompt, output_dir=args.output)


if __name__ == "__main__":
    main()
