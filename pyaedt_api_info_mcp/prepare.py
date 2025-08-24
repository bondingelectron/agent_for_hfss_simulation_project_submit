import os
import json
from difflib import get_close_matches
import re
from difflib import SequenceMatcher

def extract_html_files(folder_path, output_json):
    html_files = {}
    for root, _, files in os.walk(folder_path):
        for file in files:
            if file.lower().endswith('.html'):
                abs_path = os.path.abspath(os.path.join(root, file))
                html_files[file] = abs_path
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(html_files, f, ensure_ascii=False, indent=4)

# 示例用法
#extract_html_files(r"D:\college activities\AI_for_Sci_Beijing\pyaedt\documentation-html\API", 'api_dir.json')

def search_html_file(query):
    json_path = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_info_mcp\api_dir.json"
    with open(json_path, 'r', encoding='utf-8') as f:
        html_files = json.load(f)

    results = []

    query_lower = query.lower()
    query_words = re.split(r'[\s_]+', query_lower)

    for key, path in html_files.items():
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
    return [key for _, key, _ in results[:5]], [path for _, _, path in results[:5]]

#print(search_html_file("hfss sweep setup"))  # 示例查询


import os
from typing import Dict
from bs4 import BeautifulSoup, NavigableString, Tag
import logging
import re

# Set up logging for debugging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - INFO - %(message)s")

def html_search_pyaedt_api() -> Dict:
    
    # 读取 api_info.json 文件，提取所有 item 的值到 file_paths 列表
    api_info_json = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_info_mcp\api_dir.json"
    with open(api_info_json, "r", encoding="utf-8") as f:
        api_info = json.load(f)
    # 假设 api_info 是一个字典，所有 value 都是文件路径
    file_paths = list(api_info.values())

    main_text_list = []
    keys = list(api_info.keys())
    func_name = []
    for key in keys:
        key = key.replace(".html", "")
        func_name.append(key)

    for file_path in file_paths:

        result = {
            "file_path": file_path,
            "structured_content": {"tag": "root", "content": []},
            "text_content": "",
            "error": ""
        }

        try:
            # Verify file exists and is readable
            if not os.path.isfile(file_path):
                raise FileNotFoundError(f"HTML file not found: {file_path}")
            logging.info(f"Reading HTML file: {file_path}")

            # Read raw HTML content
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()

            # Parse with BeautifulSoup
            soup = BeautifulSoup(html_content, "html.parser")

            # Remove non-visible elements
            for element in soup(["script", "style", "noscript", "meta", "link", "head"]):
                element.decompose()

            # Function to recursively extract visible content with hierarchy
            def parse_element(element: Tag | NavigableString) -> list:
                nodes = []
                if isinstance(element, NavigableString):
                    text = str(element).strip()
                    if text:
                        nodes.append({"tag": "text", "text": text, "children": []})
                elif isinstance(element, Tag):
                    # Skip non-content elements
                    if element.name in ["header", "footer", "nav", "dialog"] or 'sidebar' in element.get("id", "") or 'skip-link' in element.get("id", ""):
                        return []
                    node = {"tag": element.name, "text": "", "children": []}
                    # Extract attributes if relevant (e.g., class for code blocks)
                    if element.name == "pre" and "highlight" in element.get("class", []):
                        node["tag"] = "code"
                        node["text"] = element.text.strip()
                    else:
                        text = element.get_text(strip=True)
                        if text:
                            node["text"] = text
                    # Recurse children
                    for child in element.children:
                        child_nodes = parse_element(child)
                        if child_nodes:
                            node["children"].extend(child_nodes)
                    # 只保留非空节点
                    if (node["text"] or node["children"]):
                        nodes.append(node)
                return nodes

            # Extract structured content from body
            body = soup.find("body")
            if body:
                # 递归解析并去除空字典
                content = parse_element(body)
                # 递归删除空字典
                def remove_empty_dicts(nodes):
                    return [node for node in nodes if node and (node.get("text") or node.get("children"))]
                cleaned_content = remove_empty_dicts(content)
                result["structured_content"]["content"] = cleaned_content

                # 保存为json文件
                json_path = r"D:\college activities\AI_for_Sci_Beijing\project\structured.json"
                with open(json_path, "w", encoding="utf-8") as jf:
                    json.dump(result["structured_content"], jf, ensure_ascii=False, indent=2)
            
               

                json_path = r"D:\college activities\AI_for_Sci_Beijing\project\structured.json"
                with open(json_path, "r", encoding="utf-8") as jf:
                    data = json.load(jf)

                main_text = ""
                try:
                    # root -> content -> body
                    for body in data.get("content", []):
                        if body.get("tag") == "body":
                            # body -> children -> div
                            for div1 in body.get("children", []):
                                if div1.get("tag") == "div":
                                # div -> children -> div
                                    for div2 in div1.get("children", []):
                                        if div2.get("tag") == "div":
                                            # div -> children -> main
                                            for main in div2.get("children", []):
                                                if main.get("tag") == "main":
                                                    main_text = main.get("text", "")
                                                    break
                except Exception as e:
                    main_text = ""

            # main_text 变量即为提取的主要文本内容

            else:
                raise ValueError("No <body> tag found in HTML")
        

        

        except Exception as e:
            error_msg = f"Failed to extract content from '{file_path}': {str(e)}"
            result["error"] = error_msg
            logging.error(error_msg)
        
        # 检查并删除 "Edit\n    on GitHubShow Source"
        if "Edit\n    on GitHubShow Source" in main_text:
            main_text = main_text.replace("Edit\n    on GitHubShow Source", "")
        main_text = main_text.replace('\n', ' ').replace('\r', ' ').strip()
        main_text_list.append(main_text)
    


    result_dict = dict(zip(func_name, main_text_list))
    return result_dict

