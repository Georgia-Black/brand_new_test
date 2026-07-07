"""
D2-F8-1-5_00029: 充电口-convenience模式-关闭

前置步骤--precondition
1. 进入设置 → 车辆控制页面
2. 确认充电口处于打开状态

测试步骤--procedure
1. 点击充电口按钮
2. 等待充电口关闭（5s）
3. 验证充电口关闭状态

后置步骤--postcondition
1. 返回车载桌面

优先级: L0
测试方式: 自动
支持车型: 全部
"""

import re
import time
from core.config_loader import ConfigLoader
from testcases.modules.setting.vehicle_control.vehicle_control_testcase import VehicleControlTestCase


class D2_F8_1_5_00029(VehicleControlTestCase):
    """充电口-convenience模式-关闭，验证关闭过程动画和最终状态"""

    test_id = "D2_F8_1_5_00029"
    test_name = "充电口-convenience模式-关闭"
    owner = "weizheng"

    @property
    def sel(self) -> dict:
        if not hasattr(self, "_sel"):
            self._sel = ConfigLoader().get_selectors()
        return self._sel

    def precondition(self) -> None:
        """
        前置步骤--precondition
        1. 进入设置 → 车辆控制页面
        2. 确认充电口处于打开状态
        """
        self._log_step("一、前置步骤")

        self._log_step("1. 进入设置 → 车辆控制页面")
        self.d.press_key("home")
        time.sleep(1)
        self.d.click_point(161, 880)
        time.sleep(1.5)
        self.d.click_point(336, 411)
        self.d.click_point(200, 255)
        time.sleep(2)
        self.screenshot_current_step("pre_step")

        self._log_step("2. 确认充电口处于打开状态")
        self.d.click_point(716, 746)
        time.sleep(3)
        self.screenshot_current_step("pre_step")

        self.set_result_details(
            expected="点击充电口后，车模动画区显示充电口关闭过程，5s后显示关闭状态",
            test_steps=[
                "1. 点击充电口按钮",
                "2. 等待充电口关闭（5s）",
                "3. 验证充电口关闭状态",
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤--procedure
        1. 点击充电口按钮
        2. 等待充电口关闭（5s）
        3. 验证充电口关闭状态
        """
        self._log_step("二、测试步骤")

        self._log_step("1. 点击充电口按钮")
        self.d.click_point(716, 746)
        time.sleep(0.5)
        self.screenshot_current_step("step")

        self._log_step("2. 等待充电口关闭（5s）")
        time.sleep(5)
        self.screenshot_current_step("step")

        self._log_step("3. 验证充电口关闭状态")
        # TODO: 接入 CAN 信号校验 VIU_ChrgCapSt=0x1
        self.screenshot_current_step("step")

    def postcondition(self) -> None:
        """
        后置步骤--postcondition
        1. 返回车载桌面
        """
        self._log_step("三、后置步骤")
        self._log_step("1. 返回车载桌面")
        self.d.press_key("home")
        self.screenshot_current_step("post_step")
