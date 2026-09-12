"""
Chroma 向量库初始化脚本
创建或连接 Chroma 集合 "foods"，配置 cosine 距离度量，验证连接和基本操作
"""

import os
import sys
import logging

from dotenv import load_dotenv

# 将项目 backend 目录加入路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

# 加载 .env 文件
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "backend", ".env"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# 集合名称（与项目 vector_service 中保持一致）
COLLECTION_NAME = "food_embeddings"


def init_chroma():
    """
    初始化 Chroma 向量库
    - 创建或连接集合 "food_embeddings"
    - 配置 cosine 距离度量
    - 验证连接和基本操作
    """
    import chromadb
    from app.config import settings

    logger.info("正在连接 ChromaDB...")
    logger.info(f"ChromaDB 地址: {settings.CHROMA_HOST}:{settings.CHROMA_PORT}")

    try:
        # 尝试连接远程 ChromaDB 服务
        client = chromadb.HttpClient(
            host=settings.CHROMA_HOST,
            port=settings.CHROMA_PORT,
        )
        # 测试连接：获取心跳
        heartbeat = client.heartbeat()
        logger.info(f"ChromaDB 连接成功，心跳: {heartbeat}")
    except Exception as e:
        logger.warning(f"远程 ChromaDB 连接失败: {e}")
        logger.info("降级为内存客户端（数据不会持久化）...")
        client = chromadb.Client()

    # 创建或获取集合，使用 cosine 距离度量
    logger.info(f"正在创建/连接集合 '{COLLECTION_NAME}'（cosine 距离度量）...")
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    # 验证集合信息
    count = collection.count()
    logger.info(f"集合 '{COLLECTION_NAME}' 当前包含 {count} 条记录")

    # 验证基本操作：添加一条测试数据
    test_id = "test_init_001"
    test_text = "初始化测试：这是一个测试食品条目"
    test_embedding = [0.1] * 1024  # bge-m3 默认 1024 维
    test_metadata = {"food_id": 0, "test": True}

    try:
        collection.upsert(
            ids=[test_id],
            documents=[test_text],
            embeddings=[test_embedding],
            metadatas=[test_metadata],
        )
        logger.info("测试数据写入成功")
    except Exception as e:
        logger.error(f"测试数据写入失败: {e}")
        return None

    # 验证读取
    try:
        result = collection.get(
            ids=[test_id],
            include=["documents", "metadatas"],
        )
        if result and result["ids"]:
            doc = result["documents"][0] if result["documents"] else ""
            logger.info(f"测试数据读取成功，文档内容: {doc[:50]}...")
        else:
            logger.warning("测试数据读取返回空结果")
    except Exception as e:
        logger.error(f"测试数据读取失败: {e}")
        return None

    # 验证查询（使用向量搜索）
    try:
        query_result = collection.query(
            query_embeddings=[test_embedding],
            n_results=1,
            include=["documents", "metadatas", "distances"],
        )
        if query_result and query_result["ids"] and query_result["ids"][0]:
            distance = query_result["distances"][0][0] if query_result["distances"] else None
            logger.info(f"测试查询成功，距离: {distance}")
        else:
            logger.warning("测试查询返回空结果")
    except Exception as e:
        logger.error(f"测试查询失败: {e}")
        return None

    # 清理测试数据
    try:
        collection.delete(ids=[test_id])
        logger.info("测试数据已清理")
    except Exception as e:
        logger.warning(f"测试数据清理失败: {e}")

    # 最终状态
    final_count = collection.count()
    logger.info(f"集合 '{COLLECTION_NAME}' 最终包含 {final_count} 条记录")
    logger.info("Chroma 向量库初始化验证完成！")

    return collection


def main():
    """主函数：初始化并验证 Chroma 向量库"""
    collection = init_chroma()
    if collection is None:
        logger.error("Chroma 向量库初始化失败！")
        sys.exit(1)
    logger.info("Chroma 向量库初始化成功！")


if __name__ == "__main__":
    main()
