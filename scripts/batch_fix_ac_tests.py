"""
批量修复空调主驾温度测试用例 (D2_F8_3_5_00036~00066):
1. 替换导航块为 _navigate_to_ac_panel()
2. 改进前置条件鲁棒性（中段目标：先到 LO 再到 HI，确保必定跨越目标）
3. 修复 log 消息中点击次数与实际代码不一致的问题
4. 添加 onFloatChangeSignal 回退匹配
"""
import re
from pathlib import Path

air_dir = Path(__file__).resolve().parent.parent / "testcases" / "modules" / "aircondition"

# ── 导航块 ──────────────────────────────────────────────────
# 原始: 两次 home + click_template(无校验)
OLD_NAV = (
    '        self.d.press_key("home")\n'
    '        time.sleep(1)\n'
    '\n'
    '        self._log_step("导航: 点击桌面底部空调面板按钮")\n'
    '        self.d.press_key("home")\n'
    '        time.sleep(1)\n'
    '        self.click_template("down_ac_icon.png")\n'
    '        time.sleep(1.5)'
)
NEW_NAV = '        self._navigate_to_ac_panel()'

# ── 前置条件块 ──────────────────────────────────────────────

# LO 目标 (16.0, 16.5): 向上推，原代码 2 次但 log 错写为 ×10
OLD_PRE_UP = (
    '        self._log_step(f"前置: 主驾温度推向目标 {self.TARGET_TEMP} 反方向 (driver_temp_rise ×10)")\n'
    '        for i in range(2):\n'
    '            self.d.click_by_resource_id("com.android.systemui:id/driver_temp_rise", timeout=3)\n'
    '            time.sleep(0.2)'
)
NEW_PRE_LO = (
    '        self._log_step(f"前置: 主驾温度推向目标 {self.TARGET_TEMP} 反方向 (driver_temp_rise ×2)")\n'
    '        for i in range(2):\n'
    '            self.d.click_by_resource_id("com.android.systemui:id/driver_temp_rise", timeout=3)\n'
    '            time.sleep(0.2)'
)

# HI 目标 (31.0): 向下推，原代码 2 次但 log 错写为 ×10
OLD_PRE_DOWN = (
    '        self._log_step(f"前置: 主驾温度推向目标 {self.TARGET_TEMP} 反方向 (driver_temp_drop ×10)")\n'
    '        for i in range(2):\n'
    '            self.d.click_by_resource_id("com.android.systemui:id/driver_temp_drop", timeout=3)\n'
    '            time.sleep(0.2)'
)
NEW_PRE_HI = (
    '        self._log_step(f"前置: 主驾温度推向目标 {self.TARGET_TEMP} 反方向 (driver_temp_drop ×2)")\n'
    '        for i in range(2):\n'
    '            self.d.click_by_resource_id("com.android.systemui:id/driver_temp_drop", timeout=3)\n'
    '            time.sleep(0.2)'
)

# 中段目标 (17.0~30.5): 先降到 LO 再升到 HI，确保 procedure 下降时必定跨越目标
NEW_PRE_MID = (
    '        # 先降到 LO 建立一致起点，再升到 HI 确保 procedure 下降时必定跨越目标\n'
    '        self._log_step(f"前置: 主驾温度降到 LO (driver_temp_drop ×32)")\n'
    '        for i in range(32):\n'
    '            self.d.click_by_resource_id("com.android.systemui:id/driver_temp_drop", timeout=3)\n'
    '            time.sleep(0.2)\n'
    '\n'
    '        self._log_step(f"前置: 主驾温度升到 HI (driver_temp_rise ×32)")\n'
    '        for i in range(32):\n'
    '            self.d.click_by_resource_id("com.android.systemui:id/driver_temp_rise", timeout=3)\n'
    '            time.sleep(0.2)'
)

# ── 信号校验块 ──────────────────────────────────────────────

