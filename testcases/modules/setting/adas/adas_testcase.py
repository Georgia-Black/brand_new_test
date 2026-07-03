"""
辅助驾驶模块测试基类。
"""
from testcases.modules.setting.setting_testcase import SettingTestCase


class AdasTestCase(SettingTestCase):
    _module_name = "辅助驾驶"
    module = "辅助驾驶"
