# app/schemas/user.py
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional, List

# ========== 用户相关 ==========
class UserCreate(BaseModel):
    """注册请求"""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=6)

class UserLogin(BaseModel):
    """登录请求"""
    username: str
    password: str

class UserResponse(BaseModel):
    """用户信息响应（不包含密码）"""
    id: int
    username: str
    email: str
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True  # 允许从 ORM 模型转换

# ========== JWT 令牌 ==========
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    """JWT 解析后的数据"""
    username: Optional[str] = None

# ========== 聊天记录 ==========
class ChatMessageCreate(BaseModel):
    """发送消息请求"""
    content: str = Field(..., min_length=1, max_length=2000)

class ChatMessageResponse(BaseModel):
    """单条消息响应"""
    id: int
    role: str
    content: str
    created_at: datetime
    
    class Config:
        from_attributes = True

class ChatHistoryResponse(BaseModel):
    """历史对话列表响应"""
    messages: List[ChatMessageResponse]