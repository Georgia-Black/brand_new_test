"""
信号校验器 — 通过解析 logcat 中的车控 App 日志，验证 SOME/IP / CAN 信号值。

原理:
    HwCarControl App 在接收到车辆信号变化时，通过 PublicSignalListener
    和 PhysicSignalCacheSimple 在 logcat 中打印信号值。本模块在操作前后
    清空并抓取 logcat，用正则匹配来校验信号是否符合预期。

Usage:
    checker = SignalChecker(serial)
    checker.clear()
    # ... 执行 UI 操作（点击充电口等）...
    result = checker.check("charge", expected_value=2, timeout=5)
    # result → True/False
"""

import re
import subprocess
import time
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class SignalMatch:
    """单次信号匹配结果。"""
    signal_name: str                        # 信号名，如 "charge"
    expected_value: str                     # 期望值，如 "2"
    actual_value: Optional[str] = None      # 实际值
    matched: bool = False                   # 是否匹配
    raw_lines: List[str] = field(default_factory=list)  # 匹配到的原始 logcat 行

    def to_dict(self) -> dict:
        return {
            "signal_name": self.signal_name,
            "expected_value": self.expected_value,
            "actual_value": self.actual_value,
            "matched": self.matched,
            "raw_lines": self.raw_lines,
        }


# 预定义的信号匹配规则
# key: 信号名 → (正则模式, 取值group名)
_SIGNAL_PATTERNS: Dict[str, tuple] = {
    # 充电口物理状态: setChargeStatus: true/false
    "charge_status": (
        r"PhysicSignalCacheSimple\s+setChargeStatus:\s*(?P<value>true|false)",
        "value",
    ),
    # 充电口最终状态 (0=关, 1=开): handleUpdateState state = <value>
    "charge_state": (
        r"grid\.charge:\s*handleUpdateState\s+state\s*=\s*(?P<value>\d+)",
        "value",
    ),
    # 充电口动画触发: onIntegerChangeSignal: <value> (2=关动画, 3=开动画)
    "charge_anim_trigger": (
        r"PanelSimpleSwitch\.charge\s*:\s*onIntegerChangeSignal:\s*(?P<value>\d+)",
        "value",
    ),
    # 充电口开关信号值变化 (整个序列: 3→1打开, 2→0关闭)
    "charge_signal_seq": (
        r"grid\.charge:\s*onIntegerChangeSignal\s+value\s*:(?P<value>\d+)",
        "value",
    ),
}


