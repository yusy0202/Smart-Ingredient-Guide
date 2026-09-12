"""
Embedding 向量生成服务模块
调用外部 Embedding API 将文本转换为向量表示
"""

import logging
import hashlib

import httpx
import numpy as np

from app.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """文本向量生成服务"""

    def __init__(self):
        self.api_base = settings.EMBEDDING_API_BASE.rstrip("/")
        self.model = settings.EMBEDDING_MODEL
        # 向量维度，bge-m3 默认输出 1024 维
        self.dimension = 1024

    def _fallback_embedding(self, text: str) -> list[float]:
        """API不可用时，基于文本hash生成确定性伪随机向量"""
        seed = int(hashlib.md5(text.encode("utf-8")).hexdigest(), 16)
        rng = np.random.RandomState(seed % (2**31))
        vec = rng.randn(self.dimension).astype(np.float32)
        # 归一化
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec.tolist()

    def get_embedding(self, text: str) -> list[float]:
        """
        获取单条文本的向量表示
        :param text: 输入文本
        :return: 浮点数列表形式的向量
        """
        try:
            with httpx.Client(timeout=5.0) as client:
                response = client.post(
                    f"{self.api_base}/embeddings",
                    json={
                        "model": self.model,
                        "input": text,
                    },
                )
                response.raise_for_status()
                data = response.json()
                embedding = data["data"][0]["embedding"]
                return embedding
        except httpx.HTTPError as e:
            logger.debug(f"Embedding API 不可用，使用本地伪向量: {e}")
            return self._fallback_embedding(text)
        except (KeyError, IndexError) as e:
            logger.debug(f"Embedding API 返回数据解析失败，使用本地伪向量: {e}")
            return self._fallback_embedding(text)

    def get_embeddings(self, texts: list[str]) -> list[list[float]]:
        """
        批量获取文本向量表示
        :param texts: 输入文本列表
        :return: 向量列表
        """
        if not texts:
            return []

        try:
            with httpx.Client(timeout=10.0) as client:
                response = client.post(
                    f"{self.api_base}/embeddings",
                    json={
                        "model": self.model,
                        "input": texts,
                    },
                )
                response.raise_for_status()
                data = response.json()
                embeddings = [item["embedding"] for item in data["data"]]
                return embeddings
        except httpx.HTTPError as e:
            logger.debug(f"批量Embedding调用失败，使用本地伪向量: {e}")
            return [self._fallback_embedding(t) for t in texts]
        except (KeyError, IndexError) as e:
            logger.debug(f"批量Embedding数据解析失败，使用本地伪向量: {e}")
            return [self._fallback_embedding(t) for t in texts]

    @staticmethod
    def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
        """
        计算两个向量的余弦相似度
        :param vec_a: 向量A
        :param vec_b: 向量B
        :return: 余弦相似度值 [-1, 1]
        """
        a = np.array(vec_a)
        b = np.array(vec_b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(np.dot(a, b) / (norm_a * norm_b))
