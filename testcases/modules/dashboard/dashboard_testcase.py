"""
DashboardTestCase — 仪表模块测试基类。
"""

from testcases.hmi_testcase import HmiTestCase


class DashboardTestCase(HmiTestCase):
    """仪表模块测试用例基类。"""

    _module_name = "Dashboard"
    module = "Dashboard"

    def setUp(self):
        super().setUp()

    def tearDown(self):
        super().tearDown()
