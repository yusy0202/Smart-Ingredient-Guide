"""
食品管理路由模块
包含食品列表、详情、分类查询、增删改操作
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Food, FoodNutrition
from app.schemas import ResponseBase, FoodOut, FoodDetailOut
from app.auth import get_current_user
from app.models import User

router = APIRouter()


@router.get("", response_model=ResponseBase, summary="食品列表")
def get_foods(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    category: str = Query(None, description="按分类筛选"),
    keyword: str = Query(None, description="关键词搜索"),
    show_all: bool = Query(False, description="是否显示所有（含已下架）"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    获取食品列表（分页）
    支持按分类筛选和关键词搜索
    管理员可以查看所有食品（含已下架），普通用户只能查看已上架的
    """
    # 管理员可以查看所有食品，普通用户只能查看已上架的
    if current_user.is_admin and show_all:
        query = db.query(Food)
    else:
        query = db.query(Food).filter(Food.is_active == True)

    # 按分类筛选
    if category:
        query = query.filter(Food.category == category)

    # 关键词搜索（名称或品牌模糊匹配）
    if keyword:
        query = query.filter(
            (Food.name.contains(keyword)) | (Food.brand.contains(keyword))
        )

    # 计算总数
    total = query.count()

    # 分页
    offset = (page - 1) * page_size
    foods = query.order_by(Food.id.desc()).offset(offset).limit(page_size).all()

    items = []
    for f in foods:
        item = FoodOut.model_validate(f).model_dump()
        # 附加营养数据到列表项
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
        # 附加状态信息
        item["is_active"] = f.is_active
        item["description"] = f.description
        item["ingredients"] = f.ingredients
        items.append(item)

    return ResponseBase(data={
        "items": items,
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": (total + page_size - 1) // page_size if total > 0 else 0,
    })


@router.get("/categories", response_model=ResponseBase, summary="获取食品分类列表")
def get_categories(db: Session = Depends(get_db)):
    """获取所有不重复的食品分类"""
    categories = db.query(Food.category).filter(
        Food.category.isnot(None),
        Food.is_active == True,
    ).distinct().all()

    category_list = [c[0] for c in categories if c[0]]

    return ResponseBase(data=category_list)


@router.get("/{food_id}", response_model=ResponseBase, summary="食品详情")
def get_food_detail(
    food_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    获取食品详情（含营养成分数据）
    管理员可以查看所有食品，普通用户只能查看已上架的
    """
    if current_user.is_admin:
        food = db.query(Food).filter(Food.id == food_id).first()
    else:
        food = db.query(Food).filter(Food.id == food_id, Food.is_active == True).first()
    
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="食品不存在",
        )

    detail = FoodDetailOut.model_validate(food).model_dump()
    
    # 添加状态信息
    detail["is_active"] = food.is_active

    return ResponseBase(data=detail)


@router.post("", response_model=ResponseBase, summary="添加食品")
def create_food(
    body: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    添加食品（管理员专用）
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以添加食品",
        )

    # 创建食品
    food = Food(
        name=body.get("name"),
        brand=body.get("brand"),
        category=body.get("category"),
        buy_url=body.get("buy_url"),
        ingredients=body.get("ingredients"),
        allergens=body.get("allergens"),
        description=body.get("description"),
        is_active=body.get("is_active", True),
        price=body.get("price", 0),
    )
    db.add(food)
    db.flush()

    # 创建营养成分
    nutrition_data = body.get("nutrition", {})
    if nutrition_data:
        nutrition = FoodNutrition(
            food_id=food.id,
            calories=nutrition_data.get("calories"),
            protein=nutrition_data.get("protein"),
            fat=nutrition_data.get("fat"),
            carbohydrates=nutrition_data.get("carbohydrates"),
            fiber=nutrition_data.get("fiber"),
            sugar=nutrition_data.get("sugar"),
            sodium=nutrition_data.get("sodium"),
        )
        db.add(nutrition)

    db.commit()
    db.refresh(food)

    return ResponseBase(data=FoodOut.model_validate(food).model_dump())


@router.put("/{food_id}", response_model=ResponseBase, summary="更新食品")
def update_food(
    food_id: int,
    body: dict,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    更新食品（管理员专用）
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以更新食品",
        )

    food = db.query(Food).filter(Food.id == food_id).first()
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="食品不存在",
        )

    # 更新食品信息
    if "name" in body:
        food.name = body["name"]
    if "brand" in body:
        food.brand = body["brand"]
    if "category" in body:
        food.category = body["category"]
    if "buy_url" in body:
        food.buy_url = body["buy_url"]
    if "ingredients" in body:
        food.ingredients = body["ingredients"]
    if "allergens" in body:
        food.allergens = body["allergens"]
    if "description" in body:
        food.description = body["description"]
    if "is_active" in body:
        food.is_active = body["is_active"]
    if "price" in body:
        food.price = body["price"]

    # 更新营养成分
    nutrition_data = body.get("nutrition")
    if nutrition_data:
        if food.nutrition:
            nutrition = food.nutrition
        else:
            nutrition = FoodNutrition(food_id=food.id)
            db.add(nutrition)
        
        if "calories" in nutrition_data:
            nutrition.calories = nutrition_data["calories"]
        if "protein" in nutrition_data:
            nutrition.protein = nutrition_data["protein"]
        if "fat" in nutrition_data:
            nutrition.fat = nutrition_data["fat"]
        if "carbohydrates" in nutrition_data:
            nutrition.carbohydrates = nutrition_data["carbohydrates"]
        if "fiber" in nutrition_data:
            nutrition.fiber = nutrition_data["fiber"]
        if "sugar" in nutrition_data:
            nutrition.sugar = nutrition_data["sugar"]
        if "sodium" in nutrition_data:
            nutrition.sodium = nutrition_data["sodium"]

    db.commit()
    db.refresh(food)

    return ResponseBase(data=FoodOut.model_validate(food).model_dump())


@router.delete("/{food_id}", response_model=ResponseBase, summary="删除食品")
def delete_food(
    food_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    删除食品（管理员专用）
    级联删除关联的购物车项和订单明细
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以删除食品",
        )

    food = db.query(Food).filter(Food.id == food_id).first()
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="食品不存在",
        )

    # 级联删除：先删除引用该食品的购物车项和订单明细
    from app.models import CartItem, OrderItem, FoodNutrition
    db.query(CartItem).filter(CartItem.food_id == food_id).delete()
    db.query(OrderItem).filter(OrderItem.food_id == food_id).delete()
    # 显式删除营养成分记录，避免外键约束冲突
    db.query(FoodNutrition).filter(FoodNutrition.food_id == food_id).delete()

    # 删除食品本身
    db.delete(food)
    db.commit()

    return ResponseBase(message="删除成功")


@router.put("/{food_id}/status", response_model=ResponseBase, summary="切换食品状态")
def toggle_food_status(
    food_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    切换食品状态（上架/下架）（管理员专用）
    """
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以切换食品状态",
        )

    food = db.query(Food).filter(Food.id == food_id).first()
    if not food:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="食品不存在",
        )

    food.is_active = not food.is_active
    db.commit()
    db.refresh(food)

    return ResponseBase(data={"is_active": food.is_active, "message": "已" + ("上架" if food.is_active else "下架")})
