import allure_pytest
import pytest, sys
import uiautomator2 as u2

# D:\brand_new\brand_new_test\test_demo\common\basic_utils.py

basic_utils_dir = r"D:\brand_new\brand_new_test\test_demo\common"
# 确保路径不存在时才添加（避免重复添加）
if basic_utils_dir not in sys.path:
    sys.path.append(r'D:\brand_new\brand_new_test')
    sys.path.append(r'D:\brand_new\brand_new_test\test_demo')
    sys.path.append(basic_utils_dir)
from basic_utils import *

d = u2.connect()


def D2_F1_1_1_001():
    login_exist = button_exist.is_button_exist(button_name="应用与服务", timeout=1)
    print(f"「应用与服务」是否存在：{login_exist}")
    if not button_exist.is_button_exist(button_name="应用与服务", timeout=1):
        button_click.click("主页图标", button_configs=ALL_BUTTONS)
    button_click.click("应用与服务", button_configs=ALL_BUTTONS)
    button_click.click("收音机", button_configs=ALL_BUTTONS)


if __name__ == '__main__':
    D2_F1_1_1_001()
