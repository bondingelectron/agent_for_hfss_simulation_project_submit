from mcp.server.fastmcp import FastMCP
import aedt_file_inspect_tools
#import anyio
#import asyncio
#import logging
#import sys





# 初始化MCP服务器
mcp = FastMCP("read_aedt_file_mcp")
mcp.add_tool(aedt_file_inspect_tools.inspect_aedt_file)

# 配置搜索工具
aedt_file_inspect_tools.inspect_aedt_file.name = "inspect_aedt_file"
aedt_file_inspect_tools.inspect_aedt_file.description = "读取 .aedt 文件的项目详细信息"
aedt_file_inspect_tools.inspect_aedt_file.parameters = [
    {"name": "file_path", "type": "string", "description": "The absolute path to the .aedt file"}
]

def main() -> None:
    mcp.run("stdio")

if __name__ == "__main__":
    main()