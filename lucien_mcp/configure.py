from mcp.server.fastmcp import FastMCP
import lucien_tools


# 创建MCP服务器实例
mcp = FastMCP("Lucien_MCP_Server")

# 配置工具函数的元数据
lucien_tools.communicate_with_lucien.name = "communicate_with_lucien"
lucien_tools.communicate_with_lucien.description = "处理通用任务并返回lucien的回复"
lucien_tools.communicate_with_lucien.parameters = [
    {"name": "input_string", "type": "string", "description": "任务描述"}
]


# 添加工具到MCP服务器
mcp.add_tool(lucien_tools.communicate_with_lucien)


def main() -> None:
    
    mcp.run("stdio")

if __name__ == "__main__":
    main()
