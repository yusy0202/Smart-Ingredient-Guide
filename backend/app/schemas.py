"""
Pydantic 数据校验与序列化模型
定义所有 API 请求/响应的 Schema
"""

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


# ==================== 通用响应 ====================

class ResponseBase(BaseModel):
    """统一响应格式"""
    code: int = 200
    message: str = "success"
    data: Any = None


# ==================== 用户相关 ====================

class UserRegister(BaseModel):
    """用户注册请求"""
    phone: Optional[str] = Field(None, max_length=20, description="手机号")
    email: Optional[str] = Field(None, max_length=100, description="邮箱")
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    password: str = Field(..., min_length=6, max_length=50, description="密码")


class UserLogin(BaseModel):
    """用户登录请求（手机号/邮箱+密码）"""
    account: str = Field(..., description="手机号或邮箱")
    password: str = Field(..., description="密码")


class UserOut(BaseModel):
    """用户信息输出"""
    id: int
    phone: Optional[str] = None
    email: Optional[str] = None
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None
    is_active: bool = True
    is_admin: bool = False
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class UserUpdate(BaseModel):
    """用户信息更新请求"""
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    avatar_url: Optional[str] = Field(None, max_length=500, description="头像URL")
    phone: Optional[str] = Field(None, max_length=20, description="手机号")
    email: Optional[str] = Field(None, max_length=100, description="邮箱")


class Token(BaseModel):
    """JWT令牌响应"""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    """JWT令牌载荷"""
    sub: int
    exp: int


# ==================== 健康档案相关 ====================

class HealthProfileCreate(BaseModel):
    """创建健康档案请求"""
    height: Optional[float] = Field(None, gt=0, description="身高(cm)")
    weight: Optional[float] = Field(None, gt=0, description="体重(kg)")
    diet_preference: Optional[str] = Field(None, max_length=50, description="饮食偏好")
    aversions: Optional[list[str]] = Field(None, description="忌口列表")
    allergies: Optional[list[str]] = Field(None, description="过敏原列表")


class HealthProfileOut(BaseModel):
    """健康档案输出"""
    id: int
    user_id: int
    height: Optional[float] = None
    weight: Optional[float] = None
    diet_preference: Optional[str] = None
    aversions: Optional[list] = None
    allergies: Optional[list] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class HealthProfileUpdate(BaseModel):
    """更新健康档案请求"""
    height: Optional[float] = Field(None, gt=0, description="身高(cm)")
    weight: Optional[float] = Field(None, gt=0, description="体重(kg)")
    diet_preference: Optional[str] = Field(None, max_length=50, description="饮食偏好")
    aversions: Optional[list[str]] = Field(None, description="忌口列表")
    allergies: Optional[list[str]] = Field(None, description="过敏原列表")


# ==================== 食品相关 ====================

class FoodNutritionOut(BaseModel):
    """食品营养数据输出"""
    id: int
    food_id: int
    calories: Optional[float] = None
    protein: Optional[float] = None
    fat: Optional[float] = None
    carbohydrates: Optional[float] = None
    fiber: Optional[float] = None
    sugar: Optional[float] = None
    sodium: Optional[float] = None
    serving_size: Optional[float] = None
    serving_unit: Optional[str] = None

    model_config = {"from_attributes": True}


class FoodOut(BaseModel):
    """食品列表项输出（含营养摘要）"""
    id: int
    name: str
    brand: Optional[str] = None
    category: Optional[str] = None
    image_url: Optional[str] = None
    buy_url: Optional[str] = None
    allergens: Optional[list] = None
    calories: Optional[float] = None
    protein: Optional[float] = None
    fat: Optional[float] = None
    carbohydrates: Optional[float] = None
    fiber: Optional[float] = None
    sugar: Optional[float] = None
    sodium: Optional[float] = None
    serving_size: Optional[float] = None
    serving_unit: Optional[str] = None
    price: Optional[float] = None

    model_config = {"from_attributes": True}


class FoodDetailOut(BaseModel):
    """食品详情输出（含营养数据）"""
    id: int
    name: str
    brand: Optional[str] = None
    category: Optional[str] = None
    image_url: Optional[str] = None
    buy_url: Optional[str] = None
    ingredients: Optional[str] = None
    allergens: Optional[list] = None
    description: Optional[str] = None
    nutrition: Optional[FoodNutritionOut] = None
    price: Optional[float] = None

    model_config = {"from_attributes": True}


