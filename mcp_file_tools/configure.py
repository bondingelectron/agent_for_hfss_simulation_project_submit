from mcp.server.fastmcp import FastMCP
import file_operations

# 初始化MCP服务器
mcp = FastMCP("mcp_file_tools")

# 添加工具函数
mcp.add_tool(file_operations.create_file)
mcp.add_tool(file_operations.create_directory)
mcp.add_tool(file_operations.read_file)
mcp.add_tool(file_operations.write_file)
mcp.add_tool(file_operations.append_file)
mcp.add_tool(file_operations.delete_file)
mcp.add_tool(file_operations.list_directory)
mcp.add_tool(file_operations.execute_command)

# 配置工具元数据
file_operations.create_file.name = "create_file"
file_operations.create_file.description = "创建文件并写入内容"
file_operations.create_file.parameters = [
    {"name": "file_path", "type": "string", "description": "文件路径"},
    {"name": "content", "type": "string", "description": "文件内容", "default": ""}
]

file_operations.create_directory.name = "create_directory"
file_operations.create_directory.description = "创建目录"
file_operations.create_directory.parameters = [
    {"name": "dir_path", "type": "string", "description": "目录路径"}
]

file_operations.read_file.name = "read_file"
file_operations.read_file.description = "读取文件内容"
file_operations.read_file.parameters = [
    {"name": "file_path", "type": "string", "description": "文件路径"}
]

file_operations.write_file.name = "write_file"
file_operations.write_file.description = "写入文件内容（覆盖）"
file_operations.write_file.parameters = [
    {"name": "file_path", "type": "string", "description": "文件路径"},
    {"name": "content", "type": "string", "description": "文件内容"}
]

file_operations.append_file.name = "append_file"
file_operations.append_file.description = "追加内容到文件"
file_operations.append_file.parameters = [
    {"name": "file_path", "type": "string", "description": "文件路径"},
    {"name": "content", "type": "string", "description": "要追加的内容"}
]

file_operations.delete_file.name = "delete_file"
file_operations.delete_file.description = "删除文件"
file_operations.delete_file.parameters = [
    {"name": "file_path", "type": "string", "description": "文件路径"}
]

file_operations.list_directory.name = "list_directory"
file_operations.list_directory.description = "列出目录内容"
file_operations.list_directory.parameters = [
    {"name": "dir_path", "type": "string", "description": "目录路径", "default": "."}
]

file_operations.execute_command.name = "execute_command"
file_operations.execute_command.description = "执行命令行命令"
file_operations.execute_command.parameters = [
    {"name": "command", "type": "string", "description": "要执行的命令"},
    {"name": "cwd", "type": "string", "description": "工作目录", "default": None},
    {"name": "timeout", "type": "int", "description": "超时时间（秒）", "default": 30}
]

def main() -> None:
    mcp.run("stdio")

if __name__ == "__main__":
    main()
