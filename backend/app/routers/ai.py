"""
AI 智能分析路由模块
包含AI营养解读和个性化推荐功能
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Food, User
from app.schemas import (
    ResponseBase, NutritionAnalysisRequest, NutritionAnalysisResponse,
)
from app.auth import get_current_user
from app.services.rag_service import RAGService

router = APIRouter()


@router.post("/nutrition", response_model=ResponseBase, summary="AI营养解读")
def nutrition_analysis(
    body: NutritionAnalysisRequest,
    db: Session = Depends(get_db),
):
    """
    AI营养解读接口
    接收食品ID，返回LLM生成的营养解读分析
    """
    # 查询食品信息
    food = db.query(Food).filter(Food.id == body.food_id, Food.is_active == True).first()
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="食品不存在",
        )

    # 使用RAG服务生成营养解读
    rag_service = RAGService()
    analysis_text = rag_service.generate_nutrition_analysis(food_id=body.food_id)

    result = NutritionAnalysisResponse(
        food_id=food.id,
        food_name=food.name,
        analysis=analysis_text,
    )

    return ResponseBase(data=result.model_dump())


@router.post("/recommend", response_model=ResponseBase, summary="个性化推荐")
def recommend(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    个性化推荐接口
    根据用户健康档案（饮食偏好、忌口、过敏原）推荐适合的食品
    """
    # 使用RAG服务生成个性化推荐
    rag_service = RAGService()
    recommendations = rag_service.generate_recommendation(user_id=current_user.id)

    return ResponseBase(data=recommendations)
