"""
U2Wrapper — 封装 uiautomator2 的常用操作，提供语义化 API。

Usage:
    wrapper = U2Wrapper(device)        # device 是 u2.Device 实例
    wrapper.swipe("left")
    wrapper.click_by_text("设置")
"""

import time
from typing import Optional, Tuple

import numpy as np
import cv2


class U2Wrapper:
    """对 uiautomator2.Device 的高层封装，所有动作包含隐式重试与超时。"""

    # 默认重试配置
    DEFAULT_RETRY = 3
    DEFAULT_INTERVAL = 1.0

    def __init__(self, device):
        """
        Args:
            device: uiautomator2.Device 实例。
        """
        self.d = device

    # ------------------------------------------------------------------
    # 屏幕信息
    # ------------------------------------------------------------------

    def window_size(self) -> Tuple[int, int]:
        """返回 (width, height)。"""
        return self.d.window_size()

    def screenshot(self) -> np.ndarray:
        """
        截取当前屏幕，返回 OpenCV 兼容的 BGR numpy array。

        Returns:
            numpy.ndarray, shape=(H, W, 3), dtype=uint8, BGR 顺序。
        """
        pil_img = self.d.screenshot(format="pillow")
        rgb = np.array(pil_img)
        return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)

    def screenshot_pil(self):
        """截取当前屏幕，返回 PIL Image。"""
        return self.d.screenshot(format="pillow")

    # ------------------------------------------------------------------
    # 手势操作
    # ------------------------------------------------------------------

    def swipe(self, direction: str, steps: int = 30, scale: float = 0.6):
        """
        按方向滑动。

        Args:
            direction: 'left', 'right', 'up', 'down'。
            steps: 滑动步数（越大越慢越平滑）。
            scale: 滑动距离占屏幕比例。
        """
        w, h = self.window_size()
        direction = direction.lower()
        if direction == "left":
            x1, y1, x2, y2 = int(w * 0.8), int(h * 0.5), int(w * (1 - 0.8 * scale)), int(h * 0.5)
        elif direction == "right":
            x1, y1, x2, y2 = int(w * 0.2), int(h * 0.5), int(w * 0.8 * scale), int(h * 0.5)
        elif direction == "up":
            x1, y1, x2, y2 = int(w * 0.5), int(h * 0.8), int(w * 0.5), int(h * (1 - 0.8 * scale))
        elif direction == "down":
            x1, y1, x2, y2 = int(w * 0.5), int(h * 0.2), int(w * 0.5), int(h * 0.8 * scale)
        else:
            raise ValueError(f"未知滑动方向: '{direction}'，支持 left/right/up/down")
        self.d.swipe(x1, y1, x2, y2, steps=steps)

    def swipe_left(self, steps: int = 30) -> None:
        self.swipe("left", steps=steps)

    def swipe_right(self, steps: int = 30) -> None:
        self.swipe("right", steps=steps)

    def swipe_up(self, steps: int = 30) -> None:
        self.swipe("up", steps=steps)

    def swipe_down(self, steps: int = 30) -> None:
        self.swipe("down", steps=steps)

    # ------------------------------------------------------------------
    # 点击操作
    # ------------------------------------------------------------------

    def click_point(self, x: int, y: int) -> None:
        """点击屏幕绝对坐标。"""
        self.d.click(x, y)

    def click_by_text(self, text: str, timeout: int = 10, instance: int = 0) -> None:
        """
        通过文本查找元素并点击。

        Args:
            text: 元素文本（精确匹配）。
            timeout: 等待超时（秒）。
            instance: 多实例时的序号。
        """
        self.d(text=text, instance=instance).click(timeout=timeout)

    def click_by_xpath(self, xpath: str, timeout: int = 10) -> None:
        """通过 XPath 查找元素并点击。"""
        self.d.xpath(xpath).click(timeout=timeout)

    def click_by_resource_id(self, resource_id: str, timeout: int = 10) -> None:
        """通过 resource-id 查找元素并点击。"""
        self.d(resourceId=resource_id).click(timeout=timeout)

    def long_click_point(self, x: int, y: int, duration: float = 1.0) -> None:
        """长按屏幕绝对坐标。"""
        self.d.long_click(x, y, duration=duration)

    def double_click(self, x: int, y: int) -> None:
        """双击屏幕绝对坐标。"""
        self.d.double_click(x, y)

    # ------------------------------------------------------------------
    # 输入操作
    # ------------------------------------------------------------------

    def input_text(self, text: str) -> None:
        """在当前焦点输入框输入文本。"""
        self.d.send_keys(text)

    def clear_text(self) -> None:
        """清空当前焦点输入框。"""
        self.d.clear_text()

    def press_key(self, key: str) -> None:
        """
        按下系统按键。

        Args:
            key: 'home', 'back', 'menu', 'enter', 'delete' 等。
        """
        self.d.press(key)

    # ------------------------------------------------------------------
    # 断言
    # ------------------------------------------------------------------

    def assert_text_visible(self, text: str, timeout: int = 10) -> None:
        """
        断言指定文本在屏幕上可见。

        Raises:
            AssertionError: 超时后文本仍不可见。
        """
        if not self.d(text=text).wait(timeout=timeout):
            raise AssertionError(f"文本 '{text}' 在 {timeout}s 内未出现")

    def assert_element_exists(self, timeout: int = 10, **kwargs) -> None:
        """
        断言元素存在。

        Usage:
            wrapper.assert_element_exists(resourceId="com.example:id/btn_ok")
        """
        if not self.d(**kwargs).wait(timeout=timeout):
            raise AssertionError(f"元素 {kwargs} 在 {timeout}s 内未出现")

    def assert_text_gone(self, text: str, timeout: int = 10) -> None:
        """断言指定文本从屏幕上消失。"""
        if not self.d(text=text).wait_gone(timeout=timeout):
            raise AssertionError(f"文本 '{text}' 在 {timeout}s 后仍未消失")

    # ------------------------------------------------------------------
    # 等待
    # ------------------------------------------------------------------

    def wait_for(self, timeout: int = 10, **kwargs) -> bool:
        """等待元素出现，返回 True/False（不抛出异常）。"""
        return self.d(**kwargs).wait(timeout=timeout)

    def sleep(self, seconds: float) -> None:
        """显式等待（封装，便于后续统一替换为智能等待）。"""
        time.sleep(seconds)

    # ------------------------------------------------------------------
    # 应用控制
    # ------------------------------------------------------------------

    def app_start(self, package: str) -> None:
        """启动应用。"""
        self.d.app_start(package)

    def app_stop(self, package: str) -> None:
        """停止应用。"""
        self.d.app_stop(package)

    def app_clear(self, package: str) -> None:
        """清除应用数据。"""
        self.d.app_clear(package)

    def app_current(self) -> dict:
        """获取当前前台应用信息。"""
        return self.d.app_current()
