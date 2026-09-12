"""
购物车管理路由
处理购物车相关的增删改查操作
"""

from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException

from app.database import get_db
from app.models import CartItem, Food
from app.schemas import CartItemCreate, CartItemUpdate, CartItemOut, ResponseBase
from app.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/api/v1/cart", tags=["购物车管理"])


@router.get("/", response_model=ResponseBase)
def get_cart_items(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取当前用户的购物车列表"""
    cart_items = db.query(CartItem).filter(CartItem.user_id == current_user.id).all()
    return ResponseBase(data=[CartItemOut.model_validate(item) for item in cart_items])


@router.post("/", response_model=ResponseBase)
def add_to_cart(
    item: CartItemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """添加商品到购物车"""
    # 检查食品是否存在
    food = db.query(Food).filter(Food.id == item.food_id).first()
    if not food:
        raise HTTPException(status_code=404, detail="食品不存在")

    # 检查是否已在购物车中
    existing_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.food_id == item.food_id
    ).first()

    if existing_item:
        # 更新数量
        existing_item.quantity += item.quantity
    else:
        # 创建新记录
        cart_item = CartItem(
            user_id=current_user.id,
            food_id=item.food_id,
            quantity=item.quantity,
        )
        db.add(cart_item)

    db.commit()
    db.refresh(existing_item if existing_item else cart_item)
    return ResponseBase(data=CartItemOut.model_validate(existing_item if existing_item else cart_item))


@router.put("/{item_id}", response_model=ResponseBase)
def update_cart_item(
    item_id: int,
    item: CartItemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新购物车商品数量"""
    cart_item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.user_id == current_user.id
    ).first()

    if not cart_item:
        raise HTTPException(status_code=404, detail="购物车项不存在")

    cart_item.quantity = item.quantity
    db.commit()
    db.refresh(cart_item)
    return ResponseBase(data=CartItemOut.model_validate(cart_item))


@router.delete("/{item_id}", response_model=ResponseBase)
def remove_cart_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除购物车中的商品"""
    cart_item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.user_id == current_user.id
    ).first()

    if not cart_item:
        raise HTTPException(status_code=404, detail="购物车项不存在")

    db.delete(cart_item)
    db.commit()
    return ResponseBase(message="删除成功")


@router.delete("/", response_model=ResponseBase)
def clear_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """清空购物车"""
    db.query(CartItem).filter(CartItem.user_id == current_user.id).delete()
    db.commit()
    return ResponseBase(message="购物车已清空")
