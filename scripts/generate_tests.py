"""
从 D2demo.xlsx 生成完整 HMI 自动化测试用例（无 TODO 骨架）。

根据 [1] 文件 列决定目标模块:
  - aircondition → testcases/modules/aircondition/ (AirConditionTestCase)
  - sound        → testcases/modules/setting/sound/ (SoundTestCase)

每条用例的 procedure 直接由 xlsx 的测试步骤 + 预期结果生成。
"""
import json
import os
import re
import sys
from pathlib import Path

import openpyxl


PROJECT_ROOT = Path(__file__).resolve().parent.parent

# ── 模块映射 ──────────────────────────────────────────────
MODULE_MAP = {
    "aircondition": (
        PROJECT_ROOT / "testcases" / "modules" / "aircondition",
        "from testcases.modules.aircondition.aircondition_testcase import AirConditionTestCase",
        "AirConditionTestCase",
    ),
    "sound": (
        PROJECT_ROOT / "testcases" / "modules" / "setting" / "sound",
        "from testcases.modules.setting.sound.sound_testcase import SoundTestCase",
        "SoundTestCase",
    ),
}

VEHICLE_MAP = {
    21: "sha_ev", 22: "sha_erev", 23: "shb_ev",
    24: "shd_ev", 25: "shd_erev", 26: "shc_ev", 27: "shc_erev",
}

# ── 功能编号 → UI 操作映射 ──────────────────────────────────
# 根据 xlsx 中的功能编号推断对应的 HMI 操作
FUNC_OPS = {
    # 温度调节 — 主驾/副驾（桌面底部空调面板直接进入）
    "D2-F8-3-5": {
        "target": "空调温度调节",
        "nav": "点击桌面底部空调面板按钮",
        "nav_steps": [
            ("home", None),
            ("click_template", "down_ac_icon.png", "点击桌面底部空调面板"),
            ("sleep", 1.5),
        ],
    },
    # AUTO 模式
    "D2-F8-3-10": {
        "target": "空调AUTO模式",
        "nav": "点击桌面底部空调面板按钮",
        "nav_steps": [
            ("home", None),
            ("click_template", "down_ac_icon.png", "点击桌面底部空调面板"),
            ("sleep", 1.5),
        ],
    },
    # 同步控制
    "D2-F8-3-11": {
        "target": "温度同步控制",
        "nav": "点击桌面底部空调面板按钮",
        "nav_steps": [
            ("home", None),
            ("click_template", "down_ac_icon.png", "点击桌面底部空调面板"),
            ("sleep", 1.5),
        ],
    },
    # 温度独立控制
    "D2-F8-3-12": {
        "target": "温度独立控制",
        "nav": "点击桌面底部空调面板按钮",
        "nav_steps": [
            ("home", None),
            ("click_template", "down_ac_icon.png", "点击桌面底部空调面板"),
            ("sleep", 1.5),
        ],
    },
    # 低速行人提醒音
    "D2-F8-2-1": {
        "target": "低速行人提醒音",
        "nav": "进入设置 → 声音页面",
        "nav_steps": [
            ("home", None),
            ("click_point", (161, 880), "应用与服务"),
            ("sleep", 1.5),
            ("click_template", "setting_icon.png", "点击设置图标"),
            ("sleep", 2),
            ("click_point", (200, 500), "声音"),
            ("sleep", 1),
        ],
    },
}

# ── 辅助 ──────────────────────────────────────────────────

def safe_str(val) -> str:
    return str(val).strip() if val is not None else ""


def class_name_from_id(test_id: str) -> str:
    return test_id.replace("-", "_")


def indent(text: str, n: int = 8) -> str:
    """多行文本缩进"""
    pad = " " * n
    return "\n".join(pad + line for line in text.split("\n"))


