"""
用户管理路由模块
包含注册、登录、个人信息和健康档案的增删改查
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import User, UserHealthProfile, SearchHistory
from app.schemas import (
    ResponseBase, UserRegister, UserLogin, UserOut, UserUpdate,
    Token, HealthProfileCreate, HealthProfileOut, HealthProfileUpdate,
)
from app.auth import (
    hash_password, verify_password,
    create_access_token, create_refresh_token,
    get_current_user,
)

router = APIRouter()


@router.post("/register", response_model=ResponseBase, summary="用户注册")
def register(body: UserRegister, db: Session = Depends(get_db)):
    """
    用户注册接口
    支持手机号或邮箱注册，至少提供一个
    """
    # 至少提供手机号或邮箱之一
    if not body.phone and not body.email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请提供手机号或邮箱",
        )

    # 检查手机号是否已注册
    if body.phone and db.query(User).filter(User.phone == body.phone).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该手机号已注册",
        )

    # 检查邮箱是否已注册
    if body.email and db.query(User).filter(User.email == body.email).first():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该邮箱已注册",
        )

    # 创建用户
    user = User(
        phone=body.phone,
        email=body.email,
        nickname=body.nickname or f"用户{body.phone or body.email}",
        password_hash=hash_password(body.password),
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # 同时创建空的健康档案
    health_profile = UserHealthProfile(user_id=user.id)
    db.add(health_profile)
    db.commit()

    return ResponseBase(data=UserOut.model_validate(user).model_dump())


@router.post("/login", response_model=ResponseBase, summary="用户登录")
def login(body: UserLogin, db: Session = Depends(get_db)):
    """
    用户登录接口
    支持手机号或邮箱+密码登录，返回JWT令牌
    """
    # 根据账号查找用户（手机号或邮箱）
    user = db.query(User).filter(
        (User.phone == body.account) | (User.email == body.account)
    ).first()

    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="账号或密码错误",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="账号已被禁用",
        )

    # 生成JWT令牌
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)
    token_data = Token(
        access_token=access_token,
        refresh_token=refresh_token,
    )

    return ResponseBase(data=token_data.model_dump())


@router.get("/profile", response_model=ResponseBase, summary="获取个人信息")
def get_profile(current_user: User = Depends(get_current_user)):
    """获取当前登录用户的个人信息及健康档案"""
    user_data = UserOut.model_validate(current_user).model_dump()
    # 附加健康档案信息
    if current_user.health_profile:
        health_data = HealthProfileOut.model_validate(current_user.health_profile).model_dump()
        user_data["health_profile"] = health_data
    else:
        user_data["health_profile"] = None

    return ResponseBase(data=user_data)


@router.put("/profile", response_model=ResponseBase, summary="更新个人信息")
def update_profile(
    body: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新当前登录用户的个人信息"""
    # 检查手机号唯一性
    if body.phone and body.phone != current_user.phone:
        if db.query(User).filter(User.phone == body.phone).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该手机号已被其他用户使用",
            )
        current_user.phone = body.phone

    # 检查邮箱唯一性
    if body.email and body.email != current_user.email:
        if db.query(User).filter(User.email == body.email).first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="该邮箱已被其他用户使用",
            )
        current_user.email = body.email

    if body.nickname is not None:
        current_user.nickname = body.nickname
    if body.avatar_url is not None:
        current_user.avatar_url = body.avatar_url

    db.commit()
    db.refresh(current_user)

    return ResponseBase(data=UserOut.model_validate(current_user).model_dump())


@router.get("/health-profile", response_model=ResponseBase, summary="获取健康档案")
def get_health_profile(current_user: User = Depends(get_current_user)):
    """获取当前登录用户的健康档案（管理员不支持）"""
    if current_user.is_admin:
        raise HTTPException(status_code=403, detail="管理员不需要健康档案")
    profile = current_user.health_profile
    if not profile:
        # 返回空数据而不是404，避免前端报错
        return ResponseBase(data=None)
    return ResponseBase(data=HealthProfileOut.model_validate(profile).model_dump())


