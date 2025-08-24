import os
import subprocess
import json
import logging
from typing import List, Dict, Any, Optional

# 配置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_file(file_path: str, content: str = "") -> Dict[str, Any]:
    """
    创建文件并写入内容
    
    Args:
        file_path (str): 文件路径
        content (str): 文件内容，默认为空字符串
        
    Returns:
        Dict[str, Any]: 操作结果
            - success (bool): 是否成功
            - message (str): 操作信息
            - file_path (str): 文件路径
    """
    try:
        # 确保目录存在
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        
        # 创建文件并写入内容
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"文件创建成功: {file_path}")
        return {
            "success": True,
            "message": f"文件创建成功: {file_path}",
            "file_path": file_path
        }
    except Exception as e:
        error_msg = f"创建文件失败: {str(e)}"
        logger.error(error_msg)
        return {
            "success": False,
            "message": error_msg,
            "file_path": file_path
        }

def create_directory(dir_path: str) -> Dict[str, Any]:
    """
    创建目录
    
    Args:
        dir_path (str): 目录路径
        
    Returns:
        Dict[str, Any]: 操作结果
            - success (bool): 是否成功
            - message (str): 操作信息
            - dir_path (str): 目录路径
    """
    try:
        if not os.path.exists(dir_path):
            os.makedirs(dir_path)
            logger.info(f"目录创建成功: {dir_path}")
            return {
                "success": True,
                "message": f"目录创建成功: {dir_path}",
                "dir_path": dir_path
            }
        else:
            logger.info(f"目录已存在: {dir_path}")
            return {
                "success": True,
                "message": f"目录已存在: {dir_path}",
                "dir_path": dir_path
            }
    except Exception as e:
        error_msg = f"创建目录失败: {str(e)}"
        logger.error(error_msg)
        return {
            "success": False,
            "message": error_msg,
            "dir_path": dir_path
        }

def read_file(file_path: str) -> Dict[str, Any]:
    """
    读取文件内容
    
    Args:
        file_path (str): 文件路径
        
    Returns:
        Dict[str, Any]: 操作结果
            - success (bool): 是否成功
            - content (str): 文件内容
            - message (str): 操作信息
            - file_path (str): 文件路径
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        logger.info(f"文件读取成功: {file_path}")
        return {
            "success": True,
            "content": content,
            "message": f"文件读取成功: {file_path}",
            "file_path": file_path
        }
    except Exception as e:
        error_msg = f"读取文件失败: {str(e)}"
        logger.error(error_msg)
        return {
            "success": False,
            "content": "",
            "message": error_msg,
            "file_path": file_path
        }

def write_file(file_path: str, content: str) -> Dict[str, Any]:
    """
    写入文件内容（覆盖）
    
    Args:
        file_path (str): 文件路径
        content (str): 文件内容
        
    Returns:
        Dict[str, Any]: 操作结果
            - success (bool): 是否成功
            - message (str): 操作信息
            - file_path (str): 文件路径
    """
    try:
        # 确保目录存在
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"文件写入成功: {file_path}")
        return {
            "success": True,
            "message": f"文件写入成功: {file_path}",
            "file_path": file_path
        }
    except Exception as e:
        error_msg = f"写入文件失败: {str(e)}"
        logger.error(error_msg)
        return {
            "success": False,
            "message": error_msg,
            "file_path": file_path
        }

def append_file(file_path: str, content: str) -> Dict[str, Any]:
    """
    追加内容到文件
    
    Args:
        file_path (str): 文件路径
        content (str): 要追加的内容
        
    Returns:
        Dict[str, Any]: 操作结果
            - success (bool): 是否成功
            - message (str): 操作信息
            - file_path (str): 文件路径
    """
    try:
        # 确保目录存在
        directory = os.path.dirname(file_path)
        if directory and not os.path.exists(directory):
            os.makedirs(directory)
        
        with open(file_path, 'a', encoding='utf-8') as f:
            f.write(content)
        
        logger.info(f"文件追加成功: {file_path}")
        return {
            "success": True,
            "message": f"文件追加成功: {file_path}",
            "file_path": file_path
        }
    except Exception as e:
        error_msg = f"追加文件失败: {str(e)}"
        logger.error(error_msg)
        return {
            "success": False,
            "message": error_msg,
            "file_path": file_path
        }

def delete_file(file_path: str) -> Dict[str, Any]:
    """
    删除文件
    
    Args:
        file_path (str): 文件路径
        
    Returns:
        Dict[str, Any]: 操作结果
            - success (bool): 是否成功
            - message (str): 操作信息
            - file_path (str): 文件路径
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"文件删除成功: {file_path}")
            return {
                "success": True,
                "message": f"文件删除成功: {file_path}",
                "file_path": file_path
            }
        else:
            logger.info(f"文件不存在: {file_path}")
            return {
                "success": True,
                "message": f"文件不存在: {file_path}",
                "file_path": file_path
            }
    except Exception as e:
        error_msg = f"删除文件失败: {str(e)}"
        logger.error(error_msg)
        return {
            "success": False,
            "message": error_msg,
            "file_path": file_path
        }

