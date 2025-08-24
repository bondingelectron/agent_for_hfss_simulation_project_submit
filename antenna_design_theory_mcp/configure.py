from mcp.server.fastmcp import FastMCP
import RAG_search
#import anyio
#import asyncio
#import logging
#import sys


# 初始化MCP服务器
mcp = FastMCP("antenna_design_theory_mcp")
mcp.add_tool(RAG_search.RAG_search)

# 配置搜索工具
RAG_search.RAG_search.name = "RAG_search"
RAG_search.RAG_search.description = "Antenna design theory searching tool."
RAG_search.RAG_search.parameters = [
    {"name": "query", "type": "string", "description": "the theory and knowledge you want to search. For example, 'Two-Stage Variable-Fidelity Modeling of Antennas with Domain Confinement'."},
    {"name": "top_k", "type": "int", "description": "返回结果数量", "default": 6}
]


def main() -> None:
    mcp.run("stdio")

if __name__ == "__main__":
    main()
