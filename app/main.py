# app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.db.session import engine
from app.models.user import Base
from app.api import auth, chat
import os

# 🔥 获取项目根目录的绝对路径
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STATIC_DIR = os.path.join(BASE_DIR, "static")

print(f"🔍 BASE_DIR: {BASE_DIR}")
print(f"🔍 STATIC_DIR: {STATIC_DIR}")
print(f"🔍 STATIC_DIR 是否存在: {os.path.exists(STATIC_DIR)}")

# 创建数据库表
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Medical AI Agent", version="1.0.0")

# 配置跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 🔥 使用绝对路径挂载静态文件
if os.path.exists(STATIC_DIR):
    print(f"✅ 静态文件目录已找到：{STATIC_DIR}")
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
else:
    print(f"⚠️  警告：静态文件目录不存在：{STATIC_DIR}")

# 注册路由
app.include_router(auth.router)
app.include_router(chat.router)

# 首页路由 - 使用绝对路径
@app.get("/")
async def read_root():
    index_path = os.path.join(STATIC_DIR, "index.html")
    print(f"🔍 请求 index.html，路径：{index_path}")
    print(f"🔍 index.html 是否存在：{os.path.exists(index_path)}")
    
    if os.path.exists(index_path):
        return FileResponse(index_path)
    else:
        return {
            "error": "Frontend not found", 
            "path": index_path,
            "STATIC_DIR": STATIC_DIR,
            "BASE_DIR": BASE_DIR
        }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}