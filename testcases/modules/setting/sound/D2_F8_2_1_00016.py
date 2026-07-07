"""
D2-F8-2-1_00016: D2-F8-2-1_00016: 【D2-F8-2-1】低速行人提醒音及设置-2

前置步骤--precondition
1. 进入设置 → 声音页面

测试步骤--procedure
1. 在设置声音界面中点击低速提示音选择森林音效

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


class D2_F8_2_1_00016(SoundTestCase):
    """D2-F8-2-1_00016: 【D2-F8-2-1】低速行人提醒音及设置-2"""

    test_id = "D2-F8-2-1_00016"
    test_name = "【D2-F8-2-1】低速行人提醒音及设置-2"
    owner = "weizheng"

    @property
    def sel(self) -> dict:
        if not hasattr(self, "_sel"):
            self._sel = ConfigLoader().get_selectors()
        return self._sel

    def precondition(self) -> None:
        """
        前置步骤--precondition
        1. 进入设置 → 声音页面
        """
        self._log_step("一、前置步骤")

        self._log_step("1. 进入设置 → 声音页面")
        self.d.press_key("home")
        time.sleep(1)
        self.d.click_point(161, 880)
        time.sleep(1.5)
        self.click_template_required("setting_icon.png")
        time.sleep(2)
        self.d.click_point(200, 500)
        time.sleep(1)
        self.screenshot_current_step("pre_step")

        self.set_result_details(
            expected="1. 低速提示音音效成功设置为森林",
            test_steps=[
                "1. 在设置声音界面中点击低速提示音选择森林音效",
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤--procedure
        1. 在设置声音界面中点击低速提示音选择森林音效
        """
        self._log_step("二、测试步骤")

        self._log_step("1. 在设置声音界面中点击低速提示音选择森林音效")
        # TODO: 添加具体操作和信号校验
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