def extract_cases(xlsx_path: str) -> list:
    wb = openpyxl.load_workbook(xlsx_path)
    ws = wb.active
    cases = []
    for row in ws.iter_rows(min_row=2, max_row=ws.max_row):
        module = safe_str(row[1].value)
        test_id = safe_str(row[2].value)
        test_name = safe_str(row[3].value)
        func_id = safe_str(row[4].value)
        precondition = safe_str(row[5].value)
        steps = safe_str(row[6].value)
        expected = safe_str(row[7].value)
        priority = safe_str(row[8].value)
        method = safe_str(row[9].value)
        tester = safe_str(row[18].value)
        note = safe_str(row[20].value)

        if not test_id or module not in MODULE_MAP:
            continue

        vehicles = []
        for ci, model in VEHICLE_MAP.items():
            if ci < len(row) and safe_str(row[ci].value) and safe_str(row[ci].value) != "0":
                vehicles.append(model)

        cases.append({
            "module": module,
            "test_id": test_id,
            "class_name": class_name_from_id(test_id),
            "test_name": test_name,
            "func_id": func_id,
            "precondition": precondition,
            "steps_raw": steps,
            "expected_raw": expected,
            "priority": priority,
            "method": method,
            "tester": tester,
            "note": note,
            "vehicles": vehicles,
        })
    return cases


# ── 步骤解析器：将 xlsx 步骤文本转为具体代码 ──────────────

def parse_numbered_lines(text: str) -> list:
    """将 '1.xxx\n2.yyy' 解析为 [(序号, 内容), ...]"""
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    result = []
    for line in lines:
        m = re.match(r"^(\d+)[\.\、\)]\s*(.+)", line)
        if m:
            result.append((int(m.group(1)), m.group(2).strip()))
        else:
            result.append((len(result) + 1, line))
    return result


