# test_base.py - 定义测试基类
import pytest


class BaseTest:
    """测试基类，封装通用的前置/后置逻辑"""
    # 公共属性（所有子类共享）
    base_url = "http://192.168.8.68:8080"
    test_account = "test_user"

    def setup_method(self):
        """pytest的前置方法（每个测试方法执行前运行），子类自动继承"""
        print(f"\n【前置操作】连接{self.base_url}，登录账号{self.test_account}")
        # 实际场景中可添加：初始化请求会话、创建测试数据、启动浏览器等

    def teardown_method(self):
        """pytest的后置方法（每个测试方法执行后运行），子类自动继承"""
        print("【后置操作】清理测试数据，关闭连接")
        # 实际场景中可添加：删除测试数据、关闭浏览器、断开数据库连接等

    # 通用方法（子类可直接调用）
    def assert_response_success(self, response):
        """封装通用断言：验证接口响应成功"""
        assert response.status_code == 200
        assert response.json()["code"] == 0
        assert response.json()["msg"] == "success"

    def steps(text):
        print(text)


# test_demo.py - 测试子类（继承基类）
class TestUser(BaseTest):
    """用户模块测试类（继承基类的所有特性）"""

    def test_get_user_info(self):
        """测试获取用户信息接口"""
        # 可直接使用基类的属性和方法
        print(f"执行测试：获取{self.test_account}的信息")

        # 模拟接口请求（实际场景替换为真实请求）
        class MockResponse:
            status_code = 200

            def json(self):
                return {"code": 0, "msg": "success", "data": {"name": self.test_account}}

        response = MockResponse()
        # 调用基类的通用断言方法
        self.assert_response_success(response)


class TestOrder(BaseTest):
    """订单模块测试类（同样继承基类）"""

    def test_create_order(self):
        """测试创建订单接口"""
        print(f"执行测试：{self.test_account}创建订单")
        # 同样可使用基类的属性和断言方法
        pass
