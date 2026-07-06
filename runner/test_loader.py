"""
TestLoader — 解析 JSON 驱动文件，发现并过滤测试用例，构建 unittest.TestSuite。

Usage:
    loader = TestLoader("drivers/sha_erev.json")
    suite = loader.build_suite()
"""

import importlib
import json
import logging
import pkgutil
from pathlib import Path
from typing import List, Optional, Set, Type

import unittest

from testcases.hmi_testcase import HmiTestCase
from core.config_loader import ConfigLoader

logger = logging.getLogger(__name__)


class TestLoader:
    """
    根据 JSON 驱动文件加载并过滤测试用例。

    驱动文件格式:
        {
            "vehicle_model": "sha_erev",
            "test_cases": {
                "AVP_TC001_0001": "1",
                "AVP_TC001_0002": "0"
            }
        }
    """

    def __init__(self, driver_path: str):
        """
        Args:
            driver_path: JSON 驱动文件路径。
        """
        self._driver_path = Path(driver_path)
        with open(self._driver_path, "r", encoding="utf-8") as f:
            self._driver_data = json.load(f)

        self.vehicle_model = self._driver_data.get("vehicle_model", "")
        self._test_cases = self._driver_data.get("test_cases", {})

        # 标记为 "1" 的用例 ID 集合
        self.enabled_ids: Set[str] = {
            tid for tid, flag in self._test_cases.items()
            if flag == "1"
        }

        self._cfg = ConfigLoader()

    @property
    def total_enabled(self) -> int:
        return len(self.enabled_ids)

    def is_enabled(self, test_id: str) -> bool:
        return test_id in self.enabled_ids

    # ------------------------------------------------------------------
    # 用例发现
    # ------------------------------------------------------------------

    def discover_all_test_classes(self) -> List[Type[HmiTestCase]]:
        """
        递归扫描 testcases.modules.* 下所有包及子包，发现所有继承 HmiTestCase 的测试类。

        Returns:
            测试类列表（未实例化）。
        """
        test_classes: List[Type[HmiTestCase]] = []

        # 顶层模块包 + setting 下的 13 个子模块
        packages = [
            "testcases.modules.avp",
            "testcases.modules.nca",
            "testcases.modules.apa",
            "testcases.modules.dashboard",
            "testcases.modules.privacy",
            "testcases.modules.account",
            "testcases.modules.setting",
            "testcases.modules.setting.vehicle_control",
            "testcases.modules.setting.lights",
            "testcases.modules.setting.energy",
            "testcases.modules.setting.driving",
            "testcases.modules.setting.adas",
            "testcases.modules.setting.vehicle_status",
            "testcases.modules.setting.smart_scenarios",
            "testcases.modules.setting.desktop_personalization",
            "testcases.modules.setting.display",
            "testcases.modules.setting.connectivity",
            "testcases.modules.setting.sound",
            "testcases.modules.setting.smart_assistant",
            "testcases.modules.setting.system",
            "testcases.modules.aircondition",
        ]

        for pkg_name in packages:
            try:
                pkg = importlib.import_module(pkg_name)
                pkg_path = Path(pkg.__file__).parent if pkg.__file__ else None
                if pkg_path is None:
                    continue

                for _, mod_name, is_pkg in pkgutil.iter_modules([str(pkg_path)]):
                    if is_pkg:
                        continue
                    full_name = f"{pkg_name}.{mod_name}"
                    try:
                        mod = importlib.import_module(full_name)
                        for attr_name in dir(mod):
                            attr = getattr(mod, attr_name)
                            if (
                                isinstance(attr, type)
                                and issubclass(attr, HmiTestCase)
                                and attr is not HmiTestCase
                                and not attr.__name__.startswith("_")
                            ):
                                # 排除模块基类（AvpTestCase 等），只保留具体测试类
                                if attr.__module__ == full_name:
                                    test_classes.append(attr)
                    except Exception as e:
                        logger.warning(f"加载模块 '{full_name}' 失败: {e}")

            except Exception as e:
                logger.warning(f"导入包 '{pkg_name}' 失败: {e}")

        return test_classes

    # ------------------------------------------------------------------
    # Suite 构建
    # ------------------------------------------------------------------

    def build_suite(
        self, device_serial: Optional[str] = None, test_ids: Optional[List[str]] = None,
        output_dir: Optional[str] = None,
        slice_enabled: bool = False,
    ) -> unittest.TestSuite:
        """
        构建 unittest.TestSuite。

        Args:
            device_serial: ADB 设备序列号，注入到每个用例实例。
            test_ids: 可选的白名单，仅加载列表中指定的用例 ID。
            output_dir: 共享输出目录，注入到每个用例实例。

        Returns:
            包含过滤后用例实例的 TestSuite。
        """
        suite = unittest.TestSuite()
        all_classes = self.discover_all_test_classes()

        # 如果 CLI 传了 --test-id，则白名单过滤
        if test_ids:
            target_ids = set(test_ids)
        else:
            target_ids = self.enabled_ids

        for cls in all_classes:
            test_id = getattr(cls, "test_id", "")
            if test_id in target_ids:
                try:
                    test_instance = cls()
                    test_instance.vehicle_model = self.vehicle_model
                    if device_serial:
                        test_instance._injected_serial = device_serial
                    if output_dir:
                        test_instance._injected_output_dir = output_dir
                    test_instance._injected_slice_enabled = slice_enabled
                    suite.addTest(test_instance)
                except Exception as e:
                    logger.warning(f"实例化 '{test_id}' 失败: {e}")

        logger.info(
            f"构建 TestSuite 完成: 车型={self.vehicle_model}, "
            f"启用={len(target_ids)}, 实际加载={suite.countTestCases()}"
        )
        return suite

    def get_disabled_ids(self) -> Set[str]:
        """返回驱动文件中标记为 "0" 的用例 ID。"""
        return {
            tid for tid, flag in self._test_cases.items()
            if flag == "0"
        }

    def get_all_ids(self) -> Set[str]:
        """返回驱动文件中所有用例 ID。"""
        return set(self._test_cases.keys())