# ==================== 搜索相关 ====================

class SearchRequest(BaseModel):
    """语义搜索请求"""
    query: str = Field(..., min_length=1, description="搜索查询文本")
    top_k: int = Field(10, ge=1, le=50, description="返回结果数量")


class SearchResponse(BaseModel):
    """搜索结果项"""
    id: int
    name: str
    brand: Optional[str] = None
    category: Optional[str] = None
    calories: Optional[float] = None
    protein: Optional[float] = None
    fat: Optional[float] = None
    carbohydrates: Optional[float] = None
    score: float = Field(0.0, description="相似度分数")
    highlight: Optional[str] = None


class FilterRequest(BaseModel):
    """多维度筛选请求"""
    keyword: Optional[str] = Field(None, description="关键词")
    category: Optional[str] = Field(None, description="分类")
    calories_min: Optional[float] = Field(None, ge=0, description="最低热量")
    calories_max: Optional[float] = Field(None, ge=0, description="最高热量")
    protein_min: Optional[float] = Field(None, ge=0, description="最低蛋白质")
    protein_max: Optional[float] = Field(None, ge=0, description="最高蛋白质")
    fat_min: Optional[float] = Field(None, ge=0, description="最低脂肪")
    fat_max: Optional[float] = Field(None, ge=0, description="最高脂肪")
    carbs_min: Optional[float] = Field(None, ge=0, description="最低碳水")
    carbs_max: Optional[float] = Field(None, ge=0, description="最高碳水")
    exclude_allergens: Optional[list[str]] = Field(None, description="排除含指定过敏原的食品")
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(20, ge=1, le=100, description="每页数量")


# ==================== 对比相关 ====================

class CompareRequest(BaseModel):
    """食品对比请求"""
    food_ids: list[int] = Field(..., min_length=2, max_length=5, description="待对比食品ID列表")


class CompareItem(BaseModel):
    """对比项"""
    food_id: int
    name: str
    brand: Optional[str] = None
    nutrition: Optional[FoodNutritionOut] = None


class CompareResponse(BaseModel):
    """食品对比响应"""
    items: list[CompareItem]
    analysis: Optional[str] = Field(None, description="AI对比分析建议")


# ==================== AI 营养分析相关 ====================

class NutritionAnalysisRequest(BaseModel):
    """营养解读请求"""
    food_id: int = Field(..., description="食品ID")


class NutritionAnalysisResponse(BaseModel):
    """营养解读响应"""
    food_id: int
    food_name: str
    analysis: str = Field(..., description="AI营养解读内容")


# ==================== 购物车相关 ====================

class CartItemCreate(BaseModel):
    """添加购物车请求"""
    food_id: int = Field(..., description="食品ID")
    quantity: int = Field(1, ge=1, description="数量")


class CartItemUpdate(BaseModel):
    """更新购物车数量请求"""
    quantity: int = Field(..., ge=1, description="数量")


class CartItemOut(BaseModel):
    """购物车项输出"""
    id: int
    user_id: int
    food_id: int
    quantity: int
    food: FoodOut
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ==================== 订单相关 ====================

class OrderItemCreate(BaseModel):
    """订单详情项"""
    food_id: int = Field(..., description="食品ID")
    quantity: int = Field(..., ge=1, description="数量")


class OrderCreate(BaseModel):
    """创建订单请求"""
    items: list[OrderItemCreate] = Field(..., description="订单商品列表")
    receiver_name: str = Field(..., max_length=50, description="收货人姓名")
    receiver_phone: str = Field(..., max_length=20, description="收货人手机号")
    receiver_address: str = Field(..., max_length=500, description="收货地址")
    remark: Optional[str] = Field(None, max_length=500, description="订单备注")


class OrderItemOut(BaseModel):
    """订单详情项输出"""
    id: int
    order_id: int
    food_id: int
    food_name: str
    food_brand: Optional[str] = None
    quantity: int
    unit_price: float

    model_config = {"from_attributes": True}


class OrderOut(BaseModel):
    """订单输出"""
    id: int
    order_no: str
    user_id: int
    total_price: float
    status: str
    receiver_name: str
    receiver_phone: str
    receiver_address: str
    remark: Optional[str] = None
    items: list[OrderItemOut]
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
