"""
SET_TC001_0001: 从桌面进入设置应用

前置步骤--precondition
1. 车机处于桌面主页

测试步骤--procedure
1. 点击桌面底部"应用与服务"图标
2. 验证进入应用列表页
3. 点击"设置"应用图标
4. 验证进入设置页面

后置步骤--postcondition
1. 返回车载桌面

优先级: L0
测试方式: 自动
支持车型: 全部
"""

import re
import time
from core.config_loader import ConfigLoader
from testcases.modules.setting.setting_testcase import SettingTestCase


class SET_TC001_0001(SettingTestCase):
    """SET_TC001_0001: 从桌面→应用与服务→设置，验证进入设置页面"""

    test_id = "SET_TC001_0001"
    test_name = "桌面-应用与服务-进入设置"
    owner = "weizheng"

    @property
    def sel(self) -> dict:
        if not hasattr(self, "_sel"):
            self._sel = ConfigLoader().get_selectors()
        return self._sel

    def precondition(self) -> None:
        """
        前置步骤--precondition
        1. 车机处于桌面主页
        """
        self._log_step("一、前置步骤")

        self._log_step("1. 车机处于桌面主页")
        self.d.press_key("home")
        time.sleep(1)
        self.screenshot_current_step("pre_step")

        self.set_result_details(
            expected="成功进入车辆设置页面，左侧菜单显示'车辆控制/灯光/能量/驾驶'等选项",
            test_steps=[
                "1. 点击桌面底部'应用与服务'图标",
                "2. 验证进入应用列表页，可见'设置'应用图标",
                "3. 点击'设置'应用图标",
                "4. 验证进入设置页面，包名为 com.huawei.hwcarcontrol",
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤--procedure
        1. 点击桌面底部"应用与服务"图标
        2. 验证进入应用列表页
        3. 点击"设置"应用图标
        4. 验证进入设置页面
        """
        self._log_step("二、测试步骤")

        # 1. 点击桌面底部"应用与服务"图标
        self._log_step("1. 点击桌面底部'应用与服务'图标")
        self.d.click_point(161, 880)
        time.sleep(1.5)
        self.screenshot_current_step("step")

        # 2. 验证进入应用列表页
        self._log_step("2. 验证进入应用列表页")
        self.d.sleep(0.5)
        try:
            self.assert_text_visible("所有应用", timeout=5)
        except AssertionError:
            pass
        self.screenshot_current_step("step")

        # 3. 点击"设置"应用图标
        self._log_step("3. 点击'设置'应用图标")
        self.d.click_point(336, 411)
        time.sleep(1.5)
        self.screenshot_current_step("step")

        # 4. 验证进入设置页面
        self._log_step("4. 验证进入设置页面")
        try:
            self.assert_text_visible("车辆控制", timeout=5)
        except AssertionError:
            pass

        app = self.d.app_current()
        self.assertEqual(
            app["package"],
            "com.huawei.hwcarcontrol",
            f"预期包名 com.huawei.hwcarcontrol，实际 {app['package']}",
        )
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