def list_directory(dir_path: str = ".") -> Dict[str, Any]:
    """
    列出目录内容
    
    Args:
        dir_path (str): 目录路径，默认为当前目录
        
    Returns:
        Dict[str, Any]: 操作结果
            - success (bool): 是否成功
            - files (List[str]): 文件列表
            - directories (List[str]): 目录列表
            - message (str): 操作信息
            - dir_path (str): 目录路径
    """
    try:
        entries = os.listdir(dir_path)
        files = []
        directories = []
        
        for entry in entries:
            full_path = os.path.join(dir_path, entry)
            if os.path.isfile(full_path):
                files.append(entry)
            elif os.path.isdir(full_path):
                directories.append(entry)
        
        logger.info(f"目录列表获取成功: {dir_path}")
        return {
            "success": True,
            "files": files,
            "directories": directories,
            "message": f"目录列表获取成功: {dir_path}",
            "dir_path": dir_path
        }
    except Exception as e:
        error_msg = f"获取目录列表失败: {str(e)}"
        logger.error(error_msg)
        return {
            "success": False,
            "files": [],
            "directories": [],
            "message": error_msg,
            "dir_path": dir_path
        }

def execute_command(command: str, cwd: Optional[str] = None, timeout: int = 30) -> Dict[str, Any]:
    """
    执行命令行命令
    
    Args:
        command (str): 要执行的命令
        cwd (str, optional): 工作目录，默认为None
        timeout (int): 超时时间（秒），默认为30秒
        
    Returns:
        Dict[str, Any]: 操作结果
            - success (bool): 是否成功
            - stdout (str): 标准输出
            - stderr (str): 标准错误
            - return_code (int): 返回码
            - message (str): 操作信息
    """
    try:
        # 执行命令
        result = subprocess.run(
            command,
            shell=True,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        
        logger.info(f"命令执行成功: {command}")
        return {
            "success": True,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "return_code": result.returncode,
            "message": f"命令执行完成: {command}"
        }
    except subprocess.TimeoutExpired:
        error_msg = f"命令执行超时: {command}"
        logger.error(error_msg)
        return {
            "success": False,
            "stdout": "",
            "stderr": error_msg,
            "return_code": -1,
            "message": error_msg
        }
    except Exception as e:
        error_msg = f"命令执行失败: {str(e)}"
        logger.error(error_msg)
        return {
            "success": False,
            "stdout": "",
            "stderr": error_msg,
            "return_code": -1,
            "message": error_msg
        }

# 测试代码
if __name__ == "__main__":
    # 测试创建文件
    result = create_file("test.txt", "Hello, World!")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 测试读取文件
    result = read_file("test.txt")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 测试写入文件
    result = write_file("test.txt", "Hello, MCP!")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 测试追加文件
    result = append_file("test.txt", "\nAppended text")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 测试创建目录
    result = create_directory("test_dir")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 测试列出目录
    result = list_directory(".")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 测试执行命令
    result = execute_command("echo Hello MCP")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    
    # 清理测试文件
    delete_file("test.txt")
    execute_command("rmdir test_dir")
