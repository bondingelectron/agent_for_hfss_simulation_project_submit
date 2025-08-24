from mcp.server.fastmcp import FastMCP
import example_search_tools
#import anyio
#import asyncio
#import logging
#import sys



# 配置搜索工具
example_search_tools.RAG_search_example.name = "RAG_search_example"
example_search_tools.RAG_search_example.description = "语义检索搜索 PyAEDT API 实例"
example_search_tools.RAG_search_example.parameters = [
    {"name": "query", "type": "string", "description": "查询内容，简要的描述性语言，用陈述句而不是问句，例如用 'create cylinder' instead of 'how to draw a cylinder', use English"},
    {"name": "top_k", "type": "int", "description": "返回结果最大数量", "default": 1},
    {"name": "threshold", "type": "float", "description": "余弦相似度阈值，低于此值的条目被过滤", "default": 0.3}
]

example_search_tools.keywords_search_example.name = "keywords_search_example"
example_search_tools.keywords_search_example.description = "关键词检索搜索 PyAEDT API 信息，优先使用该工具"
example_search_tools.keywords_search_example.parameters = [
    {"name": "query", "type": "string", "description": "the function name you want to search. For example, 'ansys.aedt.core.modeler.modeler_3d.Modeler3D.create_cylinder'. If you are not sure about the exact name, you can also input keywords like 'create cylinder'."},
    {"name": "num", "type": "int", "description": "返回结果数量", "default": 1}
]

# 初始化MCP服务器
mcp = FastMCP("pyaedt_api_examples mcp")
mcp.add_tool(example_search_tools.keywords_search_example)
mcp.add_tool(example_search_tools.RAG_search_example)

def main() -> None:
    mcp.run("stdio")

if __name__ == "__main__":
    main()
