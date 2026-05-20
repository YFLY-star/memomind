"""Agent tools — file operations, knowledge search, web search."""

import json
from pathlib import Path
from memomind.config import settings
from memomind.rag.retriever import retrieve, format_context
from memomind.rag.indexer import iter_files


# ── Tool definitions (OpenAI function-calling schema) ──

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "搜索你的个人知识库，返回与查询语义最相关的笔记/文档片段。当你需要查找用户之前记录的知识时使用此工具。",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "自然语言搜索查询",
                    },
                    "top_k": {
                        "type": "integer",
                        "description": "返回的结果数量，默认5",
                        "default": 5,
                    },
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "列出知识库中的所有文件及其路径。用于了解知识库的整体结构。",
            "parameters": {
                "type": "object",
                "properties": {},
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "读取知识库中指定文件的完整内容。",
            "parameters": {
                "type": "object",
                "properties": {
                    "file_path": {
                        "type": "string",
                        "description": "文件相对于知识库根目录的路径",
                    },
                },
                "required": ["file_path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_note",
            "description": "在知识库中创建或更新一篇笔记（Markdown格式）。",
            "parameters": {
                "type": "object",
                "properties": {
                    "filename": {
                        "type": "string",
                        "description": "笔记文件名，以.md结尾",
                    },
                    "content": {
                        "type": "string",
                        "description": "Markdown格式的笔记内容",
                    },
                },
                "required": ["filename", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "relate_notes",
            "description": "分析两篇笔记之间的关系，并自动在笔记中添加双向链接。",
            "parameters": {
                "type": "object",
                "properties": {
                    "note_a": {
                        "type": "string",
                        "description": "第一篇笔记的相对路径",
                    },
                    "note_b": {
                        "type": "string",
                        "description": "第二篇笔记的相对路径",
                    },
                },
                "required": ["note_a", "note_b"],
            },
        },
    },
]


# ── Tool implementations ──

def search_knowledge_base(query: str, top_k: int = 5) -> str:
    """Search the knowledge base and return formatted results."""
    results = retrieve(query, top_k=top_k)
    if not results:
        return "未找到相关结果。请尝试其他关键词，或先确保知识库已索引。"
    return format_context(results)


def list_files(knowledge_root: str = None) -> str:
    """List all files in the knowledge base."""
    root = Path(knowledge_root or settings.knowledge_base_path)
    if not root.exists():
        return "知识库目录不存在。请先创建一些笔记文件。"
    files = list(iter_files(root))
    if not files:
        return "知识库为空。请先添加一些文件。"
    lines = []
    for f in sorted(files):
        rel = f.relative_to(root)
        size = f.stat().st_size
        lines.append(f"  {rel} ({_fmt_size(size)})")
    return "知识库文件列表:\n" + "\n".join(lines)


def read_file(file_path: str, knowledge_root: str = None) -> str:
    """Read a file from the knowledge base."""
    root = Path(knowledge_root or settings.knowledge_base_path)
    full_path = root / file_path
    full_path = full_path.resolve()

    # Security: ensure path is inside knowledge root
    if not str(full_path).startswith(str(root.resolve())):
        return "错误：不允许访问知识库以外的文件。"

    if not full_path.exists():
        return f"文件不存在: {file_path}"

    try:
        content = full_path.read_text(encoding="utf-8", errors="replace")
        if len(content) > 8000:
            content = content[:8000] + f"\n\n... (截断，共 {len(content)} 字符)"
        return content
    except Exception as e:
        return f"读取文件时出错: {e}"


def write_note(filename: str, content: str, knowledge_root: str = None) -> str:
    """Write a note to the knowledge base."""
    root = Path(knowledge_root or settings.knowledge_base_path)
    full_path = root / filename
    full_path = full_path.resolve()

    if not str(full_path).startswith(str(root.resolve())):
        return "错误：不允许写入知识库以外的路径。"

    full_path.parent.mkdir(parents=True, exist_ok=True)
    full_path.write_text(content, encoding="utf-8")
    return f"✅ 已保存笔记: {filename} ({len(content)} 字符)"


def relate_notes(note_a: str, note_b: str, knowledge_root: str = None, llm_call=None) -> str:
    """Analyze relationship between two notes and add bi-directional links."""
    root = Path(knowledge_root or settings.knowledge_base_path)
    path_a, path_b = root / note_a, root / note_b

    content_a = path_a.read_text(encoding="utf-8") if path_a.exists() else ""
    content_b = path_b.read_text(encoding="utf-8") if path_b.exists() else ""

    if not content_a or not content_b:
        return "错误：一篇或多篇笔记不存在。"

    relation_desc = "相关笔记"
    if llm_call:
        prompt = f"""分析以下两篇笔记的关系，用一句话（20字以内）描述它们的关联主题。
笔记A ({note_a}): {content_a[:500]}
笔记B ({note_b}): {content_b[:500]}
只返回描述，不要其他内容。"""
        relation_desc = llm_call(prompt)

    # Add link to note A
    link_b = f"\n\n---\n🔗 关联笔记: [[{note_b}]] — {relation_desc}\n"
    if f"[[{note_b}]]" not in content_a:
        path_a.write_text(content_a.rstrip() + link_b + "\n", encoding="utf-8")

    # Add link to note B
    link_a = f"\n\n---\n🔗 关联笔记: [[{note_a}]] — {relation_desc}\n"
    if f"[[{note_a}]]" not in content_b:
        path_b.write_text(content_b.rstrip() + link_a + "\n", encoding="utf-8")

    return f"✅ 已在 {note_a} 和 {note_b} 之间建立双向链接 ({relation_desc})"


# ── Helpers ──

def _fmt_size(n: int) -> str:
    for unit in ("B", "KB", "MB"):
        if n < 1024:
            return f"{n:.0f}{unit}"
        n /= 1024
    return f"{n:.0f}GB"
