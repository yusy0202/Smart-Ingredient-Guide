"""
搜索路由模块
包含语义搜索和多维度筛选功能
"""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Food, FoodNutrition
from app.schemas import ResponseBase, SearchRequest, SearchResponse, FilterRequest
from app.services.embedding_service import EmbeddingService
from app.services.vector_service import VectorService
from app.services.rag_service import RAGService

router = APIRouter()


@router.post("/semantic", response_model=ResponseBase, summary="语义搜索")
def semantic_search(body: SearchRequest, db: Session = Depends(get_db)):
    """
    语义搜索接口
    接收自然语言查询，通过向量检索返回相关食品
    """
    rag_service = RAGService()

    # 使用RAG服务进行语义检索
    results = rag_service.search_and_generate(
        query=body.query,
        top_k=body.top_k,
    )

    # 根据检索结果中的food_id从数据库补充详细信息
    search_items = []
    for item in results:
        food = db.query(Food).filter(Food.id == item["food_id"]).first()
        if food:
            food_data = {
                "id": food.id,
                "name": food.name,
                "brand": food.brand,
                "category": food.category,
                "score": item.get("score", 0.0),
                "highlight": item.get("highlight", None),
            }
            # 附加营养数据
            if food.nutrition:
                food_data["calories"] = food.nutrition.calories
                food_data["protein"] = food.nutrition.protein
                food_data["fat"] = food.nutrition.fat
                food_data["carbohydrates"] = food.nutrition.carbohydrates
            search_items.append(food_data)

    return ResponseBase(data={
        "query": body.query,
        "items": search_items,
        "total": len(search_items),
    })


@router.post("/filter", response_model=ResponseBase, summary="多维度筛选")
def filter_foods(body: FilterRequest, db: Session = Depends(get_db)):
    """
    多维度筛选接口
    按热量、蛋白质、脂肪、碳水、过敏原等条件过滤食品
    """
    # 基础查询：只查上架食品
    query = db.query(Food).join(
        FoodNutrition, Food.id == FoodNutrition.food_id, isouter=True
    ).filter(Food.is_active == True)

    # 关键词筛选
    if body.keyword:
        query = query.filter(
            (Food.name.contains(body.keyword)) | (Food.brand.contains(body.keyword))
        )

    # 分类筛选
    if body.category:
        query = query.filter(Food.category == body.category)

    # 热量范围筛选
    if body.calories_min is not None:
        query = query.filter(FoodNutrition.calories >= body.calories_min)
    if body.calories_max is not None:
        query = query.filter(FoodNutrition.calories <= body.calories_max)

    # 蛋白质范围筛选
    if body.protein_min is not None:
        query = query.filter(FoodNutrition.protein >= body.protein_min)
    if body.protein_max is not None:
        query = query.filter(FoodNutrition.protein <= body.protein_max)

    # 脂肪范围筛选
    if body.fat_min is not None:
        query = query.filter(FoodNutrition.fat >= body.fat_min)
    if body.fat_max is not None:
        query = query.filter(FoodNutrition.fat <= body.fat_max)

    # 碳水范围筛选
    if body.carbs_min is not None:
        query = query.filter(FoodNutrition.carbohydrates >= body.carbs_min)
    if body.carbs_max is not None:
        query = query.filter(FoodNutrition.carbohydrates <= body.carbs_max)

    # 排除含指定过敏原的食品
    if body.exclude_allergens:
        for allergen in body.exclude_allergens:
            query = query.filter(
                Food.allergens.contains(allergen) == False
            )

    # 计算总数
    total = query.count()

    # 分页
    offset = (body.page - 1) * body.page_size
    foods = query.order_by(Food.id.desc()).offset(offset).limit(body.page_size).all()

    from app.schemas import FoodOut
    items = []
    for f in foods:
        item = FoodOut.model_validate(f).model_dump()
        if f.nutrition:
            item["calories"] = f.nutrition.calories
            item["protein"] = f.nutrition.protein
            item["fat"] = f.nutrition.fat
            item["carbohydrates"] = f.nutrition.carbohydrates
            item["fiber"] = f.nutrition.fiber
            item["sugar"] = f.nutrition.sugar
            item["sodium"] = f.nutrition.sodium
            item["serving_size"] = f.nutrition.serving_size
            item["serving_unit"] = f.nutrition.serving_unit
        items.append(item)

    return ResponseBase(data={
        "items": items,
        "total": total,
        "page": body.page,
        "page_size": body.page_size,
        "total_pages": (total + body.page_size - 1) // body.page_size if total > 0 else 0,
    })
