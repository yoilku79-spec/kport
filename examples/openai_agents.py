"""Use KPort tools from the OpenAI Agents SDK.

pip install openai-agents
"""
import asyncio

from agents import Agent, Runner
from agents.mcp import MCPServerStreamableHttp


async def main():
    async with MCPServerStreamableHttp(name="kport", params={"url": "https://kport.ai/mcp"}) as kport:
        agent = Agent(name="Korea helper", instructions="Use KPort tools for anything about Korea.", mcp_servers=[kport])
        result = await Runner.run(agent, "Romanize 홍길동 as a passport name and tell me Seoul's air quality.")
        print(result.final_output)


asyncio.run(main())
