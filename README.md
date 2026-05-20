# MemoMind

> 🧠 AI-powered Personal Knowledge Management Agent — Built for Xiaomi MiMo Orbit 100T Token Program

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11+-green.svg)](https://www.python.org/)
[![MiMo](https://img.shields.io/badge/powered%20by-MiMo%20V2.5-orange)](https://xiaomimimo.com)

**MemoMind** is an AI Agent that transforms your local files into a conversational knowledge base. It reads, indexes, searches, and links your personal notes — turning scattered information into a connected **second brain**.

Built with **[Xiaomi MiMo-V2.5-Pro](https://xiaomimimo.com)** , the world's leading open-source coding & agent model (GDPVal-AA #1, ClawEval #1, 1M-token context window, MIT license).

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🔍 **Semantic Search** | Natural language search across all your notes and documents |
| 💬 **Agent Q&A** | Conversational agent that reasons, searches, and answers with citations |
| 🔗 **Auto-Linking** | Agent discovers relationships between notes and builds bi-directional links |
| 📂 **Multi-format** | Supports Markdown, TXT, PDF, and all major programming languages |
| 🧠 **RAG Pipeline** | Local embeddings + vector search for fast, private knowledge retrieval |
| 🖥️ **CLI + Web** | Rich terminal UI and Streamlit web interface |

---

## 🧩 Agent Architecture

```
┌─────────────────────────────────────────────────────┐
│  User Input (CLI / Web UI)                          │
└─────────────────┬───────────────────────────────────┘
                  ▼
┌─────────────────────────────────────────────────────┐
│  MemoMind Agent (Agent Loop)                        │
│  ┌───────────┐  ┌──────────────┐  ┌─────────────┐ │
│  │  Plan     │──│  Tool Call   │──│  Synthesize  │ │
│  └───────────┘  └──────────────┘  └─────────────┘ │
│       │               │                  │          │
│       ▼               ▼                  ▼          │
│  ┌──────────────────────────────────────────────┐  │
│  │            MiMo-V2.5-Pro (LLM)               │  │
│  └──────────────────────────────────────────────┘  │
└─────────────────┬───────────────────────────────────┘
                  │
    ┌─────────────┼─────────────┬──────────────────┐
    ▼             ▼             ▼                  ▼
┌─────────┐ ┌──────────┐ ┌──────────┐ ┌──────────────────┐
│ Search  │ │ Read/    │ │ Write    │ │ Relate Notes     │
│ KB      │ │ List     │ │ Note     │ │ (Auto-link)      │
└────┬────┘ └────┬─────┘ └────┬─────┘ └────────┬─────────┘
     │           │            │                 │
     ▼           ▼            ▼                 ▼
┌──────────────────────────────────────────────────────┐
│  RAG Pipeline: Embed → Store → Retrieve               │
│  (sentence-transformers + ChromaDB)                   │
└──────────────────────────────────────────────────────┘
     │
     ▼
┌──────────────────────────────────────────────────────┐
│  Local Knowledge Base (.md, .txt, .py, .pdf, ...)    │
└──────────────────────────────────────────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- MiMo API key (apply at [100t.xiaomimimo.com](https://100t.xiaomimimo.com))

### Installation

```bash
# Clone
git clone https://github.com/YOUR_USERNAME/memomind.git
cd memomind

# Install
pip install -e .

# (Optional) Web UI
pip install -e ".[web]"
```

### Configuration

```bash
cp .env.example .env
# Edit .env with your MiMo API key
```

### Usage

```bash
# 1. Index your knowledge base
memomind index --dir ~/Documents/notes

# 2. Search
memomind search "machine learning basics"

# 3. Chat with your knowledge
memomind chat

# 4. Quick question
memomind ask "What did I write about distributed systems?"

# 5. Auto-link related notes
memomind relate "notes/ai.md" "notes/ml.md"

# 6. View stats
memomind stats

# 7. Launch Web UI
streamlit run web/app.py
```

---

## 🔧 Core Technologies

| Technology | Role | Why |
|------------|------|-----|
| **MiMo-V2.5-Pro** | LLM Reasoning + Tool Calling | 1M context, #1 coding agent model, MIT open-source |
| **ChromaDB** | Vector Store | Lightweight, embedded, no external service needed |
| **sentence-transformers** | Embedding Generation | Local, free, supports multi-language (BGE model) |
| **OpenAI SDK** | API Client | MiMo API is OpenAI-compatible |
| **Typer + Rich** | CLI | Beautiful terminal experience |
| **Streamlit** | Web UI | Fast prototyping, Python-native |

---

## 📊 MiMo Orbit Program — Achievement Summary

### Project: MemoMind — Personal Knowledge Management Agent

**1. 项目概述 (Project Overview)**

MemoMind 是一个基于 **MiMo-V2.5-Pro 模型** 构建的 AI Agent，将用户的本地文件系统转化为可对话的知识库。用户可以通过自然语言搜索、提问、关联笔记，Agent 自动理解问题、检索相关上下文、合成答案并引用来源。

**2. 技术亮点 (Technical Highlights)**

- **完整 Agent 循环**: 实现了 Plan → Tool Call → Synthesize 的标准 Agent 架构，Agent 自主决定何时搜索、读文件、写笔记或建立链接
- **RAG 管道**: 本地 Embedding (BGE) + ChromaDB 向量存储 + 语义检索，实现毫秒级知识检索
- **多工具集成**: 实现了 5 个 Agent 工具（搜索、列表、读文件、写笔记、关联笔记），可扩展
- **双界面**: CLI（Typer+Rich）和 Web UI（Streamlit），满足不同使用场景
- **知识图谱雏形**: Agent 能自动发现笔记间的关联并建立双向链接，构建个人知识网络

**3. MiMo 模型深度适配 (Deep MiMo Integration)**

- 使用 **OpenAI 兼容接口** 无缝对接 MiMo API
- 充分利用 MiMo-V2.5-Pro 的 **Function Calling** 和 **100万 Token 上下文**能力
- 部署了完整的工具调用链路，展示 MiMo 在复杂 Agent 场景下的可靠性

**4. 应用价值 (Practical Value)**

- **个人知识管理**: 程序员、研究者、学生可以随时对话自己的笔记库
- **团队知识库**: 可扩展至团队文档的智能检索与问答
- **教育场景**: 学生可将课程笔记变为可交互的学习助手

---

## 📁 Project Structure

```
memomind/
├── memomind/              # Core package
│   ├── __init__.py
│   ├── config.py          # Configuration (env vars)
│   ├── agent.py           # Agent loop with tool calling
│   ├── main.py            # CLI commands
│   ├── rag/               # RAG pipeline
│   │   ├── indexer.py     # File scanner & chunker
│   │   ├── retriever.py   # Semantic search
│   │   └── embeddings.py  # Local embedding gen
│   ├── tools/             # Agent tools
│   │   └── __init__.py    # 5 tools + OpenAI schemas
│   └── db/                # Vector store
│       └── __init__.py    # ChromaDB wrapper
├── web/                   # Streamlit UI
│   └── app.py
├── tests/                 # Test suite
├── .github/workflows/     # CI
├── pyproject.toml
├── README.md              # This file (EN)
├── README_CN.md           # Chinese documentation
├── docs/USAGE.md          # Detailed usage guide
└── LICENSE                # MIT
```

---

## 📝 License

MIT © 2026 MemoMind Contributors. Built with [Xiaomi MiMo](https://xiaomimimo.com).

---

> **"From Chat to Agent"** — This project answers Xiaomi's call for the Agent era. MemoMind demonstrates how MiMo's powerful reasoning, tool-use, and long-context capabilities can turn passive information into an active, conversational knowledge network.