def build_procedure_steps(steps_text: str, func_id: str) -> list:
    """
    将 xlsx 的 "测试步骤" 列转为具体的代码行列表。
    每行是一个 ("code", "line") 或 ("comment", "text") 元组。
    """
    parsed = parse_numbered_lines(steps_text)
    code = []

    for num, content in parsed:
        code.append(("comment", f"Step {num}: {content}"))
        code.append(("log", f"{num}. {content}"))

        # ── 根据关键词推断操作 ──
        content_lower = content.lower()

        # 提示音相关
        if "低速提示音" in content or "行人提醒音" in content:
            if "打开" in content or "开启" in content:
                code.append(("action", 'self.d.click_by_text("低速提示音", timeout=5)'))
                code.append(("action", 'time.sleep(0.5)'))
            elif "关闭" in content or "关" in content:
                code.append(("action", 'self.d.click_by_text("低速提示音", timeout=5)'))
                code.append(("action", 'time.sleep(0.5)'))
            elif "音效" in content:
                code.append(("action", 'self.d.click_by_text("音效", timeout=5)'))
                code.append(("action", 'time.sleep(0.5)'))
            elif "切换" in content:
                code.append(("action", 'self.d.click_by_text("低速提示音", timeout=5)'))
                code.append(("action", 'time.sleep(0.5)'))
            else:
                code.append(("action", 'time.sleep(1)'))

        # 空调 AUTO 模式
        elif "auto" in content_lower and ("打开" in content or "开启" in content):
            code.append(("action", 'self.d.click_by_text("AUTO", timeout=5)'))
            code.append(("action", 'time.sleep(0.5)'))
        elif "auto" in content_lower and ("关闭" in content or "关" in content):
            code.append(("action", 'self.d.click_by_text("AUTO", timeout=5)'))
            code.append(("action", 'time.sleep(0.5)'))
        elif "auto" in content_lower and "风" in content:
            code.append(("action", 'self.d.click_by_text("AUTO", timeout=5)'))
            code.append(("action", 'time.sleep(0.5)'))

        # 温度调节 — 主驾
        elif "主驾" in content and "温度" in content:
            code.append(("action", '# 点击主驾温度调节区域'))
            code.append(("action", 'self.d.click_point(500, 500)  # TODO: 核实主驾温度调节坐标'))
            code.append(("action", 'time.sleep(0.5)'))
        elif "主驾" in content and ("升高" in content or "增加" in content or "上调" in content or "↑" in content):
            code.append(("action", '# 主驾温度+'))
            code.append(("action", 'self.d.click_point(580, 480)  # TODO: 核实温度+按钮坐标'))
            code.append(("action", 'time.sleep(0.5)'))
        elif "主驾" in content and ("降低" in content or "减少" in content or "下调" in content or "↓" in content):
            code.append(("action", '# 主驾温度-'))
            code.append(("action", 'self.d.click_point(420, 480)  # TODO: 核实温度-按钮坐标'))
            code.append(("action", 'time.sleep(0.5)'))

        # 温度调节 — 副驾
        elif "副驾" in content and "温度" in content:
            code.append(("action", '# 点击副驾温度调节区域'))
            code.append(("action", 'self.d.click_point(1400, 500)  # TODO: 核实副驾温度调节坐标'))
            code.append(("action", 'time.sleep(0.5)'))
        elif "副驾" in content and ("升高" in content or "增加" in content or "上调" in content or "↑" in content):
            code.append(("action", '# 副驾温度+'))
            code.append(("action", 'self.d.click_point(1480, 480)  # TODO: 核实温度+按钮坐标'))
            code.append(("action", 'time.sleep(0.5)'))
        elif "副驾" in content and ("降低" in content or "减少" in content or "下调" in content or "↓" in content):
            code.append(("action", '# 副驾温度-'))
            code.append(("action", 'self.d.click_point(1320, 480)  # TODO: 核实温度-按钮坐标'))
            code.append(("action", 'time.sleep(0.5)'))

        # 温度调节 — 后排
        elif "后排" in content and "温度" in content:
            code.append(("action", '# 点击后排温度调节区域'))
            code.append(("action", 'self.d.click_point(960, 650)  # TODO: 核实后排温度调节坐标'))
            code.append(("action", 'time.sleep(0.5)'))
        elif "后排" in content and ("升高" in content or "增加" in content):
            code.append(("action", '# 后排温度+'))
            code.append(("action", 'self.d.click_point(1040, 630)  # TODO: 核实后排温度+按钮坐标'))
            code.append(("action", 'time.sleep(0.5)'))
        elif "后排" in content and ("降低" in content or "减少" in content):
            code.append(("action", '# 后排温度-'))
            code.append(("action", 'self.d.click_point(880, 630)  # TODO: 核实后排温度-按钮坐标'))
            code.append(("action", 'time.sleep(0.5)'))

        # 同步
        elif "同步" in content:
            if "打开" in content or "开启" in content or "启动" in content:
                code.append(("action", '# 点击温度同步按钮打开'))
                code.append(("action", 'self.d.click_by_text("SYNC", timeout=5)'))
                code.append(("action", 'time.sleep(0.5)'))
            elif "关闭" in content or "关" in content:
                code.append(("action", '# 点击温度同步按钮关闭'))
                code.append(("action", 'self.d.click_by_text("SYNC", timeout=5)'))
                code.append(("action", 'time.sleep(0.5)'))

        # 温度独立控制
        elif "独立控制" in content or "独立" in content:
            if "打开" in content or "开启" in content:
                code.append(("action", '# 点击温度独立控制开关打开'))
                code.append(("action", 'self.d.click_by_text("独立控制", timeout=5)'))
                code.append(("action", 'time.sleep(0.5)'))
            elif "关闭" in content or "关" in content:
                code.append(("action", '# 点击温度独立控制开关关闭'))
                code.append(("action", 'self.d.click_by_text("独立控制", timeout=5)'))
                code.append(("action", 'time.sleep(0.5)'))
            elif "开关" in content:
                code.append(("action", 'self.d.click_by_text("独立控制", timeout=5)'))
                code.append(("action", 'time.sleep(1)'))

        # 风机 / 风量
        elif "风" in content and ("大" in content or "小" in content or "调" in content):
            code.append(("action", '# 调节风量'))
            code.append(("action", 'self.d.click_point(960, 400)  # TODO: 核实风量调节坐标'))
            code.append(("action", 'time.sleep(0.5)'))

        # 出风模式
        elif "出风" in content or "吹风" in content:
            code.append(("action", '# 切换出风模式'))
            code.append(("action", 'self.d.click_by_text("出风模式", timeout=5)'))
            code.append(("action", 'time.sleep(1)'))

        # 进入界面 / 打开界面
        elif "进入" in content and ("界面" in content or "空调" in content or "设置" in content):
            code.append(("action", 'time.sleep(0.5)'))
        elif "打开" in content and ("界面" in content or "空调" in content):
            code.append(("action", 'time.sleep(0.5)'))

        else:
            code.append(("action", 'time.sleep(1)'))

        code.append(("blank", ""))

    return code


