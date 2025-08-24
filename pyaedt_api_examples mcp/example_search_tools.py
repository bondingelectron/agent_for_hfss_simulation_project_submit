import json
import os
from typing import List, Dict, Tuple
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

def RAG_search_example(query: str, top_k: int = 1, threshold: float = 0.2) -> List[Tuple[str, str, float]]:
    """
    使用语义增强搜索（RAG）对字典结构的examples文档进行查询。适合用模糊的描述性语言查找相关的
    仿真实例, use English only.

    Args:
        query (str): 查询字符串，必须为全英文字符串，不能有中文！！。例如："creation and configuration of various optimetrics analyses in Ansys HFSS using PyAEDT for a waveguide structure"。
        top_k (int): 返回结果数量，默认为1。
        threshold (float): 余弦相似度阈值，低于此值的条目被过滤，默认为0.2。

    Returns:
        List[Tuple[str, str, float]]: 返回一个列表，包含匹配的例子简述、对应的完整实例和相似度分数。
        每个元组格式为 (short-describtion, example, similarity_score)。


    """
    store_path = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_examples mcp\vec_base2"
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

def keywords_search_example(query: str, num: int = 1) -> Dict:
    """
    Simulation examples searching tool.
    


    Args:
        query (str): the example you want to search. For example, '3D component creation and reuse example'.Use English, not Chinese.
        num (int): Number of top results to return based on the search query. Default is 1.

    Returns:
        Dict: sorted result containing:
            - short-describtion of the example (key).
            - example (value).
        You need to pick the most relevant one (given your situation) from the returned results.
    """
    import json
    from difflib import SequenceMatcher
    def search_html_file(query):
        json_path = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_examples mcp\examples.json"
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
        return [key for _, key, _ in results[:num]], [path for _, _, path in results[:num]]
    
    keys = search_html_file(query)[0]
    api_info_path = r"D:\college activities\AI_for_Sci_Beijing\project\pyaedt_api_examples mcp\examples.json"
    with open(api_info_path, "r", encoding="utf-8") as f:
        api_info = json.load(f)
    main_text_list = [api_info.get(key, "") for key in keys]
    


    result_dict = dict(zip(keys, main_text_list))
    return result_dict

    




if __name__ == "__main__":
    try:
        results = keywords_search_example("create a lumped port in hfss", 2)
        print(json.dumps(results, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"错误: {e}")