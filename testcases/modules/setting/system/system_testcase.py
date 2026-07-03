"""
系统模块测试基类。
"""
from testcases.modules.setting.setting_testcase import SettingTestCase


class SystemTestCase(SettingTestCase):
    _module_name = "系统"
    module = "系统"
