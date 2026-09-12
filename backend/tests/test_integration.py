"""
集成测试脚本 - 测试运行中的后端API服务
使用方法: python -m pytest tests/test_integration.py -v
"""
import pytest
import requests
import time

BASE_URL = "http://localhost:8000/api/v1"
ADMIN_PHONE = "13900139000"
ADMIN_PASSWORD = "admin123"

class TestIntegration:
    """集成测试"""
    
    @pytest.fixture
    def admin_token(self):
        """获取管理员token"""
        response = requests.post(
            f"{BASE_URL}/users/login",
            json={"account": ADMIN_PHONE, "password": ADMIN_PASSWORD}
        )
        assert response.status_code == 200
        return response.json()["data"]["access_token"]

    @pytest.fixture
    def user_token(self):
        """创建普通用户并获取token"""
        timestamp = int(time.time())
        phone = f"135{str(timestamp)[-8:]}"
        
        # 注册
        reg_response = requests.post(
            f"{BASE_URL}/users/register",
            json={
                "phone": phone,
                "password": "integration123",
                "nickname": "集成测试用户",
            }
        )
        assert reg_response.status_code == 200
        
        # 登录
        login_response = requests.post(
            f"{BASE_URL}/users/login",
            json={"account": phone, "password": "integration123"}
        )
        return login_response.json()["data"]["access_token"]


