"""
ADB 设备管理器 — 连接、断开、重连、设备状态查询。

Usage:
    dm = DeviceManager()
    dm.connect("192.168.1.100:5555")
    info = dm.get_device_info()
"""

import subprocess
import time
from typing import List, Optional, Tuple

import uiautomator2 as u2

from core.config_loader import ConfigLoader


class DeviceManager:
    """管理 ADB 设备连接，封装 uiautomator2 的连接与重连逻辑。"""

    def __init__(self) -> None:
        self._cfg = ConfigLoader()
        self._device: Optional[u2.Device] = None
        self._serial: Optional[str] = None

    # ------------------------------------------------------------------
    # 连接 / 断开
    # ------------------------------------------------------------------

    def connect(self, serial: str) -> u2.Device:
        """
        连接指定设备。

        Args:
            serial: 设备序列号或 IP:Port。

        Returns:
            uiautomator2.Device 实例。

        Raises:
            ConnectionError: 重试耗尽后仍无法连接。
        """
        self._serial = serial
        attempts = self._cfg.get_adb_retry_attempts()
        timeout = self._cfg.get_adb_timeout()

        for attempt in range(1, attempts + 1):
            try:
                self._device = u2.connect(serial)
                # 快速健康检查
                self._device.info
                return self._device
            except Exception as e:
                if attempt < attempts:
                    interval = self._cfg.get_adb_config().get("retry_interval", 5)
                    time.sleep(interval)
                else:
                    raise ConnectionError(
                        f"无法连接设备 '{serial}'（重试 {attempts} 次后失败）: {e}"
                    ) from e

        # 不应该走到这里，但防御性返回
        raise ConnectionError(f"无法连接设备 '{serial}'")

    def disconnect(self) -> None:
        """断开当前设备连接。"""
        if self._device:
            try:
                self._device.disconnect()
            except Exception:
                pass
        self._device = None
        self._serial = None

    def reconnect(self) -> Optional[u2.Device]:
        """用上次的 serial 重新连接。"""
        if self._serial:
            return self.connect(self._serial)
        return None

    # ------------------------------------------------------------------
    # 属性
    # ------------------------------------------------------------------

    @property
    def device(self) -> Optional[u2.Device]:
        return self._device

    @property
    def serial(self) -> Optional[str]:
        return self._serial

    # ------------------------------------------------------------------
    # 设备信息
    # ------------------------------------------------------------------

    def get_device_info(self) -> dict:
        """获取当前设备基本信息。"""
        if not self._device:
            return {}
        try:
            info = self._device.info
            return {
                "serial": self._serial,
                "sdk": info.get("sdkInt"),
                "version": info.get("version"),
                "product": info.get("productName"),
                "brand": info.get("brand"),
            }
        except Exception:
            return {"serial": self._serial, "error": "unable to retrieve device info"}

    def get_window_size(self) -> Tuple[int, int]:
        """返回 (width, height)。"""
        if not self._device:
            return (0, 0)
        return self._device.window_size()

    # ------------------------------------------------------------------
    # ADB 工具方法
    # ------------------------------------------------------------------

    @staticmethod
    def list_devices() -> List[str]:
        """列出当前 ADB 连接的设备 serial 列表。"""
        result = subprocess.run(
            ["adb", "devices"], capture_output=True, text=True
        )
        lines = result.stdout.strip().split("\n")[1:]  # 跳过首行 "List of devices..."
        serials = []
        for line in lines:
            parts = line.strip().split()
            if len(parts) >= 2 and parts[1] == "device":
                serials.append(parts[0])
        return serials

    @staticmethod
    def adb_command(serial: str, *args: str) -> Tuple[int, str, str]:
        """执行 adb -s <serial> 命令，返回 (returncode, stdout, stderr)。"""
        cmd = ["adb", "-s", serial] + list(args)
        result = subprocess.run(cmd, capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr
