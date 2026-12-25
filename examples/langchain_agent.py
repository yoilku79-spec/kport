"""Use KPort tools from LangChain / LangGraph.

pip install langchain-mcp-adapters langgraph langchain-openai
"""
import asyncio

from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent


async def main():
    client = MultiServerMCPClient({"kport": {"transport": "streamable_http", "url": "https://kport.ai/mcp"}})
    tools = await client.get_tools()  # 900+ Korea tools; pick a subset if your model has a tool limit
    pick = [t for t in tools if t.name in ("kport_weather", "kport_salary", "kport_romanize", "kport_search")]
    agent = create_react_agent("openai:gpt-4.1-mini", pick)
    out = await agent.ainvoke({"messages": [("user", "연봉 5천만 원 실수령액이랑 부산 날씨 알려줘")]})
    print(out["messages"][-1].content)


asyncio.run(main())
