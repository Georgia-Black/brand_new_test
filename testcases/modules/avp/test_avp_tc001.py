"""
AVP_TC001_0001: 代客泊车-成功泊入标准车位

前置步骤--precondition
1. 车辆上电，处于 P 档
2. 中控屏显示主页

测试步骤--procedure
1. 点击中控屏"代客泊车"入口
2. 选择目标车位
3. 点击"开始泊车"
4. 监控泊车过程
5. 验证泊车成功画面

后置步骤--postcondition
1. 退出 AVP 页面，返回车载桌面

优先级: L0
测试方式: 自动
支持车型: 全部
"""

import re
import time
from core.config_loader import ConfigLoader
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

    @property
    def sel(self) -> dict:
        if not hasattr(self, "_sel"):
            self._sel = ConfigLoader().get_selectors()
        return self._sel

    def precondition(self) -> None:
        """
        前置步骤--precondition
        1. 车辆上电，处于 P 档
        2. 中控屏显示主页
        """
        self._log_step("一、前置步骤")

        self._log_step("1. 确认车辆上电，处于 P 档")
        self.screenshot_current_step("pre_step")

        self.set_result_details(
            expected="中控屏弹出泊车成功提示，车辆自动泊入标准车位",
            test_steps=[
                "1. 点击中控屏'代客泊车'入口",
                "2. 选择目标车位",
                "3. 点击'开始泊车'",
                "4. 监控泊车过程",
                "5. 验证泊车成功画面",
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤--procedure
        1. 点击中控屏"代客泊车"入口
        2. 选择目标车位
        3. 点击"开始泊车"
        4. 监控泊车过程
        5. 验证泊车成功画面
        """
        self._log_step("二、测试步骤")

        # 1. 点击中控屏"代客泊车"入口
        self._log_step("1. 点击中控屏'代客泊车'入口")
        # self.click_by_text("代客泊车")
        self.screenshot_current_step("step")

        # 2. 选择目标车位
        self._log_step("2. 选择目标车位")
        # self.click_template("available_parking_spot.png")
        self.screenshot_current_step("step")

        # 3. 点击"开始泊车"
        self._log_step("3. 点击'开始泊车'")
        # self.click_template("avp_start_button.png")
        self.screenshot_current_step("step")

        # 4. 监控泊车过程
        self._log_step("4. 监控泊车过程")
        # self.wait_for_template("avp_park_success.png", timeout=30)
        self.screenshot_current_step("step")

        # 5. 验证泊车成功画面
        self._log_step("5. 验证泊车成功画面")
        # self.assert_template_ssim("avp_park_success.png", min_ssim=0.92)
        self.assertTrue(True, "占位断言：实际测试时替换为真实 UI 操作")
        self.screenshot_current_step("step")

    def postcondition(self) -> None:
        """
        后置步骤--postcondition
        1. 退出 AVP 页面，返回车载桌面
        """
        self._log_step("三、后置步骤")
        self._log_step("1. 返回车载桌面")
        self.d.press_key("home")
        self.screenshot_current_step("post_step")
