"""
ORM 模型定义模块
定义用户、用户健康档案、食品、食品营养等数据表
"""

from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Float, Text, Boolean,
    DateTime, ForeignKey, JSON,
)
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    """用户表"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    phone = Column(String(20), unique=True, nullable=True, index=True, comment="手机号")
    email = Column(String(100), unique=True, nullable=True, index=True, comment="邮箱")
    nickname = Column(String(50), nullable=True, comment="昵称")
    password_hash = Column(String(255), nullable=False, comment="密码哈希")
    avatar_url = Column(String(500), nullable=True, comment="头像URL")
    is_active = Column(Boolean, default=True, comment="是否激活")
    is_admin = Column(Boolean, default=False, comment="是否管理员")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联关系
    health_profile = relationship("UserHealthProfile", back_populates="user", uselist=False, lazy="joined", cascade="all, delete-orphan")


class UserHealthProfile(Base):
    """用户健康档案表"""
    __tablename__ = "user_health_profiles"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True, comment="用户ID")
    height = Column(Float, nullable=True, comment="身高(cm)")
    weight = Column(Float, nullable=True, comment="体重(kg)")
    diet_preference = Column(String(50), nullable=True, comment="饮食偏好(如:素食、低碳水、低脂)")
    aversions = Column(JSON, nullable=True, comment="忌口列表")
    allergies = Column(JSON, nullable=True, comment="过敏原列表")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联关系
    user = relationship("User", back_populates="health_profile")


class Food(Base):
    """食品表"""
    __tablename__ = "foods"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    name = Column(String(200), nullable=False, index=True, comment="食品名称")
    brand = Column(String(100), nullable=True, comment="品牌")
    category = Column(String(50), nullable=True, index=True, comment="分类")
    image_url = Column(String(500), nullable=True, comment="图片URL")
    buy_url = Column(String(1000), nullable=True, comment="电商购买链接")
    ingredients = Column(Text, nullable=True, comment="成分列表")
    allergens = Column(JSON, nullable=True, comment="过敏原标签列表")
    description = Column(Text, nullable=True, comment="食品描述")
    is_active = Column(Boolean, default=True, comment="是否上架")
    price = Column(Float, default=0, nullable=False, comment="价格")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联关系
    nutrition = relationship("FoodNutrition", back_populates="food", uselist=False, lazy="joined", cascade="all, delete-orphan")


class FoodNutrition(Base):
    """食品营养成分表"""
    __tablename__ = "food_nutritions"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    food_id = Column(Integer, ForeignKey("foods.id", ondelete="CASCADE"), unique=True, nullable=False, index=True, comment="食品ID")
    calories = Column(Float, nullable=True, comment="热量(kcal)")
    protein = Column(Float, nullable=True, comment="蛋白质(g)")
    fat = Column(Float, nullable=True, comment="脂肪(g)")
    carbohydrates = Column(Float, nullable=True, comment="碳水化合物(g)")
    fiber = Column(Float, nullable=True, comment="膳食纤维(g)")
    sugar = Column(Float, nullable=True, comment="糖(g)")
    sodium = Column(Float, nullable=True, comment="钠(mg)")
    serving_size = Column(Float, nullable=True, comment="份量大小")
    serving_unit = Column(String(20), nullable=True, comment="份量单位(如: g, ml)")

    # 关联关系
    food = relationship("Food", back_populates="nutrition")


class CartItem(Base):
    """购物车表"""
    __tablename__ = "cart_items"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True, comment="用户ID")
    food_id = Column(Integer, ForeignKey("foods.id", ondelete="CASCADE"), nullable=False, index=True, comment="食品ID")
    quantity = Column(Integer, default=1, nullable=False, comment="数量")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联关系
    food = relationship("Food", lazy="joined")


class Order(Base):
    """订单表"""
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True, comment="用户ID")
    order_no = Column(String(50), unique=True, nullable=False, index=True, comment="订单编号")
    total_price = Column(Float, nullable=False, comment="订单总价")
    status = Column(String(20), default="pending", comment="订单状态(pending:待支付, paid:已支付, shipped:已发货, completed:已完成, cancelled:已取消)")
    receiver_name = Column(String(50), nullable=False, comment="收货人姓名")
    receiver_phone = Column(String(20), nullable=False, comment="收货人手机号")
    receiver_address = Column(String(500), nullable=False, comment="收货地址")
    remark = Column(String(500), nullable=True, comment="订单备注")
    created_at = Column(DateTime, default=datetime.utcnow, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="更新时间")

    # 关联关系
    items = relationship("OrderItem", back_populates="order", lazy="joined")


class OrderItem(Base):
    """订单详情表"""
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True, comment="订单ID")
    food_id = Column(Integer, ForeignKey("foods.id", ondelete="CASCADE"), nullable=False, index=True, comment="食品ID")
    food_name = Column(String(200), nullable=False, comment="食品名称")
    food_brand = Column(String(100), nullable=True, comment="品牌")
    quantity = Column(Integer, default=1, nullable=False, comment="数量")
    unit_price = Column(Float, nullable=False, comment="单价")

    # 关联关系
    order = relationship("Order", back_populates="items")


class SearchHistory(Base):
    """搜索历史表"""
    __tablename__ = "search_history"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True, comment="用户ID")
    keyword = Column(String(200), nullable=False, comment="搜索关键词")
    created_at = Column(DateTime, default=datetime.utcnow, comment="搜索时间")
