"""
向量库服务模块
使用 ChromaDB 进行食品向量的存储与检索
"""

import logging
from typing import Optional

import chromadb

from app.config import settings

logger = logging.getLogger(__name__)

# ChromaDB 集合名称
COLLECTION_NAME = "food_embeddings"


class VectorService:
    """ChromaDB 向量库操作服务"""

    def __init__(self):
        """初始化 ChromaDB 客户端和集合"""
        try:
            self.client = chromadb.HttpClient(
                host=settings.CHROMA_HOST,
                port=settings.CHROMA_PORT,
            )
            # 获取或创建食品向量集合
            self.collection = self.client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )
        except Exception as e:
            logger.error(f"ChromaDB 连接失败: {e}")
            # 降级为内存客户端（开发环境）
            self.client = chromadb.Client()
            self.collection = self.client.get_or_create_collection(
                name=COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )

    def add_food(
        self,
        food_id: int,
        text: str,
        embedding: list[float],
        metadata: Optional[dict] = None,
    ) -> bool:
        """
        添加食品向量到向量库
        :param food_id: 食品ID
        :param text: 用于生成向量的原始文本
        :param embedding: 文本向量
        :param metadata: 附加元数据（名称、品牌、分类等）
        :return: 是否添加成功
        """
        try:
            meta = metadata or {}
            self.collection.upsert(
                ids=[str(food_id)],
                documents=[text],
                embeddings=[embedding],
                metadatas=[meta],
            )
            logger.info(f"食品向量添加成功: food_id={food_id}")
            return True
        except Exception as e:
            logger.error(f"食品向量添加失败: food_id={food_id}, error={e}")
            return False

    def add_foods_batch(
        self,
        food_ids: list[int],
        texts: list[str],
        embeddings: list[list[float]],
        metadatas: Optional[list[dict]] = None,
    ) -> bool:
        """
        批量添加食品向量
        :param food_ids: 食品ID列表
        :param texts: 文本列表
        :param embeddings: 向量列表
        :param metadatas: 元数据列表
        :return: 是否添加成功
        """
        try:
            ids = [str(fid) for fid in food_ids]
            meta = metadatas if metadatas else [{} for _ in food_ids]
            self.collection.upsert(
                ids=ids,
                documents=texts,
                embeddings=embeddings,
                metadatas=meta,
            )
            logger.info(f"批量添加食品向量成功: count={len(food_ids)}")
            return True
        except Exception as e:
            logger.error(f"批量添加食品向量失败: error={e}")
            return False

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 20,
    ) -> list[dict]:
        """
        向量相似度搜索
        :param query_embedding: 查询向量
        :param top_k: 返回最相似的top_k个结果
        :return: 搜索结果列表，每项包含 id, distance, metadata, document
        """
        try:
            # 确保top_k不超过集合中的文档数量
            count = self.collection.count()
            if count == 0:
                logger.warning("向量库为空，无法搜索")
                return []

            actual_k = min(top_k, count)
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=actual_k,
                include=["documents", "metadatas", "distances"],
            )

            # 解析结果
            search_results = []
            if results and results["ids"] and results["ids"][0]:
                for i, doc_id in enumerate(results["ids"][0]):
                    # cosine空间下distance=1-similarity，转换回相似度分数
                    distance = results["distances"][0][i] if results["distances"] else 0
                    score = 1.0 - distance  # 相似度分数
                    search_results.append({
                        "food_id": int(doc_id),
                        "score": round(score, 4),
                        "document": results["documents"][0][i] if results["documents"] else "",
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                    })

            return search_results
        except Exception as e:
            logger.error(f"向量搜索失败: {e}")
            return []

    def delete_food(self, food_id: int) -> bool:
        """
        从向量库中删除指定食品的向量
        :param food_id: 食品ID
        :return: 是否删除成功
        """
        try:
            self.collection.delete(ids=[str(food_id)])
            logger.info(f"食品向量删除成功: food_id={food_id}")
            return True
        except Exception as e:
            logger.error(f"食品向量删除失败: food_id={food_id}, error={e}")
            return False

    def get_food(self, food_id: int) -> Optional[dict]:
        """
        获取指定食品的向量信息
        :param food_id: 食品ID
        :return: 食品向量信息字典，不存在返回None
        """
        try:
            result = self.collection.get(
                ids=[str(food_id)],
                include=["documents", "metadatas", "embeddings"],
            )
            if result and result["ids"]:
                return {
                    "food_id": int(result["ids"][0]),
                    "document": result["documents"][0] if result["documents"] else "",
                    "metadata": result["metadatas"][0] if result["metadatas"] else {},
                    "embedding": result["embeddings"][0] if result["embeddings"] else [],
                }
            return None
        except Exception as e:
            logger.error(f"获取食品向量失败: food_id={food_id}, error={e}")
            return None
