# app/utils/vector_store.py
import chromadb
from chromadb.config import Settings
from langchain_community.embeddings import OllamaEmbeddings
from langchain_community.vectorstores import Chroma
from app.core.config import settings
import os

# 向量数据库持久化路径
CHROMA_PERSIST_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "..", "chroma_db")

# 初始化嵌入模型（使用 Ollama 的 nomic-embed-text）
# ⚠️ 注意：这里模型名必须是你刚才 pull 的 nomic-embed-text
embeddings = OllamaEmbeddings(
    model="nomic-embed-text",
    base_url=settings.OLLAMA_BASE_URL
)

def get_vector_store():
    """获取向量数据库实例"""
    client = chromadb.PersistentClient(path=CHROMA_PERSIST_DIR)
    
    # 创建或获取集合
    collection = client.get_or_create_collection(
        name="medical_knowledge",
        metadata={"hnsw:space": "cosine"}  # 使用余弦相似度
    )
    
    # 包装成 LangChain 格式
    vectorstore = Chroma(
        client=client,
        collection_name="medical_knowledge",
        embedding_function=embeddings
    )
    return vectorstore

def add_documents_to_vectorstore(documents, metadatas, ids):
    """导入数据到向量库"""
    vectorstore = get_vector_store()
    vectorstore.add_texts(
        texts=documents,
        metadatas=metadatas,
        ids=ids
    )
    return True