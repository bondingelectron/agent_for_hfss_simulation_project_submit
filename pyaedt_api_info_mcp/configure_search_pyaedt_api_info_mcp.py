from mcp.server.fastmcp import FastMCP
import research_tools

# 给工具函数添加元数据
#research_tools.String_search_pyaedt_api.name = "String_search_pyaedt_api"
#research_tools.String_search_pyaedt_api.description = "字符串匹配搜索 PyAEDT API 信息"
#research_tools.String_search_pyaedt_api.parameters = [
#    {"name": "query", "type": "string", "description": "查询内容"}
#]

research_tools.RAG_search_pyaedt_api.name = "RAG_search_pyaedt_api"
research_tools.RAG_search_pyaedt_api.description = "语义检索搜索 PyAEDT API 信息"
research_tools.RAG_search_pyaedt_api.parameters = [
    {"name": "query", "type": "string", "description": "查询内容，简要的描述性语言，用陈述句而不是问句，例如用 'create cylinder' instead of 'how to draw a cylinder', use English"},
    {"name": "top_k", "type": "int", "description": "返回结果最大数量", "default": 5},
    {"name": "threshold", "type": "float", "description": "余弦相似度阈值，低于此值的条目被过滤", "default": 0.3}
]

research_tools.keywords_search_pyaedt_api.name = "keywords_search_pyaedt_api"
research_tools.keywords_search_pyaedt_api.description = "关键词检索搜索 PyAEDT API 信息，优先使用该工具"
research_tools.keywords_search_pyaedt_api.parameters = [
    {"name": "query", "type": "string", "description": "the function name you want to search. For example, 'ansys.aedt.core.modeler.modeler_3d.Modeler3D.create_cylinder'. If you are not sure about the exact name, you can also input keywords like 'create cylinder'."},
    {"name": "num", "type": "int", "description": "返回结果数量", "default": 5}  
]

mcp = FastMCP("Search pyaedt_api_info mcp")



#mcp.add_tool(research_tools.String_search_pyaedt_api)
mcp.add_tool(research_tools.RAG_search_pyaedt_api)
mcp.add_tool(research_tools.keywords_search_pyaedt_api)

def main() -> None:
    mcp.run("stdio")

if __name__ == "__main__":
    main()
