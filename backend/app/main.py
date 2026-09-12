"""
FastAPI 应用入口模块
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.database import engine, Base
from app.routers import users, foods, search, ai, compare, cart, orders


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期：启动时创建数据库表"""
    # 启动时自动创建所有表（开发环境使用，生产环境建议用 Alembic 迁移）
    Base.metadata.create_all(bind=engine)
    yield
    # 关闭时清理资源
    engine.dispose()


# 创建 FastAPI 应用实例
app = FastAPI(
    title="食品成分智能筛选与导购平台",
    description="基于RAG向量检索与大模型的食品成分智能筛选与导购平台后端API",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS 中间件（开发环境允许所有来源）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件目录（食品图片等）
import os
static_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "static")
if os.path.isdir(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# 注册路由
app.include_router(users, prefix="/api/v1/users", tags=["用户管理"])
app.include_router(foods, prefix="/api/v1/foods", tags=["食品管理"])
app.include_router(search, prefix="/api/v1/search", tags=["搜索"])
app.include_router(ai, prefix="/api/v1/ai", tags=["AI智能分析"])
app.include_router(compare, prefix="/api/v1/compare", tags=["食品对比"])
app.include_router(cart)
app.include_router(orders)


@app.get("/", tags=["健康检查"])
def root():
    """根路径健康检查"""
    return {"code": 200, "message": "服务运行中", "data": {"service": "食品成分智能筛选与导购平台"}}
