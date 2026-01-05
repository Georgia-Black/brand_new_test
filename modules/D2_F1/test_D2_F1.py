import allure_pytest
import pytest, sys, os
import uiautomator2 as u2


def append_dir(target_dir):
    if target_dir not in sys.path:
        sys.path.append(target_dir)
        print(f"{target_dir}已经添加成功~")
    else:
        pass


basic_utils_dir = r"D:\brand_new\brand_new_test\test_demo\common"
test_base_dir = r"D:\brand_new\brand_new_test\modules\base"
# 确保路径不存在时才添加（避免重复添加）
append_dir(basic_utils_dir)
append_dir(test_base_dir)
from basic_utils import *
from image_match_utils import *
from test_base import BaseTest

d = u2.connect()


def D2_F1_1_1_001(self):
    case_name = "D2_F1_1_1_001"
    instance = BaseTest()
    self.steps("1.打开FM/AM")
    login_exist = button_exist.is_button_exist(button_name="应用与服务", timeout=1)
    print(f"「应用与服务」是否存在：{login_exist}")
    if not button_exist.is_button_exist(button_name="应用与服务", timeout=1):
        button_click.click("主页图标", button_configs=ALL_BUTTONS)
    button_click.click("应用与服务", button_configs=ALL_BUTTONS)
    button_click.click("收音机", button_configs=ALL_BUTTONS)
    self.steps("校验打开FM/AM成功")


if __name__ == '__main__':
    D2_F1_1_1_001(BaseTest)
    sleep(1)
    saved_screen_path = capture_screen_and_save()
