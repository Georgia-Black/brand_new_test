"""
D2-F8-3-10_00009: D2-F8-3-10_00009: 【D2-F8-3-10】AUTO模式-后排打开情况下调节吹风模式

前置步骤--precondition
1. 点击桌面底部空调面板按钮
2. 进入空调界面

测试步骤--procedure
1. 进入空调界面打开空调AUTO模式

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


class D2_F8_3_10_00009(AirConditionTestCase):
    """D2-F8-3-10_00009: 【D2-F8-3-10】AUTO模式-后排打开情况下调节吹风模式"""

    test_id = "D2-F8-3-10_00009"
    test_name = "【D2-F8-3-10】AUTO模式-后排打开情况下调节吹风模式"
    owner = "weizheng"

    # ------------------------------------------------------------------
    # 选择器（懒加载，来自 config/selectors.yaml）
    # ------------------------------------------------------------------

    @property
    def sel(self) -> dict:
        if not hasattr(self, "_sel"):
            self._sel = ConfigLoader().get_selectors()
        return self._sel

    # ------------------------------------------------------------------
    # 三阶段生命周期
    # ------------------------------------------------------------------

    def precondition(self) -> None:
        """
        前置步骤--precondition
        1. 点击桌面底部空调面板按钮
        2. 进入空调界面
        """
        self._log_step("一、前置步骤")

        self._log_step("1. 点击桌面底部空调面板按钮")
        self.d.press_key("home")
        time.sleep(1)
        self.click_template_required(self.sel["toolbar_ac_icon"])
        time.sleep(1.5)
        self.screenshot_current_step("pre_step")

        self.set_result_details(
            expected="1. 空调AUTO模式成功打开，VDC_CDC_RHvacAutoModeSet=0x2 2. 空调AUTO模式成功关闭，VDC_CDC_RHvacAutoModeSet=0x1",
            test_steps=[
                "1. 进入空调界面打开空调AUTO模式",
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤--procedure
        1. 进入空调界面打开空调AUTO模式
        """
        self._log_step("二、测试步骤")

        self._log_step("1. 进入空调界面打开空调AUTO模式")
        # TODO: 添加具体操作和信号校验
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