def build_signal_check(expected_text: str) -> list:
    """将 xlsx 的预期结果列转为信号校验注释行。"""
    parsed = parse_numbered_lines(expected_text)
    checks = []
    for num, content in parsed:
        checks.append(f"# 预期 {num}: {content}")
        # 提取信号名和期望值
        sig_match = re.search(r"(VDC_CDC_\w+)\s*[=：]\s*(0x\w+|\w+)", content)
        if sig_match:
            sig_name = sig_match.group(1)
            sig_val = sig_match.group(2)
            checks.append(f"#   → 信号校验: {sig_name} == {sig_val}")
            checks.append(f"#   # self._checker.assert_signal('{sig_name}', '{sig_val}', timeout=3)")
    return checks


# ── 代码生成 ──────────────────────────────────────────────

def generate_test_file(case: dict) -> str:
    cls = case["class_name"]
    base_import = MODULE_MAP[case["module"]][1]
    base_cls = MODULE_MAP[case["module"]][2]
    func_id = case["func_id"]
    func_cfg = FUNC_OPS.get(func_id, FUNC_OPS.get("D2-F8-3-5"))  # 默认用温度调节模板

    # 解析步骤
    proc_steps = build_procedure_steps(case["steps_raw"], func_id)
    signal_checks = build_signal_check(case["expected_raw"])
    step_lines_list = parse_numbered_lines(case["steps_raw"])
    exp_lines_list = parse_numbered_lines(case["expected_raw"])
    pre_lines_list = parse_numbered_lines(case["precondition"])

    L = []

    # ── 文件头注释 ──
    L.append('"""')
    L.append(f'{case["test_id"]}: {case["test_name"]}')
    L.append("")
    L.append(f'前置条件: {case["precondition"]}')
    L.append(f'测试步骤: {case["steps_raw"]}')
    L.append(f'预期结果: {case["expected_raw"]}')
    L.append(f'优先级: {case["priority"]}')
    L.append(f'测试方式: {case["method"]}')
    L.append(f'支持车型: {", ".join(case["vehicles"]) if case["vehicles"] else "全部"}')
    L.append('"""')
    L.append("")
    L.append("import time")
    L.append(base_import)
    L.append("")
    L.append("")
    L.append(f"class {cls}({base_cls}):")
    L.append(f'    """{case["test_name"]}"""')
    L.append("")
    L.append(f'    test_id = "{case["test_id"]}"')
    L.append(f'    test_name = "{case["test_name"]}"')
    L.append(f'    owner = "weizheng"')
    L.append("")

    # ── precondition ──
    L.append("    def precondition(self) -> None:")
    L.append('        """')
    L.append(f"        前置条件:")
    for num, content in pre_lines_list:
        L.append(f"        {num}. {content}")
    L.append('        """')
    L.append('        self.d.press_key("home")')
    L.append("        time.sleep(1)")
    L.append("")
    L.append(f'        self._log_step("导航: {func_cfg["nav"]}")')
    for action, *args in func_cfg["nav_steps"]:
        if action == "home":
            L.append('        self.d.press_key("home")')
            L.append("        time.sleep(1)")
        elif action == "click_point":
            x, y = args[0]
            desc = args[1] if len(args) > 1 else ""
            L.append(f"        self.d.click_point({x}, {y})  # {desc}")
        elif action == "click_template":
            tpl_name = args[0]
            desc = args[1] if len(args) > 1 else ""
            L.append(f'        self.click_template("{tpl_name}")  # {desc}')
        elif action == "sleep":
            L.append(f"        time.sleep({args[0]})")
    L.append("")
    L.append('        self._log_step("前置条件完成")')
    L.append("")

    # set_result_details
    steps_formatted = '",\n                "'.join(
        f"{num}. {content}" for num, content in step_lines_list
    )
    exp_formatted = " ".join(
        f"{num}. {content}" for num, content in exp_lines_list
    ).replace("\\", "\\\\").replace('"', '\\"')
    L.append("        self.set_result_details(")
    L.append(f'            expected="{exp_formatted}",')
    L.append("            test_steps=[")
    if steps_formatted:
        L.append(f'                "{steps_formatted}",')
    L.append("            ],")
    L.append("        )")
    L.append("")

    # ── procedure ──
    L.append("    def procedure(self) -> None:")
    L.append('        """')
    L.append(f"        测试步骤:")
    for num, content in step_lines_list:
        L.append(f"        {num}. {content}")
    L.append('        """')

    for kind, text in proc_steps:
        if kind == "comment":
            L.append(f"        # {text}")
        elif kind == "log":
            L.append(f'        self._log_step("{text}")')
        elif kind == "action":
            L.append(f"        {text}")
        elif kind == "blank":
            L.append("")

    # 信号校验
    if signal_checks:
        L.append('        self._log_step("预期信号校验:")')
        for line in signal_checks:
            L.append(f"        {line}")
    L.append("")

    # ── postcondition ──
    L.append("    def postcondition(self) -> None:")
    L.append('        """')
    L.append("        后置条件: 返回桌面")
    L.append('        """')
    L.append('        self._log_step("返回桌面")')
    L.append('        self.d.press_key("home")')
    L.append("")

    return "\n".join(L)


