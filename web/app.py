"""Streamlit Web UI for MemoMind."""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

import streamlit as st
from memomind.config import settings
from memomind.rag.retriever import retrieve
from memomind.rag.indexer import index_directory
from memomind.agent import MemoMindAgent
from memomind.db import get_collection, get_stats


st.set_page_config(
    page_title="MemoMind — 个人知识管理 Agent",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Sidebar ──
with st.sidebar:
    st.title("🧠 MemoMind")
    st.caption("AI 驱动的个人知识管理 Agent")

    st.divider()

    # Config check
    if not settings.mimo_api_key:
        st.warning("⚠️ 请先配置 MIMO_API_KEY")
        st.text_input("API Key", type="password", key="api_key_input")
        if st.button("保存配置"):
            settings.mimo_api_key = st.session_state.api_key_input
            st.success("已保存")
    else:
        st.success(f"✅ 模型: {settings.mimo_model}")

    st.divider()

    if st.button("🔄 重新索引知识库", use_container_width=True):
        with st.spinner("索引中..."):
            n = index_directory()
            st.success(f"已索引 {n} 个文本块")

    # Stats
    try:
        s = get_stats(get_collection())
        st.metric("已索引块", s["total_chunks"])
    except Exception:
        st.metric("已索引块", 0)

    st.divider()
    if st.button("🗑️ 清空对话", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# ── Main ──
st.title("🧠 MemoMind — 个人知识管理 Agent")
st.caption("搜索 · 对话 · 关联 — 你的第二大脑")

# Init session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent" not in st.session_state:
    st.session_state.agent = MemoMindAgent()

# ── Search tab & Chat tab ──
tab1, tab2 = st.tabs(["💬 对话", "🔍 搜索"])

with tab2:
    st.subheader("语义搜索")
    query = st.text_input("搜索你的知识库...", key="search_input")
    if query:
        with st.spinner("搜索中..."):
            results = retrieve(query, top_k=5)
        if results:
            for r in results:
                with st.container():
                    st.markdown(f"**📄 {r.source}** (相关度: {r.score:.2f})")
                    st.text(r.text[:500])
                    st.divider()
        else:
            st.info("未找到相关结果")

with tab1:
    # Display messages
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Input
    if prompt := st.chat_input("向你的知识库提问..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("思考中..."):
                answer = st.session_state.agent.chat(prompt)
            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
