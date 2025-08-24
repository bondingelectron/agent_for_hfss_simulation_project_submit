import json
import os
from typing import List, Dict

def String_search_pyaedt_api(query: str) -> List[Dict]:
    """
    从本地 pyaedt_api_info.json 文件中通过字符串匹配搜索 PyAEDT API 信息，适合于已知准确的方法名称来搜索对应的用法。
    
    Args:
        query (str): 查询字符串，例如“设置扫频”或“create a cylinder in hfss”。
    
    Returns:
        List[Dict]: 匹配的 API 信息列表，每个条目包含：
            - model: PyAEDT 模块（例如“hfss”）。
            - class: 类名称（例如“Modeler”），对于模块级函数为“None”。
            - function: 函数名称（例如“create_cylinder”）。
            - signature: 函数签名。
            - description: 函数描述。
            - parameters: 参数详情列表（名称、类型、描述、默认值）。
            - example: 代码示例。
    
    Raises:
        FileNotFoundError: 如果 pyaedt_api_info.json 文件不存在。
        ValueError: 如果查询为空或无效。
    """
    # 验证查询
    if not query or not isinstance(query, str):
        raise ValueError("查询必须为非空字符串。")
    
    # 加载 JSON 文件
    
    api_file = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_info_mcp\pyaedt_api_info.json"   
    
    
    with open(api_file, "r", encoding="utf-8") as f:
        api_data = json.load(f)
    
    # 手动定义示例代码
    example_templates = {
        "hfss.modeler.create_cylinder": "hfss.modeler.create_cylinder('Z', [0, 0, 0], 10, 20, name='cylinder1', material='copper')",
        "hfss.setups.add_frequency_sweep": "setup.add_frequency_sweep('Sweep1', '1GHz', '10GHz', '0.1GHz', sweep_type='Discrete')",
        "desktop.create_project": "desktop.create_project(project_name='SimulationProject')"
    }
    
    # 中文描述映射
    chinese_descriptions = {
        "hfss.modeler.create_cylinder": "在 HFSS 中创建圆柱体。支持设置圆柱体的方向、位置、半径、材料等。",
        "hfss.setups.add_frequency_sweep": "在 HFSS 中为现有设置添加频率扫描。支持设置扫频进行频率范围分析。",
        "desktop.create_project": "创建新的 AEDT 项目。"
    }
    
    # 规范化查询
    query = query.lower().strip()
    results = []
    
    # 解析 applications
    for app_name, app_data in api_data.get("applications", {}).items():
        app_name_lower = app_name.lower()
        for method_name, method_data in app_data.get("methods", {}).items():
            func_key = f"{app_name_lower}.{method_name}"
            doc = method_data.get("doc", "No docstring").lower()
            
            # 检查查询是否匹配
            if query in func_key.lower() or query in doc:
                parameters = []
                sig_str = method_data.get("signature", "()")
                for param in sig_str.strip("()").split(","):
                    param = param.strip()
                    if not param:
                        continue
                    param_name = param.split(":")[0].strip() if ":" in param else param
                    param_type = param.split(":")[1].strip() if ":" in param else "未知"
                    param_default = None
                    if "=" in param:
                        param_name, param_default = param_name.split("=")[0].strip(), param.split("=")[1].strip()
                    parameters.append({
                        "name": param_name,
                        "type": param_type,
                        "description": f"参数 {param_name} 的作用",
                        "default": param_default
                    })
                
                description = chinese_descriptions.get(func_key, method_data.get("doc", "No docstring"))
                example = example_templates.get(func_key, "")
                
                results.append({
                    "model": app_name_lower,
                    "class": app_name_lower,
                    "function": method_name,
                    "signature": method_data.get("signature", ""),
                    "description": description,
                    "parameters": parameters,
                    "example": example
                })
    
    # 解析 modules
    for module_name, module_data in api_data.get("modules", {}).items():
        module_name_lower = module_name.lower()
        # 模块级函数
        for func_name, func_data in module_data.get("functions", {}).items():
            func_key = f"{module_name_lower}.{func_name}"
            doc = func_data.get("doc", "No docstring").lower()
            
            if query in func_key.lower() or query in doc:
                parameters = []
                sig_str = func_data.get("signature", "()")
                for param in sig_str.strip("()").split(","):
                    param = param.strip()
                    if not param:
                        continue
                    param_name = param.split(":")[0].strip() if ":" in param else param
                    param_type = param.split(":")[1].strip() if ":" in param else "未知"
                    param_default = None
                    if "=" in param:
                        param_name, param_default = param_name.split("=")[0].strip(), param.split("=")[1].strip()
                    parameters.append({
                        "name": param_name,
                        "type": param_type,
                        "description": f"参数 {param_name} 的作用",
                        "default": param_default
                    })
                
                description = chinese_descriptions.get(func_key, func_data.get("doc", "No docstring"))
                example = example_templates.get(func_key, "")
                
                results.append({
                    "model": module_name_lower,
                    "class": "None",
                    "function": func_name,
                    "signature": func_data.get("signature", ""),
                    "description": description,
                    "parameters": parameters,
                    "example": example
                })
        
        # 模块中的类
        for class_name, class_data in module_data.get("classes", {}).items():
            class_name_lower = class_name.lower()
            for method_name, method_data in class_data.get("methods", {}).items():
                func_key = f"{module_name_lower}.{class_name_lower}.{method_name}"
                doc = method_data.get("doc", "No docstring").lower()
                
                if query in func_key.lower() or query in doc:
                    parameters = []
                    sig_str = method_data.get("signature", "()")
                    for param in sig_str.strip("()").split(","):
                        param = param.strip()
                        if not param:
                            continue
                        param_name = param.split(":")[0].strip() if ":" in param else param
                        param_type = param.split(":")[1].strip() if ":" in param else "未知"
                        param_default = None
                        if "=" in param:
                            param_name, param_default = param_name.split("=")[0].strip(), param.split("=")[1].strip()
                        parameters.append({
                            "name": param_name,
                            "type": param_type,
                            "description": f"参数 {param_name} 的作用",
                            "default": param_default
                        })
                    
                    description = chinese_descriptions.get(func_key, method_data.get("doc", "No docstring"))
                    example = example_templates.get(func_key, "")
                    
                    results.append({
                        "model": module_name_lower,
                        "class": class_name_lower,
                        "function": method_name,
                        "signature": method_data.get("signature", ""),
                        "description": description,
                        "parameters": parameters,
                        "example": example
                    })
    
    return results[0:5]  # 返回前 5 个结果，避免过多输出




