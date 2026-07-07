"""
HmiTestCase — HMI 测试父类。

所有模块测试类的直接父类，集成:
    - U2 设备操作（swipe, click, assert）
    - OpenCV 图像匹配（SSIM + 模板定位）
    - 录屏 + 视频切片 + 模板比对
    - logcat crash/ANR 监控
    - SOME/IP 回放
    - 自动结果收集

子类只需编写 Precondition / Procedure / Postcondition 的业务逻辑。
"""

import logging
import os
import threading
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Tuple

from core.config_loader import ConfigLoader
from core.device_manager import DeviceManager
from core.u2_wrapper import U2Wrapper
from testcases.base_testcase import TestCase

logger = logging.getLogger(__name__)


class HmiTestCase(TestCase):
    """
    HMI 测试父类，提供所有车载 UI 测试的通用能力。

    子类属性:
        _module_name: str — 模块标识（如 "AVP"），由各模块子类设置。
    """

    _module_name: str = ""

    # ==================================================================
    # setUp / tearDown
    # ==================================================================

    def setUp(self) -> None:
        """测试前置：连接设备、启动 logcat、开始录屏、恢复 App 状态。"""
        self._cfg = ConfigLoader()
        self._device_manager: Optional[DeviceManager] = None
        self._u2_wrapper: Optional[U2Wrapper] = None

        # 输出目录
        self._output_base = self._get_output_dir()

        # 图像匹配器（延迟初始化，因为需要 U2Wrapper）
        self._matcher = None  # type: ignore[assignment]

        # 录屏器（延迟初始化）
        self._recorder = None  # type: ignore[assignment]

        # 日志监控器（延迟初始化）
        self._log_monitor = None  # type: ignore[assignment]

        # 从全局注册获取 DeviceManager
        self._init_device()

        # 启动 logcat
        self._start_logcat()

        # 开始录屏
        self._start_recording()

    def tearDown(self) -> None:
        """测试后置：停止录屏、切片比对、停止 logcat、收集结果。"""
        try:
            # 1. 停止录屏 + 切片比对
            self._stop_recording_and_compare()
        except Exception as e:
            logger.warning(f"录屏停止异常: {e}")

        try:
            # 2. 停止 logcat + 检测 crash/ANR
            self._stop_logcat_and_check()
        except Exception as e:
            logger.warning(f"logcat 停止异常: {e}")

        try:
            # 3. 填充结果
            self._finalize_result()
        except Exception as e:
            logger.warning(f"结果收集异常: {e}")

        try:
            # 4. 生成 HTML 执行日志
            self._generate_html_log()
        except Exception as e:
            logger.warning(f"HTML 日志生成异常: {e}")

    # ==================================================================
    # 设备初始化
    # ==================================================================

    def _init_device(self) -> None:
        """初始化设备连接。可被子类覆盖以自定义连接方式。"""
        # DeviceManager 由外部 Executor 注入到全局注册表，或通过序列号直连
        from core.device_manager import DeviceManager as DM
        from core.signal_checker import SignalChecker
        serial = getattr(self, "_injected_serial", None)
        if serial:
            dm = DM()
            dm.connect(serial)
            self._u2_wrapper = U2Wrapper(dm.device)
        else:
            # 尝试使用已连接的设备
            dm = DM()
            if dm.device:
                self._u2_wrapper = U2Wrapper(dm.device)
            else:
                logger.warning("未找到已连接的设备，U2 操作将不可用")

        # 初始化信号校验器（延迟绑定 log_monitor，start_logcat 后会设置）
        self._checker = SignalChecker(serial or "unknown")

    # alias 属性
    @property
    def d(self):
        """快捷访问 U2Wrapper。"""
        if self._u2_wrapper is None:
            raise RuntimeError("设备未连接，请先调用 _init_device()")
        return self._u2_wrapper

    @property
    def matcher(self):
        """快捷访问 ImageMatcher。"""
        if self._matcher is None:
            from core.image_matcher import ImageMatcher
            self._matcher = ImageMatcher(self.d, self.vehicle_model)
        return self._matcher

    # ==================================================================
    # 录屏
    # ==================================================================

    def _start_recording(self) -> None:
        """启动录屏。可被子类覆盖以跳过录屏。"""
        try:
            from core.video_recorder import VideoRecorder
            if self._u2_wrapper is None:
                logger.warning("U2Wrapper 未就绪，跳过录屏")
                return
            video_dir = self._output_base / self.test_id / "video"
            video_dir.mkdir(parents=True, exist_ok=True)
            self._recorder = VideoRecorder(self._u2_wrapper.d, video_dir)
            self._recorder.start()
        except ImportError:
            logger.debug("VideoRecorder 未实现，跳过录屏")
        except Exception as e:
            logger.warning(f"录屏启动失败: {e}")

    def _stop_recording_and_compare(self) -> None:
        """停止录屏，拉取视频，切片并比对 expected_templates。"""
        if self._recorder is None:
            return
        try:
            slice_enabled = getattr(self, "_injected_slice_enabled", False)
            video_path = self._recorder.stop_and_pull(self.test_id, save_frames=slice_enabled)
            if video_path and video_path.exists():
                self._result.video_path = str(video_path)

                # 切片（仅 --slice 开启时）
                if not slice_enabled:
                    logger.debug("切片已跳过（默认关闭，使用 --slice 开启）")
                else:
                    slice_dir = self._output_base / self.test_id / "slices"
                    slice_dir.mkdir(parents=True, exist_ok=True)
                    cfg = ConfigLoader()
                    interval = cfg.get_slice_interval()
                    frame_paths = self._recorder.slice_frames(
                        video_path, self.test_id, interval_seconds=interval
                    )

                    # 与 expected_templates 逐一比对
                    if frame_paths and self.expected_templates:
                        for tmpl_name in self.expected_templates:
                            try:
                                match_result = self.matcher.match_ssim_best(
                                    frame_paths, tmpl_name
                                )
                                self._result.template_matches.append(match_result.to_dict())
                            except FileNotFoundError:
                                logger.warning(f"模板 '{tmpl_name}' 未找到，跳过比对")
        except Exception as e:
            logger.warning(f"录屏停止/比对异常: {e}")

    # ==================================================================
    # 日志监控
    # ==================================================================

    def _start_logcat(self) -> None:
        """启动 logcat 监控。"""
        try:
            from core.log_monitor import LogMonitor
            serial = getattr(self, "_injected_serial", None) or "unknown"
            log_path = self._output_base / f"{self.test_id}" / "logcat.txt"
            log_path.parent.mkdir(parents=True, exist_ok=True)
            self._log_monitor = LogMonitor(serial)
            self._log_monitor.start(log_path)
            # 注入到信号校验器
            if hasattr(self, "_checker") and self._checker is not None:
                self._checker._log_monitor = self._log_monitor
        except ImportError:
            logger.debug("LogMonitor 未实现，跳过 logcat 监控")
        except Exception as e:
            logger.warning(f"logcat 启动失败: {e}")

    def _stop_logcat_and_check(self) -> None:
        """停止 logcat 并记录 crash/ANR 结果。"""
        if self._log_monitor is None:
            return
        try:
            crash, anr = self._log_monitor.stop()
            self._result.crash_detected = crash
            self._result.anr_detected = anr
        except Exception as e:
            logger.warning(f"logcat 停止异常: {e}")

    # ==================================================================
    # 结果
    # ==================================================================

    def _finalize_result(self) -> None:
        """填充结果的最终字段。"""
        self._result.duration_seconds = self.get_duration()
        self._result.test_steps = [
            desc for _, desc in self._step_log
            if not desc.startswith("===")  # 跳过阶段标记
        ]
        self._result.step_screenshots = list(self._step_screenshots)
        # 构建 detail_url — 指向本次执行的用例输出文件夹
        detail_dir = self._output_base / self.test_id
        self._result.detail_url = str(detail_dir)
        self._result.vehicle_model = self.vehicle_model

    def screenshot_current_step(self, prefix: str = "step") -> str:
        """为最近一条 _log_step 截图，按阶段前缀命名并关联到对应步骤索引。

        Args:
            prefix: 截图文件名前缀，如 "pre_step" / "step" / "post_step"
        """
        # 阶段内独立计数
        if not hasattr(self, "_ss_counter"):
            self._ss_counter: dict = {}
        self._ss_counter.setdefault(prefix, 0)
        self._ss_counter[prefix] += 1
        seq = self._ss_counter[prefix]

        # 关联到过滤后的步骤索引
        filtered = [d for _, d in self._step_log if not d.startswith("===")]
        idx = len(filtered) - 1
        if idx < 0:
            return ""

        screen_dir = self._output_base / self.test_id / "screenshots"
        screen_dir.mkdir(parents=True, exist_ok=True)
        path = screen_dir / f"{prefix}_{seq:03d}.png"
        self.matcher.save_screenshot(path)

        while len(self._step_screenshots) <= idx:
            self._step_screenshots.append("")
        self._step_screenshots[idx] = str(path)
        return str(path)

    def _generate_html_log(self) -> None:
        """生成单用例 HTML 执行日志。"""
        try:
            from reporting.html_reporter import HtmlReporter
            reporter = HtmlReporter()
            html_dir = self._output_base / self.test_id
            html_dir.mkdir(parents=True, exist_ok=True)
            html_path = reporter.generate_single(self._result, self.get_step_log_text(), html_dir)
            self._result.html_log_path = str(html_path)
        except ImportError:
            logger.debug("HtmlReporter 未实现，跳过 HTML 日志生成")
        except Exception as e:
            logger.warning(f"HTML 日志生成失败: {e}")

    # ==================================================================
    # 信号校验（异步模式）
    # ==================================================================

    def check_signal_async(self, signal_name: str, expected_value,
                           action, timeout: float = 5.0):
        """
        异步信号校验：清空 logcat → 执行 action → 轮询等待信号。

        适用于瞬时跳变信号（如 VDC_CDC_PASSNATempSet）。

        Args:
            signal_name: 信号名。
            expected_value: 期望值。
            action: 触发信号的无参 callable。
            timeout: 最长等待时间（秒）。

        Returns:
            SignalMatch 对象。调用方可用 self.assertTrue(match.matched, ...) 断言。

        Usage:
            match = self.check_signal_async(
                "VDC_CDC_PASSNATempSet", "16",
                action=lambda: self.d.click_by_resource_id("copilot_temp_drop"),
            )
            self.assertTrue(match.matched, f"期望 16，实际 {match.actual_value}")
        """
        self._checker.clear()
        action()
        return self._checker.wait_signal(signal_name, expected_value, timeout=timeout)

    # ==================================================================
    # 截图
    # ==================================================================

    def capture_screenshot(self, name: str) -> Path:
        """截取当前屏幕并保存到用例输出目录的 screenshots/ 下。"""
        screen_dir = self._output_base / self.test_id / "screenshots"
        screen_dir.mkdir(parents=True, exist_ok=True)
        path = screen_dir / f"{name}.png"
        self.matcher.save_screenshot(path)
        self._log_step(f"截图已保存: {path}")
        return path

    # ==================================================================
    # 工具方法
    # ==================================================================

    def _get_output_dir(self) -> Path:
        """构建本次运行输出目录路径（优先使用 Executor 注入的共享目录）。"""
        injected = getattr(self, "_injected_output_dir", None)
        if injected:
            return Path(injected)
        cfg = ConfigLoader()
        base = Path(cfg.get_output_base_dir())
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        timestamp = now.strftime("%H%M%S")
        return base / date_str / self.vehicle_model.upper() / timestamp

    # ==================================================================
    # U2 操作代理（直接暴露给子类）
    # ==================================================================

    def swipe(self, direction: str) -> None:
        self.d.swipe(direction)

    def swipe_left(self) -> None:
        self.d.swipe_left()

    def swipe_right(self) -> None:
        self.d.swipe_right()

    def swipe_up(self) -> None:
        self.d.swipe_up()

    def swipe_down(self) -> None:
        self.d.swipe_down()

    def click_by_text(self, text: str, timeout: int = 10) -> None:
        self.d.click_by_text(text, timeout=timeout)

    def click_by_xpath(self, xpath: str, timeout: int = 10) -> None:
        self.d.click_by_xpath(xpath, timeout=timeout)

    def click_by_resource_id(self, resource_id: str, timeout: int = 10) -> None:
        self.d.click_by_resource_id(resource_id, timeout=timeout)

    def assert_text_visible(self, text: str, timeout: int = 10) -> None:
        self.d.assert_text_visible(text, timeout=timeout)

    def assert_element_exists(self, timeout: int = 10, **kwargs) -> None:
        self.d.assert_element_exists(timeout=timeout, **kwargs)

    def assert_text_gone(self, text: str, timeout: int = 10) -> None:
        self.d.assert_text_gone(text, timeout=timeout)

    def sleep(self, seconds: float) -> None:
        self.d.sleep(seconds)

    # ==================================================================
    # OpenCV 图像操作（代理）
    # ==================================================================

    def click_template(self, name: str, threshold: float = 0.85) -> bool:
        return self.matcher.click_template(name, threshold)

    def click_template_required(self, name: str, threshold: float = 0.85) -> None:
        """点击模板，若未找到则直接让测试失败（快速失败，避免后续操作落空）。"""
        if not self.matcher.click_template(name, threshold):
            self.assertTrue(False, f"模板 '{name}' 未在屏幕上找到，无法继续操作")

    def wait_for_template(self, name: str, timeout: int = 10) -> bool:
        return self.matcher.wait_for_template(name, timeout=timeout)

    def assert_template_ssim(self, name: str, min_ssim: float = 0.92) -> None:
        self.matcher.assert_template_ssim(name, min_ssim)

    def assert_template_visible(self, name: str, timeout: int = 10) -> None:
        self.matcher.assert_template_visible(name, timeout=timeout)

    # ==================================================================
    # SOME/IP 回放
    # ==================================================================

    def replay_someip(self, scenario: str, module: str = None) -> None:
        """
        回放 SOME/IP 数据包。

        Args:
            scenario: 场景名称（不含 .pcap 后缀）。
            module: 模块名，默认使用当前用例的 module。
        """
        mod = module or self.module.lower()
        try:
            from core.someip_replay import SomeIpReplay
            cfg = ConfigLoader()
            vehicle_cfg = cfg.get_vehicle(self.vehicle_model)
            iface = vehicle_cfg.get("someip_interface", "eth0")
            replayer = SomeIpReplay(interface=iface)
            replayer.replay(mod, scenario)
        except ImportError:
            logger.debug("SomeIpReplay 未实现")
        except Exception as e:
            logger.warning(f"SOME/IP 回放失败: {e}")
