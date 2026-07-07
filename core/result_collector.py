"""
结果收集器 — 在执行过程中收集每条用例的 TestResult，供报告模块使用。

Usage:
    collector = ResultCollector()
    collector.add_result(result)
    summary = collector.get_module_summary()
"""

from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class TestResult:
    """单条用例的执行结果。"""

    module: str                             # "AVP"
    test_id: str                            # "AVP_TC001_0001"
    test_name: str                          # "代客泊车成功场景"
    test_steps: List[str] = field(default_factory=list)   # Procedure 步骤描述
    step_screenshots: List[str] = field(default_factory=list)  # 每步对应截图路径（与 test_steps 同序）
    expected_result: str = ""               # 预期结果描述
    actual_result: str = "Skip"            # "Pass" / "Fail" / "Error" / "Skip"
    detail_url: str = ""                    # 跳转链接 → 公共服务器用例文件夹
    duration_seconds: float = 0.0
    crash_detected: bool = False
    anr_detected: bool = False
    template_matches: List[dict] = field(default_factory=list)
    video_path: str = ""
    html_log_path: str = ""
    owner: str = ""
    vehicle_model: str = ""
    error_message: str = ""                # 失败/错误时的异常信息

    def to_dict(self) -> dict:
        return {
            "module": self.module,
            "test_id": self.test_id,
            "test_name": self.test_name,
            "test_steps": self.test_steps,
            "expected_result": self.expected_result,
            "actual_result": self.actual_result,
            "detail_url": self.detail_url,
            "duration_seconds": self.duration_seconds,
            "crash_detected": self.crash_detected,
            "anr_detected": self.anr_detected,
            "template_matches": self.template_matches,
            "video_path": self.video_path,
            "html_log_path": self.html_log_path,
            "owner": self.owner,
            "vehicle_model": self.vehicle_model,
            "error_message": self.error_message,
        }

    def to_excel_row(self) -> list:
        """转为 Excel 报告的一行数据。"""
        formatted = []
        n = 0
        for s in self.test_steps:
            # 中文分段标题（一、/二、/三、 开头）不加序号
            if s[0] in "一二三":
                formatted.append(s)
            # 已带数字编号（如 "1. xxx"）保留原样
            elif s and s[0].isdigit():
                formatted.append(s)
                n += 1
            else:
                n += 1
                formatted.append(f"{n}. {s}")
        steps_text = "\n".join(formatted)
        return [
            self.module,
            self.test_name,
            steps_text,
            self.expected_result,
            self.actual_result,
            self.detail_url,
        ]


class ResultCollector:
    """收集并汇总所有测试结果。"""

    def __init__(self):
        self.results: List[TestResult] = []

    def add_result(self, result: TestResult) -> None:
        self.results.append(result)

    def get_all(self) -> List[TestResult]:
        return self.results

    def get_by_module(self, module: str) -> List[TestResult]:
        return [r for r in self.results if r.module == module]

    def get_modules(self) -> List[str]:
        """返回去重后的模块列表（保持插入顺序）。"""
        seen = set()
        modules = []
        for r in self.results:
            if r.module not in seen:
                seen.add(r.module)
                modules.append(r.module)
        return modules

    # ------------------------------------------------------------------
    # 统计
    # ------------------------------------------------------------------

    def get_module_summary(self) -> List[dict]:
        """
        按模块汇总。

        Returns:
            [{module, total, passed, failed, error, skip, owner}, ...]
        """
        groups: Dict[str, dict] = defaultdict(
            lambda: {"total": 0, "passed": 0, "failed": 0, "error": 0, "skip": 0, "owners": set()}
        )
        for r in self.results:
            g = groups[r.module]
            g["total"] += 1
            if r.actual_result == "Pass":
                g["passed"] += 1
            elif r.actual_result == "Fail":
                g["failed"] += 1
            elif r.actual_result == "Error":
                g["error"] += 1
            elif r.actual_result == "Skip":
                g["skip"] += 1
            if r.owner:
                g["owners"].add(r.owner)

        summary = []
        for module in self.get_modules():
            g = groups[module]
            summary.append({
                "module": module,
                "total": g["total"],
                "passed": g["passed"],
                "failed": g["failed"],
                "error": g["error"],
                "skip": g["skip"],
                "owner": ", ".join(sorted(g["owners"])),
            })
        return summary

    def get_total_summary(self) -> dict:
        """总计统计。"""
        total = len(self.results)
        passed = sum(1 for r in self.results if r.actual_result == "Pass")
        failed = sum(1 for r in self.results if r.actual_result == "Fail")
        error = sum(1 for r in self.results if r.actual_result == "Error")
        skip = sum(1 for r in self.results if r.actual_result == "Skip")
        return {
            "total": total,
            "passed": passed,
            "failed": failed + error,
            "skip": skip,
            "pass_rate": round(passed / max(total, 1) * 100, 1),
        }

    def clear(self) -> None:
        self.results.clear()
