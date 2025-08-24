# Cline MCP Server

这是一个封装Cline功能的MCP服务器，让外部的其他agent可以通过MCP协议调用Cline的能力。

## 功能特性

- **任务处理**: 接收任务描述并返回执行计划
- **代码生成**: 根据需求生成各种编程语言的代码
- **文件操作**: 读取、写入、修改文件
- **系统命令**: 执行系统命令
- **文件搜索**: 搜索文件和内容

## 安装依赖

```bash
pip install mcp[cli] fastmcp
```

## 配置MCP服务器

在MCP设置文件中添加以下配置：

```json
{
  "mcpServers": {
    "cline": {
      "command": "python",
      "args": ["D:/college activities/AI_for_Sci_Beijing/project/cline_mcp/configure.py"],
      "env": {}
    }
  }
}
```

## 可用工具

### 1. process_task
处理通用任务并返回执行计划

**参数:**
- `task_description` (string): 任务描述

### 2. generate_code
根据需求生成代码

**参数:**
- `requirements` (string): 代码需求描述
- `language` (string, optional): 编程语言，默认为"python"

### 3. read_file
读取文件内容

**参数:**
- `file_path` (string): 文件路径

### 4. execute_command
执行系统命令

**参数:**
- `command` (string): 要执行的命令

### 5. search_files
搜索文件和内容

**参数:**
- `directory` (string): 搜索目录
- `pattern` (string): 搜索模式
- `file_type` (string, optional): 文件类型，默认为"*"

## 使用示例

外部agent可以通过MCP协议调用这些工具，例如：

```python
# 调用任务处理
result = cline.process_task("创建一个web应用")

# 调用代码生成
code = cline.generate_code("文件操作函数", "python")

# 调用文件读取
content = cline.read_file("path/to/file.txt")
```

## 开发说明

- 主要实现在 `cline_tools.py` 中
- MCP服务器配置在 `configure.py` 中
- 使用FastMCP框架提供高性能的MCP服务

## 许可证

MIT License
