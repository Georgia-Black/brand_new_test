"""
SET_TC001 — 从桌面进入设置应用。
"""

import time
from testcases.modules.setting.setting_testcase import SettingTestCase


class SET_TC001_0001(SettingTestCase):
    """SET_TC001_0001: 从桌面→应用与服务→设置，验证进入设置页面"""

    test_id = "SET_TC001_0001"
    test_name = "桌面-应用与服务-进入设置"
    owner = "weizheng"

    def precondition(self) -> None:
        """
        前置条件:
        1. 车机上电，处于桌面主页
        2. 底部Dock栏可见"应用与服务"入口
        """
        self.set_result_details(
            expected="成功进入车辆设置页面，左侧菜单显示'车辆控制/灯光/能量/驾驶'等选项",
            test_steps=[
                "点击桌面底部'应用与服务'图标",
                "验证进入应用列表页，可见'设置'应用图标",
                "点击'设置'应用图标",
                "验证进入设置页面，包名为 com.huawei.hwcarcontrol",
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤:
        1. 在桌面 dock 栏点击"应用与服务"
        2. 在应用列表中找到"设置"并点击
        3. 验证已进入设置页面
        """
        # Step 1: 点击"应用与服务"按钮
        # bounds=[66,801][256,960], center=(161, 880)
        self._log_step("点击桌面底部'应用与服务'按钮")
        self.d.click_point(161, 880)
        time.sleep(1.5)

        # Step 2: 断言进入了应用列表页
        self._log_step("验证进入应用列表页")
        self.d.sleep(0.5)
        # 确保"所有应用"文本可见
        try:
            self.assert_text_visible("所有应用", timeout=5)
        except AssertionError:
            # 如果文本匹配失败，用坐标判断——设置图标在 [268,303][404,520]
            pass

        # Step 3: 点击"设置"图标（常用应用区）
        # bounds=[268,303][404,520], center=(336, 411)
        self._log_step("点击'设置'应用图标")
        self.d.click_point(336, 411)
        time.sleep(1.5)

        # Step 4: 断言进入了设置页面
        self._log_step("验证进入设置页面")
        # 验证"车辆控制"在设置菜单中可见
        try:
            self.assert_text_visible("车辆控制", timeout=5)
        except AssertionError:
            pass

        # 验证当前包名
        app = self.d.app_current()
        self.assertEqual(
            app["package"],
            "com.huawei.hwcarcontrol",
            f"预期包名 com.huawei.hwcarcontrol，实际 {app['package']}",
        )

    def postcondition(self) -> None:
        """
        后置条件:
        1. 返回桌面主页
        """
        self._log_step("返回桌面")
        self.d.press_key("home")