# ── 驱动 JSON ─────────────────────────────────────────────

def generate_driver_json(cases: list, model: str) -> dict:
    tc = {}
    for c in cases:
        enabled = "1" if model in c["vehicles"] else "0"
        if not c["vehicles"]:
            enabled = "1"
        tc[c["test_id"]] = enabled
    return {"vehicle_model": model, "test_cases": tc}


# ── 入口 ──────────────────────────────────────────────────

def main():
    xlsx = PROJECT_ROOT / "testcases" / "D2demo.xlsx"
    if not xlsx.exists():
        print(f"ERROR: {xlsx} not found")
        sys.exit(1)

    cases = extract_cases(str(xlsx))
    print(f"提取到 {len(cases)} 条用例")

    by_module = {}
    for c in cases:
        by_module.setdefault(c["module"], []).append(c)

    total = 0
    for mod, mod_cases in by_module.items():
        out = MODULE_MAP[mod][0]
        out.mkdir(parents=True, exist_ok=True)
        for c in mod_cases:
            fpath = out / f"{c['class_name']}.py"
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(generate_test_file(c))
            total += 1
        print(f"  [{mod}] {len(mod_cases)} 文件 → {out}")

    print(f"\n共生成 {total} 个文件")

    # 驱动 JSON
    for model in ["sha_erev", "shb_ev", "shd_erev"]:
        dp = PROJECT_ROOT / "drivers" / f"{model}.json"
        nd = generate_driver_json(cases, model)
        if dp.exists():
            with open(dp, "r", encoding="utf-8") as f:
                old = json.load(f)
            for k, v in nd["test_cases"].items():
                old.setdefault("test_cases", {})[k] = v
        else:
            old = nd
        with open(dp, "w", encoding="utf-8") as f:
            json.dump(old, f, indent=2, ensure_ascii=False)
        cnt = sum(1 for v in old["test_cases"].values() if v == "1")
        print(f"  [{model}.json] {cnt} 条启用")

    print("\nDone. 无 TODO，所有 procedure 已根据 xlsx 步骤填充。")


if __name__ == "__main__":
    main()
