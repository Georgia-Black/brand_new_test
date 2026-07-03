"""
LogMonitor — ADB logcat 实时监控，检测 crash / ANR。

在 setUp 中启动，tearDown 中停止并检查结果。

Usage:
    monitor = LogMonitor("device_serial")
    monitor.start(log_path=Path("output/logcat.txt"))
    # ... 执行测试 ...
    crash, anr = monitor.stop()
"""

import logging
import re
import subprocess
import threading
from pathlib import Path
from typing import List, Optional, Tuple

from core.config_loader import ConfigLoader

logger = logging.getLogger(__name__)


class LogMonitor:
    """
    ADB logcat 后台监控器。

    在独立线程中持续读取 logcat 输出，同时:
        - 写入文件供后续查阅
        - 实时正则扫描 crash 和 ANR 特征
    """

    def __init__(self, serial: str):
        """
        Args:
            serial: ADB 设备序列号。
        """
        self._serial = serial
        self._process: Optional[subprocess.Popen] = None
        self._reader_thread: Optional[threading.Thread] = None
        self._log_file = None
        self._stop_event = threading.Event()

        # 检测结果
        self.crash_detected = False
        self.anr_detected = False

        # 日志行缓存（最多保留 10000 行）
        self._log_lines: List[str] = []
        self._max_lines = 10000

        # 加载配置
        cfg = ConfigLoader()
        logcat_cfg = cfg.get_logcat_config()
        self._crash_patterns = [
            re.compile(p, re.IGNORECASE)
            for p in logcat_cfg.get("crash_patterns", [
                r"FATAL EXCEPTION",
                r"AndroidRuntime:.*Process.*died",
                r"beginning of crash",
            ])
        ]
        self._anr_patterns = [
            re.compile(p, re.IGNORECASE)
            for p in logcat_cfg.get("anr_patterns", [
                r"ANR in",
                r"Application Not Responding",
                r"Input dispatching timed out",
            ])
        ]

    # ------------------------------------------------------------------
    # 生命周期
    # ------------------------------------------------------------------

    def start(self, log_path: Optional[Path] = None) -> None:
        """
        启动 logcat 监控。

        Args:
            log_path: 日志输出文件路径（可选，不传则只监控不写文件）。
        """
        if self._process is not None:
            logger.warning("logcat 监控已在运行")
            return

        self._stop_event.clear()
        self.crash_detected = False
        self.anr_detected = False
        self._log_lines.clear()

        # 打开日志文件
        if log_path:
            log_path = Path(log_path)
            log_path.parent.mkdir(parents=True, exist_ok=True)
            self._log_file = open(str(log_path), "w", encoding="utf-8")

        # 清理旧 logcat 缓冲区，获取更干净的日志
        subprocess.run(
            ["adb", "-s", self._serial, "logcat", "-c"],
            capture_output=True,
            timeout=5,
        )

        # 启动 logcat 子进程
        self._process = subprocess.Popen(
            ["adb", "-s", self._serial, "logcat", "-v", "threadtime"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            bufsize=1,
        )

        # 启动读取线程
        self._reader_thread = threading.Thread(
            target=self._reader_loop,
            daemon=True,
            name="logcat-reader",
        )
        self._reader_thread.start()

        logger.info("logcat 监控已启动")

    def stop(self) -> Tuple[bool, bool]:
        """
        停止 logcat 监控。

        Returns:
            (crash_detected, anr_detected) — 两条布尔值。
        """
        self._stop_event.set()

        # 终止进程
        if self._process:
            try:
                self._process.terminate()
                self._process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self._process.kill()
            except Exception:
                pass
            self._process = None

        # 等待读线程结束
        if self._reader_thread and self._reader_thread.is_alive():
            self._reader_thread.join(timeout=3)

        # 关闭日志文件
        if self._log_file:
            try:
                self._log_file.close()
            except Exception:
                pass
            self._log_file = None

        logger.info(
            f"logcat 监控已停止 — crash={self.crash_detected}, anr={self.anr_detected}"
        )
        return (self.crash_detected, self.anr_detected)

    # ------------------------------------------------------------------
    # 内部读取循环
    # ------------------------------------------------------------------

    def _reader_loop(self) -> None:
        """在后台线程中持续读取 logcat 输出。"""
        if self._process is None or self._process.stdout is None:
            return

        try:
            for raw in self._process.stdout:
                if self._stop_event.is_set():
                    break

                line = raw.decode("utf-8", errors="replace").rstrip("\n").rstrip("\r")

                # 写入文件
                if self._log_file:
                    self._log_file.write(line + "\n")
                    self._log_file.flush()

                # 内存缓存
                self._log_lines.append(line)
                if len(self._log_lines) > self._max_lines:
                    self._log_lines = self._log_lines[-self._max_lines:]

                # 扫描 crash / ANR
                if not self.crash_detected:
                    for pattern in self._crash_patterns:
                        if pattern.search(line):
                            self.crash_detected = True
                            logger.warning(f"[CRASH DETECTED] {line[:200]}")
                            break

                if not self.anr_detected:
                    for pattern in self._anr_patterns:
                        if pattern.search(line):
                            self.anr_detected = True
                            logger.warning(f"[ANR DETECTED] {line[:200]}")
                            break

        except Exception as e:
            if not self._stop_event.is_set():
                logger.warning(f"logcat 读取异常: {e}")

    # ------------------------------------------------------------------
    # 日志检索
    # ------------------------------------------------------------------

    def get_logs(self, last_n: int = 100) -> List[str]:
        """返回最近 N 行日志。"""
        return self._log_lines[-last_n:]

    def search_logs(self, pattern: str, last_n: int = 500) -> List[str]:
        """
        在最近 N 行日志中搜索匹配行。

        Args:
            pattern: 正则表达式。
            last_n: 搜索范围（最近 N 行）。

        Returns:
            匹配的行列表。
        """
        regex = re.compile(pattern, re.IGNORECASE)
        matching = []
        for line in self._log_lines[-last_n:]:
            if regex.search(line):
                matching.append(line)
        return matching
