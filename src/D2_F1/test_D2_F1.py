import allure_pytest
import pytest
import uiautomator2 as u2
from test_demo.common import *


d = u2.connect()


@pytest.fixture
def D2_F1_1_1_001(self):
    login_exist = button_exist.is_button_exist(button_name="应用与服务", timeout=1)
    print(f"「应用与服务」是否存在：{login_exist}")
    if not button_exist.is_button_exist(button_name="应用与服务", timeout=1):
        button_click.click("主页图标", button_configs=MAIN_BUTTONS)
    button_click.click("应用与服务", button_configs=MAIN_BUTTONS)
    button_click.click("收音机", button_configs=MAIN_BUTTONS)


if __name__ == '__main__':
    D2_F1_1_1_001()
