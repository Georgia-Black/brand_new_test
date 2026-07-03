"""
NcaTestCase — 巡航 (NCA) 模块测试基类。
"""

from testcases.hmi_testcase import HmiTestCase


class NcaTestCase(HmiTestCase):
    """NCA 模块测试用例基类。"""

    _module_name = "NCA"
    module = "NCA"

    def setUp(self):
        super().setUp()

    def tearDown(self):
        super().tearDown()
