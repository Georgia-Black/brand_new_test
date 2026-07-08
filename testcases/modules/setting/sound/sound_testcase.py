"""
声音模块测试基类。

继承自 SettingTestCase，额外提供声音设置页面的导航能力。
"""

from testcases.modules.setting.setting_testcase import SettingTestCase


class SoundTestCase(SettingTestCase):
    """声音模块测试用例基类。

    子类自动获得:
        navigate_to_sound_setting — 一键导航到声音设置的目标按钮位置
    """

    _module_name = "声音"
    module = "声音"

    def navigate_to_sound_setting(self, menu_item: str = "声音",
                                  target_button: str = "") -> None:
        """导航到声音设置中的目标按钮位置（覆盖原始步骤 1-5）。

        完整的导航流程:
            步骤 1-2: 进入设置 App（模板匹配 + 包名校验）
            步骤 3-4: 导航到指定的左侧 tab（滑动 + 点击 + 包名切换校验）
            步骤 5:   在右侧内容区域滑动找到目标按钮

        此方法封装了所有声音测试用例通用的前 5 个步骤，
        调用后子类只需执行步骤 6（具体操作，如打开/选择音效）
        和步骤 7（模板比对校验终态）。

        Args:
            menu_item: 左侧 tab 名称，默认 "声音"。
            target_button: 右侧页面目标按钮文字，如 "低速提示音"。
                           为空时跳过步骤 5 的滑动查找。
        """
        # 步骤 1-2: 进入设置 App
        self._log_step("1. 点击进入设置app")
        self._log_step("2. 校验进入设置app成功")
        self.enter_settings_app()

        # 步骤 3-4: 导航到目标 tab
        self.navigate_to_tab(menu_item)

        # 步骤 5: 在右侧内容区域滑动找到目标按钮
        if target_button:
            self._log_step(f"5. 滑动右侧页面找到\"{target_button}\"")
            self.scroll_right_panel_to_find(target_button)
            self.screenshot_current_step("step")
