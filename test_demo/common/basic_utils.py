# click_utils.py （通用点击逻辑，与配置文件分离）
from os.path import exists
from time import sleep

import uiautomator2 as u2
import time
from test_demo.common.button_all.button_configs import ALL_BUTTONS

d = u2.connect()


class ButtonClicker:
    def __init__(self, device):
        """
        初始化点击工具类
        :param device: uiautomator2设备连接实例
        """
        self.d = device

    def click(self, button_name, button_configs=None):
        """
        通用点击方法
        :param button_name: 按钮名称
        :param button_configs: 按钮配置字典（默认使用全局ALL_BUTTONS，可指定自定义配置）
        :return: 布尔值：点击结果
        """
        # 默认使用全局配置，支持传入自定义配置
        btn_configs = button_configs if button_configs is not None else ALL_BUTTONS

        try:
            # 校验按钮配置
            if button_name not in btn_configs:
                raise ValueError(f"未找到按钮【{button_name}】的配置")

            # 获取定位信息
            loc_info = btn_configs[button_name]
            print(f"loc_info是：【{loc_info}】")
            loc_type = loc_info["locator_type"]
            print(f"loc_type是：【{loc_type}】")
            loc_value = loc_info["locator_value"]
            print(f"loc_value是：【{loc_value}】")

            # 执行对应类型点击
            self._execute_click(loc_type, loc_value)
            print(f"【{button_name}】点击成功")
            return True
        except Exception as e:
            print(f"【{button_name}】点击失败但是我不明白：{e}")
            return False

    def _execute_click(self, loc_type, loc_value):
        """
        内部方法：执行具体点击操作（封装原生点击能力）
        :param loc_type: 定位类型
        :param loc_value: 定位参数
        """
        if loc_type == "text":
            if not self.d(text=loc_value).exists:
                raise Exception(f"文本元素「{loc_value}」不存在")
            self.d(text=loc_value).click()
        elif loc_type == "xpath":
            if not self.d.xpath(loc_value).exists:
                raise Exception(f"XPath元素「{loc_value}」不存在")
            self.d.xpath(loc_value).click()
        elif loc_type == "coords":
            if not isinstance(loc_value, (tuple, list)) or len(loc_value) != 2:
                raise ValueError("坐标参数格式错误，需为(x, y)元组/列表")
            self.d.click(*loc_value)
        elif loc_type == "resourceId":
            if not self.d(resourceId=loc_value).exists:
                raise Exception(f"资源ID元素「{loc_value}」不存在")
            self.d(resourceId=loc_value).click()
        else:
            raise TypeError(f"不支持的定位类型：{loc_type}")


class ButtonExist:
    def __init__(self, device):
        """
        初始化点击工具类
        :param device: uiautomator2设备连接实例
        """
        self.d = device

    import uiautomator2 as u2

    def is_button_exist(self, button_name, timeout=0):
        """
        直接接受按钮名称，判断当前页面是否存在指定按钮（兼容所有uiautomator2版本）
        :param d: uiautomator2设备连接实例
        :param button_name: 按钮名称（需在BUTTON_LOCATOR_CONFIG中配置）
        :param timeout: 超时时间（秒，0=立即判断，>0=等待指定时长）
        :return: 布尔值：True=存在，False=不存在
        """
        try:
            # 1. 校验按钮名称是否配置
            if button_name not in ALL_BUTTONS:
                raise ValueError(
                    f"按钮「{button_name}」未配置！支持的按钮：{list(ALL_BUTTONS.keys())}"
                )

            # 2. 获取定位信息
            btn_config = ALL_BUTTONS[button_name]
            locator_type = btn_config["locator_type"].strip().lower()
            locator_value = btn_config["locator_value"]
            target_element = None

            # 3. 根据定位类型获取元素
            if locator_type == "text":
                target_element = d(text=locator_value)
            elif locator_type == "xpath":
                target_element = d.xpath(locator_value)
            elif locator_type == "resourceid":
                target_element = d(resourceId=locator_value)
            elif locator_type == "coords":
                print(f"提示：按钮「{button_name}」是坐标定位，无法判断存在性")
                return False
            else:
                raise ValueError(
                    f"不支持的定位类型「{locator_type}」，仅支持 text/xpath/resourceId/coords"
                )

            # 4. 判断元素是否存在（兼容所有版本，移除exists关键字）
            if timeout > 0:
                # 统一使用无exists参数的wait方法，兼容新旧版本
                # 普通元素（text/resourceId）：wait(timeout)
                # XPath元素：wait(timeout)（默认等待元素存在，与普通元素行为一致）
                if locator_type == "xpath":
                    # 旧版本uiautomator2 XPath wait方法仅接受timeout参数
                    return target_element.wait(timeout=timeout)
                else:
                    return target_element.wait(timeout=timeout)
            else:
                # 不等待，立即判断
                if locator_type == "xpath":
                    return target_element.exists
                else:
                    return target_element.exists

        except Exception as e:
            print(f"判断按钮「{button_name}」是否存在时发生异常：{e}")
            return False


