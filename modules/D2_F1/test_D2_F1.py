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
from multipulate_method import *

d = u2.connect()


def D2_F1_1_1_001(self):
    """
    用例名称：FM/AM1
    测试步骤：1.打开FM/AM
    测试预期：1.校验打开FM/AM成功
    flag: L1
    author: weizheng
    """
    case_name = "D2_F1_1_1_001"
    instance = BaseTest()
    self.steps("1.打开FM/AM")
    if multipulate_method.find_app(app_name="收音机"):
        button_click.click(button_name="收音机")
    self.steps("校验打开FM/AM成功")
    capture_screen_and_save()
    match_res, similarity_degree = match_template_with_saved_screenshot(
        template_img_path="radio_fm_87",
        saved_screenshot_path=crop_full_screenshot(d, 300, 250, 1500, 1000, save_pic_name="radio_fm_87"),
        similarity_threshold=0.95
    )


def D2_F1_1_1_002(self):
    """
    用例名称：FM/AM2
    测试步骤：1.打开FM/AM
            2.搜索电台
    测试预期：1.校验打开FM/AM成功
            2.校验搜索电台成功
    flag: L1
    author: weizheng
    """
    case_name = "D2_F1_1_1_002"
    instance = BaseTest()
    self.steps("1.打开FM/AM")
    if multipulate_method.find_app(app_name="收音机"):
        button_click.click(button_name="收音机")
    self.steps("校验打开FM/AM成功")
    yes_or_yes.assertTrue(button_exist.is_button_exist("radio_favor"))
    self.steps("2.搜索电台")
    if button_exist.is_button_exist("radio_search"):
        button_click.click(button_name="radio_search")
    self.steps("键盘输入：广东音乐之声")
    multipulate_method.tap_and_input_text("广东音乐之声")
    self.steps("校验搜索电台成功")


def D2_F1_1_1_003(self):
    """
    用例名称：FM/AM3
    测试步骤：1.打开FM/AM
    测试预期：1.校验打开FM/AM成功
    flag: L1
    author: weizheng
    """
    case_name = "D2_F1_1_1_003"
    instance = BaseTest()
    self.steps("1.打开FM/AM")
    if multipulate_method.find_app(app_name="收音机"):
        button_click.click(button_name="收音机")
    self.steps("校验打开FM/AM成功")
    capture_screen_and_save()
    match_res, similarity_degree = match_template_with_saved_screenshot(
        template_img_path="radio_fm_87",
        saved_screenshot_path=crop_full_screenshot(d, 300, 250, 1500, 1000, save_pic_name="radio_fm_87"),
        similarity_threshold=0.95
    )


if __name__ == '__main__':
    D2_F1_1_1_002(BaseTest)
