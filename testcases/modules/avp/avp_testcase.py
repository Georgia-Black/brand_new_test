"""
AvpTestCase — 代客泊车 (AVP) 模块测试基类。
"""

from testcases.hmi_testcase import HmiTestCase


class AvpTestCase(HmiTestCase):
    """AVP 模块测试用例基类。"""

    _module_name = "AVP"
    module = "AVP"

    def setUp(self):
        super().setUp()
        # AVP 模块特有的 setUp 逻辑在此添加
        # 如：启动 AVP 应用、确保车辆处于可泊车状态等

    def tearDown(self):
        # AVP 模块特有的 tearDown 逻辑在此添加
        super().tearDown()
