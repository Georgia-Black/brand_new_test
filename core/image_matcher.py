"""
图像匹配引擎 — OpenCV 模板匹配 + SSIM 结构相似性比对。

层级策略:
    - SSIM（skimage）: 断言用，高精度非像素级比对，默认阈值 0.92。
    - TM_CCOEFF_NORMED（OpenCV）: 屏幕定位用，找模板在屏幕上的位置。

模板加载优先级:
    resources/{vehicle_model}/{template_name}  →  resources/common/{template_name}

Usage:
    matcher = ImageMatcher(u2_wrapper, "sha_erev")
    matcher.click_template("btn_back.png")
    matcher.assert_template_ssim("dashboard_home.png", min_ssim=0.90)
"""

import time
from pathlib import Path
from typing import List, Optional, Tuple, Union

import cv2
import numpy as np
from skimage.metrics import structural_similarity as ssim

from core.config_loader import ConfigLoader


class MatchResult:
    """单次模板匹配结果。"""

    def __init__(
        self,
        template_name: str,
        passed: bool,
        score: float,
        method: str,
        location: Optional[Tuple[int, int]] = None,
        frame_path: Optional[str] = None,
    ):
        self.template_name = template_name
        self.passed = passed
        self.score = score          # SSIM 值 或 TM_CCOEFF_NORMED 置信度
        self.method = method        # "SSIM" 或 "TM_CCOEFF_NORMED"
        self.location = location    # (center_x, center_y)
        self.frame_path = frame_path

    def to_dict(self) -> dict:
        return {
            "template_name": self.template_name,
            "passed": self.passed,
            "score": round(self.score, 4),
            "method": self.method,
            "location": self.location,
            "frame_path": self.frame_path,
        }


