# scripts/ingest.py
import json
import os
import sys

# 添加项目根目录到路径，以便导入 app 模块
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.utils.vector_store import add_documents_to_vectorstore

def ingest_data():
    print("🚀 开始导入医疗数据...")
    
    # 1. 读取数据
    data_path = os.path.join(os.path.dirname(__file__), "..", "data", "sample_medical.json")
    with open(data_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    documents = []
    metadatas = []
    ids = []
    
    # 2. 准备数据
    for item in data:
        # 将主题和内容拼接，增强上下文
        text = f"主题：{item['topic']}\n内容：{item['content']}"
        documents.append(text)
        metadatas.append({"topic": item['topic'], "source": "sample"})
        ids.append(f"doc_{item['id']}")
    
    # 3. 导入向量库
    try:
        add_documents_to_vectorstore(documents, metadatas, ids)
        print(f"✅ 成功导入 {len(documents)} 条医疗知识！")
        print("💡 提示：现在可以启动 FastAPI 服务进行测试了。")
    except Exception as e:
        print(f"❌ 导入失败：{e}")

if __name__ == "__main__":
    ingest_data()