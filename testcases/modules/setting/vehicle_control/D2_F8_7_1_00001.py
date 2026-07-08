"""
D2-F8-7-1_00001: 充电口控制-开关控制

前置步骤--precondition
1. 进入设置 → 车辆控制页面

测试步骤--procedure
1. 确认车辆上电，P档
2. 确认用户模式为 convenience
3. 进入车辆设置 → 车辆控制
4. 点击充电口打开 → 等待3s → 截屏比对 charge_port_opened.png + 信号校验
5. 点击充电口关闭 → 等待3s → 截屏比对 charge_port_closed.png + 信号校验

后置步骤--postcondition
1. 返回车载桌面

优先级: L0
测试方式: 自动
支持车型: 全部
"""

import time
from testcases.modules.setting.vehicle_control.vehicle_control_testcase import VehicleControlTestCase


class D2_F8_7_1_00001(VehicleControlTestCase):
    """D2-F8-7-1_00001: 充电口控制-开关控制"""

    test_id = "D2-F8-7-1_00001"
    test_name = "充电口控制-开关控制"
    owner = "weizheng"

    def precondition(self) -> None:
        """
        前置步骤--precondition
        1. 进入设置 → 车辆控制页面
        """
        self._log_step("一、前置步骤")
        self._log_step("1. 进入设置 → 车辆控制页面")
        self.navigate_to_vehicle_control()
        self.screenshot_current_step("pre_step")

        self.set_result_details(
            expected="",
            test_steps=[
                "1. 确认车辆上电，P档",
                "2. 确认用户模式为 convenience",
                "3. 进入车辆设置 → 车辆控制",
                "4. 点击充电口打开 → 等待3s → 截屏比对 charge_port_opened.png + 信号校验",
                "5. 点击充电口关闭 → 等待3s → 截屏比对 charge_port_closed.png + 信号校验"
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤--procedure
        1. 确认车辆上电，P档
        2. 确认用户模式为 convenience
        3. 进入车辆设置 → 车辆控制（已在 precondition 中完成）
        4. 点击充电口打开 → 截屏比对 + 信号校验
        5. 点击充电口关闭 → 截屏比对 + 信号校验
        """
        self._log_step("二、测试步骤")

        # Step 4: 确保先关闭，再打开
        self._log_step("确保初始关闭 → 点击充电口打开")
        self.d.click_point(716, 746)  # 关闭
        time.sleep(3)
        self.d.click_point(716, 746)  # 打开
        time.sleep(3)

        # 截屏比对打开状态（车模区域 SSIM）
        self.capture_screenshot("charge_port_opened")
        self.compare_car_area_ssim("charge_port_car_open.png", "打开状态")

        # 信号校验
        self.assert_can_signal(
            self._checker.assert_charge_port_opened,
            "setChargeStatus=true, state=1",
        )

        # Step 5: 关闭充电口
        self._log_step("点击充电口关闭")
        self.d.click_point(716, 746)
        time.sleep(3)

        # 截屏比对关闭状态（车模区域 SSIM）
        self.capture_screenshot("charge_port_closed")
        self.compare_car_area_ssim("charge_port_car_close.png", "关闭状态")

        # 信号校验
        self.assert_can_signal(
            self._checker.assert_charge_port_closed,
            "setChargeStatus=false, state=0",
        )

        self._log_step("充电口开关控制校验完成 ✓")
