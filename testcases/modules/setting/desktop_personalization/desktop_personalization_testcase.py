"""
桌面和个性化模块测试基类。
"""
from testcases.modules.setting.setting_testcase import SettingTestCase


class DesktopPersonalizationTestCase(SettingTestCase):
    _module_name = "桌面和个性化"
    module = "桌面和个性化"
