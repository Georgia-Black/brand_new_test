"""
AccountTestCase — 账号 (Account) 模块测试基类。
"""

from testcases.hmi_testcase import HmiTestCase


class AccountTestCase(HmiTestCase):
    """账号模块测试用例基类。"""

    _module_name = "Account"
    module = "Account"

    def setUp(self):
        super().setUp()

    def tearDown(self):
        super().tearDown()
