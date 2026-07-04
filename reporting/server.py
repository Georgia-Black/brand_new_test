"""
轻量级 HTTP 报告服务器 — 后台线程运行，托管输出目录。

让浏览器通过 http://localhost 访问报告，绕过 Firefox/Chrome 的
file:// 安全限制，使视频内嵌播放和超链接都能正常使用。

Usage:
    from reporting.server import ReportServer
    server = ReportServer(output_dir, port=8080)
    server.start()
    # ... 浏览器打开 http://localhost:8080/report.html ...
    server.stop()
"""

import http.server
import logging
import socket
import threading
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


def _find_free_port(start: int = 8080, max_attempts: int = 100) -> int:
    """从 start 开始查找可用端口。"""
    for port in range(start, start + max_attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            if s.connect_ex(("127.0.0.1", port)) != 0:
                return port
    return start  # 兜底


class ReportServer:
    """
    在后台线程运行 HTTP 服务器，托管报告输出目录。

    生命周期:
        server = ReportServer(output_dir)
        server.start()   # 启动后台线程
        server.stop()    # 关闭
    """

    def __init__(self, directory: Path, port: int = None):
        """
        Args:
            directory: 要托管的目录（即本次执行的输出根目录）。
            port: 端口号，默认自动查找可用端口。
        """
        self._directory = Path(directory).resolve()
        self._port = port or _find_free_port()
        self._httpd: Optional[http.server.HTTPServer] = None
        self._thread: Optional[threading.Thread] = None

    @property
    def url(self) -> str:
        return f"http://localhost:{self._port}"

    def start(self) -> str:
        """
        启动后台 HTTP 服务器。

        Returns:
            可访问的 URL 字符串，如 "http://localhost:8080"。
        """
        if self._httpd is not None:
            logger.warning("服务器已在运行中")
            return self.url

        # 切换到目标目录，这样 SimpleHTTPRequestHandler 直接 serve 该目录
        import os
        original_cwd = os.getcwd()

        class _Handler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=str(self._serve_dir), **kwargs)

            def log_message(self, format, *args):
                logger.debug(f"HTTP {args}")

        # 把 directory 注入到 handler 类
        _Handler._serve_dir = self._directory

        self._httpd = http.server.HTTPServer(
            ("127.0.0.1", self._port),
            _Handler,
        )

        self._thread = threading.Thread(
            target=self._httpd.serve_forever,
            daemon=True,
            name="report-server",
        )
        self._thread.start()

        logger.info(f"报告服务器已启动: {self.url}")
        return self.url

    def stop(self) -> None:
        """停止 HTTP 服务器。"""
        if self._httpd is None:
            return
        self._httpd.shutdown()
        self._thread = None
        self._httpd = None
        logger.info("报告服务器已停止")