#result_dict = html_search_pyaedt_api()

# 保存为 JSON 文件
#json_output_path = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_info_mcp\api_info.json"
#with open(json_output_path, "w", encoding="utf-8") as f:
    #json.dump(result_dict, f, ensure_ascii=False, indent=2)

# 保存为结构化 TXT 文件
#txt_output_path = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_info_mcp\api_info.txt"
#with open(txt_output_path, "w", encoding="utf-8") as f:
    #for key, value in result_dict.items():
        #f.write(f"{key}:\n{value}\n\n")

# 打开 JSON 文件并搜索指定键的值
#json_output_path = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_info_mcp\api_info.json"
#search_key = "ansys.aedt.core.maxwell.Maxwell2d"
#with open(json_output_path, "r", encoding="utf-8") as f:
#    data = json.load(f)
#    value = data.get(search_key, None)
#    print(f"{search_key}: {value}")

import os
from typing import Dict
from bs4 import BeautifulSoup, NavigableString, Tag
import logging
import re

# Set up logging for debugging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - INFO - %(message)s")

def keywords_search_pyaedt_api(query: str, num: int = 5) -> Dict:
    """
    Pyaedt function searching tool. Use this tool in priority.
    Very suitable for the case where:
        you know the function name and want to search for its usage,
        the script reports an error and you want to find the correct usage of a function.


    Args:
        query (str): the function name you want to search. For example, 'ansys.aedt.core.modeler.modeler_3d.Modeler3D.create_cylinder'. If you are not sure about the exact name, you can also input keywords like 'create cylinder'.
        num (int): Number of top results to return based on the search query. Default is 5.

    Returns:
        Dict: Structured result containing:
            - name of the function.
            - reference of the function usage.
        You need to pick the most relevant one from the returned results.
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
    file_paths = search_html_file(query)[1]
    main_text_list = []
    
    for file_path in file_paths:


        result = {
            "file_path": file_path,
            "structured_content": {"tag": "root", "content": []},
            "text_content": "",
            "error": ""
        }

        try:
            # Verify file exists and is readable
            if not os.path.isfile(file_path):
                raise FileNotFoundError(f"HTML file not found: {file_path}")
            logging.info(f"Reading HTML file: {file_path}")

            # Read raw HTML content
            with open(file_path, "r", encoding="utf-8") as f:
                html_content = f.read()

            # Parse with BeautifulSoup
            soup = BeautifulSoup(html_content, "html.parser")

            # Remove non-visible elements
            for element in soup(["script", "style", "noscript", "meta", "link", "head"]):
                element.decompose()

            # Function to recursively extract visible content with hierarchy
            def parse_element(element: Tag | NavigableString) -> list:
                nodes = []
                if isinstance(element, NavigableString):
                    text = str(element).strip()
                    if text:
                        nodes.append({"tag": "text", "text": text, "children": []})
                elif isinstance(element, Tag):
                    # Skip non-content elements
                    if element.name in ["header", "footer", "nav", "dialog"] or 'sidebar' in element.get("id", "") or 'skip-link' in element.get("id", ""):
                        return []
                    node = {"tag": element.name, "text": "", "children": []}
                    # Extract attributes if relevant (e.g., class for code blocks)
                    if element.name == "pre" and "highlight" in element.get("class", []):
                        node["tag"] = "code"
                        node["text"] = element.text.strip()
                    else:
                        text = element.get_text(strip=True)
                        if text:
                            node["text"] = text
                    # Recurse children
                    for child in element.children:
                        child_nodes = parse_element(child)
                        if child_nodes:
                            node["children"].extend(child_nodes)
                    # 只保留非空节点
                    if (node["text"] or node["children"]):
                        nodes.append(node)
                return nodes

            # Extract structured content from body
            body = soup.find("body")
            if body:
                # 递归解析并去除空字典
                content = parse_element(body)
                # 递归删除空字典
                def remove_empty_dicts(nodes):
                    return [node for node in nodes if node and (node.get("text") or node.get("children"))]
                cleaned_content = remove_empty_dicts(content)
                result["structured_content"]["content"] = cleaned_content

                # 保存为json文件
                json_path = r"D:\college activities\AI_for_Sci_Beijing\project\structured.json"
                with open(json_path, "w", encoding="utf-8") as jf:
                    json.dump(result["structured_content"], jf, ensure_ascii=False, indent=2)
            
               

                json_path = r"D:\college activities\AI_for_Sci_Beijing\project\structured.json"
                with open(json_path, "r", encoding="utf-8") as jf:
                    data = json.load(jf)

                main_text = ""
                try:
                    # root -> content -> body
                    for body in data.get("content", []):
                        if body.get("tag") == "body":
                            # body -> children -> div
                            for div1 in body.get("children", []):
                                if div1.get("tag") == "div":
                                # div -> children -> div
                                    for div2 in div1.get("children", []):
                                        if div2.get("tag") == "div":
                                            # div -> children -> main
                                            for main in div2.get("children", []):
                                                if main.get("tag") == "main":
                                                    main_text = main.get("text", "")
                                                    break
                except Exception as e:
                    main_text = ""

            # main_text 变量即为提取的主要文本内容

            else:
                raise ValueError("No <body> tag found in HTML")
        

        

        except Exception as e:
            error_msg = f"Failed to extract content from '{file_path}': {str(e)}"
            result["error"] = error_msg
            logging.error(error_msg)
        
        # 检查并删除 "Edit\n    on GitHubShow Source"
        if "Edit\n    on GitHubShow Source" in main_text:
            main_text = main_text.replace("Edit\n    on GitHubShow Source", "")
        main_text = main_text.replace('\n', ' ').replace('\r', ' ').strip()
        main_text_list.append(main_text)
    


    result_dict = dict(zip(keys, main_text_list))
    return result_dict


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
        query (str): 查询字符串，必须为非空字符串。例如："Validate the design based on the expected value and save the information in the log file", 或者"hfss design validation"。
        top_k (int): 返回结果数量，默认为5。
        threshold (float): 余弦相似度阈值，低于此值的条目被过滤，默认为0.3。

    Returns:
        List[Tuple[str, str, float]]: 返回一个列表，包含匹配的函数名、对应的参考信息和相似度分数。
        每个元组格式为 (function_name, reference, similarity_score)。


    """
    if not query or not isinstance(query, str):
        raise ValueError("查询必须为非空字符串。")
    
    api_file = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_info_mcp\api_info.json"
    if not os.path.exists(api_file):
        raise FileNotFoundError(f"未找到文件: {api_file}")
    
    with open(api_file, "r", encoding="utf-8") as f:
        api_data = json.load(f)
    
    # 初始化嵌入模型
    model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    
    # 每个键值对作为一个文档单元
    docs = []
    keys = []
    values = []
    for k, v in api_data.items():
        docs.append(f"{k} {v}")
        keys.append(k)
        values.append(v)
    
    # 生成嵌入
    doc_embeddings = model.encode(docs, convert_to_numpy=True)
    query_embedding = model.encode([query], convert_to_numpy=True)
    
    # 计算余弦相似度
    similarities = cosine_similarity(query_embedding, doc_embeddings)[0]
    
    # 按相似度排序，筛选结果
    results = []
    sorted_indices = np.argsort(-similarities)
    for idx in sorted_indices[:top_k]:
        sim = similarities[idx]
        if sim >= threshold:
            results.append((keys[idx], values[idx], float(sim)))
    
    return results