class ImageMatcher:
    """
    图像匹配引擎。

    自动按 车型模板 → common 模板 的优先级加载模板，
    提供屏幕定位（TM_CCOEFF_NORMED）和 断言比对（SSIM）两种能力。
    """

    def __init__(self, u2_wrapper, vehicle_model: str):
        """
        Args:
            u2_wrapper: U2Wrapper 实例（用于截图和点击）。
            vehicle_model: 车型 code（如 "sha_erev"）。
        """
        self._u2 = u2_wrapper
        self._vehicle_model = vehicle_model
        self._cfg = ConfigLoader()

        project_root = self._cfg.get_project_root()
        self._common_dir = project_root / "resources" / "common"
        self._vehicle_dir = project_root / "resources" / vehicle_model

    # ------------------------------------------------------------------
    # 模板加载
    # ------------------------------------------------------------------

    def load_template(self, name: str) -> np.ndarray:
        """
        加载模板图片。优先车型目录，fallback 到 common。

        Raises:
            FileNotFoundError: 两个目录都不存在该文件。
        """
        vehicle_path = self._vehicle_dir / name
        common_path = self._common_dir / name

        path = vehicle_path if vehicle_path.exists() else common_path
        if not path.exists():
            raise FileNotFoundError(
                f"模板 '{name}' 未找到。"
                f" 已搜索: {vehicle_path}, {common_path}"
            )
        img = cv2.imread(str(path))
        if img is None:
            raise ValueError(f"模板 '{path}' 无法读取（文件损坏或格式不支持）")
        return img

    def template_exists(self, name: str) -> bool:
        """检查模板是否存在（车型或 common）。"""
        return (self._vehicle_dir / name).exists() or (self._common_dir / name).exists()

    # ------------------------------------------------------------------
    # 屏幕定位（TM_CCOEFF_NORMED）
    # ------------------------------------------------------------------

    def find_on_screen(
        self, template_name: str, threshold: Optional[float] = None
    ) -> Optional[Tuple[int, int]]:
        """
        在屏幕上使用 TM_CCOEFF_NORMED 定位模板，返回中心坐标。

        Args:
            template_name: 模板文件名。
            threshold: 置信度阈值，默认从 global_config 读取。

        Returns:
            (center_x, center_y) 或 None。
        """
        if threshold is None:
            threshold = self._cfg.get_template_threshold()

        screen = self._u2.screenshot()
        template = self.load_template(template_name)

        # 模板不能大于屏幕
        if template.shape[0] > screen.shape[0] or template.shape[1] > screen.shape[1]:
            template = cv2.resize(template, (screen.shape[1] // 2, screen.shape[0] // 2))

        result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(result)

        if max_val < threshold:
            return None

        h, w = template.shape[:2]
        return (max_loc[0] + w // 2, max_loc[1] + h // 2)

    def click_template(
        self, template_name: str, threshold: Optional[float] = None
    ) -> bool:
        """
        在屏幕上找到模板并点击中心。

        Returns:
            True 如果找到并点击，False 如果未找到。
        """
        pt = self.find_on_screen(template_name, threshold)
        if pt is None:
            return False
        self._u2.click_point(*pt)
        return True

    def wait_for_template(
        self,
        template_name: str,
        timeout: int = 10,
        interval: float = 0.5,
        threshold: Optional[float] = None,
    ) -> bool:
        """轮询等待模板出现在屏幕上。"""
        deadline = time.time() + timeout
        while time.time() < deadline:
            if self.find_on_screen(template_name, threshold):
                return True
            time.sleep(interval)
        return False

    # ------------------------------------------------------------------
    # SSIM 结构相似性比对（断言用）
    # ------------------------------------------------------------------

    def compute_ssim(
        self, image: np.ndarray, template_name: str
    ) -> float:
        """
        计算图像与模板的 SSIM 值。

        Args:
            image: BGR numpy array（屏幕截图或切片帧）。
            template_name: 模板文件名。

        Returns:
            SSIM 值 (0~1)，越高越相似。
        """
        template = self.load_template(template_name)

        # 将 template resize 到和 image 相同尺寸
        if template.shape[:2] != image.shape[:2]:
            template = cv2.resize(template, (image.shape[1], image.shape[0]))

        # 转灰度
        gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray_template = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)

        score, _ = ssim(gray_image, gray_template, full=True)
        return float(score)

    def match_ssim(
        self,
        image: np.ndarray,
        template_name: str,
        min_ssim: Optional[float] = None,
    ) -> MatchResult:
        """
        对单帧进行 SSIM 比对，返回 MatchResult。

        Args:
            image: BGR numpy array。
            template_name: 模板文件名。
            min_ssim: SSIM 最低阈值，默认从 global_config 读取。
        """
        if min_ssim is None:
            min_ssim = self._cfg.get_ssim_threshold()

        score = self.compute_ssim(image, template_name)
        passed = score >= min_ssim
        return MatchResult(
            template_name=template_name,
            passed=passed,
            score=score,
            method="SSIM",
        )

    def match_ssim_best(
        self,
        frame_paths: List[Path],
        template_name: str,
        min_ssim: Optional[float] = None,
    ) -> MatchResult:
        """
        遍历多帧，返回 SSIM 最高的 MatchResult（用于视频切片比对）。

        Args:
            frame_paths: 切片帧文件路径列表。
            template_name: 模板文件名。
            min_ssim: SSIM 最低阈值。
        """
        if min_ssim is None:
            min_ssim = self._cfg.get_ssim_threshold()

        best: Optional[MatchResult] = None

        for fp in frame_paths:
            frame = cv2.imread(str(fp))
            if frame is None:
                continue
            score = self.compute_ssim(frame, template_name)
            if best is None or score > best.score:
                best = MatchResult(
                    template_name=template_name,
                    passed=score >= min_ssim,
                    score=score,
                    method="SSIM",
                    frame_path=str(fp),
                )

        if best is None:
            return MatchResult(
                template_name=template_name,
                passed=False,
                score=0.0,
                method="SSIM",
            )
        return best

    # ------------------------------------------------------------------
    # 便捷断言
    # ------------------------------------------------------------------

    def assert_template_ssim(
        self,
        template_name: str,
        min_ssim: Optional[float] = None,
    ) -> MatchResult:
        """
        对当前屏幕截图做 SSIM 断言。

        Raises:
            AssertionError: SSIM 低于阈值。
        """
        screen = self._u2.screenshot()
        result = self.match_ssim(screen, template_name, min_ssim)
        if not result.passed:
            raise AssertionError(
                f"SSIM 断言失败: 模板 '{template_name}' "
                f"SSIM={result.score:.4f} < 阈值 {min_ssim or self._cfg.get_ssim_threshold()}"
            )
        return result

    def assert_template_visible(
        self,
        template_name: str,
        timeout: int = 10,
        threshold: Optional[float] = None,
    ) -> None:
        """
        断言模板在屏幕上可见（TM_CCOEFF_NORMED 定位）。

        Raises:
            AssertionError: 超时后模板未出现。
        """
        if not self.wait_for_template(template_name, timeout=timeout, threshold=threshold):
            raise AssertionError(f"模板 '{template_name}' 在 {timeout}s 内未在屏幕上找到")

    # ------------------------------------------------------------------
    # 截图保存
    # ------------------------------------------------------------------

    def save_screenshot(self, path: Path) -> Path:
        """截屏并保存到指定路径。"""
        screen = self._u2.screenshot()
        cv2.imwrite(str(path), screen)
        return path
