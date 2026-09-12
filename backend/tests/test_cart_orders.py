"""
购物车和订单API单元测试
"""
import pytest
from fastapi.testclient import TestClient


class TestCart:
    """购物车测试"""

    def _get_auth_token(self, client: TestClient):
        """获取认证token"""
        # 注册用户
        client.post(
            "/api/v1/users/register",
            json={
                "phone": "13800138001",
                "password": "cart123456",
                "nickname": "购物车用户",
            }
        )
        # 登录
        response = client.post(
            "/api/v1/users/login",
            json={
                "account": "13800138001",
                "password": "cart123456",
            }
        )
        return response.json()["data"]["access_token"]

    def test_get_cart_empty(self, client: TestClient):
        """测试获取空购物车"""
        token = self._get_auth_token(client)
        response = client.get(
            "/api/v1/cart",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200

    def test_add_to_cart(self, client: TestClient):
        """测试添加商品到购物车"""
        token = self._get_auth_token(client)
        # 先获取食品ID（需要认证）
        food_response = client.get("/api/v1/foods", headers={"Authorization": f"Bearer {token}"})
        data = food_response.json()
        # 处理不同的数据格式
        response_data = data.get("data", {})
        if isinstance(response_data, dict):
            items = response_data.get("items", [])
        elif isinstance(response_data, list):
            items = response_data
        else:
            items = []
        if items and len(items) > 0:
            food_id = items[0]["id"]
            # 添加到购物车
            response = client.post(
                "/api/v1/cart",
                json={"food_id": food_id, "quantity": 2},
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code in [200, 201]
        else:
            pytest.skip("食品列表为空，跳过测试")

    def test_remove_from_cart(self, client: TestClient):
        """测试从购物车移除商品"""
        token = self._get_auth_token(client)
        # 添加商品（需要认证）
        food_response = client.get("/api/v1/foods", headers={"Authorization": f"Bearer {token}"})
        data = food_response.json()
        # 处理不同的数据格式
        response_data = data.get("data", {})
        if isinstance(response_data, dict):
            items = response_data.get("items", [])
        elif isinstance(response_data, list):
            items = response_data
        else:
            items = []
        if items and len(items) > 0:
            food_id = items[0]["id"]
            # 先添加
            client.post(
                "/api/v1/cart",
                json={"food_id": food_id, "quantity": 1},
                headers={"Authorization": f"Bearer {token}"}
            )
            # 获取购物车项
            cart_response = client.get(
                "/api/v1/cart",
                headers={"Authorization": f"Bearer {token}"}
            )
            cart_data = cart_response.json()
            cart_response_data = cart_data.get("data", {})
            if isinstance(cart_response_data, dict):
                cart_items = cart_response_data.get("items", [])
            elif isinstance(cart_response_data, list):
                cart_items = cart_response_data
            else:
                cart_items = []
            if cart_items and len(cart_items) > 0:
                cart_item_id = cart_items[0]["id"]
                # 移除
                response = client.delete(
                    f"/api/v1/cart/{cart_item_id}",
                    headers={"Authorization": f"Bearer {token}"}
                )
                assert response.status_code == 200
            else:
                pytest.skip("购物车为空，跳过删除测试")
        else:
            pytest.skip("食品列表为空，跳过测试")


class TestOrders:
    """订单测试"""

    def _get_auth_token(self, client: TestClient):
        """获取认证token"""
        # 注册用户
        client.post(
            "/api/v1/users/register",
            json={
                "phone": "13700137001",
                "password": "order123456",
                "nickname": "订单用户",
            }
        )
        # 登录
        response = client.post(
            "/api/v1/users/login",
            json={
                "account": "13700137001",
                "password": "order123456",
            }
        )
        return response.json()["data"]["access_token"]

    def test_get_orders_empty(self, client: TestClient):
        """测试获取空订单列表"""
        token = self._get_auth_token(client)
        response = client.get(
            "/api/v1/orders",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200

    def test_create_order_from_cart(self, client: TestClient):
        """测试从购物车创建订单"""
        token = self._get_auth_token(client)
        # 先添加商品到购物车（获取食品列表需要认证）
        food_response = client.get("/api/v1/foods", headers={"Authorization": f"Bearer {token}"})
        data = food_response.json()
        # 处理不同的数据格式
        response_data = data.get("data", {})
        if isinstance(response_data, dict):
            items = response_data.get("items", [])
        elif isinstance(response_data, list):
            items = response_data
        else:
            items = []
        if items and len(items) > 0:
            food_id = items[0]["id"]
            client.post(
                "/api/v1/cart",
                json={"food_id": food_id, "quantity": 1},
                headers={"Authorization": f"Bearer {token}"}
            )
            # 创建订单
            response = client.post(
                "/api/v1/orders",
                json={
                    "address": "测试地址",
                    "phone": "13700137001",
                    "receiver": "测试收件人",
                },
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code in [200, 201]
        else:
            pytest.skip("食品列表为空，跳过测试")

    def test_get_order_detail(self, client: TestClient):
        """测试获取订单详情"""
        token = self._get_auth_token(client)
        # 先获取订单列表
        list_response = client.get(
            "/api/v1/orders",
            headers={"Authorization": f"Bearer {token}"}
        )
        data = list_response.json()
        # 处理不同的数据格式
        response_data = data.get("data", {})
        if isinstance(response_data, dict):
            orders = response_data.get("items", [])
        elif isinstance(response_data, list):
            orders = response_data
        else:
            orders = []
        if orders and len(orders) > 0:
            order_id = orders[0]["id"]
            # 获取订单详情
            response = client.get(
                f"/api/v1/orders/{order_id}",
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code == 200
        else:
            pytest.skip("订单列表为空，跳过测试")


class TestOrderAdmin:
    """管理员订单管理测试"""

    def test_admin_get_all_orders(self, client: TestClient):
        """测试管理员获取所有订单"""
        # 管理员登录
        login_response = client.post(
            "/api/v1/users/login",
            json={
                "account": "13900139000",
                "password": "admin123",
            }
        )
        if login_response.status_code == 200:
            token = login_response.json()["data"]["access_token"]
            # 获取所有订单
            response = client.get(
                "/api/v1/orders/all",
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code == 200

    def test_admin_update_order_status(self, client: TestClient):
        """测试管理员更新订单状态"""
        # 管理员登录
        login_response = client.post(
            "/api/v1/users/login",
            json={
                "account": "13900139000",
                "password": "admin123",
            }
        )
        if login_response.status_code == 200:
            token = login_response.json()["data"]["access_token"]
            # 获取订单列表
            list_response = client.get(
                "/api/v1/orders/all",
                headers={"Authorization": f"Bearer {token}"}
            )
            orders = list_response.json().get("data", {}).get("items", []) or []
            if orders:
                order_id = orders[0]["id"]
                # 更新状态
                response = client.put(
                    f"/api/v1/orders/{order_id}/status",
                    json={"status": "preparing"},
                    headers={"Authorization": f"Bearer {token}"}
                )
                assert response.status_code == 200
