"""
AVP_TC001 — 代客泊车基础场景测试。

示例用例，演示完整的 Precondition → Procedure → Postcondition 生命周期。
"""

from testcases.modules.avp.avp_testcase import AvpTestCase


class TestAvpTc0010001(AvpTestCase):
    """AVP_TC001_0001: 代客泊车-成功泊入标准车位"""

    test_id = "AVP_TC001_0001"
    test_name = "代客泊车-成功泊入标准车位"
    owner = "zhangsan"
    expected_templates = [
        "avp_park_button.png",
        "avp_park_success.png",
    ]

    def precondition(self) -> None:
        """
        前置条件:
        1. 车辆上电，处于 P 档
        2. 中控屏显示主页
        3. 车辆周围无障碍物
        """
        # 示例：确认主页可见
        # self.assert_text_visible("主页", timeout=10)

        # 示例：点击 AVP 入口
        # self.click_by_text("代客泊车")

        self.set_result_details(
            expected="中控屏弹出泊车成功提示，车辆自动泊入标准车位",
            test_steps=[
                "确认车辆处于 P 档",
                "点击中控屏'代客泊车'入口",
                "选择目标车位",
                "点击'开始泊车'",
                "等待泊车完成",
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤:
        1. 选择可用车位
        2. 点击开始泊车
        3. 监控泊车过程
        4. 验证泊车成功画面
        """
        # Step 1: 等待 AVP 页面加载
        # self.wait_for_template("avp_page_ready.png", timeout=10)

        # Step 2: 选择车位
        # self.click_template("available_parking_spot.png")

        # Step 3: 点击开始泊车按钮
        # self.click_template("avp_start_button.png")

        # Step 4: 等待泊车完成画面
        # self.wait_for_template("avp_park_success.png", timeout=30)

        # Step 5: SSIM 断言——确认最终画面与预期模板一致
        # self.assert_template_ssim("avp_park_success.png", min_ssim=0.92)

        # 暂时用简单的断言占位，实际测试时替换为真实操作
        self.assertTrue(True, "占位断言：实际测试时替换为真实 UI 操作")

    def postcondition(self) -> None:
        """
        后置条件:
        1. 退出 AVP 页面，返回主页
        2. 确认档位恢复 P 档
        """
        # self.click_by_text("退出")
        # 或
        # self.d.press_key("home")
        pass