import json
import os
from typing import List, Dict, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

def RAG_search_pyaedt_api(query: str, top_k: int = 5, threshold: float = 0.3) -> List[Tuple[str, str, float]]:
    """
    使用语义增强搜索（RAG）对字典结构的pyaedt api文档进行查询。适合用模糊的描述性语言查找相关的
    函数和对应的reference。

    Args:
        query (str): 查询字符串，必须为全英文字符串，no Chinese!!! 例如："Validate the design based on the expected value and save the information in the log file", 或者"hfss design validation"。
        top_k (int): 返回结果数量，默认为5。
        threshold (float): 余弦相似度阈值，低于此值的条目被过滤，默认为0.3。

    Returns:
        List[Tuple[str, str, float]]: 返回一个列表，包含匹配的函数名、对应的参考信息和相似度分数。
        每个元组格式为 (function_name, reference, similarity_score)。


    """
    store_path = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_info_mcp\vec_base"
    embed_model = "sentence-transformers/all-MiniLM-L6-v2"


    # Validate inputs
    if not query or not isinstance(query, str):
        raise ValueError("Query must be a non-empty string")
    if top_k < 1:
        raise ValueError("top_k must be at least 1")
    
    # Load knowledge base
    store_path = os.path.expanduser(store_path)
    if not os.path.exists(store_path):
        raise FileNotFoundError(f"Knowledge base directory not found: {store_path}")
    
    try:
        embeddings = np.load(os.path.join(store_path, "embeddings.npy"))
        with open(os.path.join(store_path, "keys.jsonl"), "r", encoding="utf-8") as f:
            keys = [json.loads(line)["key"] for line in f]
        with open(os.path.join(store_path, "values.jsonl"), "r", encoding="utf-8") as f:
            values = [json.loads(line)["value"] for line in f]
        with open(os.path.join(store_path, "meta.json"), "r", encoding="utf-8") as f:
            metadata = json.load(f)
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Missing knowledge base file: {str(e)}")
    
    if top_k > len(keys):
        raise ValueError(f"top_k ({top_k}) cannot exceed number of entries ({len(keys)})")

    # Embed query
    try:
        model = SentenceTransformer(embed_model)
        query_embedding = model.encode([query], convert_to_numpy=True)[0]
    except Exception as e:
        raise RuntimeError(f"Failed to embed query with model {embed_model}: {str(e)}")

    # Compute cosine similarity
    similarities = cosine_similarity([query_embedding], embeddings)[0]

    # Sort and filter results
    results = []
    sorted_indices = np.argsort(-similarities)[:top_k]
    for idx in sorted_indices:
        sim = similarities[idx]
        if sim >= threshold:
            results.append((keys[idx], values[idx], float(sim)))

    return results








