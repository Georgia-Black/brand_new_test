"""
TestCase 基类 — 继承 unittest.TestCase，强制 Precondition → Procedure → Postcondition 三阶段生命周期。

所有具体测试用例必须实现这三个抽象方法。
"""

import time
from abc import ABC, abstractmethod

import unittest

from core.result_collector import TestResult


class TestCase(unittest.TestCase, ABC):
    """
    HMI 测试框架基类。

    类属性（子类必须设置）:
        test_id: str       — "AVP_TC001_0001"
        test_name: str     — "代客泊车成功场景"
        module: str        — "AVP"
        owner: str         — "zhangsan"
        expected_templates: list[str] — 预期出现的模板图片，用于 tearDown 自动比对
    """

    # ---- 子类必须覆盖的类属性 ----
    test_id: str = ""
    test_name: str = ""
    module: str = ""
    owner: str = ""
    expected_templates: list = []

    # ---- 运行时注入 ----
    vehicle_model: str = ""

    # ---- 结果记录 ----
    _start_time: float = 0.0
    _result: TestResult = None  # type: ignore[assignment]
    _step_log: list = []        # [(timestamp, step_description), ...]

    # ==================================================================
    # runTest — unittest 入口，委托给三阶段
    # ==================================================================

    def runTest(self) -> None:
        """unittest 默认 test method，委托给 _callTestMethod 触发三阶段。"""
        pass

    # ==================================================================
    # 抽象方法 — 子类实现
    # ==================================================================

    @abstractmethod
    def precondition(self) -> None:
        """前置步骤：准备测试环境、导航到目标页面等。"""
        ...

    @abstractmethod
    def procedure(self) -> None:
        """测试步骤：执行核心测试逻辑。"""
        ...

    @abstractmethod
    def postcondition(self) -> None:
        """后置步骤：清理、恢复状态。"""
        ...

    # ==================================================================
    # 生命周期重写
    # ==================================================================

    def run(self, result=None) -> None:
        """
        重写 unittest.TestCase.run()，强制三阶段顺序执行，
        并在 setUp/tearDown 之间加入时间统计和结果记录。

        实际上保持兼容 unittest 的标准流程:
        1. setUp()
        2. test method (在这里由 precondition → procedure → postcondition 组成)
        3. tearDown()
        """
        self._start_time = time.time()
        self._step_log = []
        self._step_screenshots: list = []  # [(step_index, screenshot_path), ...]
        self._result = TestResult(
            module=self.module,
            test_id=self.test_id,
            test_name=self.test_name,
            owner=self.owner,
            vehicle_model=self.vehicle_model,
            actual_result="Skip",
        )
        super().run(result)

    def _callTestMethod(self, method) -> None:
        """unittest 内部回调，我们在这里注入三阶段。"""
        try:
            self._log_step("=== Precondition ===")
            self.precondition()
        except Exception:
            self._result.actual_result = "Error"
            raise

        try:
            self._log_step("=== Procedure ===")
            self.procedure()
            self._result.actual_result = "Pass"
        except AssertionError:
            self._result.actual_result = "Fail"
            raise
        except Exception:
            self._result.actual_result = "Error"
            raise

        try:
            self._log_step("=== Postcondition ===")
            self.postcondition()
        except Exception:
            # postcondition 失败不改变主结果，但记录
            self._log_step(f"[WARN] Postcondition 异常: {str(Exception)}")

    # ==================================================================
    # 辅助方法
    # ==================================================================

    def _log_step(self, description: str) -> None:
        """记录步骤日志（带时间戳）。"""
        elapsed = time.time() - self._start_time
        self._step_log.append((elapsed, description))

    def get_step_log_text(self) -> str:
        """返回格式化的步骤日志文本。"""
        lines = []
        for elapsed, desc in self._step_log:
            lines.append(f"[{elapsed:6.2f}s] {desc}")
        return "\n".join(lines)

    def get_duration(self) -> float:
        """返回当前已用时间（秒）。"""
        if self._start_time:
            return time.time() - self._start_time
        return 0.0

    @property
    def result(self) -> TestResult:
        return self._result

    def set_result_details(
        self,
        expected: str = "",
        test_steps: list = None,
    ) -> None:
        """用例中调用，设置预期结果和步骤描述，供报告使用。"""
        if expected:
            self._result.expected_result = expected
        if test_steps:
            self._result.test_steps = test_steps
