"""
Batch update all AC temperature regulation test cases to the new template.
Driver: D2_F8_3_5_00036 ~ 00066 (31 files, 16.0°C ~ 31.0°C)
Copilot: D2_F8_3_5_00005 ~ 00035 (31 files, 16.0°C ~ 31.0°C)

Logic:
  - HI (31.0) / 30.5: precondition → n-1, procedure: rise ×2
  - Others: precondition → n+1, procedure: drop ×2
"""

import os

AIR_DIR = os.path.join(os.path.dirname(__file__), "..", "testcases", "modules", "aircondition")
AIR_DIR = os.path.normpath(AIR_DIR)

# Temperature range: 16.0 to 31.0 in 0.5°C steps, total 31 values
TEMPS = [round(16.0 + i * 0.5, 1) for i in range(31)]  # 16.0, 16.5, ..., 31.0

# Driver config
DRIVER = {
    "start_num": 36,
    "seat": "主驾",
    "signal": "VDC_CDC_DriverTempSet",
    "rise_sel": "driver_temp_rise",
    "drop_sel": "driver_temp_drop",
    "text_sel": "driver_temp_text",
    "temp_display_label": "主驾",
}

# Copilot config
COPILOT = {
    "start_num": 5,
    "seat": "副驾",
    "signal": "VDC_CDC_PASSNATempSet",
    "rise_sel": "copilot_temp_rise",
    "drop_sel": "copilot_temp_drop",
    "text_sel": "copilot_temp_text",
    "temp_display_label": "副驾",
}

# ---------------------------------------------------------------------------
# Template
# ---------------------------------------------------------------------------

TEMPLATE = '''"""
D2-F8-3-5_{test_id}: 【D2-F8-3-5】空调温度调节-{seat}{n}

前置步骤--precondition
1. 点击桌面底部空调面板按钮
2. 将{seat}温度向 {target_temp}℃反方向调节

测试步骤--procedure
1. 调节{seat}驾驶温度至目标 {target_temp}℃，全程保持信号异步监控模式
2. 校验空调 UI 界面{seat}温度展示 {target_temp_display}
3. 校验整车信号 {signal} == {target_temp_signal}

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


class D2_F8_3_5_{test_id}(AirConditionTestCase):
    """【D2-F8-3-5】空调温度调节-{seat}{n}"""

    test_id = "D2-F8-3-5_{test_id}"
    test_name = "【D2-F8-3-5】空调温度调节-{seat}{n}"
    owner = "weizheng"

    TARGET_TEMP = {target_temp}
    TEMP_STEP = 0.5
    IS_EXTREME = {is_extreme}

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
        temp_view = self.d.d(resourceId=self.sel["{text_sel}"])
        if not temp_view.wait(timeout=3):
            raise RuntimeError(f"无法读取 {text_sel} 控件")
        text = temp_view.get_text().strip()
        if "LO" in text:
            return 16.0
        if "HI" in text:
            return 32.0
        m = re.match(r"[\\d.]+", text)
        if not m:
            raise ValueError(f"无法解析温度文本: '{{text}}'")
        return float(m.group())

    def _adjust_to_temp(self, target: float) -> None:
        """从当前温度动态调节到目标温度（不打印日志，由调用方负责）。"""
        current = self._read_temp()
        delta = target - current
        if abs(delta) < 0.01:
            return

        clicks = max(1, int(abs(delta) / self.TEMP_STEP))
        rid = (
            self.sel["{rise_sel}"] if delta > 0
            else self.sel["{drop_sel}"]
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
        2. 将{seat}温度向 {target_temp}℃反方向调节
        """
        self._log_step("一、前置步骤")

        # 1. 点击桌面底部空调面板按钮
        self._log_step("1. 点击桌面底部空调面板按钮")
        self.d.press_key("home")
        time.sleep(1)
        self.click_template_required(self.sel["toolbar_ac_icon"])
        time.sleep(1.5)
        self.screenshot_current_step("pre_step")

        # 2. 将{seat}温度向 {target_temp}℃反方向调节
        self._log_step("2. 将{seat}温度向 {target_temp}℃反方向调节")
        self._adjust_to_temp({pre_target})  # → {pre_direction}
        self.screenshot_current_step("pre_step")

        self.set_result_details(
            expected="1. 空调温度显示为{exp_temp}，{signal}={exp_signal}",
            test_steps=[
                "1. 调节{seat}驾驶温度至目标 {target_temp}℃，全程保持信号异步监控模式",
                "2. 校验空调 UI 界面{seat}温度展示 {target_temp_display}",
                "3. 校验整车信号 {signal} == {target_temp_signal}",
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤--procedure
        1. 调节{seat}驾驶温度至目标 {target_temp}℃，全程保持信号异步监控模式
        2. 校验空调 UI 界面{seat}温度展示 {target_temp_display}
        3. 校验整车信号 {signal} == {target_temp_signal}
        """
        self._log_step("二、测试步骤")

        # 1. 调节{seat}驾驶温度至目标 {target_temp}℃，全程保持信号异步监控模式
        self._log_step("1. 调节{seat}驾驶温度至目标 {target_temp}℃，全程保持信号异步监控模式")
        self._checker.clear()

        for i in range(2):
            self.d.click_by_resource_id(self.sel["{proc_sel}"], timeout=3)
            time.sleep(0.2)
        self.screenshot_current_step("step")

        # 2. 校验空调 UI 界面{seat}温度展示 {target_temp_display}
        self._log_step("2. 校验空调 UI 界面{seat}温度展示 {target_temp_display}")
        time.sleep(0.5)
        temp_view = self.d.d(resourceId=self.sel["{text_sel}"])
        self.assertTrue(temp_view.wait(timeout=5), "温度显示控件 {text_sel} 未出现")
        actual_temp = temp_view.get_text()
        self.assertTrue(
            actual_temp.startswith("{target_temp_display}"),
            f"{seat}温度显示期望 {target_temp_display}，实际 {{actual_temp}}",
        )
        self.screenshot_current_step("step")

        # 3. 校验整车信号 {signal} == {target_temp_signal}
        self._log_step("3. 校验整车信号 {signal} == {target_temp_signal}")
        expected_signal = "{target_temp_signal}"
        match = self._checker.wait_signal("{signal}", expected_signal, timeout=5)
        if not match.matched:
            match = self._checker.wait_signal("{signal}", str(int(self.TARGET_TEMP)), timeout=1)
        if not match.matched:
            match = self._checker.wait_signal("{signal}_float", expected_signal, timeout=3)
        self.assertTrue(
            match.matched,
            f"{signal} 期望值 {{int(self.TARGET_TEMP)}}({target_temp_display})，实际值: {{match.actual_value or '未捕获'}}",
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
'''


