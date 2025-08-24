import json
import file_operations

# 测试创建文件
print("测试创建文件...")
result = file_operations.create_file("test.txt", "Hello, World!")
print(json.dumps(result, indent=2, ensure_ascii=False))

# 测试读取文件
print("\n测试读取文件...")
result = file_operations.read_file("test.txt")
print(json.dumps(result, indent=2, ensure_ascii=False))

# 测试写入文件
print("\n测试写入文件...")
result = file_operations.write_file("test.txt", "Hello, MCP!")
print(json.dumps(result, indent=2, ensure_ascii=False))

# 测试追加文件
print("\n测试追加文件...")
result = file_operations.append_file("test.txt", "\nAppended text")
print(json.dumps(result, indent=2, ensure_ascii=False))

# 测试创建目录
print("\n测试创建目录...")
result = file_operations.create_directory("test_dir")
print(json.dumps(result, indent=2, ensure_ascii=False))

# 测试列出目录
print("\n测试列出目录...")
result = file_operations.list_directory(".")
print(json.dumps(result, indent=2, ensure_ascii=False))

# 测试执行命令
print("\n测试执行命令...")
result = file_operations.execute_command("echo Hello MCP")
print(json.dumps(result, indent=2, ensure_ascii=False))

# 清理测试文件
print("\n清理测试文件...")
file_operations.delete_file("test.txt")
file_operations.execute_command("rmdir test_dir")

print("\n所有测试完成!")