class TestUserWorkflow(TestIntegration):
    """用户完整工作流测试"""

    def test_full_user_workflow(self, admin_token):
        """测试完整用户工作流：注册->登录->查看资料->修改资料->健康档案"""
        timestamp = int(time.time())
        phone = f"134{str(timestamp)[-8:]}"
        
        # 1. 注册
        reg_res = requests.post(
            f"{BASE_URL}/users/register",
            json={
                "phone": phone,
                "password": "workflow123",
                "nickname": "工作流测试用户",
            }
        )
        assert reg_res.status_code == 200, f"注册失败: {reg_res.text}"
        
        # 2. 登录
        login_res = requests.post(
            f"{BASE_URL}/users/login",
            json={"account": phone, "password": "workflow123"}
        )
        assert login_res.status_code == 200
        token = login_res.json()["data"]["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 3. 获取资料
        profile_res = requests.get(f"{BASE_URL}/users/profile", headers=headers)
        assert profile_res.status_code == 200
        
        # 4. 修改资料
        update_res = requests.put(
            f"{BASE_URL}/users/profile",
            json={"nickname": "修改后的昵称"},
            headers=headers
        )
        assert update_res.status_code == 200
        
        # 5. 创建健康档案（使用PUT方法）
        health_res = requests.put(
            f"{BASE_URL}/users/health-profile",
            json={
                "height": 175,
                "weight": 70,
                "allergies": [],
                "aversions": [],
                "diet_preference": "",
            },
            headers=headers
        )
        assert health_res.status_code == 200
        
        # 6. 获取健康档案
        get_health_res = requests.get(f"{BASE_URL}/users/health-profile", headers=headers)
        assert get_health_res.status_code == 200


class TestFoodWorkflow(TestIntegration):
    """食品管理工作流测试"""

    def test_admin_food_management(self, admin_token):
        """测试管理员食品管理完整流程"""
        headers = {"Authorization": f"Bearer {admin_token}"}
        
        # 1. 获取食品列表
        list_res = requests.get(f"{BASE_URL}/foods", headers=headers)
        assert list_res.status_code == 200
        
        # 2. 添加食品
        add_res = requests.post(
            f"{BASE_URL}/foods",
            json={
                "name": "集成测试食品",
                "brand": "测试品牌",
                "category": "测试分类",
                "price": 15.00,
                "description": "集成测试描述",
            },
            headers=headers
        )
        assert add_res.status_code in [200, 201], f"添加食品失败: {add_res.text}"
        
        food_id = add_res.json()["data"]["id"]
        
        # 3. 获取食品详情
        detail_res = requests.get(f"{BASE_URL}/foods/{food_id}", headers=headers)
        assert detail_res.status_code == 200
        
        # 4. 更新食品
        update_res = requests.put(
            f"{BASE_URL}/foods/{food_id}",
            json={"name": "更新后的食品名"},
            headers=headers
        )
        assert update_res.status_code == 200
        
        # 5. 搜索食品
        search_res = requests.get(
            f"{BASE_URL}/foods",
            params={"keyword": "测试"},
            headers=headers
        )
        assert search_res.status_code == 200
        
        # 6. 删除食品
        delete_res = requests.delete(f"{BASE_URL}/foods/{food_id}", headers=headers)
        assert delete_res.status_code == 200


class TestOrderWorkflow(TestIntegration):
    """订单工作流测试"""

    def test_full_order_workflow(self, user_token):
        """测试完整订单流程：添加购物车->创建订单->查看订单"""
        headers = {"Authorization": f"Bearer {user_token}"}
        
        # 1. 获取食品列表（需要认证）
        food_res = requests.get(f"{BASE_URL}/foods", headers=headers)
        assert food_res.status_code == 200
        food_data = food_res.json().get("data", {})
        if isinstance(food_data, dict):
            foods = food_data.get("items", [])
        elif isinstance(food_data, list):
            foods = food_data
        else:
            foods = []
        if not foods:
            pytest.skip("没有可用的食品数据")
        
        food_id = foods[0]["id"]
        
        # 2. 添加到购物车
        cart_res = requests.post(
            f"{BASE_URL}/cart",
            json={"food_id": food_id, "quantity": 2},
            headers=headers
        )
        assert cart_res.status_code in [200, 201]
        
        # 3. 查看购物车
        get_cart_res = requests.get(f"{BASE_URL}/cart", headers=headers)
        assert get_cart_res.status_code == 200
        
        # 4. 创建订单（需要包含items字段）
        order_res = requests.post(
            f"{BASE_URL}/orders",
            json={
                "items": [{"food_id": food_id, "quantity": 1}],
                "receiver_name": "测试收件人",
                "receiver_phone": "13500135000",
                "receiver_address": "集成测试地址",
            },
            headers=headers
        )
        assert order_res.status_code in [200, 201]
        
        order_id = order_res.json()["data"]["id"]
        
        # 5. 查看订单列表
        orders_res = requests.get(f"{BASE_URL}/orders", headers=headers)
        assert orders_res.status_code == 200
        
        # 6. 查看订单详情
        detail_res = requests.get(f"{BASE_URL}/orders/{order_id}", headers=headers)
        assert detail_res.status_code == 200


class TestSearchWorkflow(TestIntegration):
    """搜索功能测试"""

    def test_search_features(self, user_token):
        """测试各种搜索功能"""
        headers = {"Authorization": f"Bearer {user_token}"}
        
        # 关键词搜索（通过食品列表API）
        res1 = requests.get(f"{BASE_URL}/foods", params={"keyword": "牛奶"}, headers=headers)
        assert res1.status_code == 200
        
        # 语义搜索（POST /search/semantic）
        res2 = requests.post(f"{BASE_URL}/search/semantic", json={"query": "花生", "top_k": 5})
        assert res2.status_code == 200
        
        # 筛选搜索（POST /search/filter）
        res3 = requests.post(f"{BASE_URL}/search/filter", json={"category": "乳制品"})
        assert res3.status_code == 200
        
        # 过敏原筛选
        res4 = requests.post(f"{BASE_URL}/search/filter", json={"allergies": ["花生"]})
        assert res4.status_code == 200


class TestErrorHandling(TestIntegration):
    """错误处理测试"""

    def test_unauthorized_access(self):
        """测试未授权访问"""
        # 无token访问需要认证的接口
        res = requests.get(f"{BASE_URL}/users/profile")
        assert res.status_code in [401, 403]
    
    def test_invalid_token(self):
        """测试无效token"""
        headers = {"Authorization": "Bearer invalid_token"}
        res = requests.get(f"{BASE_URL}/users/profile", headers=headers)
        assert res.status_code in [401, 403]
    
    def test_admin_only_access(self, user_token):
        """测试普通用户访问管理员接口"""
        headers = {"Authorization": f"Bearer {user_token}"}
        res = requests.get(f"{BASE_URL}/users/list", headers=headers)
        assert res.status_code in [403, 400]
    
    def test_nonexistent_resource(self):
        """测试访问不存在的资源"""
        res = requests.get(f"{BASE_URL}/foods/99999999")
        assert res.status_code in [401, 403, 404]
    
    def test_invalid_data(self):
        """测试提交无效数据"""
        res = requests.post(
            f"{BASE_URL}/users/register",
            json={"password": "123"}  # 无手机号和邮箱
        )
        assert res.status_code in [400, 422]
