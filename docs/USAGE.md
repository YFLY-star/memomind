# MemoMind 使用文档

## 目录

1. [环境配置](#环境配置)
2. [知识库准备](#知识库准备)
3. [索引知识库](#索引知识库)
4. [搜索知识库](#搜索知识库)
5. [Agent 对话](#agent-对话)
6. [关联笔记](#关联笔记)
7. [Web 界面](#web-界面)
8. [高级配置](#高级配置)
9. [常见问题](#常见问题)

---

## 环境配置

### 获取 MiMo API Key

1. 访问 [100t.xiaomimimo.com](https://100t.xiaomimimo.com)
2. 注册并申请 API Key
3. 根据不同档位获得 Token 额度（如 Max Plan 赠 16 亿 credits）

### 配置环境变量

```bash
# 复制配置文件
cp .env.example .env

# 编辑 .env
MIMO_API_KEY=sk-xxxxxxxxxxxxxxxx
MIMO_API_BASE=https://api.xiaomimimo.com/v1
MIMO_MODEL=mimo-v2.5-pro
```

### 安装 MemoMind

```bash
# 基础安装
pip install -e .

# 完整安装（含 Web UI）
pip install -e ".[web]"

# 开发安装（含测试）
pip install -e ".[dev]"
```

首次运行时，sentence-transformers 会自动下载 Embedding 模型（约 100MB）。

---

## 知识库准备

将你的笔记、文档放入知识库目录（默认 `./knowledge`），或使用已有目录。

**支持的文件格式**:
- `.md` — Markdown 笔记
- `.txt` — 纯文本
- `.py`, `.js`, `.ts`, `.go`, `.rs`, `.java`, `.c`, `.h` 等源码文件
- `.toml`, `.yaml`, `.yml`, `.json` — 配置文件

**目录结构示例**:
```
~/Documents/notes/
├── 技术笔记/
│   ├── git常用命令.md
│   ├── docker入门.md
│   └── python技巧.txt
├── 读书笔记/
│   ├── 系统设计.md
│   └── 分布式系统.md
└── 项目文档/
    ├── myproject设计.md
    └── api文档.txt
```

---

## 索引知识库

```bash
# 索引默认目录 ./knowledge
memomind index

# 索引指定目录
memomind index --dir ~/Documents/notes

# 索引当前目录
memomind index --dir .
```

**索引过程**:
1. 扫描目录中所有支持的文件
2. 按段落+窗口策略分块（每块约 512 token）
3. 使用 BGE 模型生成 Embedding
4. 存储到 ChromaDB

**输出示例**:
```
📂 Scanning ~/Documents/notes — found 47 files
✅ Indexed 312 chunks from 47 files
```

---

## 搜索知识库

```bash
# 基本搜索
memomind search "Python 性能优化"

# 返回更多结果
memomind search "分布式系统" --top 10
```

搜索结果按语义相似度排序，展示来源文件和内容预览。

---

## Agent 对话

### 交互模式

```bash
memomind chat
```

进入对话后可以:
- 自由提问，Agent 会自动搜索知识库
- 输入 `/reset` 重置对话
- 输入 `/exit` 退出

**对话示例**:
```
你 > 我最近在学什么技术？

MemoMind > 根据你的知识库，你最近在学习以下技术：
1. **Docker 容器化** — 参考笔记 `技术笔记/docker入门.md`，记录了 Dockerfile 编写和 compose 配置
2. **分布式系统** — `读书笔记/分布式系统.md` 中有 CAP 定理和一致性协议的笔记
3. **Python 性能优化** — `技术笔记/python技巧.txt` 中有内存管理和异步编程的笔记

需要我深入讲解某个主题吗？
```

### 单次提问

```bash
memomind ask "分布式系统那篇笔记里CAP定理是怎么讲的？"
```

---

## 关联笔记

MemoMind 能分析两篇笔记的关系，并自动添加双向链接：

```bash
memomind relate "技术笔记/docker入门.md" "技术笔记/微服务.md"
```

执行后，两篇笔记末尾都会添加类似这样的链接：
```markdown
---
🔗 关联笔记: [[技术笔记/docker入门.md]] — 容器化与微服务部署
```

这帮助构建你的**个人知识图谱**——笔记不再是孤立的，而是互相连接的网络。

---

## Web 界面

启动 Streamlit Web 界面：

```bash
streamlit run web/app.py
```

Web 界面提供两个 Tab:
- **💬 对话** — 与 Agent 聊天
- **🔍 搜索** — 直接语义搜索

在侧边栏可以:
- 配置 API Key
- 重新索引知识库
- 查看索引统计
- 清空对话历史

---

## 高级配置

### 修改分块参数

在 `.env` 中:
```bash
CHUNK_SIZE=512      # 每块最大字符数
CHUNK_OVERLAP=64    # 块间重叠字符数
```

### 修改 Embedding 模型

```bash
# 更大的模型（更准确但更慢）
EMBEDDING_MODEL=BAAI/bge-large-zh-v1.5

# 英文优化模型
EMBEDDING_MODEL=BAAI/bge-small-en-v1.5

# 多语言模型
EMBEDDING_MODEL=intfloat/multilingual-e5-base
```

### 修改 MiMo 模型

```bash
# 使用 MiMo 的其他版本
MIMO_MODEL=mimo-v2.5-flash    # 更快更便宜
MIMO_MODEL=mimo-v2.5-pro      # 最强能力
```

---

## 常见问题

### Q: 首次运行 embedding 模型下载很慢？
可以手动下载模型到本地：
```bash
# 使用 modelscope 镜像（国内更快）
pip install modelscope
python -c "from modelscope import snapshot_download; snapshot_download('BAAI/bge-small-zh-v1.5')"
```

### Q: API Key 提示无效？
确保 `.env` 文件在项目根目录，且 `MIMO_API_KEY` 格式正确。

### Q: 搜索不到内容？
先确认已索引知识库：
```bash
memomind stats          # 查看索引状态
memomind index --dir .  # 重新索引
```

### Q: 如何清空索引重新开始？
```bash
rm -rf chroma_data/
memomind index --dir ~/Documents/notes
```
