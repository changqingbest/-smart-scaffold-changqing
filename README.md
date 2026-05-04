# SmartScaffold — 多Agent智能项目生成器

基于 **DeepSeek API** 的多 Agent 协作系统，输入自然语言需求，自动完成需求分析 → 架构设计 → 代码生成 → 审查文档的全流程。

---

## 核心能力

| 能力 | 描述 |
|------|------|
| **需求分析师** | 将自然语言需求解析为结构化 JSON（功能模块、技术栈、API 设计） |
| **架构师** | 基于需求设计项目文件结构、架构模式、数据模型 |
| **开发者** | 生成可直接运行的完整代码文件 |
| **审查与文档** | 代码安全/质量审查 + 自动生成专业 README |

---

## 快速开始

### 1. 安装依赖

```bash
cd smart_scaffold
pip install -r requirements.txt
```

### 2. 配置 API Key

**方式一：命令行传入（推荐，最灵活）**

```bash
python main.py --prompt "创建一个任务管理系统" --api-key sk-xxxxxxxx
```

**方式二：.env 文件**

```bash
cp .env.example .env
# 编辑 .env，填写 DEEPSEEK_API_KEY
```

**方式三：环境变量**

```bash
# Windows
set DEEPSEEK_API_KEY=sk-xxxxxxxx

# macOS/Linux
export DEEPSEEK_API_KEY=sk-xxxxxxxx
```

### 3. 运行

```bash
# 基础用法
python main.py --prompt "创建一个个人博客系统"

# 指定输出目录
python main.py -p "电商后台管理" -o ./projects

# 使用第三方中转 API
python main.py -p "API 服务" -k sk-xxx -u https://api.xxx.com/v1

# 使用 DeepSeek Reasoner 模型
python main.py -p "复杂系统" -m deepseek-reasoner
```

---

## 输出结构

```
output/
└── project_20260504_123456/
    ├── 01_requirement_analysis.json   # 需求分析结果
    ├── 02_architecture_design.json    # 架构设计文档
    ├── 03_generated_code/             # 生成的完整代码
    │   ├── README.md
    │   ├── requirements.txt
    │   ├── app.py
    │   └── ...
    ├── 04_review_report.json          # 代码审查报告
    ├── 05_README.md                   # 自动生成的项目文档
    └── pipeline.log                   # 完整执行日志
```

---

## 技术栈

- **Python 3.10+**
- **DeepSeek API**（兼容 OpenAI SDK 格式）
- **Pydantic** — 数据校验
- **Colorama** — 终端彩色输出（便于截图证明）

---

## 项目亮点

1. **多 Agent 长链协作**：4 个 Agent 串联工作，上游输出作为下游输入，形成完整闭环
2. **结构化中间产物**：每个阶段产生 JSON/文件，可追溯、可调试
3. **质量审查闭环**：不只是生成代码，还包含安全审查和质量评分
4. **灵活的 API 配置**：支持命令行、环境变量、.env 三种方式配置密钥
5. **终端友好**：彩色日志输出，适合截图作为工作流证明

---

## 获取 DeepSeek API Key

访问 [https://platform.deepseek.com/api_keys](https://platform.deepseek.com/api_keys) 注册并创建 API Key。

---

## License

MIT
