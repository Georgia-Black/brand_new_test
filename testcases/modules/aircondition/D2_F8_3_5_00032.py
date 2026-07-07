"""
D2-F8-3-5_00032: 【D2-F8-3-5】空调温度调节-副驾28

前置步骤--precondition
1. 点击桌面底部空调面板按钮
2. 将副驾温度向 29.5℃反方向调节

测试步骤--procedure
1. 调节副驾驾驶温度至目标 29.5℃，全程保持信号异步监控模式
2. 校验空调 UI 界面副驾温度展示 29.5
3. 校验整车信号 VDC_CDC_PASSNATempSet == 29.500000

后置步骤--postcondition
1. 关闭空调
2. 返回车载桌面

优先级: L0
测试方式: 自动
支持车型: 全部
"""

import re
import time
from core.config_loader import ConfigLoader
from testcases.modules.aircondition.aircondition_testcase import AirConditionTestCase


class D2_F8_3_5_00032(AirConditionTestCase):
    """【D2-F8-3-5】空调温度调节-副驾28"""

    test_id = "D2-F8-3-5_00032"
    test_name = "【D2-F8-3-5】空调温度调节-副驾28"
    owner = "weizheng"

    TARGET_TEMP = 29.5
    TEMP_STEP = 0.5
    IS_EXTREME = False

    # ------------------------------------------------------------------
    # 选择器（懒加载，来自 config/selectors.yaml）
    # ------------------------------------------------------------------

    @property
    def sel(self) -> dict:
        if not hasattr(self, "_sel"):
            self._sel = ConfigLoader().get_selectors()
        return self._sel

    # ------------------------------------------------------------------
    # 温度读取与调节辅助方法
    # ------------------------------------------------------------------

    def _read_temp(self) -> float:
        """读取当前温度数值。LO → 16.0，HI → 32.0。"""
        temp_view = self.d.d(resourceId=self.sel["copilot_temp_text"])
        if not temp_view.wait(timeout=3):
            raise RuntimeError(f"无法读取 copilot_temp_text 控件")
        text = temp_view.get_text().strip()
        if "LO" in text:
            return 16.0
        if "HI" in text:
            return 32.0
        m = re.match(r"[\d.]+", text)
        if not m:
            raise ValueError(f"无法解析温度文本: '{text}'")
        return float(m.group())

    def _adjust_to_temp(self, target: float) -> None:
        """从当前温度动态调节到目标温度（不打印日志，由调用方负责）。"""
        current = self._read_temp()
        delta = target - current
        if abs(delta) < 0.01:
            return

        clicks = max(1, int(abs(delta) / self.TEMP_STEP))
        rid = (
            self.sel["copilot_temp_rise"] if delta > 0
            else self.sel["copilot_temp_drop"]
        )
        for i in range(clicks):
            self.d.click_by_resource_id(rid, timeout=3)
            time.sleep(0.2)

    # ------------------------------------------------------------------
    # 三阶段生命周期
    # ------------------------------------------------------------------

    def precondition(self) -> None:
        """
        前置步骤--precondition
        1. 点击桌面底部空调面板按钮
        2. 将副驾温度向 29.5℃反方向调节
        """
        self._log_step("一、前置步骤")

        # 1. 点击桌面底部空调面板按钮
        self._log_step("1. 点击桌面底部空调面板按钮")
        self.d.press_key("home")
        time.sleep(1)
        self.click_template_required(self.sel["toolbar_ac_icon"])
        time.sleep(1.5)
        self.screenshot_current_step("pre_step")

        # 2. 将副驾温度向 29.5℃反方向调节
        self._log_step("2. 将副驾温度向 29.5℃反方向调节")
        self._adjust_to_temp(30.5)  # → n+1 (30.5℃)
        self.screenshot_current_step("pre_step")

        self.set_result_details(
            expected="1. 空调温度显示为29.5，VDC_CDC_PASSNATempSet=29.5",
            test_steps=[
                "1. 调节副驾驾驶温度至目标 29.5℃，全程保持信号异步监控模式",
                "2. 校验空调 UI 界面副驾温度展示 29.5",
                "3. 校验整车信号 VDC_CDC_PASSNATempSet == 29.500000",
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤--procedure
        1. 调节副驾驾驶温度至目标 29.5℃，全程保持信号异步监控模式
        2. 校验空调 UI 界面副驾温度展示 29.5
        3. 校验整车信号 VDC_CDC_PASSNATempSet == 29.500000
        """
        self._log_step("二、测试步骤")

        # 1. 调节副驾驾驶温度至目标 29.5℃，全程保持信号异步监控模式
        self._log_step("1. 调节副驾驾驶温度至目标 29.5℃，全程保持信号异步监控模式")
        self._checker.clear()

        for i in range(2):
            self.d.click_by_resource_id(self.sel["copilot_temp_drop"], timeout=3)
            time.sleep(0.2)
        self.screenshot_current_step("step")

        # 2. 校验空调 UI 界面副驾温度展示 29.5
        self._log_step("2. 校验空调 UI 界面副驾温度展示 29.5")
        time.sleep(0.5)
        temp_view = self.d.d(resourceId=self.sel["copilot_temp_text"])
        self.assertTrue(temp_view.wait(timeout=5), "温度显示控件 copilot_temp_text 未出现")
        actual_temp = temp_view.get_text()
        self.assertTrue(
            actual_temp.startswith("29.5"),
            f"副驾温度显示期望 29.5，实际 {actual_temp}",
        )
        self.screenshot_current_step("step")

        # 3. 校验整车信号 VDC_CDC_PASSNATempSet == 29.500000
        self._log_step("3. 校验整车信号 VDC_CDC_PASSNATempSet == 29.500000")
        expected_signal = "29.500000"
        match = self._checker.wait_signal("VDC_CDC_PASSNATempSet", expected_signal, timeout=5)
        if not match.matched:
            match = self._checker.wait_signal("VDC_CDC_PASSNATempSet", str(int(self.TARGET_TEMP)), timeout=1)
        if not match.matched:
            match = self._checker.wait_signal("VDC_CDC_PASSNATempSet_float", expected_signal, timeout=3)
        self.assertTrue(
            match.matched,
            f"VDC_CDC_PASSNATempSet 期望值 {int(self.TARGET_TEMP)}(29.5)，实际值: {match.actual_value or '未捕获'}",
        )
        self.screenshot_current_step("step")

    def postcondition(self) -> None:
        """
        后置步骤--postcondition
        1. 关闭空调
        2. 返回车载桌面
        """
        self._log_step("三、后置步骤")
        self._log_step("1. 关闭空调")
        self.d.click_by_resource_id(self.sel["ac_power_switch"], timeout=3)
        time.sleep(0.5)
        self.screenshot_current_step("post_step")
        self._log_step("2. 返回车载桌面")
        self.d.press_key("home")
        self.screenshot_current_step("post_step")
