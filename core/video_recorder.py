"""
VideoRecorder — 通过 uiautomator2 截帧 + OpenCV 合成视频。

设备无 screenrecord 时的替代方案：后台线程定时截屏，停止后合成 MP4。

Usage:
    recorder = VideoRecorder(u2_device, output_dir)
    recorder.start()
    # ... 执行测试 ...
    video_path = recorder.stop_and_pull("AVP_TC001_0001")
    frames = recorder.slice_frames(video_path, "AVP_TC001_0001", interval_seconds=1.0)
"""

import logging
import threading
import time
from pathlib import Path
from typing import List, Optional

import cv2
import numpy as np

logger = logging.getLogger(__name__)


class VideoRecorder:
    """
    基于 uiautomator2 截帧的录屏工具。

    录屏流程:
        1. start() — 后台线程定时截屏，保存帧到临时目录
        2. stop_and_pull() — 停止截帧，用 OpenCV 把帧合成为 MP4
        3. slice_frames() — 按间隔提取关键帧用于模板比对
    """

    # 默认帧率
    DEFAULT_FPS = 10

    def __init__(self, u2_device, output_dir: Path):
        """
        Args:
            u2_device: uiautomator2.Device 实例。
            output_dir: 本地输出目录（视频文件存放位置）。
        """
        self._device = u2_device
        self._output_dir = Path(output_dir)
        self._output_dir.mkdir(parents=True, exist_ok=True)

        self._recording = False
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None

        # 帧缓存
        self._frames: List[np.ndarray] = []
        self._fps = self.DEFAULT_FPS
        self._frame_dir: Optional[Path] = None

    # ------------------------------------------------------------------
    # 录制控制
    # ------------------------------------------------------------------

    def start(self, fps: int = None) -> None:
        """
        启动后台截帧。

        Args:
            fps: 录制帧率，默认 10。
        """
        if self._recording:
            logger.warning("录屏已在运行中，先停止再重新开始")
            self.stop()

        if fps is not None:
            self._fps = fps

        self._stop_event.clear()
        self._frames.clear()
        self._recording = True

        self._thread = threading.Thread(
            target=self._capture_loop,
            daemon=True,
            name="video-recorder",
        )
        self._thread.start()
        logger.info(f"录屏已启动 (fps={self._fps})")

    def stop(self) -> None:
        """停止截帧线程。"""
        if not self._recording:
            return

        self._recording = False
        self._stop_event.set()

        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=5)

        logger.info(f"录屏已停止，共捕获 {len(self._frames)} 帧")

    def stop_and_pull(self, test_id: str, save_frames: bool = False) -> Optional[Path]:
        """
        停止截帧 → 用 OpenCV 合成 MP4。

        Args:
            test_id: 用例 ID，用作视频文件名。
            save_frames: 是否保存全部截帧到磁盘（仅 --slice 时为 True）。

        Returns:
            本地视频文件路径，失败则返回 None。
        """
        self.stop()

        if not self._frames:
            logger.warning("无截帧数据，无法生成视频")
            return None

        # 保存帧到临时目录（仅开启切片时，output_dir 已在 .../<test_id>/video 下）
        if save_frames:
            self._frame_dir = self._output_dir.parent / "slices"
            self._frame_dir.mkdir(parents=True, exist_ok=True)
            for i, frame in enumerate(self._frames):
                path = self._frame_dir / f"frame_{i + 1:04d}.png"
                cv2.imwrite(str(path), frame)

        # 合成 MP4
        video_path = self._output_dir / f"{test_id}.mp4"
        if not self._frames:
            return None

        h, w = self._frames[0].shape[:2]
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        writer = cv2.VideoWriter(str(video_path), fourcc, self._fps, (w, h))

        if not writer.isOpened():
            logger.warning("VideoWriter 打开失败，尝试 avc1 编码")
            fourcc = cv2.VideoWriter_fourcc(*"avc1")
            writer = cv2.VideoWriter(str(video_path), fourcc, self._fps, (w, h))

        for frame in self._frames:
            writer.write(frame)

        writer.release()

        file_size = video_path.stat().st_size if video_path.exists() else 0
        logger.info(f"视频已保存: {video_path} ({file_size / 1024:.1f} KB, "
                     f"{len(self._frames)} 帧, {self._fps} fps)")
        return video_path

    # ------------------------------------------------------------------
    # 帧切片（用于模板比对）
    # ------------------------------------------------------------------

    def slice_frames(
        self,
        video_path: Path,
        test_id: str,
        interval_seconds: float = 1.0,
        output_dir: Optional[Path] = None,
    ) -> List[Path]:
        """
        按时间间隔从已保存的帧中提取关键帧。

        由于录屏本身就是按帧存储的，这里直接从 self._frame_dir 按间隔选取。

        Args:
            video_path: 视频文件路径（已合成）。
            test_id: 用例 ID。
            interval_seconds: 切片间隔（秒）。
            output_dir: 输出目录。

        Returns:
            提取到的帧文件路径列表。
        """
        if output_dir is None:
            output_dir = self._output_dir.parent / "slices"
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        # 按 fps 计算间隔
        frame_interval = max(1, int(self._fps * interval_seconds))

        selected: List[Path] = []
        for i, frame in enumerate(self._frames):
            if i % frame_interval == 0:
                path = output_dir / f"slice_{i // frame_interval + 1:04d}.png"
                cv2.imwrite(str(path), frame)
                selected.append(path)

        logger.info(f"切片完成: {len(selected)} 帧 (间隔={interval_seconds}s)")
        return selected

    def extract_representative_frame(
        self, video_path: Path, test_id: str, position: float = 0.5
    ) -> Optional[Path]:
        """
        从视频帧中提取一个代表帧（默认取中间位置）。

        Args:
            video_path: 视频文件路径（未使用，帧已在内存）。
            test_id: 用例 ID。
            position: 帧位置比例 (0~1)。

        Returns:
            帧文件路径。
        """
        if not self._frames:
            return None

        idx = min(int(len(self._frames) * position), len(self._frames) - 1)
        frame = self._frames[idx]

        output_dir = self._output_dir.parent / "slices"
        output_dir.mkdir(parents=True, exist_ok=True)
        path = output_dir / "representative.png"
        cv2.imwrite(str(path), frame)
        return path

    # ------------------------------------------------------------------
    # 内部截帧循环
    # ------------------------------------------------------------------

    def _capture_loop(self) -> None:
        """后台线程：定时截屏。"""
        interval = 1.0 / self._fps

        while not self._stop_event.is_set():
            loop_start = time.time()

            try:
                # 使用 uiautomator2 截屏
                pil_img = self._device.screenshot(format="pillow")
                frame = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2BGR)
                self._frames.append(frame)
            except Exception as e:
                logger.warning(f"截帧异常: {e}")

            elapsed = time.time() - loop_start
            sleep_time = max(0, interval - elapsed)
            if sleep_time > 0:
                time.sleep(sleep_time)
