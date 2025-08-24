# MCP File Tools

This MCP server provides a set of file operation and command execution tools that can be used by other agents without built-in MCP tools.

## Features

- Create files and directories
- Read, write, and append to files
- Delete files
- List directory contents
- Execute command-line commands

## Tools

### create_file
Create a file with specified content.

Parameters:
- `file_path` (string): Path to the file to create
- `content` (string, optional): Content to write to the file (default: "")

### create_directory
Create a directory.

Parameters:
- `dir_path` (string): Path to the directory to create

### read_file
Read the content of a file.

Parameters:
- `file_path` (string): Path to the file to read

### write_file
Write content to a file (overwrites existing content).

Parameters:
- `file_path` (string): Path to the file to write
- `content` (string): Content to write to the file

### append_file
Append content to a file.

Parameters:
- `file_path` (string): Path to the file to append to
- `content` (string): Content to append to the file

### delete_file
Delete a file.

Parameters:
- `file_path` (string): Path to the file to delete

### list_directory
List the contents of a directory.

Parameters:
- `dir_path` (string, optional): Path to the directory to list (default: current directory)

### execute_command
Execute a command-line command.

Parameters:
- `command` (string): Command to execute
- `cwd` (string, optional): Working directory (default: None)
- `timeout` (int, optional): Timeout in seconds (default: 30)

## Usage

1. Install the required dependencies:
   ```
   pip install mcp-server-fastmcp
   ```

2. Run the MCP server:
   ```
   python configure.py
   ```

3. The server will be available as an MCP tool that can be used by other agents.

## Example Usage

```python
# Example of using the tools in another agent
from mcp.server.fastmcp import FastMCP
import file_operations

# Initialize the MCP server
mcp = FastMCP("mcp_file_tools")

# Add the tools
mcp.add_tool(file_operations.create_file)
mcp.add_tool(file_operations.read_file)
# ... add other tools as needed

# Configure tool metadata
file_operations.create_file.name = "create_file"
file_operations.create_file.description = "Create a file with specified content"
# ... configure other tools

# Run the server
mcp.run("stdio")
```

## License

This project is licensed under the MIT License.
