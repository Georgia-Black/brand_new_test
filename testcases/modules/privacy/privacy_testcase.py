"""
PrivacyTestCase — 隐私 (Privacy) 模块测试基类。
"""

from testcases.hmi_testcase import HmiTestCase


class PrivacyTestCase(HmiTestCase):
    """隐私模块测试用例基类。"""

    _module_name = "Privacy"
    module = "Privacy"

    def setUp(self):
        super().setUp()

    def tearDown(self):
        super().tearDown()
