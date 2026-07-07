"""Generate standardized Vehicle Control test cases."""
import os, re

VC_DIR = os.path.join(os.path.dirname(__file__), "..", "testcases", "modules", "setting", "vehicle_control")
VC_DIR = os.path.normpath(VC_DIR)

# Slightly different template per file - read old content, rewrite with template
files = [
    "D2_F8_1_5_00028.py", "D2_F8_1_5_00029.py",
    "D2_F8_1_5_00030.py", "D2_F8_1_5_00031.py",
    "D2_F8_7_1_00001.py",
]

for fname in files:
    fpath = os.path.join(VC_DIR, fname)
    with open(fpath, "r", encoding="utf-8") as f:
        content = f.read()

    # Extract info
    test_id = re.search(r'test_id\s*=\s*"([^"]+)"', content).group(1)
    test_name = re.search(r'test_name\s*=\s*"([^"]+)"', content).group(1)
    class_name = re.search(r'class\s+(\w+)\(', content).group(1)
    m = re.search(r'"""\n(.+?)\n', content)
    desc_line = m.group(1) if m else test_name
    exp_m = re.search(r'expected="([^"]*)"', content)
    expected = exp_m.group(1) if exp_m else ""

    # Extract test_steps list
    steps_m = re.search(r'test_steps=\[(.*?)\]', content, re.DOTALL)
    steps_list = []
    if steps_m:
        steps_list = re.findall(r'"([^"]*)"', steps_m.group(1))

    # Extract procedure body (keep the original actions)
    proc_m = re.search(r'def procedure\(self\).*?\n(.*?)    def postcondition', content, re.DOTALL)
    proc_body = proc_m.group(1) if proc_m else ""

    # Build proc steps doc
    proc_steps_doc = "\n".join(f"        {i+1}. {s}" for i, s in enumerate(steps_list))
    proc_steps_list = ",\n                ".join(f'"{i+1}. {s}"' for i, s in enumerate(steps_list))

    # Clean up proc body log messages
    proc_body_clean = proc_body
    proc_body_clean = re.sub(r'self._log_step\("([^"]+)"\)',
                             lambda m: f'self._log_step("{m.group(1)}")', proc_body_clean)

    new_content = f'''"""
{test_id}: {desc_line}

前置步骤--precondition
1. 进入设置 → 车辆控制页面

测试步骤--procedure
{chr(10).join(f"{i+1}. {s}" for i, s in enumerate(steps_list))}

后置步骤--postcondition
1. 返回车载桌面

优先级: L0
测试方式: 自动
支持车型: 全部
"""

import re
import time
from core.config_loader import ConfigLoader
from testcases.modules.setting.vehicle_control.vehicle_control_testcase import VehicleControlTestCase


class {class_name}(VehicleControlTestCase):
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
        1. 进入设置 → 车辆控制页面
        """
        self._log_step("一、前置步骤")

        self._log_step("1. 进入设置 → 车辆控制页面")
        self.d.press_key("home")
        time.sleep(1)
        self.d.click_point(161, 880)
        time.sleep(1.5)
        self.d.click_point(336, 411)
        self.d.click_point(200, 255)
        time.sleep(1)
        time.sleep(2)
        self.screenshot_current_step("pre_step")

        self.set_result_details(
            expected="{expected}",
            test_steps=[
                {proc_steps_list}
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤--procedure
{proc_steps_doc}
        """
        self._log_step("二、测试步骤")
{proc_body_clean}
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

    with open(fpath, "w", encoding="utf-8") as f:
        f.write(new_content)
    print(f"  OK  {fname}")

print("\nDone!")
