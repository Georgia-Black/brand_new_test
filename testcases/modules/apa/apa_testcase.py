"""
ApaTestCase — 泊车 (APA) 模块测试基类。
"""

from testcases.hmi_testcase import HmiTestCase


class ApaTestCase(HmiTestCase):
    """APA 模块测试用例基类。"""

    _module_name = "APA"
    module = "APA"

    def setUp(self):
        super().setUp()

    def tearDown(self):
        super().tearDown()
