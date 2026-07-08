"""
SettingTestCase — 设置项 (Setting) 模块测试基类。

提供所有设置子模块（声音/显示/灯光/驾驶/车辆控制等）的通用能力：
    - 选择器缓存
    - 返回桌面
    - 设置 App 内左栏 / 右栏的滑动与点击
    - 设置 App 导航（进入 app、切换 tab）
"""

import time

from testcases.hmi_testcase import HmiTestCase


class SettingTestCase(HmiTestCase):
    """设置项模块测试用例基类。

    子类自动获得:
        sel                — 选择器配置（懒加载，复用 setUp 中的 ConfigLoader）
        go_home            — 返回桌面主页并截图
        postcondition      — 通用后置步骤（返回桌面）
        scroll_left_tab_to_find   — 在左侧 tab 栏滑动查找目标
        click_left_tab             — 点击左侧 tab 栏目标
        scroll_right_panel_to_find — 在右侧内容区域滑动查找目标
        click_right_item           — 点击右侧内容区域目标
        enter_settings_app         — 模板匹配方式进入设置 App
        navigate_to_tab            — 滑动左侧 tab → 点击 → 校验包名切换
    """

    _module_name = "Setting"
    module = "Setting"

    # ==================================================================
    # 选择器（复用 HmiTestCase.setUp 中的 ConfigLoader 实例）
    # ==================================================================

    @property
    def sel(self) -> dict:
        """选择器配置字典，由 ConfigLoader 加载。

        懒加载: 首次访问时从 self._cfg 读取并缓存到 self._sel_cache。
        self._cfg 由 HmiTestCase.setUp() 初始化，保证在 precondition/procedure 之前就绪。

        Returns:
            dict: 选择器配置，至少包含 "setting_tabs" 键，
                  mapping 中文 tab 名 → 对应 Activity 包名。
        """
        if not hasattr(self, "_sel_cache"):
            self._sel_cache = self._cfg.get_selectors()
        return self._sel_cache

    # ==================================================================
    # 通用 UI 操作
    # ==================================================================

    def go_home(self, prefix: str = "step") -> None:
        """返回桌面主页并截图。

        执行 press_key("home") 后等待 1s 确保页面稳定，然后截图。
        适用于前置步骤、后置步骤以及测试过程中需要回到桌面的场景。

        Args:
            prefix: 截图文件名前缀，如 "pre_step" / "post_step" / "step"。
        """
        self.d.press_key("home")
        time.sleep(1)
        self.screenshot_current_step(prefix)

    # ==================================================================
    # 生命周期
    # ==================================================================

    def postcondition(self) -> None:
        """通用后置步骤：返回车载桌面。

        打印后置步骤日志，调用 go_home 回到桌面并截图。
        子类可覆盖此方法以添加额外清理逻辑（如恢复开关状态）。
        """
        self._log_step("三、后置步骤")
        self._log_step("1. 返回车载桌面")
        self.go_home("post_step")

    # ==================================================================
    # 设置 App 内滑动 / 点击
    #
    # 背景: 设置 App 采用左栏 tab + 右栏内容的双栏布局。
    #       进入设置后默认定位在最后一个 tab，
    #       需要通过滑动找到目标 tab 再点击切换。
    #       由于 uiautomator2 的 text() 对部分中文字符匹配不准确，
    #       统一使用 xpath 做存在性检查与点击。
    # ==================================================================

    def scroll_left_tab_to_find(self, text: str, max_swipes: int = 8) -> None:
        """在左侧 tab 栏滑动，直到找到目标文字。

        先向下滑动（内容向上滚），若未找到再向上滑动（内容向下滚）。
        每步滑动后在 xpath 上检查目标是否存在。

        Args:
            text: 目标 tab 文字，如 "声音"、"车辆控制"。
            max_swipes: 每个方向的最大滑动次数，默认 8。
        """
        xpath = f'//*[@text="{text}"]'
        # 第一遍: 向下滑动（手指从 y=200 → y=800，内容向上滚）
        for i in range(max_swipes):
            if self.d.d.xpath(xpath).exists:
                return
            self.d.d.swipe(160, 200, 160, 800, steps=20)
            time.sleep(0.5)
        # 第二遍: 向上滑动（手指从 y=800 → y=200，内容向下滚）
        for i in range(max_swipes):
            if self.d.d.xpath(xpath).exists:
                return
            self.d.d.swipe(160, 800, 160, 200, steps=20)
            time.sleep(0.5)

    def click_left_tab(self, text: str) -> None:
        """点击左侧 tab 栏中的目标文字。

        使用 xpath 定位并点击。若目标不存在则抛出 RuntimeError
        （调用方应确保已通过 scroll_left_tab_to_find 将目标滑动到可见区域）。

        Args:
            text: 目标 tab 文字。

        Raises:
            RuntimeError: 左侧 tab 栏中未找到目标文字。
        """
        el = self.d.d.xpath(f'//*[@text="{text}"]')
        if el.exists:
            el.click()
        else:
            raise RuntimeError(f"左侧 tab 栏未找到: {text}")

    def scroll_right_panel_to_find(self, text: str, max_swipes: int = 8) -> None:
        """在右侧内容区域滑动，直到找到目标文字。

        与 scroll_left_tab_to_find 逻辑相同，但滑动区域在屏幕右侧 (x=960)。
        用于在设置子页面中定位目标按钮/选项。

        Args:
            text: 目标按钮或选项文字，如 "低速提示音"。
            max_swipes: 每个方向的最大滑动次数，默认 8。
        """
        xpath = f'//*[@text="{text}"]'
        # 第一遍: 向下滑动
        for i in range(max_swipes):
            if self.d.d.xpath(xpath).exists:
                return
            self.d.d.swipe(960, 200, 960, 800, steps=20)
            time.sleep(0.5)
        # 第二遍: 向上滑动
        for i in range(max_swipes):
            if self.d.d.xpath(xpath).exists:
                return
            self.d.d.swipe(960, 800, 960, 200, steps=20)
            time.sleep(0.5)

    def click_right_item(self, text: str) -> None:
        """点击右侧内容区域中的目标文字。

        使用 xpath 定位并点击。调用方应确保目标已在可见区域。

        Args:
            text: 目标文字。

        Raises:
            RuntimeError: 右侧页面未找到目标文字。
        """
        el = self.d.d.xpath(f'//*[@text="{text}"]')
        if el.exists:
            el.click()
        else:
            raise RuntimeError(f"右侧页面未找到: {text}")

    # ==================================================================
    # 设置 App 导航
    # ==================================================================

    def enter_settings_app(self, icon_template: str = "setting_icon.png",
                           wait_after_click: float = 2.0) -> None:
        """从桌面主页进入设置 App（模板匹配方式）。

        完整的进入 + 校验流程:
            1. 回到主页
            2. 通过模板匹配点击设置图标
            3. 等待页面加载
            4. 校验当前包名是否在合法的设置 tab 包名集合中

        注意: 此方法假设桌面上可见设置图标。如果测试需要走
        "应用与服务抽屉 → 设置" 的路径（如 SET_TC001_0001），
        请直接使用 click_point 而非此方法。

        Args:
            icon_template: 设置图标的模板文件名，默认 "setting_icon.png"。
            wait_after_click: 点击后的等待时间（秒），默认 2.0。
        """
        # 步骤 1: 回到主页并点击设置图标
        self.go_home("step")
        self.click_template_required(icon_template)
        time.sleep(wait_after_click)
        self.screenshot_current_step("step")

        # 步骤 2: 校验包名
        app = self.d.app_current()
        valid_packages = set(self.sel["setting_tabs"].values())
        self.assertIn(
            app["package"], valid_packages,
            f"未进入设置app，当前包名 {app['package']}",
        )
        self.screenshot_current_step("step")

    def navigate_to_tab(self, tab_name: str) -> None:
        """导航到指定的设置子页面 tab。

        组合操作:
            1. 滑动左侧 tab 栏找到目标 tab
            2. 点击目标 tab
            3. 校验当前包名已切换到该 tab 对应的 Activity

        对应原始测试步骤中的步骤 3 和步骤 4。

        Args:
            tab_name: 目标 tab 中文名，必须存在于 sel["setting_tabs"] 中。
                      如 "声音"、"车辆控制"、"灯光" 等。
        """
        self._log_step(f"3. 滑动左侧tab栏找到\"{tab_name}\"")
        self.scroll_left_tab_to_find(tab_name)
        self.screenshot_current_step("step")

        self._log_step(f"4. 点击\"{tab_name}\"，右侧进入{tab_name}页面")
        self.click_left_tab(tab_name)
        time.sleep(1)
        app = self.d.app_current()
        expected_pkg = self.sel["setting_tabs"].get(tab_name, "")
        self.assertEqual(
            app["package"], expected_pkg,
            f"进入{tab_name}页面失败，预期包名 {expected_pkg}，实际 {app['package']}",
        )
        self.screenshot_current_step("step")
