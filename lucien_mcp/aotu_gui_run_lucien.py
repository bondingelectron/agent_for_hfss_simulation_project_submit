import pyautogui
import time
import logging
import subprocess
import os
from pathlib import Path

# 设置日志
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def communicate_with_cline(input_string: str) -> str:
    """
    使用 pyautogui 打开 VS Code，通过点击 cline 插件图标激活插件，输入指定字符串并发送。

    参数:
        input_string (str): 要问 cline 的内容。
        
    
    返回:
        str: cline的回复
    """
    def delete_communication_md() -> bool:
        """
    检测指定文件夹中是否存在 communication.md 文件，若存在则删除，若不存在则继续。

    参数:
        folder_path (str): 要检测的文件夹路径。

    返回:
        bool: 操作是否成功（文件删除成功或文件不存在返回 True，失败返回 False）。

    抛出:
        FileNotFoundError: 如果文件夹不存在。
        PermissionError: 如果没有权限访问文件夹或删除文件。
        """
        folder_path = r"D:\ai4sci_lucien_project_uv\cline_mcp"
        folder = Path(folder_path)
        file_path = folder / "communication.md"

        # 检查文件夹是否存在
        if not folder.exists():
            logger.error(f"文件夹不存在: {folder_path}")
            raise FileNotFoundError(f"文件夹不存在: {folder_path}")

        try:
            if file_path.exists():
                logger.info(f"找到文件: {file_path}，正在删除")
                file_path.unlink()
                logger.info(f"文件 {file_path} 已删除")
                return True
            else:
                logger.info(f"文件 {file_path} 不存在，继续执行")
                return True
        except PermissionError as e:
            logger.error(f"无权限删除文件: {e}")
            raise
        except Exception as e:
            logger.error(f"删除文件时发生错误: {e}")
            raise

    delete_communication_md()

    #vscode_path = "code"
    cline_icon_position = (37, 484)
    vs_icon_position = (705, 1177)
    chatbox_position = (152, 1002)
    send_key = "enter"
    input_delay = 1.0
    try:
        # 设置 pyautogui 的安全延迟和失败保护
        pyautogui.PAUSE = 0.5  # 每个操作后暂停 0.5 秒
        pyautogui.FAILSAFE = True  # 鼠标移到屏幕左上角可终止脚本

        logger.info("启动 VS Code")
        # 通过点击启动 VS Code
        logger.info("点击vscode图标，坐标: %s", vs_icon_position)   
        
        pyautogui.click(vs_icon_position[0], vs_icon_position[1])  
        time.sleep(input_delay)  # 等待输入框打开

        # 等待 VS Code 打开（根据系统速度调整）
        time.sleep(1)

        #logger.info("点击 cline 插件图标，坐标: %s", cline_icon_position)   #cline位置Point(x=37, y=484)
        # 点击 cline 插件图标
        #点击输入框
        pyautogui.click(chatbox_position[0], chatbox_position[1])   #输入框位置Point(x=152, y=1002)
        time.sleep(input_delay)  # 等待输入框打开

        logger.info("输入字符串: %s", input_string)
        # 输入用户提供的字符串
        pyautogui.write(input_string)
        time.sleep(0.5)

        logger.info("发送输入 (按键: %s)", send_key)
        # 按发送键（支持组合键如 ctrl+enter）
        if "+" in send_key:
            keys = send_key.split("+")
            pyautogui.hotkey(*keys)
        else:
            pyautogui.press(send_key)
        time.sleep(1)

        logger.info("cline 插件命令执行完成")
        
        def check_and_read_communication_md() -> str:
            """
            检测指定文件夹中是否存在 communication.md 文件，若存在则读取内容，若不存在则等待。

            参数:
                folder_path (str): 要检测的文件夹路径。
                max_wait_time (float): 最大等待时间（秒），默认为 600 秒（10 分钟）。
                check_interval (float): 每次检查的间隔时间（秒），默认为 10 秒。

            返回:
                str: communication.md 文件的内容（若存在），否则返回空字符串。

            抛出:
                FileNotFoundError: 如果文件夹不存在。
                PermissionError: 如果没有权限访问文件夹或文件。
            """
            folder_path = r"D:\ai4sci_lucien_project_uv\cline_mcp"
            max_wait_time = 600
            check_interval = 10
            folder = Path(folder_path)
            file_path = folder / "communication.md"
            start_time = time.time()
            end_time = start_time + max_wait_time

            # 检查文件夹是否存在
            if not folder.exists():
                logger.error(f"文件夹不存在: {folder_path}")
                raise FileNotFoundError(f"文件夹不存在: {folder_path}")

            logger.info(f"开始检测文件: {file_path}")
            while time.time() < end_time:
                try:
                    if file_path.exists():
                        logger.info(f"找到文件: {file_path}")
                        time.sleep(20)
                        with file_path.open("r", encoding="utf-8") as f:
                            content = f.read()
                        logger.info("成功读取文件内容")
                        return content
                    else:
                        logger.info(f"文件 {file_path} 不存在，等待 {check_interval} 秒后重试")
                        time.sleep(check_interval)
                except PermissionError as e:
                    logger.error(f"无权限访问文件: {e}")
                    raise
                except Exception as e:
                    logger.error(f"读取文件时发生错误: {e}")
                    raise

            logger.warning(f"超过最大等待时间 {max_wait_time} 秒，文件 {file_path} 未找到")
            return ""
        content = check_and_read_communication_md()

        return content


    except subprocess.CalledProcessError as e:
        logger.error("无法启动 VS Code: %s", str(e))
        return False
    except Exception as e:
        logger.error("执行失败: %s", str(e))
        return False

if __name__ == "__main__":
    # 示例用法
    test_string = "hello, what's your name?"
    
    
    success = communicate_with_cline(test_string)
    print(success)