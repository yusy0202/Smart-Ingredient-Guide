"""
用户管理API单元测试
"""
import pytest
from fastapi.testclient import TestClient


class TestUserRegistration:
    """用户注册测试"""
    
    def test_register_success(self, client: TestClient):
        """测试用户注册成功"""
        response = client.post(
            "/api/v1/users/register",
            json={
                "phone": "13800138000",
                "password": "test123456",
                "nickname": "测试用户",
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "data" in data

    def test_register_with_email(self, client: TestClient):
        """测试邮箱注册"""
        response = client.post(
            "/api/v1/users/register",
            json={
                "email": "test_user@example.com",
                "password": "test123456",
                "nickname": "邮箱用户",
            }
        )
        assert response.status_code == 200

    def test_register_duplicate_phone(self, client: TestClient):
        """测试重复手机号注册"""
        # 第一次注册
        client.post(
            "/api/v1/users/register",
            json={
                "phone": "13900139001",
                "password": "test123456",
                "nickname": "用户1",
            }
        )
        # 重复注册
        response = client.post(
            "/api/v1/users/register",
            json={
                "phone": "13900139001",
                "password": "test123456",
                "nickname": "用户2",
            }
        )
        assert response.status_code == 400

    def test_register_no_phone_or_email(self, client: TestClient):
        """测试无手机号和邮箱注册"""
        response = client.post(
            "/api/v1/users/register",
            json={
                "password": "test123456",
                "nickname": "无联系方式用户",
            }
        )
        assert response.status_code == 400

    def test_register_weak_password(self, client: TestClient):
        """测试弱密码注册"""
        response = client.post(
            "/api/v1/users/register",
            json={
                "phone": "13800138002",
                "password": "123",  # 太短
                "nickname": "弱密码用户",
            }
        )
        assert response.status_code == 422


class TestUserLogin:
    """用户登录测试"""

    def test_login_success(self, client: TestClient):
        """测试登录成功"""
        # 先注册
        client.post(
            "/api/v1/users/register",
            json={
                "phone": "13700137000",
                "password": "login123456",
                "nickname": "登录测试用户",
            }
        )
        # 登录
        response = client.post(
            "/api/v1/users/login",
            json={
                "account": "13700137000",
                "password": "login123456",
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200
        assert "access_token" in data["data"]

    def test_login_wrong_password(self, client: TestClient):
        """测试错误密码登录"""
        # 先注册
        client.post(
            "/api/v1/users/register",
            json={
                "phone": "13600136000",
                "password": "correct123",
                "nickname": "密码测试用户",
            }
        )
        # 错误密码登录
        response = client.post(
            "/api/v1/users/login",
            json={
                "account": "13600136000",
                "password": "wrong123",
            }
        )
        assert response.status_code == 401

    def test_login_nonexistent_user(self, client: TestClient):
        """测试不存在的用户登录"""
        response = client.post(
            "/api/v1/users/login",
            json={
                "account": "19900199000",
                "password": "password123",
            }
        )
        assert response.status_code == 401

    def test_login_with_email(self, client: TestClient):
        """测试邮箱登录"""
        # 先注册
        client.post(
            "/api/v1/users/register",
            json={
                "email": "email_login@example.com",
                "password": "email123456",
                "nickname": "邮箱登录用户",
            }
        )
        # 邮箱登录
        response = client.post(
            "/api/v1/users/login",
            json={
                "account": "email_login@example.com",
                "password": "email123456",
            }
        )
        assert response.status_code == 200


class TestUserProfile:
    """用户资料测试"""

    def test_get_profile_unauthorized(self, client: TestClient):
        """测试未授权获取资料"""
        response = client.get("/api/v1/users/profile")
        assert response.status_code in [401, 403]

    def test_get_profile_authorized(self, client: TestClient):
        """测试授权获取资料"""
        # 注册并登录
        client.post(
            "/api/v1/users/register",
            json={
                "phone": "13500135000",
                "password": "profile123",
                "nickname": "资料用户",
            }
        )
        login_response = client.post(
            "/api/v1/users/login",
            json={
                "account": "13500135000",
                "password": "profile123",
            }
        )
        token = login_response.json()["data"]["access_token"]
        
        # 获取资料
        response = client.get(
            "/api/v1/users/profile",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["code"] == 200

    def test_update_profile(self, client: TestClient):
        """测试更新用户资料"""
        # 注册并登录
        client.post(
            "/api/v1/users/register",
            json={
                "phone": "13400134000",
                "password": "update123",
                "nickname": "原昵称",
            }
        )
        login_response = client.post(
            "/api/v1/users/login",
            json={
                "account": "13400134000",
                "password": "update123",
            }
        )
        token = login_response.json()["data"]["access_token"]
        
        # 更新资料
        response = client.put(
            "/api/v1/users/profile",
            json={"nickname": "新昵称"},
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200


class TestHealthProfile:
    """健康档案测试"""

    def test_create_health_profile(self, client: TestClient):
        """测试创建健康档案"""
        # 注册并登录
        client.post(
            "/api/v1/users/register",
            json={
                "phone": "13300133000",
                "password": "health123",
                "nickname": "健康档案用户",
            }
        )
        login_response = client.post(
            "/api/v1/users/login",
            json={
                "account": "13300133000",
                "password": "health123",
            }
        )
        token = login_response.json()["data"]["access_token"]
        
        # 创建健康档案（使用PUT方法）
        response = client.put(
            "/api/v1/users/health-profile",
            json={
                "height": 165,
                "weight": 55,
                "allergies": ["花生", "海鲜"],
                "aversions": ["糖", "油"],
                "diet_preference": "素食主义"
            },
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200

    def test_get_health_profile(self, client: TestClient):
        """测试获取健康档案"""
        # 注册并登录
        client.post(
            "/api/v1/users/register",
            json={
                "phone": "13200132000",
                "password": "gethealth123",
                "nickname": "获取档案用户",
            }
        )
        login_response = client.post(
            "/api/v1/users/login",
            json={
                "account": "13200132000",
                "password": "gethealth123",
            }
        )
        token = login_response.json()["data"]["access_token"]
        
        # 获取档案（还没创建应该返回空）
        response = client.get(
            "/api/v1/users/health-profile",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 200


class TestUserManagement:
    """管理员用户管理测试"""

    def test_list_users_as_admin(self, client: TestClient):
        """测试管理员获取用户列表"""
        # 使用管理员账号登录
        response = client.post(
            "/api/v1/users/login",
            json={
                "account": "13900139000",
                "password": "admin123",
            }
        )
        if response.status_code == 200:
            token = response.json()["data"]["access_token"]
            # 获取用户列表
            list_response = client.get(
                "/api/v1/users/list",
                headers={"Authorization": f"Bearer {token}"}
            )
            assert list_response.status_code == 200

    def test_list_users_as_normal_user(self, client: TestClient):
        """测试普通用户无法获取用户列表"""
        # 注册并登录普通用户
        client.post(
            "/api/v1/users/register",
            json={
                "phone": "13100131000",
                "password": "normal123",
                "nickname": "普通用户",
            }
        )
        login_response = client.post(
            "/api/v1/users/login",
            json={
                "account": "13100131000",
                "password": "normal123",
            }
        )
        token = login_response.json()["data"]["access_token"]
        
        # 尝试获取用户列表（应被拒绝）
        response = client.get(
            "/api/v1/users/list",
            headers={"Authorization": f"Bearer {token}"}
        )
        assert response.status_code == 403
