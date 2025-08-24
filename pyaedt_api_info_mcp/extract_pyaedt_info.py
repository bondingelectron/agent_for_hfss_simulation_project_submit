import inspect
import json
import os
from ansys.aedt.core import Desktop, Hfss  # 导入主要应用
import ansys.aedt.core as pyaedt_core  # 主模块

# 输出目录
output_dir = "pyaedt_api_info"
os.makedirs(output_dir, exist_ok=True)

# 存储 API 信息的字典
api_info = {
    "applications": {},
    "modules": {},
    "classes": {},
    "functions": {}
}

# 主要应用列表
apps = [Desktop, Hfss]

# 提取应用信息
for app in apps:
    app_name = app.__name__
    api_info["applications"][app_name] = {
        "doc": inspect.getdoc(app) or "No docstring",
        "methods": {}
    }
    for name, member in inspect.getmembers(app, inspect.isfunction):
        api_info["applications"][app_name]["methods"][name] = {
            "signature": str(inspect.signature(member)),
            "doc": inspect.getdoc(member) or "No docstring"
        }

# 提取模块信息
for name, member in inspect.getmembers(pyaedt_core, inspect.ismodule):
    api_info["modules"][name] = {
        "doc": inspect.getdoc(member) or "No docstring",
        "functions": {},
        "classes": {}
    }
    # 提取模块中的函数
    for fname, fmember in inspect.getmembers(member, inspect.isfunction):
        api_info["modules"][name]["functions"][fname] = {
            "signature": str(inspect.signature(fmember)),
            "doc": inspect.getdoc(fmember) or "No docstring"
        }
    # 提取模块中的类
    for cname, cmember in inspect.getmembers(member, inspect.isclass):
        api_info["modules"][name]["classes"][cname] = {
            "doc": inspect.getdoc(cmember) or "No docstring",
            "methods": {}
        }
        for mname, mmember in inspect.getmembers(cmember, inspect.isfunction):
            api_info["modules"][name]["classes"][cname]["methods"][mname] = {
                "signature": str(inspect.signature(mmember)),
                "doc": inspect.getdoc(mmember) or "No docstring"
            }

# 保存为 JSON
output_file = os.path.join(output_dir, "pyaedt_api_info.json")
with open(output_file, "w", encoding="utf-8") as f:
    json.dump(api_info, f, indent=4)

print(f"PyAEDT API info saved to {output_file}")