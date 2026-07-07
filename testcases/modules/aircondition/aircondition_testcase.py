"""
空调模块测试基类。
"""
import time

from testcases.hmi_testcase import HmiTestCase


class AirConditionTestCase(HmiTestCase):
    _module_name = "空调"
    module = "AirCondition"

    def _navigate_to_ac_panel(self) -> None:
        """导航到空调控制面板：回到桌面 → 点击底部空调图标。"""
        self.d.press_key("home")
        time.sleep(1)
        self._log_step("导航: 点击桌面底部空调面板按钮")
        self.click_template_required("down_ac_icon.png")
        time.sleep(1.5)
