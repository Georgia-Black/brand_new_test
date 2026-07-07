"""
D2-F8-2-1_00015: 【D2-F8-2-1】低速行人提醒音及设置-1

前置步骤--precondition
1. 车机处于桌面主页

测试步骤--procedure
1. 点击进入设置app
2. 校验进入设置app成功
3. 滑动左侧tab栏找到"声音"
4. 点击"声音"，右侧进入声音页面
5. 滑动右侧页面找到"低速行人提示音"
6. 打开低速提示音软开关
7. 校验按钮终态符合预期（模板图片对比）

后置步骤--postcondition
1. 返回车载桌面

优先级: L0
测试方式: 自动
支持车型: 全部
"""

import re
import time
from core.config_loader import ConfigLoader
from testcases.modules.setting.sound.sound_testcase import SoundTestCase


class D2_F8_2_1_00015(SoundTestCase):
    """【D2-F8-2-1】低速行人提醒音及设置-1"""

    test_id = "D2-F8-2-1_00015"
    test_name = "【D2-F8-2-1】低速行人提醒音及设置-1"
    owner = "weizheng"

    # 业务参数（子类可覆盖）
    menu_item = "声音"            # 左侧一级栏目
    target_button = "低速提示音"   # 右侧页面目标按钮
    action = "打开"               # 操作: 打开/关闭/选择
    expected_template = "setting/sound/low_speed_alert_on.png"        # 预期终态模板图片（可选）

    @property
    def sel(self) -> dict:
        if not hasattr(self, "_sel"):
            self._sel = ConfigLoader().get_selectors()
        return self._sel

    # ------------------------------------------------------------------
    # 滑动辅助方法
    # ------------------------------------------------------------------

    def _scroll_left_tab_to_find(self, text: str, max_swipes: int = 8) -> None:
        """在左侧 tab 栏滑动，直到找到目标文字。

        默认进入设置后定位在最后一个 tab，需手指向下滑（内容向上滚）。
        注意：uiautomator2 的 text() 对部分中文字符匹配不准确，
        改用 xpath 做存在性检查。
        """
        xpath = f'//*[@text="{text}"]'
        for i in range(max_swipes):
            if self.d.d.xpath(xpath).exists:
                return
            self.d.d.swipe(160, 200, 160, 800, steps=20)
            time.sleep(0.5)
        for i in range(max_swipes):
            if self.d.d.xpath(xpath).exists:
                return
            self.d.d.swipe(160, 800, 160, 200, steps=20)
            time.sleep(0.5)

    def _click_left_tab(self, text: str) -> None:
        """点击左侧 tab 栏中的目标文字（用 xpath 避免 text() 中文匹配偏差）。"""
        el = self.d.d.xpath(f'//*[@text="{text}"]')
        if el.exists:
            el.click()
        else:
            raise RuntimeError(f"左侧 tab 栏未找到: {text}")

    def _scroll_right_panel_to_find(self, text: str, max_swipes: int = 8) -> None:
        """在右侧内容区域滑动，直到找到目标文字（xpath 方式）。"""
        xpath = f'//*[@text="{text}"]'
        for i in range(max_swipes):
            if self.d.d.xpath(xpath).exists:
                return
            self.d.d.swipe(960, 200, 960, 800, steps=20)
            time.sleep(0.5)
        for i in range(max_swipes):
            if self.d.d.xpath(xpath).exists:
                return
            self.d.d.swipe(960, 800, 960, 200, steps=20)
            time.sleep(0.5)

    def _click_right_item(self, text: str) -> None:
        """点击右侧内容区域中的目标文字（xpath 方式）。"""
        el = self.d.d.xpath(f'//*[@text="{text}"]')
        if el.exists:
            el.click()
        else:
            raise RuntimeError(f"右侧页面未找到: {text}")

    # ------------------------------------------------------------------
    # 三阶段生命周期
    # ------------------------------------------------------------------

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
            expected=f"1. {self.target_button}软开关成功{self.action}无回弹",
            test_steps=[
                "1. 点击进入设置app",
                "2. 校验进入设置app成功",
                f"3. 滑动左侧tab栏找到\"{self.menu_item}\"",
                f"4. 点击\"{self.menu_item}\"，右侧进入{self.menu_item}页面",
                f"5. 滑动右侧页面找到\"{self.target_button}\"",
                f"6. {self.action}{self.target_button}软开关",
                "7. 校验按钮终态符合预期（模板图片对比）",
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤--procedure
        1. 点击进入设置app
        2. 校验进入设置app成功
        3. 滑动左侧tab栏找到"声音"
        4. 点击"声音"，右侧进入声音页面
        5. 滑动右侧页面找到"低速行人提示音"
        6. 打开低速提示音软开关
        7. 校验按钮终态符合预期（模板图片对比）
        """
        self._log_step("二、测试步骤")

        # 1. 点击进入设置app
        self._log_step("1. 点击进入设置app")
        self.d.press_key("home")
        time.sleep(1)
        self.click_template_required("setting_icon.png")
        time.sleep(2)
        self.screenshot_current_step("step")

        # 2. 校验进入设置app成功
        self._log_step("2. 校验进入设置app成功")
        app = self.d.app_current()
        valid_packages = set(self.sel["setting_tabs"].values())
        self.assertIn(
            app["package"], valid_packages,
            f"未进入设置app，当前包名 {app['package']}",
        )
        self.screenshot_current_step("step")

        # 3. 滑动左侧tab栏找到目标栏目
        self._log_step(f"3. 滑动左侧tab栏找到\"{self.menu_item}\"")
        self._scroll_left_tab_to_find(self.menu_item)
        self.screenshot_current_step("step")

        # 4. 点击目标栏目，校验进入对应页面
        self._log_step(f"4. 点击\"{self.menu_item}\"，右侧进入{self.menu_item}页面")
        self._click_left_tab(self.menu_item)
        time.sleep(1)
        app = self.d.app_current()
        expected_pkg = self.sel["setting_tabs"].get(self.menu_item, "")
        self.assertEqual(
            app["package"], expected_pkg,
            f"进入{self.menu_item}页面失败，预期包名 {expected_pkg}，实际 {app['package']}",
        )
        self.screenshot_current_step("step")

        # 5. 滑动右侧页面找到目标按钮
        self._log_step(f"5. 滑动右侧页面找到\"{self.target_button}\"")
        self._scroll_right_panel_to_find(self.target_button)
        self.screenshot_current_step("step")

        # 6. 确保目标按钮处于打开状态
        self._log_step(f"6. {self.action}{self.target_button}软开关")
        # 先检查当前是否为关闭态，若是则点击开关打开
        off_template = "setting/sound/low_speed_alert_off.png"
        if self.matcher.find_on_screen(off_template):
            self._log_step(f"  检测到开关处于关闭状态，点击打开")
            el = self.d.d.xpath('//*[@content-desc="低速提示音"]')
            if el.exists:
                el.click()
            else:
                raise RuntimeError("未找到低速提示音开关按钮")
            time.sleep(0.5)
        self.screenshot_current_step("step")

        # 7. 校验按钮终态符合预期（模板图片对比）
        self._log_step("7. 校验按钮终态符合预期（模板图片对比）")
        if self.expected_template:
            self.assert_template_visible(self.expected_template, timeout=5)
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
