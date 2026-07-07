"""
配置加载器 — 单例模式，一次性加载 YAML/JSON 配置，全局复用。

Usage:
    cfg = ConfigLoader()
    vehicle = cfg.get_vehicle("sha_erev")
    threshold = cfg.get_ssim_threshold()
"""

import os
import json
from pathlib import Path
from typing import Any, Dict, Optional

import yaml


class ConfigLoader:
    """单例配置加载器，管理 global_config.yaml、vehicles.yaml、email_config.json。"""

    _instance: Optional["ConfigLoader"] = None

    def __new__(cls) -> "ConfigLoader":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._loaded = False
        return cls._instance

    def __init__(self) -> None:
        if self._loaded:
            return
        self._config_dir: Path = Path(__file__).resolve().parent.parent / "config"
        self.global_cfg: Dict[str, Any] = {}
        self.vehicles_cfg: Dict[str, Any] = {}
        self.email_cfg: Dict[str, Any] = {}
        self._load()
        self._loaded = True

    # ------------------------------------------------------------------
    # 内部加载
    # ------------------------------------------------------------------

    def _load(self) -> None:
        """加载全部配置文件。"""
        self._load_global()
        self._load_vehicles()
        self._load_email()

    def _load_global(self) -> None:
        path = self._config_dir / "global_config.yaml"
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                self.global_cfg = yaml.safe_load(f) or {}

    def _load_vehicles(self) -> None:
        path = self._config_dir / "vehicles.yaml"
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                self.vehicles_cfg = yaml.safe_load(f) or {}

    def _load_email(self) -> None:
        path = self._config_dir / "email_config.json"
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                self.email_cfg = json.load(f)

    # ------------------------------------------------------------------
    # 车型相关
    # ------------------------------------------------------------------

    def get_vehicle(self, model: str) -> Dict[str, Any]:
        """获取指定车型配置。"""
        vehicles = self.vehicles_cfg.get("vehicles", {})
        if model not in vehicles:
            raise KeyError(
                f"车型 '{model}' 未在 config/vehicles.yaml 中配置。"
                f" 可用车型: {list(vehicles.keys())}"
            )
        return vehicles[model]

    def get_all_vehicle_models(self) -> list:
        """返回所有已注册的车型 code 列表。"""
        return list(self.vehicles_cfg.get("vehicles", {}).keys())

    def get_driver_file(self, model: str) -> str:
        """获取车型对应的 JSON 驱动文件名。"""
        v = self.get_vehicle(model)
        return v.get("driver_file", f"{model}.json")

    # ------------------------------------------------------------------
    # ADB 配置
    # ------------------------------------------------------------------

    def get_adb_config(self) -> Dict[str, Any]:
        return self.global_cfg.get("adb", {})

    def get_adb_timeout(self) -> int:
        return self.get_adb_config().get("timeout", 30)

    def get_adb_retry_attempts(self) -> int:
        return self.get_adb_config().get("retry_attempts", 3)

    # ------------------------------------------------------------------
    # 图像匹配配置
    # ------------------------------------------------------------------

    def get_image_config(self) -> Dict[str, Any]:
        return self.global_cfg.get("image_matching", {})

    def get_ssim_threshold(self) -> float:
        return self.get_image_config().get("ssim_threshold", 0.92)

    def get_template_threshold(self) -> float:
        return self.get_image_config().get("template_threshold", 0.85)

    # ------------------------------------------------------------------
    # 视频配置
    # ------------------------------------------------------------------

    def get_video_config(self) -> Dict[str, Any]:
        return self.global_cfg.get("video", {})

    def get_slice_interval(self) -> float:
        return self.get_video_config().get("slice_interval", 1.0)

    def is_slice_enabled(self) -> bool:
        return self.get_video_config().get("slice_enabled", True)

    # ------------------------------------------------------------------
    # 输出配置
    # ------------------------------------------------------------------

    def get_output_config(self) -> Dict[str, Any]:
        return self.global_cfg.get("output", {})

    def get_output_base_dir(self) -> str:
        return self.get_output_config().get("base_dir", "output")

    def get_server_base_url(self) -> str:
        return self.get_output_config().get("server_base_url", "")

    # ------------------------------------------------------------------
    # logcat 配置
    # ------------------------------------------------------------------

    def get_logcat_config(self) -> Dict[str, Any]:
        return self.global_cfg.get("logcat", {})

    def get_crash_patterns(self) -> list:
        return self.get_logcat_config().get("crash_patterns", [])

    def get_anr_patterns(self) -> list:
        return self.get_logcat_config().get("anr_patterns", [])

    # ------------------------------------------------------------------
    # 用例执行配置
    # ------------------------------------------------------------------

    def get_test_config(self) -> Dict[str, Any]:
        return self.global_cfg.get("test", {})

    def get_default_timeout(self) -> int:
        return self.get_test_config().get("default_timeout", 60)

    def get_retry_failed(self) -> int:
        return self.get_test_config().get("retry_failed", 0)

    # ------------------------------------------------------------------
    # UI 选择器配置
    # ------------------------------------------------------------------

    def get_selectors(self) -> Dict[str, Any]:
        """返回 selectors.yaml 的全部内容。"""
        path = self._config_dir / "selectors.yaml"
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return yaml.safe_load(f) or {}
        return {}

    # ------------------------------------------------------------------
    # 邮件配置
    # ------------------------------------------------------------------

    def get_email_config(self) -> Dict[str, Any]:
        return self.email_cfg

    # ------------------------------------------------------------------
    # 项目根目录
    # ------------------------------------------------------------------

    @staticmethod
    def get_project_root() -> Path:
        """返回项目根目录绝对路径。"""
        return Path(__file__).resolve().parent.parent
