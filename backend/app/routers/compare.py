"""
食品对比路由模块
支持多食品营养成分对比及AI分析建议
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Food, FoodNutrition
from app.schemas import (
    ResponseBase, CompareRequest, CompareResponse,
    CompareItem, FoodNutritionOut,
)
from app.services.rag_service import RAGService

router = APIRouter()


@router.post("", response_model=ResponseBase, summary="食品对比")
def compare_foods(body: CompareRequest, db: Session = Depends(get_db)):
    """
    食品对比接口
    接收食品ID列表，返回对比数据及LLM生成的分析建议
    """
    # 查询所有指定食品
    foods = db.query(Food).filter(
        Food.id.in_(body.food_ids),
        Food.is_active == True,
    ).all()

    if len(foods) != len(body.food_ids):
        found_ids = {f.id for f in foods}
        missing_ids = set(body.food_ids) - found_ids
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"以下食品不存在: {missing_ids}",
        )

    # 构建对比项列表
    compare_items = []
    foods_data_for_ai = []
    for food in foods:
        nutrition_out = None
        if food.nutrition:
            nutrition_out = FoodNutritionOut.model_validate(food.nutrition)

        compare_items.append(CompareItem(
            food_id=food.id,
            name=food.name,
            brand=food.brand,
            nutrition=nutrition_out,
        ))

        # 为AI分析准备数据
        food_dict = {
            "food_id": food.id,
            "name": food.name,
            "brand": food.brand,
            "category": food.category,
            "ingredients": food.ingredients,
        }
        if food.nutrition:
            food_dict["nutrition"] = {
                "calories": food.nutrition.calories,
                "protein": food.nutrition.protein,
                "fat": food.nutrition.fat,
                "carbohydrates": food.nutrition.carbohydrates,
                "fiber": food.nutrition.fiber,
                "sugar": food.nutrition.sugar,
                "sodium": food.nutrition.sodium,
                "serving_size": food.nutrition.serving_size,
                "serving_unit": food.nutrition.serving_unit,
            }
        foods_data_for_ai.append(food_dict)

    # 调用RAG服务生成对比分析
    rag_service = RAGService()
    analysis = rag_service.generate_compare_analysis(foods_data=foods_data_for_ai)

    result = CompareResponse(
        items=compare_items,
        analysis=analysis,
    )

    return ResponseBase(data=result.model_dump())
