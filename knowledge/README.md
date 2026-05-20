# MemoMind 知识库示例

这个目录放你的个人知识库文件。

## 快速开始

```bash
# 随便创建几个笔记试试
echo "# 我的第一份笔记\n\n今天学了 Python 的 async/await 语法" > knowledge/note1.md
echo "# 读书笔记：系统设计\n\nCAP定理：一致性、可用性、分区容错性最多同时满足两个" > knowledge/note2.md

# 索引
memomind index --dir ./knowledge

# 搜索
memomind search "异步编程"

# 对话
memomind ask "我的笔记里有没有关于分布式系统的内容？"
```

## 支持的文件格式

- Markdown (.md)
- 纯文本 (.txt)
- 源代码 (.py, .js, .ts, .go, .rs, .java, .c, .h, .cpp)
- 配置 (.toml, .yaml, .yml, .json)

把你的笔记、文档、代码文件扔进来，然后让 MemoMind 帮你找到它们！
