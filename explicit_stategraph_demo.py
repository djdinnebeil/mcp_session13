# explicit_stategraph_demo.py
"""
explicit_stategraph_demo.py — Prebuilt ReAct vs Explicit Graph (aligned main)
Builds an explicit LangGraph StateGraph (nodes/edges). The main() flow matches
the prebuilt demo; only the agent build is more verbose for full control.
"""
import asyncio
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition
from langchain.chat_models import init_chat_model

load_dotenv()
model = init_chat_model("openai:gpt-4.1")
DIV = "-" * 70

def _coerce_text(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for c in content:
            if isinstance(c, dict) and "text" in c:
                parts.append(c["text"])
            else:
                parts.append(str(c))
        return "\n".join(parts)
    return str(content)

def _print_final(messages):
    for m in reversed(messages or []):
        t = getattr(m, "type", getattr(m, "role", ""))
        if t in ("ai", "assistant"):
            print("\nFINAL:\n" + DIV)
            print(_coerce_text(getattr(m, "content", "")))
            print(DIV)
            return

# ---- helpers with same names/signatures as the prebuilt version ----
async def start_mcp_and_load_tools():
    client = MultiServerMCPClient({
        "weather": {"command": "python", "args": ["server.py"], "transport": "stdio"}
    })
    tools = await client.get_tools()
    class _NullCtx:
        async def __aenter__(self): return None
        async def __aexit__(self, exc_type, exc, tb): return False
    return tools, _NullCtx()

def build_agent(tools):
    # Explicit wiring: nodes + edges
    def call_model(state: MessagesState):
        resp = model.bind_tools(tools).invoke(state["messages"])
        return {"messages": resp}

    builder = StateGraph(MessagesState)
    builder.add_node("call_model", call_model)
    builder.add_node("tools", ToolNode(tools))
    builder.add_edge(START, "call_model")
    builder.add_conditional_edges("call_model", tools_condition)
    builder.add_edge("tools", "call_model")
    return builder.compile()

async def run_demo(agent, questions):
    for q in questions:
        print(f"\nUSER: {q}\n{DIV}")
        last_state_msgs = None

        # Stream events so we can print tool calls/results live
        async for ev in agent.astream_events({"messages": [("user", q)]}, version="v2"):
            et = ev.get("event")
            name = ev.get("name")

            if et == "on_tool_start":
                # Try to show compact arg list
                inp = ev.get("data", {}).get("input", {})
                if isinstance(inp, dict):
                    try:
                        arg_str = ", ".join(f"{k}={repr(v)}" for k, v in inp.items())
                    except Exception:
                        arg_str = str(inp)
                else:
                    arg_str = repr(inp)
                print(f"CALL: {name}({arg_str})")

            elif et == "on_tool_end":
                out = ev.get("data", {}).get("output", "")
                out_str = out if isinstance(out, str) else str(out)
                snippet = out_str.replace("\n", " ")
                if len(snippet) > 180:
                    snippet = snippet[:177] + "..."
                print(f"RESULT: {name} → {snippet}")

            elif et in ("on_graph_end", "on_chain_end"):
                # Capture final messages if provided by the executor
                output = ev.get("data", {}).get("output")
                if isinstance(output, list):
                    last_state_msgs = output
                elif isinstance(output, dict) and isinstance(output.get("messages"), list):
                    last_state_msgs = output["messages"]

        # Fallback to a single invoke if the stream didn't include final messages
        if last_state_msgs is None:
            resp = await agent.ainvoke({"messages": [("user", q)]})
            last_state_msgs = resp.get("messages", [])

        _print_final(last_state_msgs)


async def main():
    questions = [
        "What is the weather in 07054?",
        "What is the weather right now in Trumbull, CT?",
    ]
    # 1) start MCP + load tools
    tools, ctx = await start_mcp_and_load_tools()
    async with ctx:
        # 2) build agent
        agent = build_agent(tools)
        # 3) run demo
        await run_demo(agent, questions)

if __name__ == "__main__":
    asyncio.run(main())