def generate():
    for config, label in [(DRIVER, "主驾"), (COPILOT, "副驾")]:
        for i, temp in enumerate(TEMPS):
            n = i + 1  # 1-based index
            test_num = config["start_num"] + i
            test_id = f"{test_num:05d}"

            # Determine if extreme (30.5 or HI/31.0)
            is_extreme = temp in (30.5, 31.0)

            if is_extreme:
                # precondition → n-1, procedure: rise to target
                pre_target = temp - 1.0
                pre_direction = f"n-1 ({pre_target}℃)"
                proc_sel = config["rise_sel"]  # rise in procedure
            else:
                # precondition → n+1, procedure: drop to target
                pre_target = temp + 1.0
                pre_direction = f"n+1 ({pre_target}℃)"
                proc_sel = config["drop_sel"]  # drop in procedure

            # Display values
            if temp == 16.0:
                target_temp_display = "LO"
                exp_temp = "LO"
            elif temp == 31.0:
                target_temp_display = "HI"
                exp_temp = "HI"
            else:
                target_temp_display = f"{temp:.1f}"
                exp_temp = f"{temp:.1f}"

            # Expected signal value
            if temp == 16.0:
                exp_signal = "16"
            elif temp == 31.0:
                exp_signal = "31"
            else:
                exp_signal = f"{int(temp)}" if temp == int(temp) else f"{temp:.1f}"

            target_temp_signal = f"{temp:.6f}"

            # Fill template
            content = TEMPLATE.format(
                test_id=test_id,
                seat=config["seat"],
                n=n,
                target_temp=temp,
                target_temp_display=target_temp_display,
                target_temp_signal=target_temp_signal,
                signal=config["signal"],
                is_extreme=str(is_extreme),
                rise_sel=config["rise_sel"],
                drop_sel=config["drop_sel"],
                text_sel=config["text_sel"],
                pre_target=pre_target,
                pre_direction=pre_direction,
                proc_sel=proc_sel,
                exp_temp=exp_temp,
                exp_signal=exp_signal,
            )

            filepath = os.path.join(AIR_DIR, f"D2_F8_3_5_{test_id}.py")
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)

            status = "OK" if os.path.exists(filepath) else "FAIL"
            print(f"  [{status}] D2_F8_3_5_{test_id}.py  "
                  f"({config['seat']}{n}, target={temp}, extreme={is_extreme})")


if __name__ == "__main__":
    print("Generating AC temperature test cases...")
    generate()
    print("Done!")
