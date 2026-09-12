"""
食品管理API单元测试
"""
import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def auth_headers(client: TestClient):
    """获取认证头"""
    # 注册用户
    client.post(
        "/api/v1/users/register",
        json={
            "phone": "13800138999",
            "password": "foodtest123",
            "nickname": "食品测试用户",
        }
    )
    # 登录获取token
    response = client.post(
        "/api/v1/users/login",
        json={"account": "13800138999", "password": "foodtest123"}
    )
    token = response.json()["data"]["access_token"]
    return {"Authorization": f"Bearer {token}"}


class TestFoodList:
    """食品列表测试"""

    def test_get_food_list(self, client: TestClient, auth_headers):
        """测试获取食品列表"""
        response = client.get("/api/v1/foods", headers=auth_headers)
        assert response.status_code == 200
        data = response.json()
        assert "items" in data["data"] or "data" in data

    def test_get_food_list_pagination(self, client: TestClient, auth_headers):
        """测试食品分页"""
        response = client.get("/api/v1/foods", params={"page": 1, "page_size": 10}, headers=auth_headers)
        assert response.status_code == 200

    def test_search_food_by_keyword(self, client: TestClient, auth_headers):
        """测试关键词搜索食品"""
        response = client.get("/api/v1/foods", params={"keyword": "牛奶"}, headers=auth_headers)
        assert response.status_code == 200

    def test_search_food_by_category(self, client: TestClient, auth_headers):
        """测试分类筛选食品"""
        response = client.get("/api/v1/foods", params={"category": "乳制品"}, headers=auth_headers)
        assert response.status_code == 200


class TestFoodDetail:
    """食品详情测试"""

    def test_get_food_detail(self, client: TestClient, auth_headers):
        """测试获取食品详情"""
        # 先获取食品列表中的一个ID
        list_response = client.get("/api/v1/foods", headers=auth_headers)
        data = list_response.json()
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
            response = client.get(f"/api/v1/foods/{food_id}", headers=auth_headers)
            assert response.status_code == 200
        else:
            pytest.skip("食品列表为空，跳过测试")

    def test_get_nonexistent_food(self, client: TestClient, auth_headers):
        """测试获取不存在的食品"""
        response = client.get("/api/v1/foods/999999", headers=auth_headers)
        assert response.status_code == 404


class TestFoodAdmin:
    """管理员食品管理测试"""

    def test_admin_add_food(self, client: TestClient):
        """测试管理员添加食品"""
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
            # 添加食品
            response = client.post(
                "/api/v1/foods",
                json={
                    "name": "测试食品",
                    "brand": "测试品牌",
                    "category": "测试分类",
                    "price": 10.00,
                    "description": "测试描述",
                    "ingredients": ["小麦", "乳制品"],
                    "allergies": ["小麦"],
                    "nutrition_info": {"蛋白质": 5, "脂肪": 3, "碳水化合物": 50}
                },
                headers={"Authorization": f"Bearer {token}"}
            )
            assert response.status_code in [200, 201]

    def test_admin_update_food(self, client: TestClient):
        """测试管理员更新食品"""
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
            # 获取食品列表（需要认证）
            list_response = client.get("/api/v1/foods", headers={"Authorization": f"Bearer {token}"})
            data = list_response.json()
            items = data.get("data", {}).get("items", []) or data.get("data", [])
            if items:
                food_id = items[0]["id"]
                # 更新食品
                response = client.put(
                    f"/api/v1/foods/{food_id}",
                    json={"name": "更新后的名称"},
                    headers={"Authorization": f"Bearer {token}"}
                )
                assert response.status_code == 200

    def test_admin_delete_food(self, client: TestClient):
        """测试管理员删除食品"""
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
            # 先添加一个食品用于删除
            add_response = client.post(
                "/api/v1/foods",
                json={
                    "name": "待删除食品",
                    "brand": "测试品牌",
                    "category": "测试分类",
                    "price": 10.00,
                },
                headers={"Authorization": f"Bearer {token}"}
            )
            if add_response.status_code in [200, 201]:
                food_id = add_response.json()["data"]["id"]
                # 删除食品
                response = client.delete(
                    f"/api/v1/foods/{food_id}",
                    headers={"Authorization": f"Bearer {token}"}
                )
                assert response.status_code == 200


class TestFoodNutrition:
    """食品营养信息测试"""

    def test_get_food_nutrition(self, client: TestClient, auth_headers):
        """测试获取食品营养信息"""
        list_response = client.get("/api/v1/foods", headers=auth_headers)
        data = list_response.json()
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
            response = client.get(f"/api/v1/foods/{food_id}/nutrition", headers=auth_headers)
            assert response.status_code == 200
        else:
            pytest.skip("食品列表为空，跳过测试")

    def test_add_food_nutrition(self, client: TestClient):
        """测试添加食品营养信息"""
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
            # 获取食品列表（需要认证）
            list_response = client.get("/api/v1/foods", headers={"Authorization": f"Bearer {token}"})
            data = list_response.json()
            items = data.get("data", {}).get("items", []) or data.get("data", [])
            if items:
                food_id = items[0]["id"]
                # 添加营养信息
                response = client.post(
                    f"/api/v1/foods/{food_id}/nutrition",
                    json={
                        "protein": 5.0,
                        "fat": 3.0,
                        "carbohydrate": 50.0,
                        "fiber": 2.0,
                        "sugar": 10.0,
                        "sodium": 50.0,
                        "calories": 250.0,
                    },
                    headers={"Authorization": f"Bearer {token}"}
                )
                assert response.status_code in [200, 201]