class SwipeAnyWay:
    def __init__(self, device):
        """
        初始化滑动工具类
        :param device: uiautomator2设备连接实例（d = u2.connect()）
        """
        self.d = device
        # 自动获取设备屏幕尺寸，适配不同分辨率设备
        self.screen_width, self.screen_height = self.d.window_size()
        print(f"设备屏幕尺寸：宽={self.screen_width}，高={self.screen_height}")

    def swipe_down(self, swipe_area=None, duration=1):
        """
        独立实现下滑功能（不依赖swipe_point_to_point，直接调用uiautomator2原生API）
        核心特性：x轴坐标不变，仅y轴垂直向下滑动
        :param swipe_area: 滑动区域（可选，格式：(left, top, right, bottom)）
                           None = 全屏滑动，指定区域可避免误触
        :param duration: 滑动时长（单位：秒），值越大滑动越慢，默认0.5秒
        :return: 布尔值：True=滑动成功，False=滑动失败
        """
        try:
            # 步骤1：获取有效滑动区域（全屏/自定义）
            left, top, right, bottom = self._get_swipe_area(swipe_area)

            # 步骤2：计算下滑坐标（核心：x轴固定不变，仅y轴变化）
            fixed_x = (left + right) / 2  # 固定x轴为滑动区域水平中点，确保垂直下滑
            start_y = top + 50  # 起始y轴（上方偏移50px，避免屏幕边缘失效）
            end_y = bottom - 50  # 结束y轴（下方偏移50px，避免屏幕边缘失效）
            end_x = fixed_x  # 结束x轴 = 起始x轴，x轴完全不变

            # 步骤3：直接调用uiautomator2原生swipe API实现下滑（无需中间方法）
            print(f"独立实现下滑（x轴固定：{fixed_x}）：y轴从 {start_y} → {end_y}，时长：{duration}秒")
            self.d.swipe(fixed_x, start_y, end_x, end_y, duration=duration)

            # 滑动后短暂休眠，避免页面未加载完成就执行后续操作
            time.sleep(0.2)
            return True
        except Exception as e:
            print(f"下滑失败：{e}")
            return False

    def swipe_up(self, swipe_area=None, duration=1):
        """
        独立实现上滑（同样不依赖中间方法，直接调用原生API）
        """
        try:
            left, top, right, bottom = self._get_swipe_area(swipe_area)
            fixed_x = (left + right) / 2  # x轴不变
            start_y = bottom - 50
            end_y = top + 50
            end_x = fixed_x

            print(f"独立实现上滑（x轴固定：{fixed_x}）：y轴从 {start_y} → {end_y}，时长：{duration}秒")
            self.d.swipe(fixed_x, start_y, end_x, end_y, duration=duration)
            time.sleep(0.2)
            return True
        except Exception as e:
            print(f"上滑失败：{e}")
            return False

    def swipe_left(self, swipe_area=None, duration=1):
        """
        独立实现左滑（同样不依赖中间方法，直接调用原生API）
        """
        try:
            left, top, right, bottom = self._get_swipe_area(swipe_area)
            fixed_y = (top + bottom) / 2  # y轴不变
            start_x = right - 50
            end_x = left + 50
            end_y = fixed_y

            print(f"独立实现左滑（y轴固定：{fixed_y}）：x轴从 {start_x} → {end_x}，时长：{duration}秒")
            self.d.swipe(start_x, fixed_y, end_x, end_y, duration=duration)
            time.sleep(0.2)
            return True
        except Exception as e:
            print(f"左滑失败：{e}")
            return False

    def swipe_right(self, swipe_area=None, duration=1):
        """
        独立实现右滑（同样不依赖中间方法，直接调用原生API）
        """
        try:
            left, top, right, bottom = self._get_swipe_area(swipe_area)
            fixed_y = (top + bottom) / 2  # y轴不变
            start_x = left + 50
            end_x = right - 50
            end_y = fixed_y

            print(f"独立实现右滑（y轴固定：{fixed_y}）：x轴从 {start_x} → {end_x}，时长：{duration}秒")
            self.d.swipe(start_x, fixed_y, end_x, end_y, duration=duration)
            time.sleep(0.2)
            return True
        except Exception as e:
            print(f"右滑失败：{e}")
            return False

    def _get_swipe_area(self, swipe_area):
        """
        内部辅助方法：获取有效滑动区域（全屏/自定义）
        """
        if swipe_area is None:
            # 返回全屏区域坐标
            return 0, 0, self.screen_width, self.screen_height
        else:
            # 校验自定义区域格式有效性
            if not (isinstance(swipe_area, (tuple, list)) and len(swipe_area) == 4):
                raise ValueError("滑动区域格式错误，必须是(left, top, right, bottom)元组/列表")
            left, top, right, bottom = swipe_area
            if left >= right or top >= bottom:
                raise ValueError("滑动区域参数错误：必须满足 left < right 且 top < bottom")
            return left, top, right, bottom


