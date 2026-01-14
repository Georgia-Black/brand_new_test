import allure_pytest
import pytest, sys, os
import uiautomator2 as u2
from self import self
import logger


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


class Multipulate_Method:
    def __init__(self, device):
        """
        初始化点击工具类
        :param device: uiautomator2设备连接实例
        """
        self.d = device

    def find_app(self, app_name):
        self.open_apps_and_services()
        if button_exist.is_button_exist(app_name):
            if multipulate_method.check_text(app_name, False):
                print(f"找到了{app_name}")
                return True
        # 上划
        for i in range(2):
            multipulate_method.sweep_down()
            time.sleep(0.5)
            if multipulate_method.check_text(app_name, False):
                print(f"找到了{app_name}")
                return True
        # 上划
        for i in range(2):
            multipulate_method.sweep_up()
            time.sleep(0.5)
            if multipulate_method.check_text(app_name, False):
                print(f"找到了{app_name}")
                return True
        logger.error(f"未找到{app_name}")
        return False

    @staticmethod
    def sweep_down():
        # 手势操作示例
        # 滑动操作（从(x1, y1)滑动到(x2, y2)，持续时间0.5秒）
        d.swipe(100, 500, 100, 100, 0.5)  # 500 600
        time.sleep(0.5)

    @staticmethod
    def open_apps_and_services():
        login_exist = button_exist.is_button_exist(button_name="应用与服务", timeout=1)
        print(f"「应用与服务」是否存在：{login_exist}")
        if not button_exist.is_button_exist(button_name="应用与服务", timeout=1):
            button_click.click("主页图标", button_configs=ALL_BUTTONS)
        button_click.click("应用与服务", button_configs=ALL_BUTTONS)

    def get_screen_text(self, msg: bool = True):
        all_views = d.xpath("//*").all()  # 获取所有控件
        screen_texts = [view.text for view in all_views if view.text]  # 过滤空文本
        print("屏幕所有文本：", screen_texts) if msg else None
        return screen_texts

    # 检查文本
    def check_text(self, text: str, msg: bool = True):
        text_list = self.get_screen_text(False)
        for ele in text_list:
            if text in ele:
                print(f'{text}文本找到了！') if msg else None
                return True, f'{text}已显示,{ele}'
        logger.error(f'{text}文本未找到！{text_list}') if msg else None
        return False, f'{text}文本未找到！{text_list}'

    def tap_and_input_text(self, target_str):
        """使用XPath定位输入框并输入文本"""
        try:
            # ========== 核心修改：XPath定位 ==========
            # 示例1：匹配text="搜索"且className="android.widget.EditText"的元素（等价于原定位）
            # search_edit = self.d.xpath('//android.widget.EditText[@text="搜索"]')

            # 示例2（更通用）：匹配所有EditText类型且包含"搜索"相关提示的元素
            # search_edit = self.d.xpath('//android.widget.EditText[contains(@hint, "搜索")]')

            # 示例3：通过resource-id定位（最精准，推荐）
            search_edit = self.d.xpath('//android.widget.EditText[@resource-id="com.xxx.xxx:id/search_et"]')

            # 检查元素是否存在并操作
            if button_exist.is_button_exist(button_name="radio_search_long_box", timeout=1):
                button_click.click("radio_search_long_box", button_configs=ALL_BUTTONS)  # 点击激活输入框
                time.sleep(1)
                # 输入文本（注意：XPath定位的元素需要用set_text方法）
                radio_search_long_box.set_text(target_str)
                print(f"✅ 已通过XPath定位输入「{target_str}」")
            else:
                print("❌ 未找到输入框（XPath定位失败）")

        except Exception as e:
            print(f"❌ 操作失败：{e}")


multipulate_method = Multipulate_Method(d)

if __name__ == '__main__':
    multipulate_method.tap_and_input_text("顺德音乐之声")
