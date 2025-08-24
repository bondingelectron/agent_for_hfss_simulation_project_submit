import json
import os
import subprocess
import sys
from typing import Dict, List, Any, Optional
import re
import pyautogui
import time
import logging
import subprocess
from pathlib import Path

    
    
    

    

def communicate_with_lucien(input_string: str) -> str:
        
        """
        communicate with lucien, use English only and don't use line break!!! Just pure words.

        args:
            input_string (str): the content to send to lucien
        
    
        returns:
            str: the reply from lucien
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
                
                raise FileNotFoundError(f"文件夹不存在: {folder_path}")

            try:
                if file_path.exists():
                    
                    file_path.unlink()
                    
                    return True
                else:
                    
                    return True
            except PermissionError as e:
                
                raise
            except Exception as e:
               
                raise

        delete_communication_md()

        #vscode_path = "code"
        
        lc_icon_position = (767, 1174)
        chatbox_position = (854, 1009)
        send_key = "enter"
        input_delay = 1.0
        try:
            # 设置 pyautogui 的安全延迟和失败保护
            pyautogui.PAUSE = 0.5  # 每个操作后暂停 0.5 秒
            pyautogui.FAILSAFE = True  # 鼠标移到屏幕左上角可终止脚本

            
            # 通过点击启动 VS Code
           
        
            pyautogui.click(lc_icon_position[0], lc_icon_position[1])  
            time.sleep(input_delay)  # 等待输入框打开

            # 等待 VS Code 打开（根据系统速度调整）
            time.sleep(1)

        #logger.info("点击 cline 插件图标，坐标: %s", cline_icon_position)   #cline位置Point(x=37, y=484)
        # 点击 cline 插件图标
        #点击输入框
            pyautogui.click(chatbox_position[0], chatbox_position[1])   #输入框位置Point(x=152, y=1002)
            time.sleep(input_delay)  # 等待输入框打开

          
        # 输入用户提供的字符串
            pyautogui.write(input_string)
            time.sleep(0.5)

           
        # 按发送键（支持组合键如 ctrl+enter）
            if "+" in send_key:
                keys = send_key.split("+")
                pyautogui.hotkey(*keys)
            else:
                pyautogui.press(send_key)
            time.sleep(1)

           
        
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
                max_wait_time = 900  # 15 分钟
                check_interval = 10
                folder = Path(folder_path)
                file_path = folder / "communication.md"
                start_time = time.time()
                end_time = start_time + max_wait_time

            # 检查文件夹是否存在
                if not folder.exists():
                   
                    raise FileNotFoundError(f"文件夹不存在: {folder_path}")

           
                while time.time() < end_time:
                    try:
                        if file_path.exists():
                         
                            time.sleep(20)
                            with file_path.open("r", encoding="utf-8") as f:
                                content = f.read()
                          
                            return content
                        else:
                           
                            time.sleep(check_interval)
                    except PermissionError as e:
                       
                        raise
                    except Exception as e:
                       
                        raise

               
                return ""
            content = check_and_read_communication_md()

            return content


        except subprocess.CalledProcessError as e:
          
            return False
        except Exception as e:
          
            return False

    
