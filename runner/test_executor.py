"""
TestExecutor — 测试执行编排器。

负责加载驱动、连接设备、构建 Suite、执行测试、生成报告。

Usage:
    executor = TestExecutor("sha_erev")
    executor.run()
"""

import logging
import sys
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import unittest

from core.config_loader import ConfigLoader
from core.device_manager import DeviceManager
from core.result_collector import ResultCollector
from runner.test_loader import TestLoader

logger = logging.getLogger(__name__)


class TestExecutor:
    """
    一次完整的车型测试执行。

    生命周期:
        1. 加载驱动 JSON
        2. 连接设备
        3. 构建 TestSuite
        4. 执行测试
        5. 生成报告
        6. 可选发送邮件
    """

    def __init__(self, vehicle_model: str, device_serial: Optional[str] = None):
        """
        Args:
            vehicle_model: 车型 code（如 "sha_erev"）。
            device_serial: ADB 设备序列号（可选，从 vehicles.yaml 或 CLI 获取）。
        """
        self._cfg = ConfigLoader()
        self._vehicle_model = vehicle_model
        self._vehicle_config = self._cfg.get_vehicle(vehicle_model)

        driver_file = self._vehicle_config.get("driver_file", f"{vehicle_model}.json")
        driver_path = self._cfg.get_project_root() / "drivers" / driver_file
        self._loader = TestLoader(str(driver_path))

        # 设备序列号优先级: CLI > vehicles.yaml
        if device_serial is None:
            device_serial = self._vehicle_config.get("device_serial")
        self._device_serial = device_serial

        self._device_manager = DeviceManager()
        self._collector = ResultCollector()

        # 日志
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            handlers=[
                logging.StreamHandler(sys.stdout),
            ],
        )

    # ------------------------------------------------------------------
    # 执行
    # ------------------------------------------------------------------

    def run(
        self,
        test_ids: Optional[List[str]] = None,
        tag: str = "",
        send_email: bool = False,
        slice_enabled: bool = False,
        serve: bool = False,
    ) -> dict:
        """
        执行测试。

        Args:
            test_ids: 可选白名单，仅执行指定用例（覆盖 driver JSON）。
            send_email: 是否在报告生成后发送邮件。
            serve: 是否启动 HTTP 服务器托管报告。

        Returns:
            测试汇总 dict。
        """
        logger.info(f"========== 开始执行 ==========")
        logger.info(f"车型: {self._vehicle_model} ({self._vehicle_config.get('name')})")
        logger.info(f"启用用例数: {self._loader.total_enabled}")
        if test_ids:
            logger.info(f"CLI 白名单: {test_ids}")

        # 1. 连接设备
        if self._device_serial:
            logger.info(f"连接设备: {self._device_serial}")
            try:
                self._device_manager.connect(self._device_serial)
            except Exception as e:
                logger.error(f"设备连接失败: {e}")
                logger.warning("将以离线模式继续（仅执行不依赖设备的用例）")

        # 1.5 生成本次执行的共享输出目录: base/日期/车型/时间戳[-tag]
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        timestamp = now.strftime("%H%M%S")
        session_name = f"{timestamp}-{tag}" if tag else timestamp
        run_output_dir = (
            Path(self._cfg.get_output_base_dir())
            / date_str
            / self._vehicle_model.upper()
            / session_name
        )

        # 2. 构建 Suite（注入共享输出目录）
        suite = self._loader.build_suite(
            device_serial=self._device_serial,
            test_ids=test_ids,
            output_dir=str(run_output_dir),
            slice_enabled=slice_enabled,
        )
        logger.info(f"TestSuite 包含 {suite.countTestCases()} 条用例")

        # 3. 执行（前：缓存 test 引用，unittest 运行后会清空 suite._tests）
        self._suite_tests = list(suite)
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)

        # 4. 收集结果（从缓存的 TestCase 实例中提取 TestResult）
        self._collect_results_from_suite(self._suite_tests)

        # 5. 报告（使用共享输出目录）
        self._generate_reports(run_output_dir)

        # 6. 邮件
        if send_email:
            self._send_email()

        # 7. HTTP 服务器（必须在汇总之前启动，因为会阻塞）
        if serve:
            self._start_report_server(run_output_dir)

        # 8. 汇总
        summary = self._collector.get_total_summary()
        logger.info(f"========== 执行完成 ==========")
        logger.info(f"总计: {summary['total']}, "
                     f"通过: {summary['passed']}, "
                     f"失败: {summary['failed']}, "
                     f"跳过: {summary['skip']}, "
                     f"通过率: {summary['pass_rate']}%")

        return summary

    # ------------------------------------------------------------------
    # 结果收集
    # ------------------------------------------------------------------

    def _collect_results_from_suite(self, tests: list) -> None:
        """从缓存的 TestCase 实例列表中提取 TestResult。"""
        for test in tests:
            if test is None:
                continue
            if hasattr(test, "result"):
                tr = test.result
                if tr is not None:
                    self._collector.add_result(tr)
                else:
                    logger.warning(f"用例 {test} 的 result 为 None")
            else:
                logger.warning(f"用例实例无 result 属性: {test}")

    # ------------------------------------------------------------------
    # 报告
    # ------------------------------------------------------------------

    def _generate_reports(self, output_dir: Path) -> None:
        """生成全部报告。"""
        try:
            from reporting.console_reporter import ConsoleReporter
            from reporting.excel_reporter import ExcelReporter
            from reporting.html_reporter import HtmlReporter

            console = ConsoleReporter(self._collector)
            console.print_summary(self._vehicle_model)

            # 共享输出目录
            output_dir.mkdir(parents=True, exist_ok=True)

            # Excel 报告
            excel = ExcelReporter()
            excel_path = output_dir / "report.xlsx"
            excel.generate(self._collector.get_all(), excel_path)
            logger.info(f"Excel 报告: {excel_path}")

            # HTML 报告
            html = HtmlReporter()
            html_path = output_dir / "report.html"
            html.generate(
                self._collector.get_all(),
                self._vehicle_model,
                output_dir,
                html_path,
            )
            logger.info(f"HTML 报告: {html_path}")

        except Exception as e:
            logger.warning(f"报告生成失败: {e}")

    # ------------------------------------------------------------------
    # HTTP 报告服务器
    # ------------------------------------------------------------------

    def _start_report_server(self, output_dir: Path) -> None:
        """启动 HTTP 报告服务器并自动打开浏览器。"""
        import webbrowser
        from reporting.server import ReportServer

        server = ReportServer(output_dir)
        url = server.start()

        report_url = f"{url}/report.html"
        logger.info("=" * 60)
        logger.info(f"📊 报告地址: {report_url}")
        logger.info(f"   按 Ctrl+C 停止服务器")
        logger.info("=" * 60)

        try:
            webbrowser.open(report_url)
        except Exception:
            pass

        try:
            # 阻塞主线程，保持服务器运行
            while True:
                import time
                time.sleep(1)
        except KeyboardInterrupt:
            server.stop()
            logger.info("服务器已关闭")

    # ------------------------------------------------------------------
    # 邮件
    # ------------------------------------------------------------------

    def _send_email(self) -> None:
        """发送邮件报告。"""
        try:
            from reporting.email_sender import EmailSender
            sender = EmailSender()
            summary = self._collector.get_total_summary()
            sender.send_report(
                vehicle_model=self._vehicle_model,
                summary=summary,
            )
            logger.info("邮件已发送")
        except Exception as e:
            logger.warning(f"邮件发送失败: {e}")

    @property
    def collector(self) -> ResultCollector:
        return self._collector
