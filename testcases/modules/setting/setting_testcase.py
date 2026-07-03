"""
SettingTestCase — 设置项 (Setting) 模块测试基类。
"""

from testcases.hmi_testcase import HmiTestCase


class SettingTestCase(HmiTestCase):
    """设置项模块测试用例基类。"""

    _module_name = "Setting"
    module = "Setting"

    def precondition(self) -> None:
        ...
    # 校验车辆上电

    def precedure(self) -> None:
        ...
    # 点击应用按钮
    step1 = "precondition"
    step2 = "precedure"
    # 进入应用与服务
    # 点击设置app
    # 校验进入设置app成功

    def postcondition(self) -> None:
        ...