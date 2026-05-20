# MemoMind · 个人知识管理 AI Agent

> 🧠 基于小米 MiMo-V2.5-Pro 构建的 AI 知识管理 Agent — 专为 MiMo Orbit 百万亿 Token 计划打造

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11+-green.svg)](https://www.python.org/)
[![MiMo](https://img.shields.io/badge/powered%20by-MiMo%20V2.5-orange)](https://xiaomimimo.com)

**MemoMind** 是一个将本地文件转变为可对话知识库的 AI Agent。它能读取、索引、搜索和关联你的个人笔记——把零散的信息转化为一个互联的**第二大脑**。

**本项目专为参加 [小米 MiMo Orbit 百万亿Token激励计划](https://100t.xiaomimimo.com) 而构建**，深度适配 MiMo-V2.5-Pro 模型，展示 Agent 工具调用、RAG 检索增强生成、长上下文处理等核心能力。

---

## 📋 小米 MiMo Orbit 计划 · 参赛成果描述

### 一、项目基本信息

| 项目 | 内容 |
|------|------|
| **项目名称** | MemoMind — 个人知识管理 AI Agent |
| **项目定位** | 基于 MiMo-V2.5-Pro 的 RAG Agent 应用 |
| **GitHub 仓库** | `https://github.com/YOUR_USERNAME/memomind` |
| **开源协议** | MIT |
| **技术栈** | Python 3.11+ / MiMo API / ChromaDB / sentence-transformers |
| **接口形式** | CLI 命令行 + Streamlit Web 界面 |

### 二、项目概述

MemoMind 是一个完整的 AI Agent 系统，能将用户的本地文件（笔记、文档、代码等）转化为可供自然语言对话的知识库。用户可以通过中文提问，Agent 会自动理解问题意图、调用工具搜索知识库、综合多源信息、给出带引用的答案。

**解决的核心问题**: 个人知识资产散落在各个文件中，难以检索、难以关联、难以对话。MemoMind 让用户能用自然语言"与自己的笔记对话"。

### 三、Agent 能力展示

#### 3.1 Agent 推理循环

MemoMind 实现了完整的 **Plan → Tool Call → Synthesize** Agent 循环：

1. **理解意图**: Agent 接收用户问题，分析需要哪些信息
2. **工具调用**: 自主决定调用哪些工具（搜索、读文件、写笔记等）
3. **结果综合**: 整合多工具返回的信息，生成带引用的回答
4. **迭代推理**: 如果信息不足，Agent 会继续调用工具，直到能给出完整答案

**最多支持 15 轮工具调用链**，充分利用 MiMo-V2.5-Pro 的推理能力。

#### 3.2 实现的 Agent 工具 (5个)

| 工具名称 | 功能 | 展示能力 |
|----------|------|----------|
| `search_knowledge_base` | 语义搜索知识库 | RAG 检索 + 语义理解 |
| `list_files` | 列出知识库所有文件 | 文件系统感知 |
| `read_file` | 读取指定文件内容 | 长文档处理（利用1M上下文） |
| `write_note` | 创建/更新笔记 | 自主内容生成 |
| `relate_notes` | 分析笔记关联并建立双向链接 | 知识图谱构建 + Agent 判断力 |

#### 3.3 RAG 管道

- **文档解析**: 支持 Markdown、TXT、Python/JS/Go/Rust/Java 等源码文件
- **智能分块**: 按段落+固定窗口双策略分块，保留语义完整性
- **本地 Embedding**: 使用 `BAAI/bge-small-zh-v1.5` 模型（中英双语优化）
- **向量存储**: ChromaDB 嵌入式数据库，零外部依赖
- **语义检索**: 余弦相似度排序，支持按文件类型过滤

#### 3.4 MiMo 模型适配

- 使用 **OpenAI 兼容 API 接口**对接 MiMo
- 完整的 **Function Calling** 工具定义和调用
- 充分利用 **100万 Token 超长上下文**窗口
- 系统提示词深度优化，引导模型正确使用工具

### 四、实际应用价值

1. **开发者知识管理**: 程序员可以将项目文档、技术笔记索引后随时问答
2. **学习助手**: 学生把课程笔记放入知识库，随时提问复习
3. **研究工具**: 研究者索引论文笔记，快速发现跨领域关联
4. **团队知识库**: 可扩展为企业团队文档的智能检索系统

### 五、MiMo Orbit 计划契合度

- ✅ 使用 MiMo-V2.5-Pro 作为核心推理引擎
- ✅ 展示完整的 Agent 工具调用能力
- ✅ 展示 RAG 检索增强生成技术
- ✅ 展示长上下文（1M Token）的实际应用场景
- ✅ 开源（MIT）且可立即运行
- ✅ 提供 CLI 和 Web 双界面
- ✅ 面向全球用户，中英双语文档

---

## 🚀 快速开始

### 前置条件
- Python 3.11+
- MiMo API Key（在 [100t.xiaomimimo.com](https://100t.xiaomimimo.com) 申请）

### 安装

```bash
git clone https://github.com/YOUR_USERNAME/memomind.git
cd memomind
pip install -e .

# 安装 Web UI（可选）
pip install -e ".[web]"
```

### 配置

```bash
cp .env.example .env
# 编辑 .env 填入 MIMO_API_KEY
```

### 使用

```bash
# 1. 索引知识库
memomind index --dir ~/Documents/notes

# 2. 语义搜索
memomind search "机器学习基础概念"

# 3. 交互对话
memomind chat

# 4. 单次提问
memomind ask "我在分布式系统笔记里写了什么？"

# 5. 自动关联笔记
memomind relate "notes/ai.md" "notes/ml.md"

# 6. 查看统计
memomind stats

# 7. 启动 Web 界面
streamlit run web/app.py
```

---

## 🧩 系统架构

```
用户输入
  │
  ▼
┌─────────────────────────────┐
│  MemoMind Agent 循环         │
│  ┌──────┐ ┌──────┐ ┌──────┐│
│  │ Plan │→│ Tool │→│ Synth ││
│  └──────┘ └──┬───┘ └──────┘│
│              │              │
│  MiMo-V2.5-Pro (LLM)        │
└──────────────┬──────────────┘
               │
  ┌────────────┼────────────┬──────────────┐
  ▼            ▼            ▼              ▼
搜索知识库   列出文件    读/写笔记    关联笔记
  │            │            │              │
  └────────────┴────────────┴──────┬───────┘
                                   ▼
┌──────────────────────────────────────────┐
│  RAG 管道: Embed → ChromaDB → Retrieve   │
│  (sentence-transformers + ChromaDB)      │
└──────────────────────────────────────────┘
                                   │
                                   ▼
┌──────────────────────────────────────────┐
│  本地知识库 (.md, .txt, .py, ...)       │
└──────────────────────────────────────────┘
```

---

## 📁 项目结构

```
memomind/
├── memomind/              # 核心包
│   ├── agent.py           # Agent 循环 + 工具调用
│   ├── config.py          # 配置管理
│   ├── main.py            # CLI 命令行入口
│   ├── rag/               # RAG 管道
│   │   ├── indexer.py     # 文件扫描 + 文本分块
│   │   ├── retriever.py   # 语义检索
│   │   └── embeddings.py  # 本地 Embedding 生成
│   ├── tools/             # Agent 工具集
│   │   └── __init__.py    # 5个工具 + OpenAI Schema
│   └── db/                # 向量数据库
│       └── __init__.py    # ChromaDB 封装
├── web/app.py             # Streamlit Web UI
├── tests/                 # 测试
├── docs/USAGE.md          # 详细使用文档
├── README.md              # 英文文档
├── README_CN.md           # 中文文档（本文件）
└── pyproject.toml
```

---

## 🔧 技术选型说明

| 技术 | 用途 | 选型理由 |
|------|------|----------|
| **MiMo-V2.5-Pro** | 推理 + 工具调用 | 开源第一的 Agent 模型，100万Token上下文，MIT协议 |
| **ChromaDB** | 向量存储 | 嵌入式部署，零运维成本 |
| **BGE Embedding** | 文本向量化 | 中英双语优化，本地免费运行 |
| **OpenAI SDK** | API 客户端 | MiMo 提供 OpenAI 兼容接口 |
| **Typer + Rich** | CLI | 美观的终端交互体验 |
| **Streamlit** | Web UI | 纯 Python，快速搭建 |

---

## 🧪 运行测试

```bash
pip install -e ".[dev]"
pytest tests/ -v
```

---

## 📝 许可证

MIT © 2026 MemoMind Contributors。

本项目基于 [小米 MiMo](https://xiaomimimo.com) 模型构建，MiMo 模型本身采用 MIT 协议开源。

---

> **"从 Chat 到 Agent"** — 小米大模型负责人罗福莉判断 AI 已进入 Agent 时代。MemoMind 正是对这一判断的实践回应：展示 MiMo 如何从"聊天工具"进化为能自主推理、搜索、写作、关联知识的智能体。
