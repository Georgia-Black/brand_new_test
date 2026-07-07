"""Generate standardized AC non-temperature test cases."""
import os, re

AIR_DIR = os.path.join(os.path.dirname(__file__), "..", "testcases", "modules", "aircondition")
AIR_DIR = os.path.normpath(AIR_DIR)

TEMPLATE = '''"""
{test_id}: {desc_line}

前置步骤--precondition
1. 点击桌面底部空调面板按钮
2. 进入空调界面

测试步骤--procedure
1. {step_desc}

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


class {class_name}(AirConditionTestCase):
    """{desc_line}"""

    test_id = "{test_id}"
    test_name = "{test_name}"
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
            expected="{expected}",
            test_steps=[
                "1. {step_desc}",
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤--procedure
        1. {step_desc}
        """
        self._log_step("二、测试步骤")

        self._log_step("1. {step_desc}")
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
'''


def main():
    files = [
        "D2_F8_3_10_00003.py", "D2_F8_3_10_00004.py", "D2_F8_3_10_00005.py",
        "D2_F8_3_10_00006.py", "D2_F8_3_10_00007.py", "D2_F8_3_10_00008.py",
        "D2_F8_3_10_00009.py", "D2_F8_3_10_00010.py",
        "D2_F8_3_11_00003.py", "D2_F8_3_11_00004.py",
        "D2_F8_3_12_00003.py", "D2_F8_3_12_00004.py", "D2_F8_3_12_00005.py",
        "D2_F8_3_12_00006.py", "D2_F8_3_12_00007.py", "D2_F8_3_12_00008.py",
    ]

    for fname in files:
        fpath = os.path.join(AIR_DIR, fname)
        with open(fpath, "r", encoding="utf-8") as f:
            content = f.read()

        test_id = re.search(r'test_id\s*=\s*"([^"]+)"', content).group(1)
        test_name = re.search(r'test_name\s*=\s*"([^"]+)"', content).group(1)
        class_name = re.search(r'class\s+(\w+)\(', content).group(1)
        m = re.search(r'"""\n(.+?)\n', content)
        desc_line = m.group(1) if m else test_name
        exp_m = re.search(r'expected="([^"]*)"', content)
        expected = exp_m.group(1) if exp_m else ""
        step_m = re.search(r'test_steps=\[\s*"([^"]+)"', content)
        step_desc = step_m.group(1) if step_m else ""
        step_desc = re.sub(r'^\d+\.\s*', '', step_desc)

        new_content = TEMPLATE.format(
            test_id=test_id,
            test_name=test_name,
            class_name=class_name,
            desc_line=desc_line,
            expected=expected,
            step_desc=step_desc,
        )

        with open(fpath, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"  OK  {fname}")


if __name__ == "__main__":
    main()
