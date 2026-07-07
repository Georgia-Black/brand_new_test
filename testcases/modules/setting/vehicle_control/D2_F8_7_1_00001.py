"""
D2-F8-7-1_00001: 车窗控制-升降控制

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

import re
import time
from core.config_loader import ConfigLoader
from testcases.modules.setting.vehicle_control.vehicle_control_testcase import VehicleControlTestCase


class D2_F8_7_1_00001(VehicleControlTestCase):
    """D2-F8-7-1_00001: 充电口控制-开关控制"""

    test_id = "D2-F8-7-1_00001"
    test_name = "车窗控制-升降控制"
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
        3. 进入车辆设置 → 车辆控制
        4. 点击充电口打开 → 等待3s → 截屏比对 charge_port_opened.png + 信号校验
        5. 点击充电口关闭 → 等待3s → 截屏比对 charge_port_closed.png + 信号校验
        """
        self._log_step("二、测试步骤")
        """
        测试步骤:
        1. 进入车辆控制页面
        2. 打开充电口 → 截屏比对 + 信号校验
        3. 关闭充电口 → 截屏比对 + 信号校验
        """
        # Step 1: 进入设置 → 车辆控制
        self._log_step("进入设置 → 车辆控制")
        self.d.click_point(161, 880)  # 应用与服务
        time.sleep(1.5)
        self.d.click_point(336, 411)  # 设置
        time.sleep(2)
        self.d.click_point(200, 255)  # 车辆控制
        time.sleep(1)

        # Step 2: 确保先关闭，再打开
        self._log_step("确保初始关闭 → 点击充电口打开")
        self.d.click_point(716, 746)  # 关闭
        time.sleep(3)
        self.d.click_point(716, 746)  # 打开
        time.sleep(3)

        # 截屏比对打开状态（车模区域 SSIM）
        self._log_step("截屏比对充电口打开状态")
        self.capture_screenshot("charge_port_opened")
        pil = self.d.screenshot_pil()
        frame = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        car_area = frame[0:656, 480:1920]  # 车模区域
        ssim_score = self.matcher.compute_ssim(car_area, "charge_port_car_open.png")
        self._log_step(f"  SSIM 打开状态相似度: {ssim_score:.4f}")
        self.assertGreaterEqual(ssim_score, 0.85, f"车模打开状态 SSIM={ssim_score:.4f} < 0.85")

        # 信号校验
        self._log_step("信号校验: setChargeStatus=true, state=1")
        result = self._checker.assert_charge_port_opened(timeout=1)
        self._log_step(f"  信号匹配={result.matched}")
        for line in result.raw_lines:
            self._log_step(f"    {line[:120]}")
        self.assertTrue(result.matched, f"打开信号校验失败: {result.matched}")

        # Step 3: 关闭充电口
        self._log_step("点击充电口关闭")
        self.d.click_point(716, 746)
        time.sleep(3)

        # 截屏比对关闭状态（车模区域 SSIM）
        self._log_step("截屏比对充电口关闭状态")
        self.capture_screenshot("charge_port_closed")
        pil = self.d.screenshot_pil()
        frame = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        car_area = frame[0:656, 480:1920]  # 车模区域
        ssim_score = self.matcher.compute_ssim(car_area, "charge_port_car_close.png")
        self._log_step(f"  SSIM 关闭状态相似度: {ssim_score:.4f}")
        self.assertGreaterEqual(ssim_score, 0.85, f"车模关闭状态 SSIM={ssim_score:.4f} < 0.85")

        # 信号校验
        self._log_step("信号校验: setChargeStatus=false, state=0")
        result = self._checker.assert_charge_port_closed(timeout=1)
        self._log_step(f"  信号匹配={result.matched}")
        for line in result.raw_lines:
            self._log_step(f"    {line[:120]}")
        self.assertTrue(result.matched, f"关闭信号校验失败: {result.matched}")

        self._log_step("充电口开关控制校验完成 ✓")


    def postcondition(self) -> None:
        """
        后置步骤--postcondition
        1. 返回车载桌面
        """
        self._log_step("三、后置步骤")
        self._log_step("1. 返回车载桌面")
        self.d.press_key("home")
        self.screenshot_current_step("post_step")
