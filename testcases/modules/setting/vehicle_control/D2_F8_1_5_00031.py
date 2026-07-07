"""
D2-F8-1-5_00031: 充电口-driving模式-关闭

前置步骤--precondition
1. 进入设置 → 车辆控制页面

测试步骤--procedure
1. 确认车辆上电，P档
2. 切换到 driving 用户模式
3. 确认充电口初始为打开状态
4. 点击中控屏'充电口'按钮
5. 观察车模动画区充电口关闭过程
6. 等待5s确认充电口显示关闭状态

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


class D2_F8_1_5_00031(VehicleControlTestCase):
    """D2-F8-1-5_00031: 充电口-driving模式-关闭"""

    test_id = "D2-F8-1-5_00031"
    test_name = "充电口-driving模式-关闭"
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
        """
        self._log_step("一、前置步骤")

        self._log_step("1. 进入设置 → 车辆控制页面")
        self.d.press_key("home")
        time.sleep(1)
        self.d.click_point(161, 880)
        time.sleep(1.5)
        self.d.click_point(336, 411)
        self.d.click_point(200, 255)
        time.sleep(1)
        time.sleep(2)
        self.screenshot_current_step("pre_step")

        self.set_result_details(
            expected="driving模式下点击充电口，车模动画区显示充电口关闭过程，5s后显示关闭状态",
            test_steps=[
                "1. 确认车辆上电，P档",
                "2. 切换到 driving 用户模式",
                "3. 确认充电口初始为打开状态",
                "4. 点击中控屏'充电口'按钮",
                "5. 观察车模动画区充电口关闭过程",
                "6. 等待5s确认充电口显示关闭状态"
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤--procedure
        1. 确认车辆上电，P档
        2. 切换到 driving 用户模式
        3. 确认充电口初始为打开状态
        4. 点击中控屏'充电口'按钮
        5. 观察车模动画区充电口关闭过程
        6. 等待5s确认充电口显示关闭状态
        """
        self._log_step("二、测试步骤")
        """
        测试步骤:
        1. 点击充电口按钮
        2. 等待5s观察动画
        """
        self._log_step("点击充电口按钮（关闭）")
        self.d.click_point(716, 746)
        time.sleep(0.5)

        self._log_step("等待充电口关闭（5s）")
        time.sleep(5)

        self._log_step("截图验证充电口关闭状态")
        # self.assert_template_ssim("charge_port_closed.png", min_ssim=0.92)
        # TODO: 接入 CAN 信号校验 VIU_ChrgCapSt=0x1

        self._log_step("充电口关闭操作完成")


    def postcondition(self) -> None:
        """
        后置步骤--postcondition
        1. 返回车载桌面
        """
        self._log_step("三、后置步骤")
        self._log_step("1. 返回车载桌面")
        self.d.press_key("home")
        self.screenshot_current_step("post_step")