# 原始: 仅 VDC_CDC_DriverTempSet + int 回退
OLD_SIG_CHECK = (
    '        match = self._checker.wait_signal("VDC_CDC_DriverTempSet", expected_signal, timeout=5)\n'
    '        if not match.matched:\n'
    '            match = self._checker.wait_signal("VDC_CDC_DriverTempSet", str(int(self.TARGET_TEMP)), timeout=1)\n'
    '        self.assertTrue('
)
# 新增: 加入 onFloatChangeSignal 回退
NEW_SIG_CHECK = (
    '        match = self._checker.wait_signal("VDC_CDC_DriverTempSet", expected_signal, timeout=5)\n'
    '        if not match.matched:\n'
    '            match = self._checker.wait_signal("VDC_CDC_DriverTempSet", str(int(self.TARGET_TEMP)), timeout=1)\n'
    '        if not match.matched:\n'
    '            match = self._checker.wait_signal("VDC_CDC_DriverTempSet_float", expected_signal, timeout=3)\n'
    '        self.assertTrue('
)

# ── 分类 ────────────────────────────────────────────────────
LO_TARGETS = {16.0, 16.5}
HI_TARGET = 31.0

# 只处理主驾温度调节且包含完整信号校验的文件
SKIP_FILES = {
    # 副驾骨架用例 (00005 是副驾 LO 但结构不同，单独处理)
    "D2_F8_3_5_00005.py",  # 副驾 LO，使用 copilot_temp 资源 ID
    # 骨架用例 (信号校验被注释掉)
    "D2_F8_3_5_00006.py", "D2_F8_3_5_00007.py", "D2_F8_3_5_00008.py",
    "D2_F8_3_5_00009.py", "D2_F8_3_5_00010.py", "D2_F8_3_5_00011.py",
    "D2_F8_3_5_00012.py", "D2_F8_3_5_00013.py", "D2_F8_3_5_00014.py",
    "D2_F8_3_5_00015.py", "D2_F8_3_5_00017.py",
}

count = 0
skipped = 0
for py_file in sorted(air_dir.glob("D2_F8_3_5_*.py")):
    if py_file.name in SKIP_FILES:
        print(f"  -- {py_file.name}: 骨架/副驾用例，跳过")
        skipped += 1
        continue

    content = py_file.read_text(encoding="utf-8")

    # 检查是否有 TARGET_TEMP（过滤掉已修改的文件和非目标文件）
    m = re.search(r"TARGET_TEMP\s*=\s*([\d.]+)", content)
    if not m:
        print(f"  -- {py_file.name}: 无 TARGET_TEMP，跳过")
        skipped += 1
        continue
    target = float(m.group(1))

    original = content

    # 1. 导航块替换
    if OLD_NAV in content:
        content = content.replace(OLD_NAV, NEW_NAV)
    else:
        print(f"  ~~ {py_file.name}: 导航块已修改或不匹配，跳过")
        skipped += 1
        continue

    # 2. 前置条件块替换
    if target in LO_TARGETS:
        if OLD_PRE_UP in content:
            content = content.replace(OLD_PRE_UP, NEW_PRE_LO)
    elif target == HI_TARGET:
        if OLD_PRE_DOWN in content:
            content = content.replace(OLD_PRE_DOWN, NEW_PRE_HI)
    else:
        # 中段目标: 替换旧前置为 LO→HI 策略
        if OLD_PRE_UP in content:
            content = content.replace(OLD_PRE_UP, NEW_PRE_MID)
        else:
            print(f"  !! {py_file.name} (target={target}): 前置块不匹配，跳过")
            skipped += 1
            continue

    # 3. 信号校验增加 float 回退
    if OLD_SIG_CHECK in content:
        content = content.replace(OLD_SIG_CHECK, NEW_SIG_CHECK)
    # 如果已经有了 float 回退（如已修改的 00048），跳过即可

    if content != original:
        py_file.write_text(content, encoding="utf-8")
        print(f"  OK  {py_file.name} (target={target})")
        count += 1
    else:
        print(f"  == {py_file.name}: 无变化")
        skipped += 1

print(f"\nDone. Updated: {count}, Skipped: {skipped}")
