"""Generate standardized Sound setting test cases."""
import os, re

SOUND_DIR = os.path.join(os.path.dirname(__file__), "..", "testcases", "modules", "setting", "sound")
SOUND_DIR = os.path.normpath(SOUND_DIR)

TEMPLATE = '''"""
{test_id}: {desc_line}

前置步骤--precondition
1. 进入设置 → 声音页面

测试步骤--procedure
1. {step_desc}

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


class {class_name}(SoundTestCase):
    """{desc_line}"""

    test_id = "{test_id}"
    test_name = "{test_name}"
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
        1. 返回车载桌面
        """
        self._log_step("三、后置步骤")
        self._log_step("1. 返回车载桌面")
        self.d.press_key("home")
        self.screenshot_current_step("post_step")
'''


def main():
    files = [
        "D2_F8_2_1_00015.py", "D2_F8_2_1_00016.py",
        "D2_F8_2_1_00017.py", "D2_F8_2_1_00018.py",
    ]

    for fname in files:
        fpath = os.path.join(SOUND_DIR, fname)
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
            test_id=test_id, test_name=test_name,
            class_name=class_name, desc_line=desc_line,
            expected=expected, step_desc=step_desc,
        )

        with open(fpath, "w", encoding="utf-8") as f:
            f.write(new_content)
        print(f"  OK  {fname}")


if __name__ == "__main__":
    main()
