"""
订单管理路由
处理订单相关的增删改查操作，包含管理员订单管理功能
"""

import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import APIRouter, Depends, HTTPException

from app.database import get_db
from app.models import Order, OrderItem, Food, User, CartItem
from app.schemas import OrderCreate, OrderOut, ResponseBase
from app.auth import get_current_user

router = APIRouter(prefix="/api/v1/orders", tags=["订单管理"])


@router.get("/", response_model=ResponseBase)
def get_orders(
    status: str = None,
    order_no: str = None,
    user_id: int = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取订单列表
    
    - 普通用户：获取自己的订单
    - 管理员：获取所有订单，支持按订单编号和用户ID搜索
    """
    query = db.query(Order)
    
    # 普通用户只能查看自己的订单，管理员可以查看所有订单
    if not current_user.is_admin:
        query = query.filter(Order.user_id == current_user.id)
    
    if status:
        query = query.filter(Order.status == status)
    
    # 按订单编号搜索（模糊匹配）
    if order_no:
        query = query.filter(Order.order_no.contains(order_no))
    
    # 按用户ID搜索
    if user_id:
        query = query.filter(Order.user_id == user_id)
    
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

        # 使用食品的price字段作为单价
        unit_price = food.price if food.price and food.price > 0 else 0.0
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
    """更新订单状态
    
    权限说明：
    - 普通用户：只能更新自己的订单，支持状态：待支付->已支付、待支付->已取消
    - 管理员：可以更新所有订单，支持所有状态流转
    """
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="订单不存在")

    # 验证状态值
    valid_statuses = ["pending", "paid", "shipped", "completed", "cancelled"]
    if status not in valid_statuses:
        raise HTTPException(status_code=400, detail=f"无效的订单状态，可选值: {', '.join(valid_statuses)}")

    # 检查权限
    is_admin = current_user.is_admin
    is_order_owner = order.user_id == current_user.id

    if not is_admin and not is_order_owner:
        raise HTTPException(status_code=403, detail="无权操作此订单")

    # 状态流转规则
    status_transitions = {
        "pending": ["paid", "cancelled"],      # 待支付：可以支付或取消
        "paid": ["shipped", "cancelled"],      # 已支付：可以发货或取消
        "shipped": ["completed"],              # 已发货：可以完成
        "completed": [],                       # 已完成：不可更改
        "cancelled": [],                       # 已取消：不可更改
    }

    # 管理员可以进行所有合法状态流转
    # 普通用户只能进行：待支付->已支付、待支付->已取消
    if is_admin:
        # 管理员验证状态流转合法性
        if status not in status_transitions.get(order.status, []):
            raise HTTPException(status_code=400, detail=f"订单状态无法从 {order.status} 变更为 {status}")
    else:
        # 普通用户验证
        if not is_order_owner:
            raise HTTPException(status_code=403, detail="无权操作此订单")
        # 普通用户只能支付或取消待支付的订单
        if order.status != "pending":
            raise HTTPException(status_code=400, detail="只有待支付的订单可以操作")
        if status not in ["paid", "cancelled"]:
            raise HTTPException(status_code=400, detail="普通用户只能执行支付或取消操作")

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