@router.put("/health-profile", response_model=ResponseBase, summary="更新健康档案")
def update_health_profile(
    body: HealthProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新当前登录用户的健康档案（管理员不支持）"""
    if current_user.is_admin:
        raise HTTPException(status_code=403, detail="管理员不需要健康档案")
    profile = current_user.health_profile
    if not profile:
        # 如果不存在则创建
        profile = UserHealthProfile(user_id=current_user.id)
        db.add(profile)
        db.flush()

    # 更新非空字段
    if body.height is not None:
        profile.height = body.height
    if body.weight is not None:
        profile.weight = body.weight
    if body.diet_preference is not None:
        profile.diet_preference = body.diet_preference
    if body.aversions is not None:
        profile.aversions = body.aversions
    if body.allergies is not None:
        profile.allergies = body.allergies

    db.commit()
    db.refresh(profile)

    return ResponseBase(data=HealthProfileOut.model_validate(profile).model_dump())


@router.get("/search-history", response_model=ResponseBase, summary="获取搜索历史")
def get_search_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取当前登录用户的搜索历史"""
    history = db.query(SearchHistory).filter(
        SearchHistory.user_id == current_user.id
    ).order_by(SearchHistory.created_at.desc()).limit(20).all()
    
    history_data = [
        {
            "id": h.id,
            "keyword": h.keyword,
            "created_at": h.created_at.isoformat() if h.created_at else None,
        }
        for h in history
    ]
    
    return ResponseBase(data=history_data)


@router.post("/search-history", response_model=ResponseBase, summary="保存搜索历史")
def save_search_history(
    keyword: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """保存搜索关键词到搜索历史"""
    if not keyword or not keyword.strip():
        return ResponseBase(message="关键词不能为空")
    
    # 检查是否已存在相同关键词（避免重复）
    existing = db.query(SearchHistory).filter(
        SearchHistory.user_id == current_user.id,
        SearchHistory.keyword == keyword.strip()
    ).first()
    
    if existing:
        # 更新时间
        from datetime import datetime
        existing.created_at = datetime.utcnow()
        db.commit()
    else:
        # 创建新记录
        history = SearchHistory(
            user_id=current_user.id,
            keyword=keyword.strip(),
        )
        db.add(history)
        db.commit()
    
    return ResponseBase(message="搜索历史已保存")


@router.get("/list", response_model=ResponseBase, summary="获取用户列表（管理员专用）")
def get_user_list(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取所有用户列表（管理员专用）"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以查看用户列表",
        )
    
    users = db.query(User).order_by(User.id.desc()).all()
    
    user_list = [
        UserOut.model_validate(user).model_dump()
        for user in users
    ]
    
    return ResponseBase(data=user_list)


@router.put("/{user_id}/status", response_model=ResponseBase, summary="切换用户状态（管理员专用）")
def toggle_user_status(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """切换用户状态（启用/禁用）（管理员专用）"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以切换用户状态",
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    # 不能禁用自己
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能禁用自己的账号",
        )
    
    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    
    return ResponseBase(data={"is_active": user.is_active, "message": "已" + ("启用" if user.is_active else "禁用")})


@router.put("/{user_id}/admin", response_model=ResponseBase, summary="切换管理员权限（管理员专用）")
def toggle_admin(
    user_id: int,
    is_admin: bool,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """切换用户管理员权限（管理员专用）"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以设置管理员权限",
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    # 不能取消自己的管理员权限
    if user.id == current_user.id and not is_admin:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能取消自己的管理员权限",
        )
    
    user.is_admin = is_admin
    db.commit()
    db.refresh(user)
    
    return ResponseBase(data={"is_admin": user.is_admin, "message": "已" + ("设置为管理员" if is_admin else "取消管理员权限")})


@router.delete("/{user_id}", response_model=ResponseBase, summary="删除用户（管理员专用）")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除用户（管理员专用）"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只有管理员可以删除用户",
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在",
        )
    
    # 不能删除自己
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除自己的账号",
        )
    
    # 级联删除：先删除关联的用户数据
    from app.models import UserHealthProfile, CartItem, Order, SearchHistory
    db.query(UserHealthProfile).filter(UserHealthProfile.user_id == user_id).delete()
    db.query(CartItem).filter(CartItem.user_id == user_id).delete()
    db.query(SearchHistory).filter(SearchHistory.user_id == user_id).delete()
    # 订单需要级联删除订单明细
    orders = db.query(Order).filter(Order.user_id == user_id).all()
    for order in orders:
        from app.models import OrderItem
        db.query(OrderItem).filter(OrderItem.order_id == order.id).delete()
    db.query(Order).filter(Order.user_id == user_id).delete()
    
    db.delete(user)
    db.commit()
    
    return ResponseBase(message="删除成功")
