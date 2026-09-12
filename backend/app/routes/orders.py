"""
订单管理路由
处理订单相关的增删改查操作，包含管理员订单管理功能
"""

import uuid
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException

from app.database import get_db
from app.models import Order, OrderItem, Food, User, CartItem
from app.schemas import OrderCreate, OrderOut, ResponseBase
from app.auth import get_current_user
from app.models import User

router = APIRouter(prefix="/api/v1/orders", tags=["订单管理"])


@router.get("/", response_model=ResponseBase)
def get_orders(
    status: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取当前用户的订单列表"""
    query = db.query(Order).filter(Order.user_id == current_user.id)
    if status:
        query = query.filter(Order.status == status)
    orders = query.order_by(Order.created_at.desc()).all()
    return ResponseBase(data=[OrderOut.model_validate(order) for order in orders])


@router.get("/admin", response_model=ResponseBase)
def get_all_orders(
    status: str = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """管理员获取所有订单（需管理员权限）"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="无管理员权限")

    query = db.query(Order)
    if status:
        query = query.filter(Order.status == status)
    orders = query.order_by(Order.created_at.desc()).all()
    return ResponseBase(data=[OrderOut.model_validate(order) for order in orders])


@router.get("/{order_id}", response_model=ResponseBase)
def get_order_detail(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取订单详情"""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")

    # 普通用户只能查看自己的订单，管理员可以查看所有订单
    if not current_user.is_admin and order.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权查看此订单")

    return ResponseBase(data=OrderOut.model_validate(order))


@router.post("/", response_model=ResponseBase)
def create_order(
    order_data: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建订单"""
    total_price = 0.0
    order_items = []

    for item_data in order_data.items:
        food = db.query(Food).filter(Food.id == item_data.food_id).first()
        if not food:
            raise HTTPException(status_code=404, detail=f"食品ID {item_data.food_id} 不存在")

        # 使用热量作为单价（简化处理，实际项目中应有价格字段）
        unit_price = food.nutrition.calories if food.nutrition and food.nutrition.calories else 10.0
        total_price += unit_price * item_data.quantity

        order_items.append(OrderItem(
            food_id=item_data.food_id,
            food_name=food.name,
            food_brand=food.brand,
            quantity=item_data.quantity,
            unit_price=unit_price,
        ))

    # 生成订单编号
    order_no = f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:6].upper()}"

    order = Order(
        user_id=current_user.id,
        order_no=order_no,
        total_price=total_price,
        status="pending",
        receiver_name=order_data.receiver_name,
        receiver_phone=order_data.receiver_phone,
        receiver_address=order_data.receiver_address,
        remark=order_data.remark,
        items=order_items,
    )

    db.add(order)
    db.commit()
    db.refresh(order)

    # 清空购物车
    db.query(CartItem).filter(CartItem.user_id == current_user.id).delete()
    db.commit()

    return ResponseBase(data=OrderOut.model_validate(order))


@router.put("/{order_id}/status", response_model=ResponseBase)
def update_order_status(
    order_id: int,
    status: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新订单状态（需管理员权限）"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="无管理员权限")

    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")

    # 验证状态值
    valid_statuses = ["pending", "paid", "shipped", "completed", "cancelled"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"无效的订单状态，可选值: {', '.join(valid_statuses)}")

    order.status = status
    db.commit()
    db.refresh(order)
    return ResponseBase(data=OrderOut.model_validate(order))


@router.delete("/{order_id}", response_model=ResponseBase)
def delete_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除订单（需管理员权限）"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="无管理员权限")

    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")

    db.delete(order)
    db.commit()
    return ResponseBase(message="订单已删除")


# 需要导入datetime
from datetime import datetime