import os
from typing import Dict
#from bs4 import BeautifulSoup, NavigableString, Tag
import logging
import re

# Set up logging for debugging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - INFO - %(message)s")

def keywords_search_pyaedt_api(query: str, num: int = 5) -> Dict:
    """
    Pyaedt function searching tool.
    Very suitable for the case where:
        you know the function name and want to search for its usage,
        the script reports an error and you want to find the correct usage of a function.


    Args:
        query (str): the function name you want to search. For example, 'ansys.aedt.core.modeler.modeler_3d.Modeler3D.create_cylinder'. If you are not sure about the exact name, you can also input keywords like 'create cylinder'.Use English keywords, not Chinese.
        num (int): Number of top results to return based on the search query. Default is 5.

    Returns:
        Dict: sorted result containing:
            - name of the function (key).
            - reference of the function usage (value).
        You need to pick the most relevant one (given your situation) from the returned results.
    """
    import json
    from difflib import SequenceMatcher
    def search_html_file(query):
        json_path = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_info_mcp\api_dir.json"
        with open(json_path, 'r', encoding='utf-8') as f:
            html_files = json.load(f)

        results = []

        query_lower = query.lower()
        query_words = re.split(r'[\s_]+', query_lower)
        

        for key, path in html_files.items():
            key = key.replace(".html", "")
            key_lower = key.lower()

            # 1. Exact match
            if key_lower == query_lower:
                score = 100
            # 2. Startswith
            elif key_lower.startswith(query_lower):
                score = 90
            # 3. Substring match
            elif query_lower in key_lower:
                score = 80
            # 4. All query words present (in any order)
            elif all(word in key_lower for word in query_words):
                score = 70
            # 5. Fuzzy match (difflib)
            else:
                # Ratio of similarity
                ratio = SequenceMatcher(None, key_lower, query_lower).ratio()
                if ratio > 0.6:
                    score = int(ratio * 60)
                else:
                    continue  # Skip low similarity

            results.append((score, key, path))

        # Sort by score descending, then alphabetically
        results.sort(key=lambda x: (-x[0], x[1]))
        # Return a list of sorted absolute paths
        return [key for _, key, _ in results[:num]], [path for _, _, path in results[:num]]
    
    keys = search_html_file(query)[0]
    api_info_path = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_info_mcp\api_info.json"
    with open(api_info_path, "r", encoding="utf-8") as f:
        api_info = json.load(f)
    main_text_list = [api_info.get(key, "") for key in keys]
    


    result_dict = dict(zip(keys, main_text_list))
    return result_dict

    




if __name__ == "__main__":
    try:
        results = RAG_search_pyaedt_api("create cylinder", 2)
        print(json.dumps(results, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"错误: {e}")
