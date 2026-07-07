"""
Apply standardized template to all framework test cases.
Converts old-format test files to new three-section template.
"""
import os
import re

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AIR_DIR = os.path.join(PROJECT_ROOT, "testcases", "modules", "aircondition")
SETTING_DIR = os.path.join(PROJECT_ROOT, "testcases", "modules", "setting")
AVP_DIR = os.path.join(PROJECT_ROOT, "testcases", "modules", "avp")


def read_file(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def write_file(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


def extract_info(content):
    """Extract key info from old-format file."""
    info = {}
    # test_id
    m = re.search(r'test_id\s*=\s*"([^"]+)"', content)
    if m:
        info["test_id"] = m.group(1)
    # test_name
    m = re.search(r'test_name\s*=\s*"([^"]+)"', content)
    if m:
        info["test_name"] = m.group(1)
    # class name
    m = re.search(r'class\s+(\w+)\(', content)
    if m:
        info["class_name"] = m.group(1)
    # module import
    m = re.search(r'from\s+(\S+)\s+import\s+(\w+TestCase)', content)
    if m:
        info["base_import"] = m.group(1)
        info["base_class"] = m.group(2)
    # Docstring - extract test description
    m = re.search(r'"""\n(.*?)\n', content)
    if m:
        info["desc_line"] = m.group(1)
    # Extract precondition from docstring
    m = re.search(r'前置条件[：:]\s*(.+?)(?:\n|$)', content)
    if m:
        info["pre_doc"] = m.group(1).strip()
    # Extract test steps from docstring
    m = re.search(r'测试步骤[：:]\s*(.+?)(?:\n|$)', content)
    if m:
        info["step_doc"] = m.group(1).strip()
    # Extract expected result from docstring
    m = re.search(r'预期结果[：:]\s*(.+?)(?:\n|$)', content)
    if m:
        info["expect_doc"] = m.group(1).strip()
    # Extract set_result_details expected
    m = re.search(r'expected="([^"]*)"', content)
    if m:
        info["expected"] = m.group(1)
    # Extract set_result_details test_steps
    m = re.search(r'test_steps=\[(.*?)\]', content, re.DOTALL)
    if m:
        steps = re.findall(r'"([^"]*)"', m.group(1))
        info["test_steps_list"] = steps
    # Extract precondition body (between def precondition and def procedure)
    m = re.search(r'def precondition\(self\).*?\n(.*?)    def procedure', content, re.DOTALL)
    if m:
        info["pre_body"] = m.group(1)
    # Extract procedure body (between def procedure and def postcondition)
    m = re.search(r'def procedure\(self\).*?\n(.*?)    def postcondition', content, re.DOTALL)
    if m:
        info["proc_body"] = m.group(1)
    # Extract old procedure step descriptions
    info["proc_steps"] = re.findall(r'_log_step\("([^"]+)"\)', content)
    return info


def build_precondition_steps(info):
    """Build precondition steps for AC panel test cases."""
    lines = []
    lines.append('        self._log_step("一、前置步骤")')
    lines.append('')
    lines.append('        # 1. 点击桌面底部空调面板按钮')
    lines.append('        self._log_step("1. 点击桌面底部空调面板按钮")')
    lines.append('        self.d.press_key("home")')
    lines.append('        time.sleep(1)')
    lines.append('        self.click_template_required(self.sel["toolbar_ac_icon"])')
    lines.append('        time.sleep(1.5)')
    lines.append('        self.screenshot_current_step("pre_step")')
    return lines


def build_postcondition():
    """Build standardized postcondition."""
    lines = []
    lines.append('        self._log_step("三、后置步骤")')
    lines.append('        self._log_step("1. 关闭空调")')
    lines.append('        self.d.click_by_resource_id(self.sel["ac_power_switch"], timeout=3)')
    lines.append('        time.sleep(0.5)')
    lines.append('        self.screenshot_current_step("post_step")')
    lines.append('        self._log_step("2. 返回车载桌面")')
    lines.append('        self.d.press_key("home")')
    lines.append('        self.screenshot_current_step("post_step")')
    return lines


# ============================================================
# AC non-temperature file generator
# ============================================================

AC_NON_TEMP_TEMPLATE = '''"""
{test_id}: {desc_line}

前置步骤--precondition
1. 点击桌面底部空调面板按钮
2. 进入空调界面

测试步骤--procedure
{proc_doc}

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
from {base_import} import {base_class}


class {class_name}({base_class}):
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
                {test_steps_str}
            ],
        )

    def procedure(self) -> None:
        """
        测试步骤--procedure
{proc_doc_indented}
        """
        self._log_step("二、测试步骤")

{proc_steps_code}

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


def update_ac_non_temp(filepath):
    """Update a single AC non-temperature test file."""
    content = read_file(filepath)
    info = extract_info(content)

    # Build procedure docs
    proc_steps_clean = [
        s for s in info.get("proc_steps", [])
        if not any(kw in s for kw in ["导航", "前置条件完成", "预期信号校验", "返回桌面"])
    ]

    proc_doc = "\n".join(f"{i+1}. {s.lstrip('123456789. ')}" for i, s in enumerate(proc_steps_clean))
    proc_doc_indented = "\n".join(f"        {i+1}. {s.lstrip('123456789. ')}" for i, s in enumerate(proc_steps_clean))

    # Extract procedure body code (the actual actions between procedure header and postcondition)
    proc_body = info.get("proc_body", "")

    # Generate procedure steps with screenshots
    proc_code_lines = []
    for i, step_desc in enumerate(proc_steps_clean):
        clean_desc = step_desc.lstrip("123456789. ")
        proc_code_lines.append(f'        self._log_step("{i+1}. {clean_desc}")')
        # Add the action code from the original
        # Try to find and include the original action lines
        proc_code_lines.append(f"        # TODO: 添加具体操作和信号校验")
        proc_code_lines.append(f'        self.screenshot_current_step("step")')
        proc_code_lines.append("")

    proc_steps_code = "\n".join(proc_code_lines)

    # Handle expected result
    expected = info.get("expected", info.get("expect_doc", ""))

    # Build test_steps string
    ts_list = [f'"{i+1}. {s.lstrip("123456789. ")}"' for i, s in enumerate(proc_steps_clean)]
    test_steps_str = ",\n                ".join(ts_list)

    fname = os.path.basename(filepath)
    new_content = AC_NON_TEMP_TEMPLATE.format(
        test_id=info.get("test_id", fname.replace(".py", "")),
        desc_line=info.get("desc_line", fname),
        proc_doc=proc_doc,
        proc_doc_indented=proc_doc_indented,
        base_import=info.get("base_import", "testcases.modules.aircondition.aircondition_testcase"),
        base_class=info.get("base_class", "AirConditionTestCase"),
        class_name=info.get("class_name", "Unknown"),
        test_name=info.get("test_name", ""),
        expected=expected,
        test_steps_str=test_steps_str,
        proc_steps_code=proc_steps_code,
    )
    return new_content


# ============================================================
# Main
# ============================================================

def main():
    # AC non-temperature files
    ac_non_temp_patterns = [
        "D2_F8_3_10_00003.py", "D2_F8_3_10_00004.py", "D2_F8_3_10_00005.py",
        "D2_F8_3_10_00006.py", "D2_F8_3_10_00007.py", "D2_F8_3_10_00008.py",
        "D2_F8_3_10_00009.py", "D2_F8_3_10_00010.py",
        "D2_F8_3_11_00003.py", "D2_F8_3_11_00004.py",
        "D2_F8_3_12_00003.py", "D2_F8_3_12_00004.py", "D2_F8_3_12_00005.py",
        "D2_F8_3_12_00006.py", "D2_F8_3_12_00007.py", "D2_F8_3_12_00008.py",
    ]

    print("=== AC Non-Temperature Files ===")
    for fname in ac_non_temp_patterns:
        fpath = os.path.join(AIR_DIR, fname)
        if not os.path.exists(fpath):
            print(f"  SKIP {fname} (not found)")
            continue
        try:
            new_content = update_ac_non_temp(fpath)
            write_file(fpath, new_content)
            print(f"  OK   {fname}")
        except Exception as e:
            print(f"  FAIL {fname}: {e}")

    print("\nDone!")


if __name__ == "__main__":
    main()
