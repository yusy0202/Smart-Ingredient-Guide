"""
数据库初始化和种子数据脚本
读取 data/raw_foods.json，插入MySQL数据库，并生成向量存入Chroma向量库
"""

import os
import sys
import json
import logging

from tqdm import tqdm
from dotenv import load_dotenv

# 将项目 backend 目录加入路径，以便导入 app 模块
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

# 加载 .env 文件
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "backend", ".env"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def load_raw_foods(json_path: str) -> list[dict]:
    """
    读取 raw_foods.json 文件
    :param json_path: JSON 文件路径
    :return: 食品数据列表
    """
    if not os.path.exists(json_path):
        logger.error(f"文件不存在: {json_path}")
        logger.info("请先运行 fetch_usda_data.py 获取食品数据")
        return []

    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    logger.info(f"从 {json_path} 读取了 {len(data)} 条食品数据")
    return data


def build_food_text(food_data: dict) -> str:
    """
    生成食品的文本描述，用于向量化
    拼接名称+品牌+分类+配料+营养信息
    :param food_data: 食品数据字典
    :return: 文本描述字符串
    """
    parts = []

    # 名称
    name = food_data.get("name", "")
    if name:
        parts.append(f"食品名称: {name}")

    # 品牌
    brand = food_data.get("brand", "")
    if brand:
        parts.append(f"品牌: {brand}")

    # 分类
    category = food_data.get("category", "")
    if category:
        parts.append(f"分类: {category}")

    # 配料表
    ingredients = food_data.get("ingredients", "")
    if ingredients:
        parts.append(f"配料: {ingredients}")

    # 过敏原
    allergens = food_data.get("allergens", [])
    if allergens:
        parts.append(f"过敏原: {', '.join(allergens)}")

    # 营养信息
    nutrients = food_data.get("nutrients", {})
    nutrition_parts = []
    if nutrients.get("calories") is not None:
        nutrition_parts.append(f"热量{nutrients['calories']}kcal")
    if nutrients.get("protein") is not None:
        nutrition_parts.append(f"蛋白质{nutrients['protein']}g")
    if nutrients.get("fat") is not None:
        nutrition_parts.append(f"脂肪{nutrients['fat']}g")
    if nutrients.get("carbohydrates") is not None:
        nutrition_parts.append(f"碳水化合物{nutrients['carbohydrates']}g")
    if nutrients.get("fiber") is not None:
        nutrition_parts.append(f"膳食纤维{nutrients['fiber']}g")
    if nutrients.get("sugar") is not None:
        nutrition_parts.append(f"糖{nutrients['sugar']}g")
    if nutrients.get("sodium") is not None:
        nutrition_parts.append(f"钠{nutrients['sodium']}mg")
    if nutrition_parts:
        parts.append(f"营养成分: {', '.join(nutrition_parts)}")

    return " | ".join(parts)


def init_database():
    """
    初始化数据库：创建所有表
    """
    from app.database import engine, Base
    from app.models import User, UserHealthProfile, Food, FoodNutrition

    logger.info("正在创建数据库表...")
    Base.metadata.create_all(bind=engine)
    logger.info("数据库表创建完成")


def seed_foods(foods_data: list[dict]) -> list[tuple[int, str]]:
    """
    将食品数据插入数据库
    :param foods_data: 食品数据列表
    :return: [(food_id, text_description), ...] 列表，用于后续向量化
    """
    from app.database import SessionLocal
    from app.models import Food, FoodNutrition

    results = []

    with SessionLocal() as session:
        for food_data in tqdm(foods_data, desc="插入食品数据"):
            # 生成文本描述
            text = build_food_text(food_data)

            # 检查是否已存在（按 fdc_id 或名称去重）
            existing = session.query(Food).filter(
                Food.name == food_data.get("name", "")
            ).first()

            if existing:
                # 已存在则跳过，但记录id用于向量化
                results.append((existing.id, text))
                continue

            # 创建食品记录
            food = Food(
                name=food_data.get("name", ""),
                brand=food_data.get("brand", ""),
                category=food_data.get("category", ""),
                ingredients=food_data.get("ingredients", ""),
                allergens=food_data.get("allergens", []),
                description=text,
                is_active=True,
            )
            session.add(food)
            session.flush()  # 获取 food.id

            # 创建营养记录
            nutrients = food_data.get("nutrients", {})
            nutrition = FoodNutrition(
                food_id=food.id,
                calories=nutrients.get("calories"),
                protein=nutrients.get("protein"),
                fat=nutrients.get("fat"),
                carbohydrates=nutrients.get("carbohydrates"),
                fiber=nutrients.get("fiber"),
                sugar=nutrients.get("sugar"),
                sodium=nutrients.get("sodium"),
                serving_size=food_data.get("serving_size"),
                serving_unit=food_data.get("serving_unit"),
            )
            session.add(nutrition)

            results.append((food.id, text))

        session.commit()

    logger.info(f"食品数据插入完成，共 {len(results)} 条")
    return results


def vectorize_foods(food_text_pairs: list[tuple[int, str]], batch_size: int = 20) -> None:
    """
    将食品文本描述向量化并存入 Chroma 向量库
    :param food_text_pairs: [(food_id, text), ...] 列表
    :param batch_size: 每批处理的数量
    """
    from app.services.embedding_service import EmbeddingService
    from app.services.vector_service import VectorService

    embedding_svc = EmbeddingService()
    vector_svc = VectorService()

    logger.info(f"开始向量化 {len(food_text_pairs)} 条食品数据...")

    # 分批处理，避免内存溢出
    for i in tqdm(range(0, len(food_text_pairs), batch_size), desc="向量化食品数据"):
        batch = food_text_pairs[i:i + batch_size]
        food_ids = [pair[0] for pair in batch]
        texts = [pair[1] for pair in batch]

        # 生成文本向量
        embeddings = embedding_svc.get_embeddings(texts)

        # 准备元数据
        metadatas = []
        for food_id, text in batch:
            metadatas.append({"food_id": food_id})

        # 存入 Chroma
        vector_svc.add_foods_batch(
            food_ids=food_ids,
            texts=texts,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    logger.info(f"向量化完成，共处理 {len(food_text_pairs)} 条")


def main():
    """主函数：读取数据 -> 创建表 -> 插入数据 -> 向量化"""
    # 1. 读取 raw_foods.json
    json_path = os.path.join(os.path.dirname(__file__), "..", "data", "raw_foods.json")
    foods_data = load_raw_foods(json_path)
    if not foods_data:
        return

    # 2. 初始化数据库表
    init_database()

    # 3. 插入食品数据
    food_text_pairs = seed_foods(foods_data)
    if not food_text_pairs:
        logger.warning("没有食品数据需要向量化")
        return

    # 4. 向量化并存入 Chroma
    vectorize_foods(food_text_pairs)

    logger.info("数据库种子数据初始化完成！")


if __name__ == "__main__":
    main()
