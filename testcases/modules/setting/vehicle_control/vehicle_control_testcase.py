"""
车辆控制模块测试基类。

继承自 SettingTestCase，额外提供:
    - 坐标导航到车辆控制页面
    - 车模区域 SSIM 图像比对
    - CAN 信号校验断言
"""

import time

import cv2
import numpy as np

from testcases.modules.setting.setting_testcase import SettingTestCase


class VehicleControlTestCase(SettingTestCase):
    """车辆控制模块测试用例基类。

    子类自动获得:
        navigate_to_vehicle_control — 通过硬编码坐标导航到车辆控制页面
        compare_car_area_ssim       — 截取车模区域进行 SSIM 比对
        assert_can_signal            — 执行 CAN 信号校验并断言通过
    """

    _module_name = "车辆控制"
    module = "车辆控制"

    # ==================================================================
    # 导航
    # ==================================================================

    def navigate_to_vehicle_control(self) -> None:
        """导航到设置 → 车辆控制页面（硬编码坐标方式）。

        导航序列:
            home → 应用与服务 (161, 880) → 设置图标 (336, 411) → 车辆控制 tab (200, 255)

        每个步骤之间插入 sleep 等待页面加载，最后等待 3s 确保页面稳定。
        此方法适用于需要通过应用抽屉进入设置的场景（convenience / driving 模式）。
        """
        self.d.press_key("home")
        time.sleep(1)
        self.d.click_point(161, 880)   # 应用与服务
        time.sleep(1.5)
        self.d.click_point(336, 411)   # 设置图标
        time.sleep(1.5)
        self.d.click_point(200, 255)   # 车辆控制 tab
        time.sleep(3)

    # ==================================================================
    # 图像比对
    # ==================================================================

    def compare_car_area_ssim(self, template_name: str, description: str,
                              crop_region: tuple = (0, 656, 480, 1920),
                              min_ssim: float = 0.85) -> float:
        """截取车模区域并与模板进行 SSIM 结构相似度比对。

        从当前屏幕截图中裁剪出车模动画区域（默认 y:0-656, x:480-1920），
        与预存模板计算 SSIM 值，并断言不低于阈值。

        典型使用场景: 充电口打开/关闭后，校验车模动画区是否正确显示了
        打开状态或关闭状态。

        Args:
            template_name: 模板图片文件名，如 "charge_port_car_open.png"。
            description:   状态描述，用于日志输出，如 "打开状态"、"关闭状态"。
            crop_region:   裁剪区域 (y_start, y_end, x_start, x_end)，
                           默认 (0, 656, 480, 1920) 为车模动画区。
            min_ssim:      最低通过阈值，默认 0.85。

        Returns:
            float: 计算得到的 SSIM 分数（0~1，越高越相似）。

        Raises:
            AssertionError: SSIM 低于 min_ssim 阈值时测试失败。
        """
        self._log_step(f"截屏比对充电口{description}")
        pil = self.d.screenshot_pil()
        frame = cv2.cvtColor(np.array(pil), cv2.COLOR_RGB2BGR)
        y1, y2, x1, x2 = crop_region
        car_area = frame[y1:y2, x1:x2]
        ssim_score = self.matcher.compute_ssim(car_area, template_name)
        self._log_step(f"  SSIM {description}相似度: {ssim_score:.4f}")
        self.assertGreaterEqual(
            ssim_score, min_ssim,
            f"车模{description} SSIM={ssim_score:.4f} < {min_ssim}",
        )
        return ssim_score

    # ==================================================================
    # CAN 信号校验
    # ==================================================================

    def assert_can_signal(self, check_fn, description: str,
                          timeout: float = 1.0) -> None:
        """执行 CAN 信号校验并断言通过。

        封装了 "调用校验函数 → 打印匹配结果 → 打印原始信号行 → 断言" 的
        标准模式。用于验证车辆控制操作（如充电口开关）是否触发了正确的
        CAN 总线信号。

        Args:
            check_fn:    校验 callable，如 self._checker.assert_charge_port_opened。
                         接收 timeout 参数，返回包含 matched / raw_lines 的结果对象。
            description: 信号描述，用于日志和失败消息，如 "setChargeStatus=true, state=1"。
            timeout:     信号等待超时时间（秒），默认 1.0。

        Raises:
            AssertionError: 信号未匹配到预期值时测试失败。
        """
        self._log_step(f"信号校验: {description}")
        result = check_fn(timeout=timeout)
        self._log_step(f"  信号匹配={result.matched}")
        for line in result.raw_lines:
            self._log_step(f"    {line[:120]}")
        self.assertTrue(result.matched, f"{description}信号校验失败: {result.matched}")
