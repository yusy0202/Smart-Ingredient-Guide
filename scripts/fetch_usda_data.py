"""
USDA FoodData Central API 食品数据获取脚本
从 USDA FDC API 搜索和获取食品数据，提取营养信息和过敏原，保存为JSON文件
"""

import os
import sys
import json
import time
import logging
from typing import Optional

import httpx
from dotenv import load_dotenv

# 将项目 backend 目录加入路径，以便加载环境变量
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

# 加载 .env 文件
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "backend", ".env"))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

# USDA FDC API 基础地址
USDA_API_BASE = "https://api.nal.usda.gov/fdc/v1"

# 常见过敏原关键词映射
ALLERGEN_KEYWORDS = {
    "milk": ["milk", "cream", "butter", "cheese", "whey", "casein", "lactose", "yogurt", "乳", "奶", "奶油", "黄油", "奶酪", "乳清"],
    "eggs": ["egg", "albumin", "mayonnaise", "蛋", "蛋黄", "蛋白", "蛋黄酱"],
    "fish": ["fish", "cod", "salmon", "tuna", "anchovy", "鱼", "鲑鱼", "金枪鱼", "鳕鱼"],
    "shellfish": ["shrimp", "crab", "lobster", "oyster", "clam", "mussel", "虾", "蟹", "龙虾", "牡蛎", "贝"],
    "tree_nuts": ["almond", "cashew", "walnut", "pecan", "pistachio", "hazelnut", "macadamia",
                  "杏仁", "腰果", "核桃", "开心果", "榛子", "夏威夷果"],
    "peanuts": ["peanut", "花生"],
    "wheat": ["wheat", "flour", "gluten", "bread", "pasta", "noodle", "麦", "面粉", "面筋", "面包", "面条"],
    "soybeans": ["soy", "soybean", "tofu", "tempeh", "edamame", "大豆", "豆", "豆腐", "酱油"],
}

# USDA 营养素编号映射（对应 FoodData Central 中的 nutrient id）
NUTRIENT_IDS = {
    "calories": 1008,        # Energy (kcal)
    "protein": 1003,         # Protein (g)
    "fat": 1004,             # Total lipid (fat) (g)
    "carbohydrates": 1005,   # Carbohydrate (g)
    "fiber": 1079,           # Fiber, total dietary (g)
    "sugar": 2000,           # Sugars, total including NLEA (g)
    "sodium": 1093,          # Sodium (mg)
}


def get_api_key() -> str:
    """获取 USDA API Key"""
    api_key = os.getenv("USDA_API_KEY", "").strip()
    if not api_key:
        logger.error("未设置 USDA_API_KEY 环境变量，请先在 .env 文件中配置")
        sys.exit(1)
    return api_key


def search_foods(
    client: httpx.Client,
    api_key: str,
    query: str = "*",
    page_size: int = 50,
    page_number: int = 1,
) -> dict:
    """
    按关键词搜索食品
    :param client: httpx 客户端
    :param api_key: USDA API Key
    :param query: 搜索关键词，* 表示获取所有
    :param page_size: 每页数量（最大200）
    :param page_number: 页码
    :return: 搜索结果字典
    """
    url = f"{USDA_API_BASE}/foods/search"
    params = {
        "api_key": api_key,
        "query": query,
        "pageSize": min(page_size, 200),
        "pageNumber": page_number,
        "dataType": ["Foundation", "SR Legacy", "Branded"],
    }
    try:
        response = client.get(url, params=params, timeout=30.0)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        logger.error(f"搜索食品失败: query={query}, page={page_number}, error={e}")
        return {}


def get_food_detail(
    client: httpx.Client,
    api_key: str,
    fdc_id: int,
) -> dict:
    """
    获取食品详情
    :param client: httpx 客户端
    :param api_key: USDA API Key
    :param fdc_id: FoodData Central ID
    :return: 食品详情字典
    """
    url = f"{USDA_API_BASE}/food/{fdc_id}"
    params = {"api_key": api_key}
    try:
        response = client.get(url, params=params, timeout=30.0)
        response.raise_for_status()
        return response.json()
    except httpx.HTTPError as e:
        logger.error(f"获取食品详情失败: fdcId={fdc_id}, error={e}")
        return {}


def extract_nutrients(food_detail: dict) -> dict:
    """
    从食品详情中提取营养信息
    :param food_detail: USDA 食品详情字典
    :return: 营养信息字典
    """
    nutrients = {}
    food_nutrients = food_detail.get("foodNutrients", [])

    for nutrient in food_nutrients:
        nutrient_id = nutrient.get("nutrientNumber")
        # 尝试通过 nutrientNumber 或 nutrient id 匹配
        nutrient_info = nutrient.get("nutrient", {})
        n_id = nutrient_info.get("id")

        amount = nutrient.get("amount")

        # 匹配目标营养素
        for name, target_id in NUTRIENT_IDS.items():
            if str(nutrient_id) == str(target_id) or n_id == target_id:
                nutrients[name] = amount
                break

    return nutrients


