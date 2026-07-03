"""
Excel 报告生成器 — 基于 openpyxl，输出按模块分组的测试报告。
"""

from pathlib import Path
from typing import List

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from core.result_collector import TestResult


class ExcelReporter:
    """生成 Excel 格式的测试报告。"""

    # 样式常量
    HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    HEADER_FONT = Font(name="微软雅黑", bold=True, color="FFFFFF", size=11)
    PASS_FILL = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
    FAIL_FILL = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
    ERROR_FILL = PatternFill(start_color="FFEB9C", end_color="FFEB9C", fill_type="solid")
    SKIP_FILL = PatternFill(start_color="F2F2F2", end_color="F2F2F2", fill_type="solid")
    NORMAL_FONT = Font(name="微软雅黑", size=10)
    THIN_BORDER = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    def generate(self, results: List[TestResult], output_path: Path) -> Path:
        """
        生成 Excel 报告。

        Args:
            results: 测试结果列表。
            output_path: 输出文件路径。

        Returns:
            输出文件 Path。
        """
        wb = Workbook()

        # Sheet 1: 汇总
        ws_summary = wb.active
        ws_summary.title = "汇总"
        self._write_summary(ws_summary, results)

        # Sheet 2: 按模块详情
        if results:
            modules = sorted(set(r.module for r in results))
            for i, module in enumerate(modules):
                # 每个模块一个 sheet，sheet 名最多 31 字符
                ws = wb.create_sheet(title=module[:31])
                mod_results = [r for r in results if r.module == module]
                self._write_module_detail(ws, mod_results, module)

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        wb.save(str(output_path))
        return output_path

    def _write_summary(self, ws, results: List[TestResult]) -> None:
        """写汇总 sheet。"""
        from core.result_collector import ResultCollector
        collector = ResultCollector()
        for r in results:
            collector.add_result(r)

        headers = ["模块", "总数", "通过", "失败/错误", "跳过", "通过率", "负责人"]
        widths = [16, 8, 8, 12, 8, 10, 20]

        for col, (h, w) in enumerate(zip(headers, widths), 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = self.HEADER_FONT
            cell.fill = self.HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = self.THIN_BORDER
            ws.column_dimensions[cell.column_letter].width = w

        total = collector.get_total_summary()
        for col in range(1, len(headers) + 1):
            ws.cell(row=2, column=col).border = self.THIN_BORDER
            ws.cell(row=2, column=col).font = Font(name="微软雅黑", bold=True, size=10)

        ws.cell(row=2, column=1, value="全部")
        ws.cell(row=2, column=2, value=total["total"])
        ws.cell(row=2, column=3, value=total["passed"])
        ws.cell(row=2, column=4, value=total["failed"])
        ws.cell(row=2, column=5, value=total["skip"])
        ws.cell(row=2, column=6, value=f"{total['pass_rate']}%")
        ws.cell(row=2, column=7, value="")

        # 行颜色
        if total["failed"] > 0:
            row_fill = self.FAIL_FILL
        elif total["skip"] == total["total"]:
            row_fill = self.SKIP_FILL
        else:
            row_fill = self.PASS_FILL
        for col in range(1, len(headers) + 1):
            ws.cell(row=2, column=col).fill = row_fill

    def _write_module_detail(self, ws, results: List[TestResult], module: str) -> None:
        """写模块详情 sheet。"""
        headers = ["用例ID", "用例名称", "测试步骤", "预期结果", "实际结果", "详情链接"]
        widths = [22, 28, 40, 30, 12, 40]

        for col, (h, w) in enumerate(zip(headers, widths), 1):
            cell = ws.cell(row=1, column=col, value=h)
            cell.font = self.HEADER_FONT
            cell.fill = self.HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = self.THIN_BORDER
            ws.column_dimensions[cell.column_letter].width = w

        for row_idx, r in enumerate(results, 2):
            row_data = r.to_excel_row()
            for col_idx, value in enumerate(row_data, 1):
                # 详情链接列：设为可点击的超链接（打开文件夹）
                if col_idx == 6 and value:
                    cell = ws.cell(row=row_idx, column=col_idx, value="打开文件夹")
                    cell.hyperlink = value
                    cell.font = Font(name="微软雅黑", size=10, color="0563C1", underline="single")
                else:
                    cell = ws.cell(row=row_idx, column=col_idx, value=value)
                    cell.font = self.NORMAL_FONT
                cell.border = self.THIN_BORDER
                if col_idx <= 2:
                    cell.alignment = Alignment(wrap_text=False)
                else:
                    cell.alignment = Alignment(wrap_text=True)

            # 行颜色
            if r.actual_result == "Pass":
                fill = self.PASS_FILL
            elif r.actual_result == "Fail":
                fill = self.FAIL_FILL
            elif r.actual_result == "Error":
                fill = self.ERROR_FILL
            else:
                fill = self.SKIP_FILL

            for col_idx in range(1, len(headers) + 1):
                ws.cell(row=row_idx, column=col_idx).fill = fill

        ws.auto_filter.ref = ws.dimensions
