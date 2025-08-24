import json
import os
import pdoc
import inspect
from typing import Dict, List
from ansys.aedt.core import hfss, desktop  # 导入主要模块
import ansys.aedt.core as pyaedt  # 导入整个 PyAEDT 包

def generate_pyaedt_api_info(output_file: str = "pyaedt_api_info2.json") -> None:
    """
    解析 PyAEDT 库，生成包含所有 API 信息的结构化 JSON 文件。
    
    Args:
        output_file (str): 输出 JSON 文件路径，默认为 "pyaedt_api_info.json"。
    
    Returns:
        None: 将结果保存到指定的 JSON 文件。
    """
    # 初始化 pdoc 上下文
    pdoc_context = pdoc.Context()
    
    # 定义要解析的 PyAEDT 模块
    modules = [
        desktop,
        hfss
        
        # 可根据需要添加更多模块
    ]
    
    # 存储 API 信息的字典
    api_data: Dict[str, Dict] = {}
    
    # 手动定义示例代码（pdoc 可能无法自动生成示例）
    example_templates = {
        "hfss.modeler.create_cylinder": "hfss.modeler.create_cylinder('Z', [0, 0, 0], 10, 20, name='cylinder1', material='copper')",
        "hfss.setups.add_frequency_sweep": "setup.add_frequency_sweep('Sweep1', '1GHz', '10GHz', '0.1GHz', sweep_type='Discrete')",
        "desktop.create_project": "desktop.create_project(project_name='SimulationProject')"
    }
    
    # 中文描述映射（补充文档中的英文描述）
    chinese_descriptions = {
        "hfss.modeler.create_cylinder": "在 HFSS 中创建圆柱体。支持设置圆柱体的方向、位置、半径、材料等。",
        "hfss.setups.add_frequency_sweep": "在 HFSS 中为现有设置添加频率扫描。支持设置扫频进行频率范围分析。",
        "desktop.create_project": "创建新的 AEDT 项目。"
    }
    
    for module in modules:
        # 使用 pdoc 解析模块
        pdoc_module = pdoc.Module(module, context=pdoc_context)
        
        # 遍历模块中的类
        for cls in pdoc_module.classes():
            class_name = cls.qualname.lower()
            module_name = module.__name__.split(".")[-1].lower()
            
            # 获取类的所有方法
            try:
                cls_obj = getattr(module, cls.name)
                for member_name, member in inspect.getmembers(cls_obj, inspect.isfunction):
                    func_key = f"{module_name}.{class_name}.{member_name}"
                    
                    # 获取函数签名
                    try:
                        signature = str(inspect.signature(member))
                    except ValueError:
                        signature = f"{member_name}()"
                    
                    # 获取文档字符串
                    docstring = inspect.getdoc(member) or "无描述"
                    
                    # 提取参数信息
                    parameters = []
                    try:
                        sig = inspect.signature(member)
                        for param_name, param in sig.parameters.items():
                            param_info = {
                                "name": param_name,
                                "type": str(param.annotation) if param.annotation != inspect.Parameter.empty else "未知",
                                "description": f"参数 {param_name} 的作用" if not docstring else "从文档提取",
                                "default": str(param.default) if param.default != inspect.Parameter.empty else None
                            }
                            parameters.append(param_info)
                    except Exception:
                        parameters = []
                    
                    # 添加中文描述（如果有）
                    description = chinese_descriptions.get(func_key, docstring)
                    
                    # 添加示例代码（如果有）
                    example = example_templates.get(func_key, "")
                    
                    # 存储 API 信息
                    api_data[func_key] = {
                        "signature": f"{member_name}{signature}",
                        "description": description,
                        "parameters": parameters,
                        "example": example
                    }
            
            except Exception as e:
                print(f"无法解析类 {module_name}.{class_name}: {e}")
        
        # 解析模块级函数
        for func in pdoc_module.functions():
            func_key = f"{module_name}.{func.name}"
            try:
                func_obj = getattr(module, func.name)
                signature = str(inspect.signature(func_obj))
                docstring = inspect.getdoc(func_obj) or "无描述"
                
                parameters = []
                try:
                    sig = inspect.signature(func_obj)
                    for param_name, param in sig.parameters.items():
                        param_info = {
                            "name": param_name,
                            "type": str(param.annotation) if param.annotation != inspect.Parameter.empty else "未知",
                            "description": f"参数 {param_name} 的作用" if not docstring else "从文档提取",
                            "default": str(param.default) if param.default != inspect.Parameter.empty else None
                        }
                        parameters.append(param_info)
                except Exception:
                    parameters = []
                
                description = chinese_descriptions.get(func_key, docstring)
                example = example_templates.get(func_key, "")
                
                api_data[func_key] = {
                    "signature": f"{func.name}{signature}",
                    "description": description,
                    "parameters": parameters,
                    "example": example
                }
            except Exception as e:
                print(f"无法解析函数 {func_key}: {e}")
    
    # 保存到 JSON 文件
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(api_data, f, ensure_ascii=False, indent=2)
    
    print(f"API 信息已保存到 {output_file}，共 {len(api_data)} 个条目")

if __name__ == "__main__":
    generate_pyaedt_api_info()