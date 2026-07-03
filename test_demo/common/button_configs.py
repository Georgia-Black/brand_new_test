# 按钮定位配置字典（可按页面拆分，更清晰）
MAIN_BUTTONS = {
    "主页图标": {
        "locator_type": "xpath",
        "locator_value": '//*[@resource-id="com.android.systemui:id/toolbar_home_icon"]'
    },
    "设置图标": {
        "locator_type": "xpath",
        "locator_value": '//*[@resource-id="com.android.systemui:id/toolbar_home_icon"]'
    },
    "应用与服务": {
        "locator_type": "xpath",
        "locator_value": "//*[@text='应用与服务']"
    },
    "收音机": {
        "locator_type": "xpath",
        "locator_value": "//*[@text='收音机']"
    },
    "radio_favor": { 
        "locator_type": "xpath",
        "locator_value": '//*[@resource-id="com.huawei.fmradio.auto:id/fm_radio_favor"]'
    },
    "radio_search": {
        "locator_type": "xpath",
        "locator_value": '//*[@resource-id="com.huawei.fmradio.auto:id/right_search_ic"]'
    },
    "radio_search_long_box": {
        "locator_type": "xpath",
        "locator_value": '//*[@resource-id="com.huawei.fmradio.auto:id/search_src_text"]'
    },
    "华为音乐": {
        "locator_type": "xpath",
        "locator_value": "//*[@text='音乐']"
    }
}
# 设置APP-左侧状态栏各模块
CAR_CONTROL_BUTTONS = {
    "近车自动解锁": {"type": "text", "value": "近车自动解锁"},
    "离车自动上锁": {"type": "coords", "value": (700, 500)},
    "主驾解锁保护": {"type": "xpath", "value": "//*[@text='主驾解锁保护']"}
}

LIGHT_BUTTONS = {
    "车灯控制": {"type": "coords", "value": (450, 800)}
}

# 合并所有页面按钮（可选，也可按页面单独调用）
ALL_BUTTONS = {}
ALL_BUTTONS.update(MAIN_BUTTONS)
ALL_BUTTONS.update(CAR_CONTROL_BUTTONS)
ALL_BUTTONS.update(LIGHT_BUTTONS)
if __name__ == '__main__':
    print(MAIN_BUTTONS["主页图标"].values())
    print(type(MAIN_BUTTONS["主页图标"].values()))
