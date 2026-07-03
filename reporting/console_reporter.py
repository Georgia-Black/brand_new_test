"""
控制台报告 — 在终端中输出测试执行汇总。
"""

from core.result_collector import ResultCollector


class ConsoleReporter:
    """在终端打印测试结果汇总。"""

    def __init__(self, collector: ResultCollector):
        self._collector = collector

    def print_summary(self, vehicle_model: str) -> None:
        """打印执行汇总到控制台。"""
        total = self._collector.get_total_summary()
        module_summary = self._collector.get_module_summary()

        print()
        print("=" * 72)
        print(f"  测试报告 — {vehicle_model}")
        print("=" * 72)
        self._print_table(module_summary)
        print("-" * 72)
        print(f"  总计: {total['total']}  |  通过: {total['passed']}  |  "
              f"失败: {total['failed']}  |  跳过: {total['skip']}  |  "
              f"通过率: {total['pass_rate']}%")
        print("=" * 72)

    @staticmethod
    def _print_table(rows: list) -> None:
        """打印模块汇总表。"""
        if not rows:
            print("  (无结果)")
            return

        # 列宽
        col_widths = {
            "module": 16,
            "total": 6,
            "passed": 6,
            "failed": 8,
            "error": 6,
            "skip": 6,
            "owner": 20,
        }

        header = (
            f"  {'模块':16s} {'总数':>6s} {'通过':>6s} "
            f"{'失败':>8s} {'跳过':>6s} {'负责人':20s}"
        )
        print(header)
        print("  " + "-" * 68)

        for row in rows:
            line = (
                f"  {row['module']:16s} {row['total']:>6d} {row['passed']:>6d} "
                f"{row['failed']:>8d} {row['skip']:>6d} {row['owner']:20s}"
            )
            print(line)
