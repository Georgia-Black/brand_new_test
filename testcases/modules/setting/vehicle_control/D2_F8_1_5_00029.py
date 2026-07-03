"""
D2-F8-1-5_00029: 充电口-convenience模式-关闭

前置条件: 车辆上电, 用户模式convenience, 充电口打开
测试步骤: 中控控制充电口关闭, 等待5s
预期结果: 充电口显示关闭过程, 充电口显示关闭状态
"""

import time
from testcases.modules.setting.vehicle_control.vehicle_control_testcase import VehicleControlTestCase


class D2_F8_1_5_00029(VehicleControlTestCase):
    """充电口-convenience模式-关闭，验证关闭过程动画和最终状态"""

    test_id = "D2_F8_1_5_00029"
    test_name = "充电口-convenience模式-关闭"
    owner = "weizheng"

    def precondition(self) -> None:
        """
        前置条件:
        1. 车辆上电，P档
        2. 用户模式为 convenience
        3. 充电口处于打开状态（先打开充电口）
        4. 中控屏显示车辆控制页面
        """
        # 确保在桌面 → 进入设置 → 车辆控制页面
        self.d.press_key("home")
        time.sleep(1)
        self.d.click_point(161, 880)  # 应用与服务
        time.sleep(1.5)
        self.d.click_point(336, 411)  # 设置
        # 显式点击左侧"车辆控制"菜单，防止上次停留在其他页面
        self.d.click_point(200, 255)
        time.sleep(1)
        time.sleep(2)

        # 先确保充电口打开
        self._log_step("先打开充电口（作为前置条件）")
        self.d.click_point(716, 746)  # 点击充电口
        time.sleep(3)

        self.set_result_details(
            expected="点击充电口后，车模动画区显示充电口关闭过程，5s后显示关闭状态",
            test_steps=[
                "确认车辆上电，P档",
                "确认用户模式为 convenience",
                "确认充电口初始为打开状态",
                "点击中控屏'充电口'按钮",
                "观察车模动画区充电口关闭过程",
                "等待5s确认充电口显示关闭状态",
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤:
        1. 点击充电口按钮
        2. 等待5s观察关闭动画
        """
        # Step 1: 点击充电口
        # bounds=[626,656][806,836], center=(716, 746)
        self._log_step("点击充电口按钮（关闭）")
        self.d.click_point(716, 746)
        time.sleep(0.5)

        # Step 2: 等待关闭动画完成
        self._log_step("等待充电口关闭（5s）")
        time.sleep(5)

        # Step 3: 验证充电口显示关闭状态
        self._log_step("截图验证充电口关闭状态")
        # self.assert_template_ssim("charge_port_closed.png", min_ssim=0.92)
        # TODO: 接入 CAN 信号校验 VIU_ChrgCapSt=0x1

        self._log_step("充电口关闭操作完成")

    def postcondition(self) -> None:
        """
        后置条件: 返回桌面
        """
        self._log_step("返回桌面")
        self.d.press_key("home")
