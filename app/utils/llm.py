# app/utils/llm.py
from langchain_community.chat_models import ChatOllama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from app.core.config import settings

# 初始化聊天模型
llm = ChatOllama(
    model=settings.OLLAMA_MODEL,  # qwen2:0.5b
    base_url=settings.OLLAMA_BASE_URL,
    temperature=0.1,  # 低温，减少随机性
)

# 🔥 医疗专用严谨提示词
MEDICAL_RAG_PROMPT = """
你是一个专业的医疗助手。请严格根据提供的【参考知识】回答用户问题。

【参考知识】
{context}

【用户问题】
{question}

【回答规则】
1. **严格基于知识**：只能使用【参考知识】中的信息。如果知识中没有答案，必须说"抱歉，我的知识库中没有相关信息"。
2. **禁止编造**：不要猜测、不要编造药品名称、剂量或治疗方案。
3. **专业易懂**：使用专业术语但要解释清楚。
4. **强制免责声明**：无论回答什么，必须在末尾添加："⚠️ 温馨提示：以上信息仅供参考，不能替代专业医生诊断。如有不适请及时就医。"
5. **紧急情况提示**：如果用户描述的症状严重（如昏迷、大出血、剧烈胸痛），必须建议"请立即拨打 120 或前往急诊"。

【回答格式】
直接回答问题，不要说"根据参考知识"这类废话。

【你的回答】
"""

def create_rag_chain(retriever):
    """创建 RAG 问答链"""
    prompt = ChatPromptTemplate.from_template(MEDICAL_RAG_PROMPT)
    
    rag_chain = (
        {"context": retriever, "question": RunnablePassthrough()}
        | prompt
        | llm
        | StrOutputParser()
    )
    
    return rag_chain