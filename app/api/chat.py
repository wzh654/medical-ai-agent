# app/api/chat.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from app.db.session import get_db
from app.models.user import User, ChatHistory
from app.schemas.user import ChatMessageCreate, ChatMessageResponse, ChatHistoryResponse
from app.utils.security import get_current_user
from app.utils.vector_store import get_vector_store
from app.utils.llm import create_rag_chain, llm

router = APIRouter(prefix="/api/chat", tags=["聊天"])

# 免责声明模板
DISCLAIMER = "\n\n⚠️ 温馨提示：以上信息仅供参考，不能替代专业医生诊断。如有不适请及时就医。"

@router.post("/message", response_model=ChatMessageResponse)
def send_message(
    message: ChatMessageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """发送消息并获取 AI 回答（需要登录）"""
    
    # 1. 保存用户消息
    user_msg = ChatHistory(
        user_id=current_user.id,
        role="user",
        content=message.content
    )
    db.add(user_msg)
    db.commit()
    db.refresh(user_msg)
    
    # 2. 检索相关知识并生成回答
    try:
        vectorstore = get_vector_store()
        retriever = vectorstore.as_retriever(search_kwargs={"k": 2})
        rag_chain = create_rag_chain(retriever)
        ai_response = rag_chain.invoke(message.content)
        
        # 🔥 强制添加免责声明
        if not ai_response.endswith(DISCLAIMER.strip()):
            ai_response += DISCLAIMER
        
    except Exception as e:
        print(f"❌ RAG 错误：{e}")
        # 降级处理
        ai_response = "抱歉，系统繁忙，请稍后重试。" + DISCLAIMER
    
    # 3. 保存 AI 回答
    ai_msg = ChatHistory(
        user_id=current_user.id,
        role="assistant",
        content=ai_response
    )
    db.add(ai_msg)
    db.commit()
    db.refresh(ai_msg)
    
    return ai_msg

@router.get("/history", response_model=ChatHistoryResponse)
def get_chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取历史对话"""
    messages = db.query(ChatHistory).filter(
        ChatHistory.user_id == current_user.id
    ).order_by(ChatHistory.created_at.asc()).all()
    
    return {"messages": messages}

@router.delete("/history")
def clear_chat_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """清空历史记录"""
    db.query(ChatHistory).filter(
        ChatHistory.user_id == current_user.id
    ).delete()
    db.commit()
    return {"message": "历史记录已清空"}