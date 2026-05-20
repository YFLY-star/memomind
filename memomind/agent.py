"""Core Agent loop — OpenAI-compatible function-calling with MiMo model."""

import json
from openai import OpenAI
from memomind.config import settings
from memomind.tools import TOOL_DEFINITIONS, search_knowledge_base, list_files, read_file, write_note, relate_notes

SYSTEM_PROMPT = """你是 MemoMind，一个个人知识管理 AI 助手。
你的职责是帮助用户管理、检索、关联他们的个人知识库。

核心能力:
1. 语义搜索知识库 — 找到最相关的历史笔记和文档片段
2. 阅读和整理文件 — 浏览、读取、总结知识库内容
3. 创建和更新笔记 — 帮助用户记录新知识
4. 发现知识关联 — 自动为相关笔记建立链接，构建知识网络

规则:
- 回答问题时，始终基于知识库搜索结果，并引用来源（文件名）
- 当用户问的问题知识库中没有答案时，诚实说明，并建议添加相关内容
- 使用中文回答（除非知识库内容是英文）
- 主动发现用户笔记之间的潜在联系并向用户报告
- 回复简洁、有结构、附带引用来源"""


class MemoMindAgent:
    """Core Agent that orchestrates tool calls and reasoning."""

    def __init__(self, api_key: str = None, api_base: str = None, model: str = None):
        self.client = OpenAI(
            api_key=api_key or settings.mimo_api_key,
            base_url=api_base or settings.mimo_api_base,
        )
        self.model = model or settings.mimo_model
        self.messages: list[dict] = []
        self.max_turns = 15

    def _call_llm(self, messages: list[dict], tools: list[dict] = None):
        """Call the MiMo API."""
        kwargs = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": 4096,
        }
        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"
        return self.client.chat.completions.create(**kwargs)

    def _execute_tool(self, name: str, args: dict) -> str:
        """Execute a tool and return its output string."""
        if name == "search_knowledge_base":
            return search_knowledge_base(args["query"], args.get("top_k", 5))
        elif name == "list_files":
            return list_files()
        elif name == "read_file":
            return read_file(args["file_path"])
        elif name == "write_note":
            return write_note(args["filename"], args["content"])
        elif name == "relate_notes":
            def llm_call(prompt):
                resp = self._call_llm([{"role": "user", "content": prompt}])
                return resp.choices[0].message.content
            return relate_notes(args["note_a"], args["note_b"], llm_call=llm_call)
        else:
            return f"未知工具: {name}"

    def chat(self, user_input: str) -> str:
        """Process a user message and return the agent's response."""
        self.messages.append({"role": "user", "content": user_input})

        # Build system + history
        full_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + self.messages[-20:]

        for _ in range(self.max_turns):
            response = self._call_llm(full_messages, tools=TOOL_DEFINITIONS)
            choice = response.choices[0]

            if choice.finish_reason == "stop":
                self.messages.append({"role": "assistant", "content": choice.message.content})
                return choice.message.content

            # Tool call
            tool_calls = choice.message.tool_calls
            if tool_calls:
                # Add assistant message with tool calls
                self.messages.append({
                    "role": "assistant",
                    "content": choice.message.content,
                    "tool_calls": [
                        {
                            "id": tc.id,
                            "type": tc.type,
                            "function": {
                                "name": tc.function.name,
                                "arguments": tc.function.arguments,
                            },
                        }
                        for tc in tool_calls
                    ],
                })

                for tc in tool_calls:
                    args = json.loads(tc.function.arguments)
                    result = self._execute_tool(tc.function.name, args)
                    self.messages.append({
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": result,
                    })

                # Rebuild full messages for next turn
                full_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + self.messages[-20:]
            else:
                self.messages.append({"role": "assistant", "content": choice.message.content})
                return choice.message.content

        return "已达到最大推理轮次，请简化您的问题。"

    def reset(self):
        """Clear conversation history."""
        self.messages = []


# Singleton helper
_agent_instance = None


def get_agent() -> MemoMindAgent:
    global _agent_instance
    if _agent_instance is None:
        _agent_instance = MemoMindAgent()
    return _agent_instance