class SignalChecker:
    """
    基于 logcat 的车辆信号校验器。

    两种模式:
        A. 独立模式: clear() → UI操作 → dump() → check()
        B. 注入模式: check_text(text, signal, expected) — 直接搜索给定文本

    工作流程:
        1. clear() — 清空 logcat 缓冲区
        2. 执行 UI 操作
        3. check() / check_any() — 从 logcat 中匹配预期信号值
    """

    def __init__(self, serial: str = "", log_monitor=None):
        """
        Args:
            serial: ADB 设备序列号（独立模式）。
            log_monitor: LogMonitor 实例（注入模式，优先使用）。
        """
        self._serial = serial
        self._log_monitor = log_monitor

    # ------------------------------------------------------------------
    # 日志控制
    # ------------------------------------------------------------------

    def clear(self) -> None:
        """清空 logcat 缓冲区（操作前调用）。"""
        subprocess.run(
            ["adb", "-s", self._serial, "logcat", "-c"],
            capture_output=True,
            timeout=5,
        )

    def dump(self, timeout: float = 5.0) -> str:
        """
        等待指定时间后抓取当前 logcat。

        Args:
            timeout: 等待时间（等待日志写入）。

        Returns:
            logcat 文本内容。
        """
        time.sleep(timeout)
        result = subprocess.run(
            ["adb", "-s", self._serial, "logcat", "-d"],
            capture_output=True,
            timeout=10,
        )
        return result.stdout.decode("utf-8", errors="replace")

    # ------------------------------------------------------------------
    # 信号校验
    # ------------------------------------------------------------------

    def check_text(self, text: str, signal_name: str, expected_value) -> SignalMatch:
        """
        在给定文本中搜索信号（不访问 logcat，直接搜索传入的文本）。

        Args:
            text: 要搜索的日志文本（如 LogMonitor 的缓存日志）。
            signal_name: 信号名。
            expected_value: 期望值。

        Returns:
            SignalMatch 对象。
        """
        expected_str = str(expected_value)
        match = SignalMatch(
            signal_name=signal_name,
            expected_value=expected_str,
        )

        if signal_name not in _SIGNAL_PATTERNS:
            match.raw_lines = [f"未知信号: {signal_name}"]
            return match

        pattern_str, group_name = _SIGNAL_PATTERNS[signal_name]
        pattern = re.compile(pattern_str, re.IGNORECASE)

        for line in text.split("\n"):
            m = pattern.search(line)
            if m:
                match.raw_lines.append(line.strip())
                actual = m.group(group_name)
                match.actual_value = actual
                if actual.lower() == expected_str.lower():
                    match.matched = True

        return match

    def check(
        self,
        signal_name: str,
        expected_value,
        timeout: float = 5.0,
    ) -> SignalMatch:
        """
        校验指定信号是否达到期望值。
        优先使用 LogMonitor 的日志缓存，fallback 到 adb logcat -d。

        Args:
            signal_name: 信号名（见 _SIGNAL_PATTERNS），如 "charge_status"。
            expected_value: 期望值，如 "true"、"2"。
            timeout: 等待时间。

        Returns:
            SignalMatch 对象。
        """
        # 优先使用 LogMonitor 的日志
        if self._log_monitor:
            time.sleep(timeout)
            all_logs = self._log_monitor._log_lines  # 直接取全部
            log_text = "\n".join(all_logs)
        else:
            log_text = self.dump(timeout)

        expected_str = str(expected_value)

        match = SignalMatch(
            signal_name=signal_name,
            expected_value=expected_str,
        )

        if signal_name not in _SIGNAL_PATTERNS:
            match.raw_lines = [f"未知信号: {signal_name}"]
            return match

        pattern_str, group_name = _SIGNAL_PATTERNS[signal_name]
        pattern = re.compile(pattern_str, re.IGNORECASE)

        for line in log_text.split("\n"):
            m = pattern.search(line)
            if m:
                match.raw_lines.append(line.strip())
                actual = m.group(group_name)
                match.actual_value = actual
                # 比较：字符串匹配 或 数字相等
                if actual.lower() == expected_str.lower():
                    match.matched = True

        return match

    def check_any(
        self,
        signals: List[tuple],
        timeout: float = 5.0,
    ) -> List[SignalMatch]:
        """
        批量校验多个信号，在一次 logcat dump 中完成。

        Args:
            signals: [(signal_name, expected_value), ...] 列表。
            timeout: 等待时间。

        Returns:
            SignalMatch 列表。
        """
        log_text = self.dump(timeout)
        results = []

        for signal_name, expected_value in signals:
            expected_str = str(expected_value)
            match = SignalMatch(
                signal_name=signal_name,
                expected_value=expected_str,
            )

            if signal_name not in _SIGNAL_PATTERNS:
                match.raw_lines = [f"未知信号: {signal_name}"]
                results.append(match)
                continue

            pattern_str, group_name = _SIGNAL_PATTERNS[signal_name]
            pattern = re.compile(pattern_str, re.IGNORECASE)

            for line in log_text.split("\n"):
                m = pattern.search(line)
                if m:
                    match.raw_lines.append(line.strip())
                    actual = m.group(group_name)
                    match.actual_value = actual
                    if actual.lower() == expected_str.lower():
                        match.matched = True

            results.append(match)

        return results

    # ------------------------------------------------------------------
    # 快捷方法 — 充电口
    # ------------------------------------------------------------------

    def assert_charge_port_opened(self, timeout: float = 5.0) -> SignalMatch:
        """
        断言充电口已打开。
        logcat: setChargeStatus: true 且 handleUpdateState state=1
        """
        status = self.check("charge_status", "true", timeout)
        state = self.check("charge_state", 1, timeout)
        # 综合结果
        status.matched = status.matched and state.matched
        status.raw_lines.extend(state.raw_lines)
        return status

    def assert_charge_port_closed(self, timeout: float = 5.0) -> SignalMatch:
        """
        断言充电口已关闭。
        logcat: setChargeStatus: false 且 handleUpdateState state=0
        """
        status = self.check("charge_status", "false", timeout)
        state = self.check("charge_state", 0, timeout)
        status.matched = status.matched and state.matched
        status.raw_lines.extend(state.raw_lines)
        return status

    def assert_charge_anim_triggered(self, timeout: float = 5.0) -> SignalMatch:
        """断言充电口动画已触发（2=关动画 或 3=开动画）。"""
        result_open = self.check("charge_anim_trigger", 3, timeout)
        result_close = self.check("charge_anim_trigger", 2, timeout)
        if result_open.matched or result_close.matched:
            return result_open if result_open.matched else result_close
        result_open.matched = False
        result_open.raw_lines = ["动画触发信号(2或3)未捕获"]
        return result_open