class YesOrYes:
    def assertTrue(condition, msg=None):
        """
        断言条件为「真」（True）
        :param condition: 待断言的条件（可以是布尔值、表达式结果等）
        :param msg: 断言失败时的自定义提示信息（可选，默认有默认提示）
        :raises AssertionError: 当 condition 为 False 时，抛出断言异常
        """
        # 设置默认失败提示
        default_msg = f"assertTrue 断言失败：预期条件为 True，实际为 {condition}"
        # 优先使用自定义提示，无自定义提示则使用默认提示
        error_msg = msg if msg is not None else default_msg
        # 执行断言（本质是基于Python原生assert关键字扩展）
        assert condition, error_msg

    def assertFalse(condition, msg=None):
        """
        断言条件为「假」（False）
        :param condition: 待断言的条件（可以是布尔值、表达式结果等）
        :param msg: 断言失败时的自定义提示信息（可选，默认有默认提示）
        :raises AssertionError: 当 condition 为 True 时，抛出断言异常
        """
        # 设置默认失败提示
        default_msg = f"assertFalse 断言失败：预期条件为 False，实际为 {condition}"
        # 优先使用自定义提示，无自定义提示则使用默认提示
        error_msg = msg if msg is not None else default_msg
        # 执行断言（本质是基于Python原生assert关键字扩展）
        assert not condition, error_msg


button_click = ButtonClicker(d)
button_exist = ButtonExist(d)
swipe_any_way = SwipeAnyWay(d)
yes_or_yes = YesOrYes()

if __name__ == '__main__':
    d = u2.connect()
    login_exist = button_exist.is_button_exist(button_name="应用与服务", timeout=1)
    print(f"「应用与服务」是否存在：{login_exist}")
    if not button_exist.is_button_exist(button_name="应用与服务", timeout=1):
        button_click.click("主页图标", button_configs=MAIN_BUTTONS)
    button_click.click("应用与服务", button_configs=MAIN_BUTTONS)
