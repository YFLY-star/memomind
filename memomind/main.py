"""CLI entry point — Typer-based command line interface."""

import os
import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.table import Table
from dotenv import load_dotenv

load_dotenv()

app = typer.Typer(
    name="memomind",
    help="🧠 MemoMind — AI 驱动的个人知识管理 Agent",
)
console = Console()


@app.command()
def index(
    directory: str = typer.Option(None, "--dir", "-d", help="知识库目录路径"),
):
    """扫描并索引知识库中的所有文件。"""
    from memomind.rag.indexer import index_directory
    from memomind.db import get_stats, get_collection

    console.print("[bold cyan]🔍 正在索引知识库...[/bold cyan]\n")
    chunks = index_directory(directory)

    stats = get_stats(get_collection())
    table = Table(title="索引统计")
    table.add_column("指标", style="cyan")
    table.add_column("数值", style="green")
    for k, v in stats.items():
        table.add_row(k, str(v))
    console.print(table)


@app.command()
def search(
    query: str = typer.Argument(..., help="搜索查询"),
    top_k: int = typer.Option(5, "--top", "-k", help="返回结果数"),
):
    """语义搜索知识库。"""
    from memomind.rag.retriever import retrieve, format_context

    console.print(f"[bold cyan]🔍 搜索: {query}[/bold cyan]\n")
    results = retrieve(query, top_k=top_k)

    if not results:
        console.print("[yellow]未找到相关结果[/yellow]")
        return

    for i, r in enumerate(results):
        panel = Panel(
            r.text[:500],
            title=f"[bold]{i+1}[/bold]. {r.source} (相似度: {r.score:.3f})",
            border_style="green" if r.score > 0.7 else "yellow",
        )
        console.print(panel)


@app.command()
def ask(
    question: str = typer.Argument(..., help="向 Agent 提问"),
):
    """向知识管理 Agent 对话提问。"""
    from memomind.agent import get_agent

    agent = get_agent()
    with console.status("[cyan]Agent 思考中...[/cyan]"):
        answer = agent.chat(question)

    console.print(Markdown(answer))


@app.command()
def chat():
    """进入交互式对话模式。"""
    from memomind.agent import get_agent

    agent = get_agent()
    console.print(Panel(
        "🧠 [bold green]MemoMind 对话模式[/bold green]\n"
        "输入问题与 Agent 对话，输入 [bold]/reset[/bold] 重置对话，输入 [bold]/exit[/bold] 退出",
        border_style="cyan",
    ))

    while True:
        try:
            user_input = console.input("\n[bold cyan]你 > [/bold cyan]")
        except (KeyboardInterrupt, EOFError):
            console.print("\n👋 再见！")
            break

        if user_input.strip() == "/exit":
            console.print("👋 再见！")
            break
        elif user_input.strip() == "/reset":
            agent.reset()
            console.print("[yellow]对话已重置[/yellow]")
            continue
        elif not user_input.strip():
            continue

        with console.status("[cyan]思考中...[/cyan]"):
            answer = agent.chat(user_input)

        console.print(f"\n[bold green]MemoMind > [/bold green]")
        console.print(Markdown(answer))


@app.command()
def stats():
    """查看知识库统计信息。"""
    from memomind.db import get_collection, get_stats
    from memomind.config import settings
    from memomind.rag.indexer import iter_files

    collection = get_collection()
    s = get_stats(collection)

    table = Table(title="📊 MemoMind 知识库统计")
    table.add_column("指标", style="cyan")
    table.add_column("数值", style="green")

    table.add_row("知识库路径", str(settings.knowledge_base_path))
    table.add_row("索引块数", str(s["total_chunks"]))
    table.add_row("使用模型", settings.mimo_model)
    table.add_row("Embedding模型", settings.embedding_model)

    kb_path = settings.knowledge_base_path
    if kb_path.exists():
        files = list(iter_files(kb_path))
        table.add_row("源文件数", str(len(files)))
        total_size = sum(f.stat().st_size for f in files)
        table.add_row("总大小", f"{total_size / 1024:.1f} KB")

    console.print(table)


@app.command()
def relate(
    note_a: str = typer.Argument(..., help="第一篇笔记路径"),
    note_b: str = typer.Argument(..., help="第二篇笔记路径"),
):
    """为两篇笔记建立双向链接。"""
    from memomind.tools import relate_notes as do_relate
    from memomind.agent import get_agent

    agent = get_agent()

    def llm_call(prompt):
        resp = agent._call_llm([{"role": "user", "content": prompt}])
        return resp.choices[0].message.content

    result = do_relate(note_a, note_b, llm_call=llm_call)
    console.print(f"[green]{result}[/green]")


if __name__ == "__main__":
    app()