#print(RAG_search_pyaedt_api("hfss design validation", top_k=5, threshold=0.3))  # 示例查询



import json
import os
from typing import List, Dict
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import inspect

def RAG_search_pyaedt_api_old(query: str, top_k: int = 5, threshold: float = 0.5) -> List[Dict]:
    """
    使用 RAG 方法从本地 pyaedt_api_info.json 文件中搜索 PyAEDT API 信息。 该方法通过计算查询与 API 文档的余弦相似度来找到最相关的条目，适合于模糊或不完全匹配的查询。
    
    Args:
        query (str): 查询字符串，例如“create a cylinder in hfss”
        top_k (int): 返回的最多结果数，默认为 5。
        threshold (float): 余弦相似度阈值，低于此值的条目被过滤，默认为 0.5。
    
    Returns:
        List[Dict]: 匹配的 API 信息列表，每个条目包含：
            - module: PyAEDT 模块（例如“hfss”）。
            - class: 类名称（例如“Modeler”），对于模块级函数为“None”。
            - function: 函数名称（例如“create_cylinder”）。
            - signature: 函数签名。
            - description: 函数描述。
            - parameters: 参数详情列表（名称、类型、描述、默认值）。
            - example: 代码示例。
            - similarity: 与查询的余弦相似度。
    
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
    
    # 初始化嵌入模型
    try:
        model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    except Exception as e:
        raise RuntimeError(f"加载 SentenceTransformer 模型失败: {e}")
    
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
    
    # 准备文档内容和元数据
    documents = []
    doc_metadata = []
    
    # 解析 applications
    for app_name, app_data in api_data.get("applications", {}).items():
        app_name_lower = app_name.lower()
        for method_name, method_data in app_data.get("methods", {}).items():
            func_key = f"{app_name_lower}.{method_name}"
            doc = f"{func_key} {method_data.get('doc', 'No docstring')}"
            documents.append(doc)
            parameters = []
            try:
                # 从签名中提取参数
                sig = inspect.Signature.from_callable(lambda: None)  # 占位函数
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
            except Exception:
                parameters = []
            
            description = chinese_descriptions.get(func_key, method_data.get("doc", "No docstring"))
            example = example_templates.get(func_key, "")
            
            doc_metadata.append({
                "module": app_name_lower,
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
            doc = f"{func_key} {func_data.get('doc', 'No docstring')}"
            documents.append(doc)
            parameters = []
            try:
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
            except Exception:
                parameters = []
            
            description = chinese_descriptions.get(func_key, func_data.get("doc", "No docstring"))
            example = example_templates.get(func_key, "")
            
            doc_metadata.append({
                "module": module_name_lower,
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
                doc = f"{func_key} {method_data.get('doc', 'No docstring')}"
                documents.append(doc)
                parameters = []
                try:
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
                except Exception:
                    parameters = []
                
                description = chinese_descriptions.get(func_key, method_data.get("doc", "No docstring"))
                example = example_templates.get(func_key, "")
                
                doc_metadata.append({
                    "module": module_name_lower,
                    "class": class_name_lower,
                    "function": method_name,
                    "signature": method_data.get("signature", ""),
                    "description": description,
                    "parameters": parameters,
                    "example": example
                })
    
    # 生成文档和查询的嵌入
    doc_embeddings = model.encode(documents, convert_to_numpy=True)
    query_embedding = model.encode([query], convert_to_numpy=True)
    
    # 计算余弦相似度
    similarities = cosine_similarity(query_embedding, doc_embeddings)[0]
    
    # 按相似度排序并筛选结果
    results = []
    for idx, sim in sorted(enumerate(similarities), key=lambda x: x[1], reverse=True)[:top_k]:
        if sim >= threshold:
            result = doc_metadata[idx].copy()
            result["similarity"] = float(sim)
            results.append(result)
    
    return results



def RAG_pyaedt_api(query: str, top_k: int = 5, threshold: float = 0.3) -> List[Tuple[str, str, float]]:
    """
    Query a pre-vectorized PyAEDT API knowledge base to find the top_k most semantically similar entries.

    This function loads a pre-built knowledge base containing embeddings, keys, and values of PyAEDT API
    documentation, embeds the query string, computes cosine similarity, and returns the top_k most similar
    entries that meet the similarity threshold. Each result is a tuple of (function_name, reference,
    similarity_score).

    Args:
        query (str): Query string to search the knowledge base (e.g., "Validate the design based on the expected value").
        top_k (int, optional): Number of results to return. Defaults to 5.
        threshold (float, optional): Minimum cosine similarity score to include a result. Defaults to 0.3.
        store_path (str, optional): Directory path containing the knowledge base files ('embeddings.npy',
            'keys.jsonl', 'values.jsonl', 'meta.json'). Defaults to "./pyaedt_kb".
        embed_model (str, optional): Name of the SentenceTransformer model to embed the query.
            Must match the model used in vectorization. Defaults to 'sentence-transformers/all-MiniLM-L6-v2'.

    Returns:
        List[Tuple[str, str, float]]: A list of tuples, each containing the function name (key), reference
            (value), and cosine similarity score for the top_k most similar entries meeting the threshold.

    Raises:
        FileNotFoundError: If the knowledge base directory or required files do not exist.
        ValueError: If the query is empty or top_k is invalid.
        RuntimeError: If embedding the query fails.

    Example:
        >>> results = query_pyaedt_api(
        ...     query="hfss design validation",
        ...     top_k=5,
        ...     threshold=0.3,
        ...     store_path="./pyaedt_kb"
        ... )
        >>> for func, ref, score in results:
        ...     print(f"{func}: {ref} (score: {score:.3f})")
    """
    store_path = "./pyaedt_api_info_mcp/vec_base"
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

#print(RAG_pyaedt_api("hfss design validation", top_k=3, threshold=0.3)) 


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
    向量化和查询一体函数

    Args:
        query (str): 查询字符串，必须为非空字符串。例如："Validate the design based on the expected value and save the information in the log file", 或者"hfss design validation"。
        top_k (int): 返回结果数量，默认为5。
        threshold (float): 余弦相似度阈值，低于此值的条目被过滤，默认为0.3。

    Returns:
        List[Tuple[str, str, float]]: 返回一个列表，包含匹配的函数名、对应的参考信息和相似度分数。
        每个元组格式为 (function_name, reference, similarity_score)。


    """
    if not query or not isinstance(query, str):
        raise ValueError("查询必须为非空字符串。")
    
    api_file = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_info_mcp\api_info.json"
    if not os.path.exists(api_file):
        raise FileNotFoundError(f"未找到文件: {api_file}")
    
    with open(api_file, "r", encoding="utf-8") as f:
        api_data = json.load(f)
    
    # 初始化嵌入模型
    model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    
    # 每个键值对作为一个文档单元
    docs = []
    keys = []
    values = []
    for k, v in api_data.items():
        docs.append(f"{k} {v}")
        keys.append(k)
        values.append(v)
    
    # 生成嵌入
    doc_embeddings = model.encode(docs, convert_to_numpy=True)
    query_embedding = model.encode([query], convert_to_numpy=True)
    
    # 计算余弦相似度
    similarities = cosine_similarity(query_embedding, doc_embeddings)[0]
    
    # 按相似度排序，筛选结果
    results = []
    sorted_indices = np.argsort(-similarities)
    for idx in sorted_indices[:top_k]:
        sim = similarities[idx]
        if sim >= threshold:
            results.append((keys[idx], values[idx], float(sim)))
    
    return results