def extract_allergens(ingredients_text: str) -> list[str]:
    """
    从配料表中提取过敏原信息
    :param ingredients_text: 配料表文本
    :return: 过敏原标签列表
    """
    if not ingredients_text:
        return []

    text_lower = ingredients_text.lower()
    found_allergens = []

    for allergen, keywords in ALLERGEN_KEYWORDS.items():
        for keyword in keywords:
            if keyword in text_lower:
                found_allergens.append(allergen)
                break

    return found_allergens


def parse_food_detail(food_detail: dict) -> Optional[dict]:
    """
    解析食品详情，提取结构化数据
    :param food_detail: USDA 食品详情字典
    :return: 结构化食品数据
    """
    if not food_detail:
        return None

    fdc_id = food_detail.get("fdcId")
    description = food_detail.get("description", "")
    if not description:
        return None

    # 提取品牌信息
    brand_owner = food_detail.get("brandOwner") or food_detail.get("brandName") or ""

    # 提取分类信息
    food_category = food_detail.get("foodCategory") or ""
    if isinstance(food_category, dict):
        food_category = food_category.get("description", "")

    # 提取配料表
    ingredients_text = food_detail.get("ingredients") or ""
    if isinstance(ingredients_text, dict):
        ingredients_text = ingredients_text.get("description", "")

    # 提取过敏原
    allergens = extract_allergens(ingredients_text)

    # 提取营养成分
    nutrients = extract_nutrients(food_detail)

    # 提取份量信息
    serving_size = food_detail.get("servingSize")
    serving_unit = food_detail.get("servingSizeUnit")

    return {
        "fdc_id": fdc_id,
        "name": description,
        "brand": brand_owner,
        "category": food_category,
        "ingredients": ingredients_text,
        "allergens": allergens,
        "nutrients": {
            "calories": nutrients.get("calories"),
            "protein": nutrients.get("protein"),
            "fat": nutrients.get("fat"),
            "carbohydrates": nutrients.get("carbohydrates"),
            "fiber": nutrients.get("fiber"),
            "sugar": nutrients.get("sugar"),
            "sodium": nutrients.get("sodium"),
        },
        "serving_size": serving_size,
        "serving_unit": serving_unit,
    }


def fetch_batch(
    api_key: str,
    total_count: int = 500,
    page_size: int = 50,
) -> list[dict]:
    """
    批量获取食品数据
    :param api_key: USDA API Key
    :param total_count: 目标获取数量
    :param page_size: 每页数量
    :return: 食品数据列表
    """
    all_foods = []
    total_fetched = 0

    # 搜索关键词列表，覆盖常见食品类别
    search_queries = [
        "bread", "milk", "cheese", "yogurt", "cereal",
        "chicken", "beef", "fish", "rice", "pasta",
        "fruit", "vegetable", "snack", "cookie", "juice",
        "nuts", "soup", "sauce", "butter", "egg",
    ]

    with httpx.Client() as client:
        for query in search_queries:
            if total_fetched >= total_count:
                break

            logger.info(f"搜索关键词: {query}, 已获取: {total_fetched}/{total_count}")

            # 搜索食品列表
            search_result = search_foods(client, api_key, query=query, page_size=page_size)
            if not search_result:
                continue

            foods = search_result.get("foods", [])
            if not foods:
                continue

            for food_item in foods:
                if total_fetched >= total_count:
                    break

                fdc_id = food_item.get("fdcId")
                if not fdc_id:
                    continue

                # 获取食品详情
                detail = get_food_detail(client, api_key, fdc_id)
                parsed = parse_food_detail(detail)

                if parsed:
                    all_foods.append(parsed)
                    total_fetched += 1

                    if total_fetched % 10 == 0:
                        logger.info(f"已获取 {total_fetched}/{total_count} 条食品数据")

                # 请求间隔，避免触发API限流
                time.sleep(0.3)

    return all_foods


def save_to_json(data: list[dict], output_path: str) -> None:
    """
    将数据保存为JSON文件
    :param data: 食品数据列表
    :param output_path: 输出文件路径
    """
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    logger.info(f"数据已保存到 {output_path}, 共 {len(data)} 条记录")


def main():
    """主函数：获取USDA食品数据并保存"""
    api_key = get_api_key()
    logger.info("开始从 USDA FoodData Central 获取食品数据...")

    # 获取500条食品数据
    foods = fetch_batch(api_key, total_count=500, page_size=50)

    if not foods:
        logger.warning("未获取到任何食品数据")
        return

    # 保存到 data/raw_foods.json
    output_path = os.path.join(os.path.dirname(__file__), "..", "data", "raw_foods.json")
    save_to_json(foods, output_path)

    logger.info(f"完成！共获取 {len(foods)} 条食品数据")


if __name__ == "__main__":
    main()
