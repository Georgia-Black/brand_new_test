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

import time
from testcases.modules.setting.sound.sound_testcase import SoundTestCase


class D2_F8_2_1_00015(SoundTestCase):
    """【D2-F8-2-1】低速行人提醒音及设置-1"""

    test_id = "D2-F8-2-1_00015"
    test_name = "【D2-F8-2-1】低速行人提醒音及设置-1"
    owner = "weizheng"

    # 业务参数
    menu_item = "声音"
    target_button = "低速提示音"
    action = "打开"
    expected_template = "setting/sound/low_speed_alert_on.png"

    # ------------------------------------------------------------------
    # 生命周期
    # ------------------------------------------------------------------

    def precondition(self) -> None:
        """
        前置步骤--precondition
        1. 车机处于桌面主页
        """
        self._log_step("一、前置步骤")
        self._log_step("1. 车机处于桌面主页")
        self.go_home("pre_step")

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
        1-5: 导航到声音 → 低速提示音
        6. 打开低速提示音软开关
        7. 校验按钮终态
        """
        self._log_step("二、测试步骤")

        # 步骤 1-5: 导航到目标位置
        self.navigate_to_sound_setting(self.menu_item, self.target_button)

        # 步骤 6: 确保目标按钮处于打开状态
        self._log_step(f"6. {self.action}{self.target_button}软开关")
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

        # 步骤 7: 校验按钮终态
        self._log_step("7. 校验按钮终态符合预期（模板图片对比）")
        if self.expected_template:
            self.assert_template_visible(self.expected_template, timeout=5)
        self.screenshot_current_step("step")
