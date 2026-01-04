import subprocess,threading, queue
from PIL import Image
import numpy as np
import sys
from airtest.core.api import *
from airtest.core.error import AirtestError, TargetNotFoundError
import time
import logging
from pathlib import Path
from typing import Dict, Optional, List, Tuple
import uiautomator2 as u2  # 导入uiautomator2
import requests


#屏幕    1920×1080
#self.div(textContains='自适应').exists

dir = '.'
online = True
if __name__ == '__main__':
    online = False

if not Path(f'{dir}/res/tpl1756187791864.png').exists():
    dir = 'module/main_screen'



msg_queue = queue.Queue()
task_flag = True
def http_post(url, desc, json_data=None):
    try:
        r = requests.post(url, json=json_data, timeout=10)
        r.raise_for_status()
        print(f"{desc} -> {r.json()}")
        return True, r.json()
    except Exception as e:
        print(f"{desc} 异常: {e}", "ERROR")
        return False, str(e)
def control_adb(IP:str,switch: bool = True):
    logger.info(f"http://{IP}:5000/api/adb")
    return http_post(f"http://{IP}:5000/api/adb", "ADB 控制", {"switch": switch})


jian_pan_dict = {
    'q': (444, 624), 'w': (594, 624), 'e': (744, 624), 'r': (894, 624), 't': (1044, 624), 'y': (1194, 624), 'u': (1344, 624), 'i': (1494, 624),'o': (1644, 624),'p': (1794, 624),
    'a': (517, 716), 's': (667, 716), 'd': (817, 716), 'f': (967, 716), 'g': (1117, 716), 'h': (1267, 716), 'j': (1417, 716), 'k': (1567, 716), 'l': (1717, 716),
    'z': (671, 800), 'x': (821, 800), 'c': (971, 800), 'v': (1121, 800), 'b': (1271, 800), 'n': (1421, 800), 'm': (1571, 800),
}
class ColoredFormatter(logging.Formatter):
    """自定义带颜色的日志格式化器"""
    COLOR_CODES = {
        "DEBUG": "\033[36m",    # 青色
        "INFO": "\033[32m",     # 绿色
        "WARNING": "\033[33m",  # 黄色
        "ERROR": "\033[31m",    # 红色
        "CRITICAL": "\033[1;31m" # 红色加粗
    }
    RESET_CODE = "\033[0m"    # 重置颜色

    def format(self, record):
        color = self.COLOR_CODES.get(record.levelname, "")
        record.msg = f"{color}{record.msg}{self.RESET_CODE}"
        return super().format(record)


def setup_unified_logger() -> logging.Logger:
    """
    统一配置日志系统：
    1. 处理自定义日志器（airtest_automation）
    2. 处理Airtest原生日志器（airtest）
    3. 确保所有日志使用相同的格式和处理器
    """
    # 创建通用的控制台处理器和文件处理器
    console_handler = logging.StreamHandler()
    console_formatter = ColoredFormatter(
        fmt="%(asctime)s [%(levelname)s] %(filename)s-%(lineno)d行 %(message)s",
        datefmt="%H:%M:%S",
    )
    console_handler.setFormatter(console_formatter)
    console_handler.setLevel(logging.INFO)
    #日志存储
    # log_dir = Path("logs")
    # log_dir.mkdir(exist_ok=True)
    # file_handler = logging.FileHandler(log_dir / f"automation_{time.strftime('%Y%m%d')}.log", encoding="utf-8")
    # file_formatter = logging.Formatter(
    #     fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",  # 增加日志器名称区分
    #     datefmt="%Y-%m-%d %H:%M:%S",
    # )
    # file_handler.setFormatter(file_formatter)
    # file_handler.setLevel(logging.DEBUG)

    # 配置自定义日志器（airtest_automation）
    custom_logger = logging.getLogger("airtest_automation")
    custom_logger.setLevel(logging.DEBUG)
    custom_logger.handlers.clear()
    custom_logger.addHandler(console_handler)
    # 日志存储
    #custom_logger.addHandler(file_handler)
    custom_logger.propagate = False  # 防止日志扩散到root logger

    # 配置Airtest原生日志器（airtest）
    airtest_logger = logging.getLogger("airtest")
    airtest_logger.setLevel(logging.INFO)  # 可根据需要调整Airtest日志级别
    airtest_logger.handlers.clear()
    airtest_logger.addHandler(console_handler)
    # 日志存储
    #airtest_logger.addHandler(file_handler)
    airtest_logger.propagate = False

    # 配置uiautomator2日志器（如果需要）
    u2_logger = logging.getLogger("uiautomator2")
    u2_logger.setLevel(logging.WARNING)  # uiautomator2日志级别设为WARNING减少冗余
    u2_logger.handlers.clear()
    u2_logger.addHandler(console_handler)
    #u2_logger.addHandler(file_handler)
    u2_logger.propagate = False
    return custom_logger


# 初始化统一日志器
logger = setup_unified_logger()
def get_logger():
    global logger
    return logger

# 1. 集中配置：所有按键的模板信息
# 键：按键名称（如"加油口"）；值：字典（模板路径、匹配阈值、可选备注）
BUTTON_CONFIG: Dict[str, Dict[str, any]] = {
    "主界面": {
        "template_path": Path(f"{dir}/res/tpl1756174121381.png"),
        "threshold": 0.5,
        "remark": "主界面按钮"
    },
    "访客模式": {
        "template_path": Path(f"{dir}/res/tpl1757475045916.png"),
        "threshold": 0.98,
        
    },
    "挂断": {
        "template_path": Path(f"{dir}/res/tpl1757494562689.png"),
        "threshold": 0.98,
        
    },
    "进入电话": {
        "template_path": Path(f"{dir}/res/tpl1757494586292.png"),
        "threshold": 0.98,
        
    },
    "车门锁开": {
        "template_path": Path(f"{dir}/res/tpl1756867151466.png"),
        "threshold": 0.98,
        
    },
    "车门锁关": {
        "template_path": Path(f"{dir}/res/tpl1756867165068.png"),
        "threshold": 0.98,
        
    },
    "后视镜折叠": {
        "template_path": Path(f"{dir}/res/tpl1756867234315.png"),
        "threshold": 0.98,
        
    },
    "后视镜展开": {
        "template_path": Path(f"{dir}/res/tpl1756867215823.png"),
        "threshold": 0.98,
        
    },
    "座椅": {
        "template_path": Path(f"{dir}/res/tpl1756261060001.png"),
        "threshold": 0.6,
        "remark": "座椅按钮"
    },
    "后雾灯开": {
        "template_path": Path(f"{dir}/res/tpl1756711121475.png"),
        "threshold": 0.98,
        
    },
    "后雾灯关": {
        "template_path": Path(f"{dir}/res/tpl1756711140225.png"),
        "threshold": 0.98,
        
    },
    "近光灯开": {
        "template_path": Path(f"{dir}/res/tpl1757311155682.png"),
        "threshold": 0.98,
        
    },
    "近光灯关": {
        "template_path": Path(f"{dir}/res/tpl1757311165844.png"),
        "threshold": 0.98,
        
    },
    "主驾座椅加热": {
        "template_path": Path(f"{dir}/res/tpl1756261097159.png"),
        "threshold": 0.95,
        "remark": "主驾座椅加热"
    },
    "主驾座椅加热3档": {
        "template_path": Path(f"{dir}/res/tpl1756261123930.png"),
        "threshold": 0.99,
        "remark": "主驾座椅加热温度3档"
    },
    "主驾座椅加热2档": {
        "template_path": Path(f"{dir}/res/tpl1756269815228.png"),
        "threshold": 0.99,
        "remark": "主驾座椅加热温度2档"
    },
    "主驾座椅加热1档": {
        "template_path": Path(f"{dir}/res/tpl1756269828789.png"),
        "threshold": 0.99,
        "remark": "主驾座椅加热温度1档"
    },
    "副驾座椅加热": {
        "template_path": Path(f"{dir}/res/tpl1756261153652.png"),
        "threshold": 0.95,
        "remark": "副驾座椅加热"
    },
    "方向盘加热": {
        "template_path": Path(f"{dir}/res/tpl1756261833156.png"),
        "threshold": 0.9,
        "remark": "方向盘加热"
    },
    #座椅通风
    "主驾座椅通风": {
        "template_path": Path(f"{dir}/res/tpl1756262549217.png"),
        "threshold": 1,
        "remark": "主驾座椅通风"
    },
    "主驾座椅通风3档": {
        "template_path": Path(f"{dir}/res/tpl1756262595447.png"),
        "threshold": 0.99,
        "remark": "主驾座椅通风3档"
    },
    "主驾座椅通风2档": {
        "template_path": Path(f"{dir}/res/tpl1756262634494.png"),
        "threshold": 0.99,
        "remark": "主驾座椅通风2档"
    },
    "主驾座椅通风1档": {
        "template_path": Path(f"{dir}/res/tpl1756262639971.png"),
        "threshold": 0.99,
        "remark": "主驾座椅通风1档"
    },
    "副驾座椅通风": {
        "template_path": Path(f"{dir}/res/tpl1756262537060.png"),
        "threshold": 1,
        "remark": "副驾座椅通风"
    },
    "副驾座椅通风3档": {
        "template_path": Path(f"{dir}/res/tpl1756262582330.png"),
        "threshold": 0.99,
        "remark": "副驾座椅通风3档"
    },
    "副驾座椅通风2档": {
        "template_path": Path(f"{dir}/res/tpl1756262614289.png"),
        "threshold": 0.99,
        "remark": "副驾座椅通风2档"
    },
    "副驾座椅通风1档": {
        "template_path": Path(f"{dir}/res/tpl1756262622527.png"),
        "threshold": 0.99,
        "remark": "副驾座椅通风1档"
    },
    "设置": {
        "template_path": Path(f"{dir}/res/tpl1756187791864.png"),
        "threshold": 0.9,
        "remark": "设置按键"
    },
    "空调": {
        "template_path": Path(f"{dir}/res/tpl1756268066455.png"),
        "threshold": 0.6,
        "remark": "空调"
    },
    "": {
        "template_path": Path(f"{dir}/res/tpl1756281316637.png"),
        "threshold": 0.99,
        "remark": "Bug:空调自动模式开 和 空调自动模式关 被识别为同一个"
    },
    "空调自动模式关": {
        "template_path": Path(f"{dir}/res/tpl1756281341962.png"),
        "threshold": 0.99,
        "remark": "Bug:空调自动模式开 和 空调自动模式关 被识别为同一个"
    },
    "空调自动模式关2": {
        "template_path": Path(f"{dir}/res/tpl1757387614090.png"),
        "threshold": 0.95,
        
    },
    "空调A/C模式开": {
        "template_path": Path(f"{dir}/res/tpl1756281329872.png"),
        "threshold": 0.999,

    },
    "空调A/C模式关": {
        "template_path": Path(f"{dir}/res/tpl1756281363133.png"),
        "threshold": 0.999,

    },
    "制热Max开": {
        "template_path": Path(f"{dir}/res/tpl1756268112220.png"),
        "threshold": 0.999,

    },
    "制热Max关": {
        "template_path": Path(f"{dir}/res/tpl1756281373273.png"),
        "threshold": 0.999,

    },
    "制冷Max开": {
        "template_path": Path(f"{dir}/res/tpl1756268121904.png"),
        "threshold": 0.999,

    },
    "制冷Max关": {
        "template_path": Path(f"{dir}/res/tpl1761537110844.png"),
        "threshold": 0.999,
    },
    "热点图标": {
        "template_path": Path(f"{dir}/res/tpl1761795446130.png"),
        "threshold": 0.999,
    },
    "后除霜开": {
        "template_path": Path(f"{dir}/res/tpl1761537066764.png"),
        "threshold": 0.999,
    },
    "后除霜关": {
        "template_path": Path(f"{dir}/res/tpl1761537081095.png"),
        "threshold": 0.999,
    },
    "后排空调开": {
        "template_path": Path(f"{dir}/res/tpl1761537038828.png"),
        "threshold": 0.999,
    },
    "后排空调关": {
        "template_path": Path(f"{dir}/res/tpl1761537131419.png"),
        "threshold": 0.999,
    },
    "温度同步开": {
        "template_path": Path(f"{dir}/res/tpl1761537030557.png"),
        "threshold": 0.999,
    },
    "温度同步关": {
        "template_path": Path(f"{dir}/res/tpl1761537136984.png"),
        "threshold": 0.999,
    },
    "空调打开": {
        "template_path": Path(f"{dir}/res/tpl1756275838416.png"),
        "threshold": 0.98,
        "remark": "开空调"
    },
    "空调关闭": {
        "template_path": Path(f"{dir}/res/tpl1756275895767.png"),
        "threshold": 0.98,
        "remark": "开空调"
    },
    "远离闭锁开": {
        "template_path": Path(f"{dir}/res/tpl1756870164196.png"),
        "threshold": 0.99,
        "remark": "远离闭锁开"
    },
    "远离闭锁关": {
        "template_path": Path(f"{dir}/res/tpl1756344300045.png"),
        "threshold": 0.99,
        "remark": "远离闭锁关"
    },
    "近车自动解锁开": {
        "template_path": Path(f"{dir}/res/tpl1756872793437.png"),
        "threshold": 0.99,
        
    },
    "近车自动解锁关": {
        "template_path": Path(f"{dir}/res/tpl1756872774508.png"),
        "threshold": 0.99,
        
    },
    "主驾解锁保护开": {
        "template_path": Path(f"{dir}/res/tpl1756870130372.png"),
        "threshold": 0.99,
        
    },
    "主驾解锁保护关": {
        "template_path": Path(f"{dir}/res/tpl1756870120292.png"),
        "threshold": 0.99,
        
    },
    "上锁自动关闭车窗开": {
        "template_path": Path(f"{dir}/res/tpl1756870010509.png"),
        "threshold": 0.98,
        
    },
    "上锁自动关闭车窗关": {
        "template_path": Path(f"{dir}/res/tpl1756870067417.png"),
        "threshold": 0.98,
        
    },
    "车窗": {
        "template_path": Path(f"{dir}/res/tpl1757919565172.png"),
        "threshold": 0.98,
    },
    "上锁自动关闭遮阳帘开": {
        "template_path": Path(f"{dir}/res/tpl1756870108445.png"),
        "threshold": 0.98,
    },
    "上锁自动关闭遮阳帘关": {
        "template_path": Path(f"{dir}/res/tpl1756877052902.png"),
        "threshold": 0.98,
    },
    "开启按键": {
        "template_path": Path(f"{dir}/res/tpl1756344311079.png"),
        "threshold": 0.99,
        "remark": "开启按键"
    },
    "红开启按键": {
        "template_path": Path(f"{dir}/res/tpl1757485652407.png"),
        "threshold": 0.99,
        "remark": "开启按键"
    },
    "空调外循环": {
        "template_path": Path(f"{dir}/res/tpl1756348078723.png"),
        "threshold": 0.95,
        
    },
    "空调内循环": {
        "template_path": Path(f"{dir}/res/tpl1756348096940.png"),
        "threshold": 0.95,
        
    },
    "空调自动循环": {
        "template_path": Path(f"{dir}/res/tpl1756348086243.png"),
        "threshold": 0.95,
        
    },
    "空调吹脸开": {
        "template_path": Path(f"{dir}/res/tpl1761197815122.png"),
        "threshold": 0.97,

    },
    "空调吹脸关": {
        "template_path": Path(f"{dir}/res/tpl1761197758933.png"),
        "threshold": 0.99,

    },
    "空调吹脚开": {
        "template_path": Path(f"{dir}/res/tpl1761197805963.png"),
        "threshold": 0.97,

    },
    "空调吹脚关": {
        "template_path": Path(f"{dir}/res/tpl1761197783925.png"),
        "threshold": 0.97,

    },
    "空调吹窗开": {
        "template_path": Path(f"{dir}/res/tpl1761197801034.png"),
        "threshold": 0.97,

    },
    "空调吹窗关": {
        "template_path": Path(f"{dir}/res/tpl1761197795095.png"),
        "threshold": 0.97,

    },
    "下电": {
        "template_path": Path(f"{dir}/res/tpl1756359520061.png"),
        "threshold": 0.95,
        
    },
    "99%": {
        "template_path": Path(f"{dir}/res/tpl1756445207873.png"),
        "threshold": 0.99,
        
    },
    "100%": {
        "template_path": Path(f"{dir}/res/tpl1756445404839.png"),
        "threshold": 0.99,
        
    },
    "系统": {
        "template_path": Path(f"{dir}/res/tpl1756446488361.png"),
        "threshold": 0.95,
        
    },
    "洗车模式": {
        "template_path": Path(f"{dir}/res/tpl1756447190415.png"),
        "threshold": 0.99,
        
    },
    "退出": {
        "template_path": Path(f"{dir}/res/tpl1756447237659.png"),
        "threshold": 0.95,
        
    },
    "拖车模式开": {
        "template_path": Path(f"{dir}/res/tpl1756448484228.png"),
        "threshold": 0.99,
        
    },
    "拖车模式关": {
        "template_path": Path(f"{dir}/res/tpl1758083205308.png"),
        "threshold": 0.99,
        
    },
    "电子手刹开": {
        "template_path": Path(f"{dir}/res/tpl1758075576432.png"),
        "threshold": 0.99,
        
    },
    "电子手刹关": {
        "template_path": Path(f"{dir}/res/tpl1758075542864.png"),
        "threshold": 0.99,
        
    },
    "英里": {
        "template_path": Path(f"{dir}/res/tpl1763107575073.png"),
        "threshold": 0.99,

    },
    "公里": {
        "template_path": Path(f"{dir}/res/tpl1763107584075.png"),
        "threshold": 0.99,

    },
    "路面辅助模式": {
        "template_path": Path(f"{dir}/res/tpl1756791220656.png"),
        "threshold": 0.8,
        
    },
    "湿滑模式开": {
        "template_path": Path(f"{dir}/res/tpl1756791298280.png"),
        "threshold": 0.99,
        
    },
    "湿滑模式关": {
        "template_path": Path(f"{dir}/res/tpl1756791315033.png"),
        "threshold": 0.99,
        
    },
    "雪地模式开": {
        "template_path": Path(f"{dir}/res/tpl1756791285107.png"),
        "threshold": 0.98,
        
    },
    "雪地模式关": {
        "template_path": Path(f"{dir}/res/tpl1756791256976.png"),
        "threshold": 0.98,
        
    },
    "疲劳监测开": {
        "template_path": Path(f"{dir}/res/tpl1758083951452.png"),
        "threshold": 0.99,
        
    },
    "疲劳监测关": {
        "template_path": Path(f"{dir}/res/tpl1758083968928.png"),
        "threshold": 0.99,
        
    },
    "分神监测开": {
        "template_path": Path(f"{dir}/res/tpl1758083958099.png"),
        "threshold": 0.99,
        
    },
    "分神监测关": {
        "template_path": Path(f"{dir}/res/tpl1758083975648.png"),
        "threshold": 0.99,
        
    },
    "雨刮维修模式开": {
        "template_path": Path(f"{dir}/res/tpl1758086846067.png"),
        "threshold": 0.99,
        
    },
    "雨刮维修模式关": {
        "template_path": Path(f"{dir}/res/tpl1758086831237.png"),
        "threshold": 0.99,
        
    },
    "默认节能驾驶模式开": {
        "template_path": Path(f"{dir}/res/tpl1758086851047.png"),
        "threshold": 0.99,
        
    },
    "默认节能驾驶模式关": {
        "template_path": Path(f"{dir}/res/tpl1758086825023.png"),
        "threshold": 0.99,
        
    },
    "驾驶": {
        "template_path": Path(f"{dir}/res/tpl1756448618607.png"),
        "threshold": 0.99,
    },
    "单曲循环": {
        "template_path": Path(f"{dir}/res/tpl1761635976676.png"),
        "threshold": 0.99,
    },
    "车身稳定性系统关": {
        "template_path": Path(f"{dir}/res/tpl1757473536957.png"),
        "threshold": 0.99,
        
    },
    "车身稳定性系统开": {
        "template_path": Path(f"{dir}/res/tpl1762762423113.pn"),
        "threshold": 0.99,
    },
    "节能模式关": {
        "template_path": Path(f"{dir}/res/tpl1756449870324.png"),
        "threshold": 0.99,
        
    },
    "节能模式开": {
        "template_path": Path(f"{dir}/res/tpl1756449858975.png"),
        "threshold": 0.99,
        
    },
    "舒适模式关": {
        "template_path": Path(f"{dir}/res/tpl1756784008270.png"),
        "threshold": 0.99,
        
    },
    "舒适模式开": {
        "template_path": Path(f"{dir}/res/tpl1756783965966.png"),
        "threshold": 0.99,
        
    },
    "运动模式关": {
        "template_path": Path(f"{dir}/res/tpl1756783974748.png"),
        "threshold": 0.99,
        
    },
    "运动模式开": {
        "template_path": Path(f"{dir}/res/tpl1756784017501.png"),
        "threshold": 0.99,
        
    },
    "个性化模式关": {
        "template_path": Path(f"{dir}/res/tpl1756784041359.png"),
        "threshold": 0.99,
        
    },
    "个性化模式开": {
        "template_path": Path(f"{dir}/res/tpl1756783992812.png"),
        "threshold": 0.99,
        
    },
    "车灯控制": {
        "template_path": Path(f"{dir}/res/tpl1756457688859.png"),
        "threshold": 0.98,
    },
    "收音机": {
        "template_path": Path(f"{dir}/res/tpl1756693363822.png"),
        "threshold": 0.98,
        
    },
    "收音机2": {
        "template_path": Path(f"{dir}/res/tpl1757063328415.png"),
        "threshold": 0.98,
        
    },
    "USB 音乐": {
        "template_path": Path(f"{dir}/res/tpl1761023818525.png"),
        "threshold": 0.98,
        
    },
    "蓝牙音乐": {
        "template_path": Path(f"{dir}/res/tpl1761024169785.png"),
        "threshold": 0.98,
        
    },
    "华为音乐": {
        "template_path": Path(f"{dir}/res/tpl1761024139895.png"),
        "threshold": 0.98,
    },
    "上一曲": {
        "template_path": Path(f"{dir}/res/tpl1756693325444.png"),
        "threshold": 0.8,
    },
    "下一曲": {
        "template_path": Path(f"{dir}/res/tpl1756693319270.png"),
        "threshold": 0.8,
        
    },
    "位置灯开": {
        "template_path": Path(f"{dir}/res/tpl1756697967846.png"),
        "threshold": 0.98,
        
    },
    "位置灯关": {
        "template_path": Path(f"{dir}/res/tpl1756697975224.png"),
        "threshold": 0.98,
        
    },
    "近灯光照射距离": {
        "template_path": Path(f"{dir}/res/tpl1756712977563.png"),
        "threshold": 0.98,
        
    },
    "大灯延时关闭": {
        "template_path": Path(f"{dir}/res/tpl1756715431988.png"),
        "threshold": 0.98,
        
    },
    "大灯延时关": {
        "template_path": Path(f"{dir}/res/tpl1764313190430.png"),
        "threshold": 0.98,
    },
    "大灯延时15秒": {
        "template_path": Path(f"{dir}/res/tpl1764313177643.png"),
        "threshold": 0.98,
    },
    "大灯延时30秒": {
        "template_path": Path(f"{dir}/res/tpl1764313181616.png"),
        "threshold": 0.98,
    },
    "大灯延时60秒": {
        "template_path": Path(f"{dir}/res/tpl1764313186220.png"),
        "threshold": 0.98,
    },
    "秒": {
        "template_path": Path(f"{dir}/res/tpl1756716298004.png"),
        "threshold": 0.98,
        
    },
    "开始": {
        "template_path": Path(f"{dir}/res/tpl1756781420022.png"),
        "threshold": 0.9,
        
    },
    "暂停": {
        "template_path": Path(f"{dir}/res/tpl1756781388165.png"),
        "threshold": 0.9,
        
    },
    "后视镜倒车自动下翻开": {
        "template_path": Path(f"{dir}/res/tpl1756889342229.png"),
        "threshold": 0.97,
        
    },
    "后视镜倒车自动下翻关": {
        "template_path": Path(f"{dir}/res/tpl1756889349685.png"),
        "threshold": 0.97,
        
    },
    "后视镜锁车自动折叠开": {
        "template_path": Path(f"{dir}/res/tpl1756889357574.png"),
        "threshold": 0.97,
        
    },
    "后视镜锁车自动折叠关": {
        "template_path": Path(f"{dir}/res/tpl1756889366158.png"),
        "threshold": 0.97,
        
    },
    "进入收音机？": {
        "template_path": Path(f"{dir}/res/tpl1756885873490.png"),
        "threshold": 0.98,
        
    },
    "智能泊车辅助": {
        "template_path": Path(f"{dir}/res/tpl1756966659349.png"),
        "threshold": 0.98,
        
    },
    "360全景环视": {
        "template_path": Path(f"{dir}/res/tpl1756966667727.png"),
        "threshold": 0.98,
        
    },
    "切换仪表显示主题": {
        "template_path": Path(f"{dir}/res/tpl1756966672001.png"),
        "threshold": 0.98,
        
    },
    "切换多媒体音源": {
        "template_path": Path(f"{dir}/res/tpl1756966678534.png"),
        "threshold": 0.98,
        
    },
    "拍照": {
        "template_path": Path(f"{dir}/res/tpl1756966686203.png"),
        "threshold": 0.98,
        
    },
    "抓拍录像": {
        "template_path": Path(f"{dir}/res/tpl1756966697935.png"),
        "threshold": 0.98,
        
    },
    "低速提示音开关": {
        "template_path": Path(f"{dir}/res/tpl1756966708399.png"),
        "threshold": 0.98,
        
    },
    "森林关": {
        "template_path": Path(f"{dir}/res/tpl1762927134491.png"),
        "threshold": 0.99,

    },
    "海洋关": {
        "template_path": Path(f"{dir}/res/tpl1762927118705.png"),
        "threshold": 0.99,

    },
    "星辰关": {
        "template_path": Path(f"{dir}/res/tpl1762927125231.png"),
        "threshold": 0.99,

    },
    "无": {
        "template_path": Path(f"{dir}/res/tpl1756966717604.png"),
        "threshold": 0.98,
        
    },
    "前除霜开": {
        "template_path": Path(f"{dir}/res/tpl1760153340871.png"),
        "threshold": 0.99,
        
    },
    "前除霜关": {
        "template_path": Path(f"{dir}/res/tpl1760004370215.png"),
        "threshold": 0.99,
        
    },
    "智能泊车辅助-": {
        "template_path": Path(f"{dir}/res/tpl1756969283685.png"),
        "threshold": 0.98,
        
    },
    "360全景环视-": {
        "template_path": Path(f"{dir}/res/tpl1756969288569.png"),
        "threshold": 0.98,
        
    },
    "切换仪表显示主题-": {
        "template_path": Path(f"{dir}/res/tpl1756969293117.png"),
        "threshold": 0.98,
        
    },
    "切换多媒体音源-": {
        "template_path": Path(f"{dir}/res/tpl1756969298918.png"),
        "threshold": 0.98,
        
    },
    "拍照-": {
        "template_path": Path(f"{dir}/res/tpl1756969303574.png"),
        "threshold": 0.98,
        
    },
    "抓拍录像-": {
        "template_path": Path(f"{dir}/res/tpl1756969308968.png"),
        "threshold": 0.98,
        
    },
    "低速提示音开关-": {
        "template_path": Path(f"{dir}/res/tpl1756969313565.png"),
        "threshold": 0.98,
        
    },
    "无-": {
        "template_path": Path(f"{dir}/res/tpl1756969319018.png"),
        "threshold": 0.98,
        
    },
    "极光": {
        "template_path": Path(f"{dir}/res/tpl1756977700130.png"),
        "threshold": 0.98,
        
    },
    "篝火": {
        "template_path": Path(f"{dir}/res/tpl1756977704549.png"),
        "threshold": 0.98,
        
    },
    "晨曦": {
        "template_path": Path(f"{dir}/res/tpl1756977709973.png"),
        "threshold": 0.98,
        
    },
    "月影": {
        "template_path": Path(f"{dir}/res/tpl1756977717225.png"),
        "threshold": 0.98,
        
    },
    "氛围灯开": {
        "template_path": Path(f"{dir}/res/tpl1757037837004.png"),
        "threshold": 0.98,
        
    },
    "氛围灯关": {
        "template_path": Path(f"{dir}/res/tpl1757037850748.png"),
        "threshold": 0.98,
        
    },
    "收藏": {
        "template_path": Path(f"{dir}/res/tpl1757041857337.png"),
        "threshold": 0.99,
        
    },
    "取消收藏": {
        "template_path": Path(f"{dir}/res/tpl1757041904485.png"),
        "threshold": 0.99,
        
    },
    "音乐暂停": {
        "template_path": Path(f"{dir}/res/tpl1761638760378.png"),
        "threshold": 0.99,

    },
    "音乐播放": {
        "template_path": Path(f"{dir}/res/tpl1761638772201.png"),
        "threshold": 0.99,

    },
    "音乐收藏": {
        "template_path": Path(f"{dir}/res/tpl1761640673584.png"),
        "threshold": 0.99,

    },
    "音乐取消收藏": {
        "template_path": Path(f"{dir}/res/tpl1761640681914.png"),
        "threshold": 0.99,

    },
    "华为视频": {
        "template_path": Path(f"{dir}/res/tpl1757041930656.png"),
        "threshold": 0.98,
        
    },
    "音量0": {
        "template_path": Path(f"{dir}/res/tpl1757046313612.png"),
        "threshold": 0.95,
        
    },
    "音量100": {
        "template_path": Path(f"{dir}/res/tpl1757046340215.png"),
        "threshold": 0.95,
        
    },
    "音量": {
        "template_path": Path(f"{dir}/res/tpl1757054145848.png"),
        "threshold": 0.95,
        
    },
    "是否播放": {
        "template_path": Path(f"{dir}/res/tpl1757047008984.png"),
        "threshold": 0.95,
        
    },
    "VIP": {
        "template_path": Path(f"{dir}/res/tpl1757049386673.png"),
        "threshold": 0.95,
        
    },
    "视频暂停": {
        "template_path": Path(f"{dir}/res/tpl1757050188146.png"),
        "threshold": 0.95,
        
    },
    "视频播放": {
        "template_path": Path(f"{dir}/res/tpl1757050197558.png"),
        "threshold": 0.95,
        
    },
    "广播切回": {
        "template_path": Path(f"{dir}/res/tpl1757054819024.png"),
        "threshold": 0.95,
        
    },

    "远光灯智能调节开": {
        "template_path": Path(f"{dir}/res/tpl1757308846026.png"),
        "threshold": 0.95,
        
    },
    "远光灯智能调节关": {
        "template_path": Path(f"{dir}/res/tpl1757308827085.png"),
        "threshold": 0.95,
        
    },
    "照明灯自动开启开": {
        "template_path": Path(f"{dir}/res/tpl1757307318345.png"),
        "threshold": 0.95,
        
    },
    "照明灯自动开启关": {
        "template_path": Path(f"{dir}/res/tpl1757307328419.png"),
        "threshold": 0.95,
        
    },
    "主驾车门开": {
        "template_path": Path(f"{dir}/res/tpl1762143562715.png"),
        "threshold": 0.98,

    },
    "主驾车门关": {
        "template_path": Path(f"{dir}/res/tpl1762143288389.png"),
        "threshold": 0.98,

    },
    "车模": {
        "template_path": Path(f"{dir}/res/tpl1762748678653.png"),
        "threshold": 0.98,

    },
    "车模后视镜折叠": {
        "template_path": Path(f"{dir}/res/tpl1762828720662.png"),
        "threshold": 0.98,

    },
    "车模后视镜展开": {
        "template_path": Path(f"{dir}/res/tpl1762828708819.png"),
        "threshold": 0.98,

    },
    "车模充电口关闭": {
        "template_path": Path(f"{dir}/res/tpl1762828748020.png"),
        "threshold": 0.9,

    },
    "左后车门关": {
        "template_path": Path(f"{dir}/res/tpl1762147741300.png"),
        "threshold": 0.98,

    },
    "左后车门开": {
        "template_path": Path(f"{dir}/res/tpl1762147854064.png"),
        "threshold": 0.98,

    },
    "副驾车门开": {
        "template_path": Path(f"{dir}/res/tpl1762146734031.png"),
        "threshold": 0.98,

    },
    "副驾车门关": {
        "template_path": Path(f"{dir}/res/tpl1762147107224.png"),
        "threshold": 0.98,

    },

    "右后车门开": {
        "template_path": Path(f"{dir}/res/tpl1762148005520.png"),
        "threshold": 0.98,

    },
    "右后车门关": {
        "template_path": Path(f"{dir}/res/tpl1762147963125.png"),
        "threshold": 0.98,

    },

    "场景灯效开": {
        "template_path": Path(f"{dir}/res/tpl1757307348284.png"),
        "threshold": 0.98,
        
    },
    "场景灯效关": {
        "template_path": Path(f"{dir}/res/tpl1757307338122.png"),
        "threshold": 0.98,
        
    },
    "应用与服务": {
        "template_path": Path(f"{dir}/res/tpl1756187785275.png"),
        "threshold": 0.9,
        
    },
    "超级省电模式开": {
        "template_path": Path(f"{dir}/res/tpl1757484954095.png"),
        "threshold": 0.98,
        
    },
    "超级省电模式关": {
        "template_path": Path(f"{dir}/res/tpl1757485845773.png"),
        "threshold": 0.98,
        
    },
    "超级省电模式检查": {
        "template_path": Path(f"{dir}/res/tpl1757485745155.png"),
        "threshold": 0.98,
        
    },
    "电话自动开": {
        "template_path": Path(f"{dir}/res/tpl1757562870789.png"),
        "threshold": 0.99,
        
    },
    "电话自动关": {
        "template_path": Path(f"{dir}/res/tpl1757562918757.png"),
        "threshold": 0.99,
    },
    "中国移动开": {
        "template_path": Path(f"{dir}/res/tpl1757562903761.png"),
        "threshold": 0.99,
        
    },
    "中国移动关": {
        "template_path": Path(f"{dir}/res/tpl1757562881169.png"),
        "threshold": 0.99,
        
    },
    "中国电信开": {
        "template_path": Path(f"{dir}/res/tpl1757562888238.png"),
        "threshold": 0.99,
        
    },
    "中国电信关": {
        "template_path": Path(f"{dir}/res/tpl1757562913261.png"),
        "threshold": 0.99,
        
    },
    "断高压开": {
        "template_path": Path(f"{dir}/res/tpl1757576027072.png"),
        "threshold": 0.99,
        
    },
    "断高压关": {
        "template_path": Path(f"{dir}/res/tpl1757576056709.png"),
        "threshold": 0.99,
        
    },
    "上锁提示开": {
        "template_path": Path(f"{dir}/res/tpl1761727716451.png"),
        "threshold": 0.99,

    },
    "上锁提示关": {
        "template_path": Path(f"{dir}/res/tpl1761727681787.png"),
        "threshold": 0.99,

    },
    "GPS反馈": {
        "template_path": Path(f"{dir}/res/tpl1757582209748.png"),
        "threshold": 0.99,
        
    },
    "减速缓行开": {
        "template_path": Path(f"{dir}/res/tpl1757662093847.png"),
        "threshold": 0.99,
        
    },
    "减速缓行关": {
        "template_path": Path(f"{dir}/res/tpl1757662100963.png"),
        "threshold": 0.99,
        
    },
    "制动回收标准": {
        "template_path": Path(f"{dir}/res/tpl1757667544298.png"),
        "threshold": 0.99,
        
    },
    "制动回收高": {
        "template_path": Path(f"{dir}/res/tpl1757667520704.png"),
        "threshold": 0.99,
        
    },
    "维修模式开": {
        "template_path": Path(f"{dir}/res/tpl1757668765881.png"),
        "threshold": 0.99,
        
    },
    "维修模式关": {
        "template_path": Path(f"{dir}/res/tpl1757668745352.png"),
        "threshold": 0.99,
        
    },
    "车内电源延时下电开": {
        "template_path": Path(f"{dir}/res/tpl1757901005261.png"),
        "threshold": 0.99,
        
    },
    "车内电源延时下电关": {
        "template_path": Path(f"{dir}/res/tpl1757901036000.png"),
        "threshold": 0.99,
        
    },
    "离车不下电开": {
        "template_path": Path(f"{dir}/res/tpl1757901016152.png"),
        "threshold": 0.99,
        
    },
    "离车不下电关": {
        "template_path": Path(f"{dir}/res/tpl1757901046907.png"),
        "threshold": 0.99,
        
    },
    "中控自动亮度开": {
        "template_path": Path(f"{dir}/res/tpl1758163014111.png"),
        "threshold": 0.99,
        
    },
    "中控自动亮度关": {
        "template_path": Path(f"{dir}/res/tpl1758163023949.png"),
        "threshold": 0.99,
        
    },
    "仪表盘自动亮度开": {
        "template_path": Path(f"{dir}/res/tpl1758163030486.png"),
        "threshold": 0.99,
        
    },
    "仪表盘自动亮度关": {
        "template_path": Path(f"{dir}/res/tpl1758163049550.png"),
        "threshold": 0.99,
        
    },
    "蓝牙开": {
        "template_path": Path(f"{dir}/res/tpl1758166549193.png"),
        "threshold": 0.99,
        
    },
    "蓝牙关": {
        "template_path": Path(f"{dir}/res/tpl1758166555310.png"),
        "threshold": 0.99,
        
    },
    "热点开": {
        "template_path": Path(f"{dir}/res/tpl1758166568554.png"),
        "threshold": 0.99,
        
    },
    "热点关": {
        "template_path": Path(f"{dir}/res/tpl1758166562904.png"),
        "threshold": 0.99,
        
    },
    "WLAN开": {
        "template_path": Path(f"{dir}/res/tpl1758166575193.png"),
        "threshold": 0.99,
        
    },
    "WLAN关": {
        "template_path": Path(f"{dir}/res/tpl1758166580640.png"),
        "threshold": 0.99,
        
    },
    "wifi已连": {
        "template_path": Path(f"{dir}/res/tpl1763000314890.png"),
        "threshold": 0.99,

    },
    "wifi未连": {
        "template_path": Path(f"{dir}/res/tpl1763000335246.png"),
        "threshold": 0.99,

    },
    "无线充电开": {
        "template_path": Path(f"{dir}/res/tpl1758166586334.png"),
        "threshold": 0.99,
        
    },
    "无线充电关": {
        "template_path": Path(f"{dir}/res/tpl1758166593170.png"),
        "threshold": 0.99,
        
    },
    "华为分享开": {
        "template_path": Path(f"{dir}/res/tpl1758166646403.png"),
        "threshold": 0.99,
        
    },
    "华为分享关": {
        "template_path": Path(f"{dir}/res/tpl1758166628508.png"),
        "threshold": 0.99,
        
    },
    "声浪模拟开": {
        "template_path": Path(f"{dir}/res/tpl1758176708552.png"),
        "threshold": 0.99,
        
    },
    "声浪模拟关": {
        "template_path": Path(f"{dir}/res/tpl1758176729879.png"),
        "threshold": 0.99,
        
    },
    "低速提示音开": {
        "template_path": Path(f"{dir}/res/tpl1758181589761.png"),
        "threshold": 0.99,
        
    },
    "低速提示音关": {
        "template_path": Path(f"{dir}/res/tpl1758181581596.png"),
        "threshold": 0.99,
        
    },
    "自动驻车开": {
        "template_path": Path(f"{dir}/res/tpl1762762407413.png"),
        "threshold": 0.99,
    },
    "自动驻车关": {
        "template_path": Path(f"{dir}/res/tpl1758181581596.png"),
        "threshold": 0.99,
    },
    "舒适制动开": {
        "template_path": Path(f"{dir}/res/tpl1762762423113.png"),
        "threshold": 0.99,
    },
    "舒适制动关": {
        "template_path": Path(f"{dir}/res/tpl1758181581596.png"),
        "threshold": 0.99,
    },
    "陡坡缓降开": {
        "template_path": Path(f"{dir}/res/tpl1762762442471.png"),
        "threshold": 0.99,
    },
    "陡坡缓降关": {
        "template_path": Path(f"{dir}/res/tpl1758181581596.png"),
        "threshold": 0.99,
    },
    "后座安全带提示音开": {
        "template_path": Path(f"{dir}/res/tpl1758181619211.png"),
        "threshold": 0.99,
        
    },
    "后座安全带提示音关": {
        "template_path": Path(f"{dir}/res/tpl1758181610666.png"),
        "threshold": 0.99,
        
    },
    "触摸提示音开": {
        "template_path": Path(f"{dir}/res/tpl1758181602671.png"),
        "threshold": 0.99,
        
    },
    "触摸提示音关": {
        "template_path": Path(f"{dir}/res/tpl1758181596494.png"),
        "threshold": 0.99,
        
    },
    "驻车通风开": {
        "template_path": Path(f"{dir}/res/tpl1760003062514.png"),
        "threshold": 0.99,
        
    },
    "驻车通风关": {
        "template_path": Path(f"{dir}/res/tpl1760003053616.png"),
        "threshold": 0.99,
        
    },
    "近光灯开图标": {
        "template_path": Path(f"{dir}/res/tpl1762752587373.png"),
        "threshold": 0.99,

    },
    "远光灯开图标": {
        "template_path": Path(f"{dir}/res/tpl1762754192678.png"),
        "threshold": 0.99,

    },
    "搜索": {
        "template_path": Path(f"{dir}/res/tpl1760945723872.png"),
        "threshold": 0.99,
        
    },
    "视频搜索": {
        "template_path": Path(f"{dir}/res/tpl1761556327981.png"),
        "threshold": 0.99,

    },
    "进行搜索": {
        "template_path": Path(f"{dir}/res/tpl1760945807559.png"),
        "threshold": 0.99,
        
    },
    "音量图标": {
        "template_path": Path(f"{dir}/res/tpl1761112853175.png"),
        "threshold": 0.98,

    },
    "倍速表": {
        "template_path": Path(f"{dir}/res/tpl1761285547392.png"),
        "threshold": 0.99,

    },
    "自适应": {
        "template_path": Path(f"{dir}/res/tpl1763350039439.png"),
        "threshold": 0.99,

    },
    "深色": {
        "template_path": Path(f"{dir}/res/tpl1763350047699.png"),
        "threshold": 0.99,

    },
    "深色模式切换成功": {
        "template_path": Path(f"{dir}/res/tpl1766546902594.png"),
        "threshold": 0.99,

    },
    "浅色": {
        "template_path": Path(f"{dir}/res/tpl1763350056195.png"),
        "threshold": 0.99,

    },
    "浅色模式切换成功": {
        "template_path": Path(f"{dir}/res/tpl1766546884240.png"),
        "threshold": 0.99,

    },
    "熊猫壁纸开": {
        "template_path": Path(f"{dir}/res/tpl1761725710169.png"),
        "threshold": 0.99,

    },
    "熊猫壁纸关": {
        "template_path": Path(f"{dir}/res/tpl1761725672794.png"),
        "threshold": 0.99,

    },
    "超级省电图标": {
        "template_path": Path(f"{dir}/res/tpl1761718728838.png"),
        "threshold": 0.99,

    },
    "胎压": {
        "template_path": Path(f"{dir}/res/tpl1762137597646.png"),
        "threshold": 0.70,

    },
    "超级省电图标_关闭": {
        "template_path": Path(f"{dir}/res/tpl1761720109121.png"),
        "threshold": 0.99,

    },
    "超级省电_驾驶模式不可调": {
        "template_path": Path(f"{dir}/res/tpl1761724270405.png"),
        "threshold": 0.99,

    },
    "维修模式_小图标": {
        "template_path": Path(f"{dir}/res/tpl1761809829968.png"),
        "threshold": 0.98,

    },
    "超级省电_取消": {
        "template_path": Path(f"{dir}/res/tpl1761805424397.png"),
        "threshold": 0.99,

    },
    "车门车窗部件检查_失败": {
        "template_path": Path(f"{dir}/res/tpl1761534917271.png"),
        "threshold": 0.98,

    },
    "前舱盖后备箱部件检查_失败": {
        "template_path": Path(f"{dir}/res/tpl1761535606124.png"),
        "threshold": 0.98,
    },
    "空调外循环自动循环部件检查_失败": {
        "template_path": Path(f"{dir}/res/tpl1761536050728.png"),
        "threshold": 0.98,
    },
    "离车自动上锁部件检查_失败": {
        "template_path": Path(f"{dir}/res/tpl1761536157560.png"),
        "threshold": 0.98,
    },
    "自动雨刮部件检查_失败": {
        "template_path": Path(f"{dir}/res/tpl1761536223722.png"),
        "threshold": 0.98,
    },
    "常规洗车_展开后视镜": {
        "template_path": Path(f"{dir}/res/tpl1761537032710.png"),
        "threshold": 0.98,
    },
    "常规洗车_折叠后视镜": {
        "template_path": Path(f"{dir}/res/tpl1761537046361.png"),
        "threshold": 0.98,
    },
    "小憩模式开启_其他功能不能开启": {
        "template_path": Path(f"{dir}/res/tpl1761548949533.png"),
        "threshold": 0.98,
    },
    "强制纯电开": {
            "template_path": Path(f"{dir}/res/tpl1762775411667.png"),
            "threshold": 0.98,
        },
    "强制纯电关": {
            "template_path": Path(f"{dir}/res/tpl1762775454285.png"),
            "threshold": 0.98,
        },
    "纯电优先开": {
        "template_path": Path(f"{dir}/res/tpl1762776751029.png"),
        "threshold": 0.98,
    },
    "纯电优先关": {
        "template_path": Path(f"{dir}/res/tpl1762776733195.png"),
        "threshold": 0.98,
    },
    "智能推荐开": {
        "template_path": Path(f"{dir}/res/tpl1762776827360.png"),
        "threshold": 0.98,
    },
    "智能推荐关": {
        "template_path": Path(f"{dir}/res/tpl1762776813269.png"),
        "threshold": 0.99,
    },
    "燃油优先开": {
        "template_path": Path(f"{dir}/res/tpl1762776852947.png"),
        "threshold": 0.98,
    },
    "燃油优先关": {
        "template_path": Path(f"{dir}/res/tpl1762776838479.png"),
        "threshold": 0.98,
    },
    "强制发电开": {
        "template_path": Path(f"{dir}/res/tpl1762776921429.png"),
        "threshold": 0.98,
    },
    "强制发电关": {
        "template_path": Path(f"{dir}/res/tpl1762776906583.png"),
        "threshold": 0.98,
    },
    "白色车": {
        "template_path": Path(f"{dir}/res/tpl1762847970970.png"),  # 615, 574   1102, 574
        "threshold": 0.98,
    },
    "黑色车": {
        "template_path": Path(f"{dir}/res/tpl1762849382058.png"),  # 615, 574   1102, 574
        "threshold": 0.98,
    },
    "控制中心_洗车模式": {
        "template_path": Path(f"{dir}/res/tpl1762156650564.png"),
        "threshold": 0.98,
    },
    "洗车模式_图标": {
        "template_path": Path(f"{dir}/res/tpl1762417613981.png"),
        "threshold": 0.98,
    },
    "控制中心_小憩模式": {
        "template_path": Path(f"{dir}/res/tpl1762851285775.png"),
        "threshold": 0.98,
    },
    "雪地模式_驾驶模式不可调": {
        "template_path": Path(f"{dir}/res/tpl1762932260854.png"),
        "threshold": 0.99,

    },
    "雪地模式_超级省电不可调": {
        "template_path": Path(f"{dir}/res/tpl1762932584954.png"),
        "threshold": 0.99,

    },
    "强制发电_30": {
        "template_path": Path(f"{dir}/res/tpl1763114261189.png"),
        "threshold": 0.99,

    },
    "强制发电_40": {
        "template_path": Path(f"{dir}/res/tpl1763114297654.png"),
        "threshold": 0.99,

    },
    "强制发电_50": {
        "template_path": Path(f"{dir}/res/tpl1763114330958.png"),
        "threshold": 0.99,

    },
    "强制发电_60": {
        "template_path": Path(f"{dir}/res/tpl1763114353536.png"),
        "threshold": 0.99,
    },
    "强制发电_70": {
        "template_path": Path(f"{dir}/res/tpl1763114378352.png"),
        "threshold": 0.99,
    },
    "强制发电_80": {
        "template_path": Path(f"{dir}/res/tpl1763114397079.png"),
        "threshold": 0.99,
    },
    "灯光自动": {
        "template_path": Path(f"{dir}/res/tpl1763363701035.png"),
        "threshold": 0.99
    },
    "能量回收不可用": {
        "template_path": Path(f"{dir}/res/tpl1763365439486.png"),
        "threshold": 0.99,
    },
    "12小时制": {
        "template_path": Path(f"{dir}/res/tpl1763447647866.png"),
        "threshold": 0.99,
    },
    "24小时制": {
        "template_path": Path(f"{dir}/res/tpl1763447640357.png"),
        "threshold": 0.99,
    },
    "键盘分布": {
        "template_path": Path(f"{dir}/res/tpl1763453366902.png"),
        "threshold": 0.99,
    },
    "中文键盘": {
        "template_path": Path(f"{dir}/res/tpl1763453324913.png"),
        "threshold": 0.99,
    },
    "英文键盘": {
        "template_path": Path(f"{dir}/res/tpl1763453314835.png"),
        "threshold": 0.99,
    },
    "语音按键": {
        "template_path": Path(f"{dir}/res/tpl1763453336091.png"),
        "threshold": 0.99,
    },
    "键盘放大": {
        "template_path": Path(f"{dir}/res/tpl1763455040685.png"),
        "threshold": 0.99,
    },
    "键盘缩小": {
        "template_path": Path(f"{dir}/res/tpl1763455040684.png"),
        "threshold": 0.99,
    },
    "预警纠偏开": {
        "template_path": Path(f"{dir}/res/tpl1763552931718.png"),
        "threshold": 0.99,
    },
    "禁止": {
        "template_path": Path(f"{dir}/res/tpl1763623386647.png"),
        "threshold": 0.99,
    },
    "每次使用询问": {
        "template_path": Path(f"{dir}/res/tpl1763623372445.png"),
        "threshold": 0.99,
    },
    "仅使用期间允许": {
        "template_path": Path(f"{dir}/res/tpl1763623352966.png"),
        "threshold": 0.99,
    },
    "相机": {
        "template_path": Path(f"{dir}/res/tpl1763626631753.png"),
        "threshold": 0.99,
    },
    "隐私政策": {
        "template_path": Path(f"{dir}/res/tpl1763694555429.png"),
        "threshold": 0.99,
    },
    "断高压维修模式开": {
        "template_path": Path(f"{dir}/res/tpl1763616673468.png"),
        "threshold": 0.99,
    },
    "断高压维修模式关": {
        "template_path": Path(f"{dir}/res/tpl1763616733390.png"),
        "threshold": 0.99,
    },
    "主驾座椅迎宾开": {
        "template_path": Path(f"{dir}/res/tpl1763621577588.png"),
        "threshold": 0.99,
    },
    "主驾座椅迎宾关": {
        "template_path": Path(f"{dir}/res/tpl1763621636714.png"),
        "threshold": 0.99,
    },
    "车窗全开": {
        "template_path": Path(f"{dir}/res/tpl1763630935521.png"),
        "threshold": 0.99,
    },
    "车窗全关": {
        "template_path": Path(f"{dir}/res/tpl1763630970131.png"),
        "threshold": 0.99,
    },
    "车窗通风": {
        "template_path": Path(f"{dir}/res/tpl1763631055309.png"),
        "threshold": 0.99,
    },
    "明日坐标": {
        "template_path": Path(f"{dir}/res/tpl1764062000621.png"),
        "threshold": 0.99,
    },
    "小憩模式_再睡一会": {
            "template_path": Path(f"{dir}/res/tpl1763456212277.png"),
            "threshold": 0.97,
    },

    "控制中心_车辆下电": {
        "template_path": Path(f"{dir}/res/tpl1764059426653.png"),
        "threshold": 0.98,
    },
    "1": {
        "template_path": Path(f"{dir}/res/tpl1764216532985.png"),
        "threshold": 0.99,
    },
    "2": {
        "template_path": Path(f"{dir}/res/tpl1764216524492.png"),
        "threshold": 0.99,
    },
    "雨刷自动灵敏度低": {
        "template_path": Path(f"{dir}/res/tpl1764213130671.png"),
        "threshold": 0.98,
    },
    "雨刷自动灵敏度中": {
        "template_path": Path(f"{dir}/res/tpl1764213147735.png"),
        "threshold": 0.98,
    },
    "雨刷自动灵敏度高": {
        "template_path": Path(f"{dir}/res/tpl1764213161729.png"),
        "threshold": 0.98,
    },
    "有信号": {
        "template_path": Path(f"{dir}/res/tpl1764569785370.png"),
        "threshold": 0.97,
    },
    "kWh": {
        "template_path": Path(f"{dir}/res/tpl1764818938768.png"),
        "threshold": 0.95,
    },
    "遮阳帘全开": {
        "template_path": Path(f"{dir}/res/tpl1764742599538.png"),
        "threshold": 0.99,
    },
    "遮阳帘半开": {
        "template_path": Path(f"{dir}/res/tpl1764742752925.png"),
        "threshold": 0.99,
    },
    "遮阳帘全关": {
        "template_path": Path(f"{dir}/res/tpl1764742843124.png"),
        "threshold": 0.99,
    },
    "下载": {
        "template_path": Path(f"{dir}/res/tpl1764900431738.png"),
        "threshold": 0.99,
    },
    "N档-维修模式": {
        "template_path": Path(f"{dir}/res/tpl1764927626559.png"),
        "threshold": 0.98,
    },
    "N档-小憩模式": {
        "template_path": Path(f"{dir}/res/tpl1765162630924.png"),
        "threshold": 0.98,
    },
    "N档-离车不下电": {
        "template_path": Path(f"{dir}/res/tpl1765163748774.png"),
        "threshold": 0.98,
    },
    "R档-高压维修模式": {
        "template_path": Path(f"{dir}/res/tpl1765177054260.png"),
        "threshold": 0.98,
    },
    "不踩刹车-拖车模式": {
        "template_path": Path(f"{dir}/res/tpl1765181898829.png"),
        "threshold": 0.98,
    },
    "拖车模式-取消": {
        "template_path": Path(f"{dir}/res/tpl1765335099962.png"),
        "threshold": 0.98,
    },
    "拖车模式-传送带洗车": {
        "template_path": Path(f"{dir}/res/tpl1765336855869.png"),
        "threshold": 0.98,
    },
    "全键盘A": {
            "template_path": Path(f"{dir}/res/tpl1765351144571.png"),
            "threshold": 0.98,
    },
    "全键盘B": {
            "template_path": Path(f"{dir}/res/tpl1765351165376.png"),
            "threshold": 0.98,
    },
    "全键盘C": {
            "template_path": Path(f"{dir}/res/tpl1765351185054.png"),
            "threshold": 0.98,
    },
    "全键盘D": {
            "template_path": Path(f"{dir}/res/tpl1765351204533.png"),
            "threshold": 0.98,
    },
    "下班回家已添加": {
            "template_path": Path(f"{dir}/res/tpl1765875491846.png"),
            "threshold": 0.98,
    },
    "下班回家": {
            "template_path": Path(f"{dir}/res/tpl1765875532409.png"),
            "threshold": 0.98,
    },
    "尚未登录": {
        "template_path": Path(f"{dir}/res/tpl1766028202886.png"),
        "threshold": 0.98,
    },
    "音乐之声": {
        "template_path": Path(f"{dir}/res/tpl1766031424370.png"),
        "threshold": 0.98,
    },
    "网络广播": {
        "template_path": Path(f"{dir}/res/tpl1766049956043.png"),
        "threshold": 0.98,
    },
    "调频广播": {
        "template_path": Path(f"{dir}/res/tpl1766049963095.png"),
        "threshold": 0.98,
    },
    "中文12小时": {
        "template_path": Path(f"{dir}/res/tpl1766399635785.png"),
        "threshold": 0.98,
    },
    "中文24小时": {
        "template_path": Path(f"{dir}/res/tpl1766399563862.png"),
        "threshold": 0.98,
    },
    "英文12小时": {
        "template_path": Path(f"{dir}/res/tpl1766399652494.png"),
        "threshold": 0.98,
    },
    "英文24小时": {
        "template_path": Path(f"{dir}/res/tpl1766399582225.png"),
        "threshold": 0.98,
    },
    "tmp": {
        "template_path": Path(f"{dir}/res/tpl1764664603913.png"),
        "threshold": 0.97,
    },
    "超级隐私模式关": {
        "template_path": Path(f"{dir}/res/tpl1766460397824.png"),
        "threshold": 0.98,
    },
    "超级隐私模式开": {
        "template_path": Path(f"{dir}/res/tpl1766460352587.png"),
        "threshold": 0.98,
    },
    "开启超级隐私模式": {
        "template_path": Path(f"{dir}/res/tpl1766470640482.png"),
        "threshold": 0.98,
    },
    "喜马拉雅": {
        "template_path": Path(f"{dir}/res/tpl1766131105857.png"),
        "threshold": 0.98,
    },
    "网易云音乐": {
        "template_path": Path(f"{dir}/res/tpl1766455513878.png"),
        "threshold": 0.98,
    },
}



def scan_connected_devices():
    """
    扫描通过USB连接的Android设备序列号
    :return: 设备序列号列表，如无设备则返回空列表
    """
    try:
        # 执行adb命令获取已连接设备
        result = subprocess.run(
            ["adb", "devices"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )

        # 解析命令输出
        output = result.stdout
        device_serials = []

        # 跳过第一行（"List of devices attached"）
        for line in output.splitlines()[1:]:
            line = line.strip()
            if line and "device" in line:  # 确保是已连接状态
                serial = line.split()[0]
                device_serials.append(serial)

        if device_serials:
            logger.info(f"发现ADB设备：{device_serials}")
        else:
            logger.warning("未发现任何已连接的Android设备")

        return device_serials

    except Exception as e:
        logger.error(f"扫描设备时发生错误：{str(e)}", exc_info=True)
        return []

#查找图标
class SuppressCV2Errors:
    def __enter__(self):
        self.old_stderr = sys.stderr
        sys.stderr = open(os.devnull, 'w')

    def __exit__(self, exc_type, exc_val, exc_tb):
        sys.stderr = self.old_stderr


def FindButton(button_name: str, timeout=3):
    try:
        button_info = BUTTON_CONFIG[button_name]
        template_path = button_info["template_path"]
        threshold = button_info["threshold"]

        if not template_path.exists():
            logger.error(f"按键「{button_name}」的模板文件不存在: {template_path}")
            return False

        template = Template(str(template_path), threshold=threshold)

        # 在查找操作时屏蔽错误输出
        with SuppressCV2Errors():
            start_time = time.time()
            pos = loop_find(template, timeout=timeout)
            find_cost = round(time.time() - start_time, 2)
            logger.info(f"成功！按键「{button_name}」找到了，位置：{pos}，耗时：{find_cost}秒")
            return pos
    except TargetNotFoundError as e:
        logger.info(f"按键「{button_name}」未找到")
        return False
    except Exception as e:
        logger.error(f"ERROR,按键「{button_name}」点击失败！错误信息：{str(e)}")
        return False

# 2. 通用按键点击函数（适配所有按键，无需重复写逻辑）
def click_button(
        button_name: str,
        retry_times: int = 1,
        retry_interval: float = 1.0,
        timeout: int = 4
) -> bool:
    """
    通用按键点击函数
    :param button_name: 按键名称（必须在 BUTTON_CONFIG 中配置）
    :param retry_times: 未找到时重试次数
    :param retry_interval: 重试间隔（秒）
    :param timeout: 单次查找超时时间（秒）
    :return: 点击成功返回 True，失败返回 False
    """
    # 1. 检查按键配置是否存在
    if button_name not in BUTTON_CONFIG:
        logger.error(f"按键「{button_name}」未在配置中定义，请检查 BUTTON_CONFIG！")
        return False

    # 2. 获取该按键的配置信息
    button_info = BUTTON_CONFIG[button_name]
    template_path = button_info["template_path"]
    threshold = button_info["threshold"]
    remark = button_info.get("remark", "无备注")

    # 检查模板文件是否存在
    if not template_path.exists():
        logger.error(f"按键「{button_name}」的模板文件不存在: {template_path}")
        return False

    # 3. 重试逻辑
    for attempt in range(1, retry_times + 1):
        try:
            logger.info(f"\n开始查找按键「{button_name}」（第{attempt}/{retry_times}次尝试）")
            logger.debug(f"配置信息：路径={template_path} | 阈值={threshold} | 备注={remark}")

            # 定义模板
            template = Template(str(template_path), threshold=threshold)

            # 查找模板（带超时）
            start_time = time.time()
            pos = loop_find(template, timeout=timeout)
            find_cost = round(time.time() - start_time, 2)

            # 执行点击
            touch(pos)
            logger.info(f"成功！按键「{button_name}」找到并点击，位置：{pos}，耗时：{find_cost}秒")
            return True

        # 4. 捕获「模板未找到」异常
        except TargetNotFoundError:
            # 保存失败时的截图
            #screenshot_path = save_screenshot(f"fail_{button_name}_attempt{attempt}")

            # if attempt < retry_times:
            #     logger.warning(f"第{attempt}次尝试失败：未找到按键「{button_name}」，{retry_interval}秒后重试...")
            #     logger.debug(f"失败截图保存至: {screenshot_path}")
            #     time.sleep(retry_interval)
            # else:
            logger.warning(f"失败！第{attempt}次尝试仍未找到按键「{button_name}」，请检查：")
            logger.warning(f"1. 模板图「{template_path}」是否与当前屏幕按键一致；")
            logger.warning(f"2. 阈值「{threshold}」是否过低（可适当降低至 0.5）；")
            logger.warning(f"3. 设备屏幕是否显示了该按键（如是否在正确页面）。")
            #logger.error(f"失败截图保存至: {screenshot_path}")
            return False

        # 5. 捕获其他异常
        except Exception as e:
            logger.error(f"按键「{button_name}」处理异常：{str(e)}", exc_info=True)
            return False

class ScreenButton:
    # 类变量，用于存储单例实例和设备连接
    _instance = None
    _device_connection = None
    #菜单滑动字典 CatCtrl
    menu_dict = {
        "车辆控制": "up",
        "灯光": "up",
        "能量": "up",
        "驾驶": "up",
        "辅助驾驶": "up",
        "车辆状况": "up",
        "智慧场景": "up",
        "显示": "down",
        "连接": "down",
        "声音": "down",
        "智慧助手": "down",
        "系统": "down"
    }

    def __new__(cls, *args, **kwargs):
        # 确保只创建一个实例
        if not cls._instance:
            cls._instance = super().__new__(cls)
        return cls._instance

    #线上运行要塔架IP
    def __init__(self,IP: str = '127.0.0.1'):
        # # 仅在首次初始化时建立设备连接
        # if ScreenButton._device_connection is None:
        #     lis = scan_connected_devices()
        #     # 假设lis至少有一个设备，实际使用时应添加异常处理
        #     ScreenButton._device_connection = self.connect_to_device(lis[0])
        # # 将单例的设备连接赋值给实例变量
        # self.div = ScreenButton._device_connection
        self.div = None
        try:
            for i in range(3):
                if online:
                    control_adb(IP,True)
                    time.sleep(2)
                if ScreenButton._device_connection is None:
                    lis = scan_connected_devices()
                    #print(lis)
                    # 假设lis至少有一个设备，实际使用时应添加异常处理
                    if len(lis) == 0:
                        print("没有发现可连接设备.")
                        continue
                    ScreenButton._device_connection = self.connect_to_device(lis[0])
                #将单例的设备连接赋值给实例变量
                if ScreenButton._device_connection:
                    self.div = ScreenButton._device_connection
                    time.sleep(1)
                    #访客模式位置
                    if self.div:
                        self.click_part_text('访客模式',False)
                        break
                else:
                    logger.warning(f"第{i+1}次尝试连接设备失败，请检查设备是否已连接并启动ADB服务")
                    time.sleep(2)
        except Exception as e:
            logger.error(f"无法连接到设备：{e}")
            exit(1)

        #直连
        #self.div = u2.connect()
        # connect_device("Android:///")

        #self.div = vehicle_sleep.ADB_connect()
    #检测adb连接
    def check_connect(self):
        if self.div:
            return True
        else:
            return False
    def connect_to_device(self,device_serial: str) -> Optional[u2.Device]:
        """
        连接到Android设备（使用uiautomator2）
        :param device_serial: 设备序列号
        :return: uiautomator2的Device实例，如果连接失败则返回None
        """
        try:
            logger.info(f"正在连接设备：{device_serial}")
            # 使用uiautomator2连接设备
            d = u2.connect(device_serial)
            # 验证连接是否成功
            # airtest连接（没用到airtest对象不用接收div）
            connect_device(f"Android://127.0.0.1:5037/{device_serial}")
            if d.info:  # 获取设备信息，验证连接
                logger.info(f"设备「{device_serial}」连接成功！")
                return d
            else:
                logger.error("无法获取设备信息，连接失败")
                return None
        except Exception as e:
            logger.error(f"连接设备时发生异常：{str(e)}", exc_info=True)
            return None

    #坐标点击
    def click_pos(self, x, y):
        self.div.click(x,y)
        logger.info(f'点击({x},{y})成功')
        return True
    #向上划一次，三格,两次到底（设置）

    #菜单下滑
    def sweep_down(self):
        # 手势操作示例
        # 滑动操作（从(x1, y1)滑动到(x2, y2)，持续时间0.5秒）
        self.div.swipe(100, 500, 100, 100, 0.5)  #500 600
        time.sleep(0.1)

    #五次到底页面
    def sweep_page_down(self):
        self.div.swipe(800, 550, 800, 100, 0.5)   #(800, 500, 800, 100, 0.5)
        time.sleep(0.1)

    # 菜单上滑
    def sweep_up(self):
        # 手势操作示例
        # 滑动操作（从(x1, y1)滑动到(x2, y2)，持续时间0.5秒）
        self.div.swipe(100, 300, 100, 700, 0.5)
        time.sleep(0.1)

    #页面
    def sweep_page_up(self):
        self.div.swipe(800, 300, 800, 800, 0.5)
        time.sleep(0.1)

    #右划工具栏 （2-3）此到底
    def right_sweep_gon_ju_lan(self):
        self.div.swipe(900, 882, 200, 882, 0.3)

    #左划工具栏
    def left_sweep_gon_ju_lan(self):
        self.div.swipe(400, 882, 900, 882, 0.5)


    #进入设置2
    def goto_she_zhi(self):
        if self.div(text="访客模式").exists:
            self.div(text="访客模式").click()
            time.sleep(0.2)
        for i in range(3):
            if self.div(text="车辆控制").exists or self.div(text="显示").exists or self.div(text='车辆状况').exists:
                return True
            else:
                if (pos := FindButton("设置")):
                    touch(pos)
                    logger.info("设置进入成功！")
                    return True
                else:
                    time.sleep(0.2)
                    if self.div(text="访客模式").exists:
                        self.div(text="访客模式").click()
                        time.sleep(0.2)
                    click_button("主界面")
                    time.sleep(0.5)
                    if click_button("设置"):
                        time.sleep(0.2)
                        logger.info("设置进入成功！")
                        return True
                    time.sleep(0.5)
        logger.error("设置进入失败！")
        return False

    # name = 加油口、后备箱、遮阳帘、后视镜折叠、车门锁、车窗  （菜单名、点击内容、是否下滑、下滑列表、菜单图片（None\（图片名））、点击内容图片（None、picture））
    def CatCtrl(self, enum_name: str, name: str, sweep_down: bool = False, sweep_list: list = None, enum_pic: str = None, name_pic: str = None):
        if sweep_list is None:
            sweep_list = []
        if self.goto_she_zhi():
            flag = 0
            for i in range(4):
                if self.div(text=enum_name).exists and True if not enum_pic else FindButton(enum_pic):
                    self.div(text=enum_name).click()
                    time.sleep(0.3)
                    flag = 1
                    if name != '车窗' and self.div(text='全开').exists:
                        self.div(text='车窗').click()
                        time.sleep(0.5)
                    for k in range(5):
                        #文字点击  （None  name）
                        if not name_pic and self.div(text=name).exists:
                            self.div(text=name).click()
                            logger.info(f"{name}按钮点击成功")
                            return True
                        #实现内容图片点击 （name  name_pic不为空即可"xxx"）
                        elif name_pic:
                            pos = FindButton(name)
                            if pos:
                                touch(pos)
                                logger.info(f"{name}按钮点击成功")
                                return True
                            else:
                                flag = False
                                for ele in sweep_list:
                                    if self.check_text(ele, False)[0]:
                                        flag = True
                                        break

                                if sweep_down and name_pic and flag:
                                    self.sweep_page_down()
                                elif sweep_down and name_pic and (
                                        FindButton(sweep_list[0]) or FindButton(sweep_list[1])):
                                    self.sweep_page_down()
                                else:
                                    self.sweep_page_up()
                                if name != '车窗' and self.div(text='全开').exists:
                                    self.div(text='车窗').click()
                                    time.sleep(0.2)
                        else:
                            flag = False
                            for ele in sweep_list:
                                if self.check_text(ele, False)[0]:
                                    flag = True
                                    break

                            if sweep_down and not name_pic and flag:
                                self.sweep_page_down()
                            elif sweep_down and name_pic and (FindButton(sweep_list[0]) or FindButton(sweep_list[1])):
                                self.sweep_page_down()
                            else:
                                self.sweep_page_up()
                            if name != '车窗' and self.div(text='全开').exists:
                                self.div(text='车窗').click()
                                time.sleep(0.2)
                    logger.error(f"未找到{name}文本元素")
                    return False
                else:
                    #菜单
                    if ScreenButton.menu_dict[enum_name]=='up':
                        self.sweep_up()
                    else:
                        self.sweep_down()
                    time.sleep(0.1)
            if not flag:
                logger.error(f"未找到{enum_name}文本元素")
                return False
        else:
            return False

    #座椅控制  menu_name = 座椅加热、座椅通风。 name = 主驾座椅加热、主驾座椅通风... ctrl = single 单个元素menu_name点击
    def zuo_yi_ctrl(self, menu_name: str, name: str, ctrl: str = None):
        if self.div(text=menu_name).exists:
            self.div(text=menu_name).click()
            time.sleep(0.2)
        else:
            click_button('座椅')
            time.sleep(0.5)
            if self.div(text=menu_name).exists:
                self.div(text=menu_name).click()
                time.sleep(0.2)
            else:
                logger.error(f"未找到{menu_name}文本元素")
                return False
        #进入座椅界面后
        #带Ctrl,点击一下加热图标
        if ctrl == "ctrl":
            pos = FindButton(f"{name}")
            if pos:
                touch(pos)
                return f"{name}3档"
            pos = FindButton(f"{name}3档")
            if pos:
                touch(pos)
                return f"{name}2档"
            self.div(text=menu_name).click()
            pos = FindButton(f"{name}2档")
            if pos:
                touch(pos)
                return f"{name}1档"
            pos = FindButton(f"{name}1档")
            if pos:
                touch(pos)
                return f"{name}功能关闭"
            logger.error(f"{name}控制失败")
            return None
        #单点一下 enum_name 菜单
        elif ctrl == "single":
            return True
        #name具体子功能
        else:
            if click_button(name):
                logger.info(f"{name}点击成功")
                return True
            else:
                if FindButton(f"{name}3档") or FindButton(f"{name}2档") or FindButton(f"{name}1档"):
                    logger.info(f"{name}功能已开启")
                    return True
                else:
                    logger.error(f"未找到{name}按钮")
                    return False

    #空调控制
    def kon_tiao_ctrl(self, picture: str = None, un_picture: str = None, name: str = None):
        if self.div(text='后排空调').exists:
            if name is not None and self.div(text=name).exists:
                self.div(text=name).click()
                logger.info(f"{name}点击成功!")
                return True
            else:
                #空调自动模式 图片识别有Bug,才加此if条件
                if '空调自动模式' in picture:
                    if FindButton(un_picture):
                        logger.warning(f'目前以为{un_picture}状态！')
                        return True
                return self.switchs(picture, un_picture)
        else:
            if click_button('空调'):
                time.sleep(0.3)
                if name is not None and self.div(text=name).exists:
                    self.div(text=name).click()
                    logger.info(f"{name}点击成功")
                    return True
                else:
                    # 图片
                    if '空调自动模式' in picture:
                        if FindButton(un_picture):
                            logger.warning(f'目前以为{un_picture}状态！')
                            return True
                    return self.switchs(picture, un_picture)
            else:
                logger.error(f"未找到空调文本元素")
                return False
    #空调循环控制
    def kon_tiao_xun_huan(self, target: str,lists: list):
        dicts = {
            '空调外循环-空调自动循环': 1, '空调外循环-空调内循环': 2,
            '空调自动循环-空调内循环': 1, '空调自动循环-空调外循环': 2,
            '空调内循环-空调外循环': 1, '空调内循环-空调自动循环': 2,
        }
        pos = FindButton(target)
        if pos:
            logger.info(f"{target}成功开启")
            return True
        pos = FindButton(lists[0])
        if pos:
            key = lists[0] + f"-{target}"
            for num in range(dicts[key]):
                touch(pos)
                time.sleep(0.2)
            time.sleep(0.3)
            if FindButton(target):
                logger.info(f"{target}成功开启")
                return True
        else:
            pos = FindButton(lists[1])
            if pos:
                key = lists[1] + f"-{target}"
                for num in range(dicts[key]):
                    touch(pos)
                    time.sleep(0.2)
                time.sleep(0.3)
                if FindButton(target):
                    logger.info(f"{target}成功开启")
                    return True
        logger.error(f"{target}开启失败")
        return False

    #空调A_C模式开
    def kon_tiao_AC_on(self):
        return self.kon_tiao_switch_ctr('空调A/C模式开', '空调A/C模式关')

    #空调A_C模式关
    def kon_tiao_AC_off(self):
        return self.kon_tiao_switch_ctr('空调A/C模式关', '空调A/C模式开')

    #制热Max开
    def kon_tiao_zhi_re_max_on(self):
        return self.kon_tiao_switch_ctr('制热Max开', '制热Max关')

    #制热Max关
    def kon_tiao_zhi_re_max_off(self):
        return self.kon_tiao_switch_ctr('制热Max关', '制热Max开')

    #制冷Max开
    def kon_tiao_zhi_leng_max_on(self):
        return self.kon_tiao_switch_ctr('制冷Max开', '制冷Max关')

    # 制冷Max关
    def kon_tiao_zhi_leng_max_off(self):
        return self.kon_tiao_switch_ctr('制冷Max关', '制冷Max开')

    #后排空调开
    def hou_pai_kon_tiao_on(self):
        return self.kon_tiao_switch_ctr('后排空调开', '后排空调关')
    #后排空调关
    def hou_pai_kon_tiao_off(self):
        return self.kon_tiao_switch_ctr('后排空调关', '后排空调开')

    #温度同步开
    def wen_du_ton_bu_on(self):
        self.kon_tiao_on()
        time.sleep(0.3)
        return self.kon_tiao_switch_ctr('温度同步开', '温度同步关')
    #温度同步关
    def wen_du_ton_bu_off(self):
        self.kon_tiao_on()
        time.sleep(0.3)
        return self.kon_tiao_switch_ctr('温度同步关', '温度同步开')

    #后除霜开
    def hou_chu_shuang_on(self):
        return self.kon_tiao_switch_ctr('后除霜开', '后除霜关')

    #后除霜关
    def hou_chu_shuang_off(self):
        return self.kon_tiao_switch_ctr('后除霜关', '后除霜开')
    #驻车通风
    def zhu_che_ton_fen_on(self):
        if self.div(text='驻车通风').exists:
            return self.switchs('驻车通风开','驻车通风关')
        if self.goto_kon_tiao():
            time.sleep(0.4)
            if self.div(text='更多').exists:
                self.div(text='更多').click()
                time.sleep(0.3)
                return self.switchs('驻车通风开', '驻车通风关')
            logger.error(f"未找到更多文本元素")
            return False
        return False

    #前除霜点击
    def qian_chu_shuang_on(self):
        #return self.switchs('前除霜开', '前除霜关')
        self.div.click(505, 1030)
        logger.info(f"前除霜点击成功")
        return True

    #座椅加热档位控制
    def zou_yi_dang_wei_ctrl(self, mod_name: str, name: str, rank: str):
        if self.zuo_yi_ctrl('座椅加热',  "", 'single'):
            time.sleep(0.2)
            if rank == 'off':
                if (pos := FindButton(f"{name}3档")):
                    for i in range(3):
                        touch(pos)
                        time.sleep(0.2)
                    logger.info(f"{name}关闭成功")
                    return True
                self.div(text=mod_name).click()
                if (pos := FindButton(f"{name}2档")):
                    for i in range(2):
                        touch(pos)
                        self.div(text=mod_name).click()
                        time.sleep(0.2)
                    logger.info(f"{name}关闭成功")
                    return True
                if pos := FindButton(f"{name}1档"):
                    touch(pos)
                    time.sleep(0.2)
                    logger.info(f"{name}关闭成功")
                    return True
                self.div(text=mod_name).click()
                if FindButton(f"{name}"):
                    logger.info(f"{name}已关闭")
                    return True
                else:
                    logger.error(f"{name}关闭失败！")
                    return False
            else:
                logger.error("功能未开发")
                return False
        logger.error(f"{name}关闭失败！")
        return False


    #车窗控制·
    def che_chuang_ctrl(self, name: str):
        for i in range(3):
            if self.div(text=name).exists and self.div(text='车窗').exists:
                self.div(text=name).click()
                logger.info(f"车窗{name}点击成功")
                return True
            self.che_chuang()
            time.sleep(0.5)
            print(i)
        logger.error(f"未找到'车窗{name}'文本元素")
        return False

    # 远离闭锁控制
    def yuan_li_bi_suo_area(self, target_mod: str, un_mod: str, ok: bool = False):
        if self.CatCtrl('车辆控制', "钥匙远离车辆后，自动上锁", True, ["加油口", "车锁"]) and self.CatCtrl('车辆控制',
                                                                                                "离车自动上锁", True,
                                                                                                ["加油口", "车锁"]):
            if FindButton(un_mod):
                logger.info(f"目前已经为{target_mod}")
                return True
            else:
                if click_button(target_mod):
                    if ok:
                        time.sleep(0.4)
                        if not click_button('开启按键'):
                            logger.error(f"{target_mod}开启按键未找到")
                            return False
                    logger.info(f"{target_mod}成功")
                    return True
                else:
                    logger.error(f"{target_mod}操作失败,点击失败")
                    return False
        logger.error(f"{target_mod}操作失败，未找到{target_mod}")
        return False

    # 上锁提示开
    def shang_suo_ti_shi_on(self):
        if self.CatCtrl('车辆控制', "上锁提示", True, ["加油口", "车锁"]):
            return self.switchs('上锁提示开', '上锁提示关')

    # 上锁提示关
    def shang_suo_ti_shi_off(self):
        if self.CatCtrl('车辆控制', "上锁提示", True, ["加油口", "车锁"]):
            return self.switchs('上锁提示关', '上锁提示开')


    #儿童锁
    def er_tong_suo(self):
        if self.CatCtrl('车辆控制', "儿童锁", True, ["加油口", "车锁"]):
            logger.info('儿童锁界面进入成功！')
            return True
        logger.error('儿童锁未找到！')
        return False

    # 前备箱开
    def qian_bei_xiang_on(self):
        flag = False
        if self.CatCtrl('车辆控制', '前后备箱'):
            if self.click_part_text('前备箱'):
                logger.info('前备箱打开成功！')
                flag = True
            self.click_part_text('前后备箱')
            if flag:
                return True, '前备箱打开成功！'
            logger.error('前备箱打开失败！')
            return False, '前备箱打开失败！'
        logger.error('未找到前后备箱按键')
        return False, '未找到前后备箱按键'

    #前备箱关
    def qian_bei_xiang_on(self):
        logger.info('未完成函数,前备箱关')
        return True,  '未完成函数,前备箱关'

    # 检查前备箱开
    def check_qian_bei_xiang_on(self):
        logger.info('未完成函数,检查前备箱开')
        return True,  '未完成函数,检查前备箱开'

    # 检查前备箱关
    def check_qian_bei_xiang_off(self):
        logger.info('未完成函数,检查前备箱关')
        return True,  '未完成函数,检查前备箱关'


    #后备箱开
    def hou_bei_xiang_on(self):
        flag = False
        if self.CatCtrl('车辆控制', '前后备箱'):
            if self.click_part_text('后备箱'):
                logger.info('后备箱打开成功！')
                flag = True
            self.click_part_text('前后备箱')
            if flag:
                return True, '后备箱打开成功！'
            logger.error('后备箱打开失败！')
            return False, '后备箱打开失败！'
        logger.error('未找到前后备箱按键')
        return False, '未找到前后备箱按键'

    # 后备箱关
    def hou_bei_xiang_off(self):
        logger.info('未完成函数,后备箱关')
        return True,  '未完成函数,后备箱关'

    # 检查后备箱开
    def check_hou_bei_xiang_on(self):
        logger.info('未完成函数')
        return True, '未完成函数'

    # 检查后备箱关
    def check_hou_bei_xiang_off(self):
        logger.info('未完成函数,检查后备箱关')
        return True, '未完成函数,检查后备箱关'

    #后视镜控制
    def hou_shi_jin_ctrl(self, target_mod: str, un_mod: str):
        if self.CatCtrl('车辆控制', "离车上锁自动关闭车窗", True, ["加油口", "车锁"]) and \
                self.CatCtrl('车辆控制', "方向盘", True, ["车门锁", "儿童锁"]):
            time.sleep(0.2)
            if FindButton(un_mod):
                logger.info(f"目前已经为{target_mod}")
                return True
            else:
                if click_button(target_mod):
                    logger.info(f"{target_mod}成功")
                    return True
                else:
                    logger.error(f"{target_mod}操作失败,点击失败")
                    return False
        logger.error(f"{target_mod}操作失败，未找到倒车自动下翻、方向盘")
        return False

    #mod = 后视镜调节 or 方向盘
    def MidCtrl(self, mod: str):
        return self.CatCtrl('车辆控制', mod, True, ["加油口", "后视镜"])

    #后视镜调节
    def hou_shi_jin_tiao_jie(self):
        return self.MidCtrl('后视镜调节')

    #方向盘自定义
    def fang_xiang_pan_zi_ding_yi(self):
        return self.MidCtrl('方向盘自定义按键')

    #在方向盘自定义中实现下滑
    def down_sweep_fang_xiang_pan(self):
        self.div.swipe(500, 600, 500, 300, 0.5)

    dict_up = {
        "智能泊车辅助": 2, "360全景环视": 1, "切换仪表显示主题": 1, "切换多媒体音源": 1,
        "拍照": 0, "抓拍录像": 0, "低速提示音开关": 0, "无": 0,
    }
    #方向盘页面上划
    def up_sweep_fang_xiang_pan(self):
        self.div.swipe(500, 300, 500, 600, 0.5)

    # def check(self, picture: str):
    #     self.up_sweep_fang_xiang_pan()
    #     time.sleep(0.2)
    #     pos
    #方向盘按键设置
    def fang_xiang_set(self, mod: str, un_mod: str, button: str):
        if self.MidCtrl('方向盘自定义按键'):
            time.sleep(0.2)
            if self.div(text=mod).exists():
                self.div(text=mod).click()
                time.sleep(0.3)
                if ScreenButton.dict_up[button] == 1:
                    self.up_sweep_fang_xiang_pan()
                elif ScreenButton.dict_up[button] == 2:
                    self.up_sweep_fang_xiang_pan()
                    self.up_sweep_fang_xiang_pan()
                    time.sleep(0.2)
                else:
                    self.down_sweep_fang_xiang_pan()
                time.sleep(0.2)
                pos = FindButton(button)
                if pos:
                    touch(pos)
                    touch(pos)
                    touch(pos)
                    logger.info(f'方向盘{mod}设置为{button}成功！')
                    return True
                else:
                    if FindButton(button+'-'):
                        logger.warning(f"目前方向盘{mod}已经设置为{button}！")
                        return True
                logger.error(f'{button}按键不存在！')
                return False
            else:
                logger.error(f"{mod}文本未找到！")
                return False
        else:
            logger.error('方向盘自定义面板打开失败')
            return False

    #方向盘短按智能泊车辅助
    def fang_xiang_pan_duan_an_zhi_neng_bo_che_fu_zhu(self):
        return self.fang_xiang_set('短按', '长按', '智能泊车辅助')

    #方向盘自定义短按360全景环视
    def fang_xiang_pan_duan_an_360_quan_jing_huan_shi(self):
        return self.fang_xiang_set('短按', '长按', '360全景环视')

    #方向盘自定义短按切换仪表显示主题
    def fang_xiang_pan_duan_an_qie_huan_yi_biao_xian_shi_zhu_ti(self):
        return self.fang_xiang_set('短按', '长按', '切换仪表显示主题')

    #方向盘自定义短按切换多媒体音源
    def fang_xiang_pan_duan_an_qie_huan_duo_mei_ti_yin_yuan(self):
        return self.fang_xiang_set('短按', '长按', '切换多媒体音源')

    # 方向盘自定义短按拍照（行车记录仪）
    def fang_xiang_pan_duan_an_pai_zhao(self):
        return self.fang_xiang_set('短按', '长按', '拍照')

    # 方向盘自定义短按抓拍录像（行车记录仪）
    def fang_xiang_pan_duan_an_zhua_pai_lu_xiang(self):
        return self.fang_xiang_set('短按', '长按', '抓拍录像')

    # 方向盘自定义短按低速提示音开关
    def fang_xiang_pan_duan_an_di_su_ti_shi_yin_kai_guan(self):
        return self.fang_xiang_set('短按', '长按', '低速提示音开关')

    # 方向盘自定义短按无
    def fang_xiang_pan_duan_an_wu(self):
        return self.fang_xiang_set('短按', '长按', '无')

    #方向盘自定义长按智能泊车辅助
    def fang_xiang_pan_chang_an_zhi_neng_bo_che_fu_zhu(self):
        return self.fang_xiang_set('长按', '短按', '智能泊车辅助')

    #方向盘自定义长按360全景环视
    def fang_xiang_pan_chang_an_360_quan_jing_huan_shi(self):
        return self.fang_xiang_set('长按', '短按', '360全景环视')

    #方向盘自定义长按切换仪表显示主题
    def fang_xiang_pan_chang_an_qie_huan_yi_biao_xian_shi_zhu_ti(self):
        return self.fang_xiang_set('长按', '短按', '切换仪表显示主题')

    #方向盘自定义长按切换多媒体音源
    def fang_xiang_pan_chang_an_qie_huan_duo_mei_ti_yin_yuan(self):
        return self.fang_xiang_set('长按', '短按', '切换多媒体音源')

    #方向盘自定义长按拍照（行车记录仪）
    def fang_xiang_pan_chang_an_pai_zhao(self):
        return self.fang_xiang_set('长按', '短按', '拍照')

    #方向盘长按抓拍录像（行车记录仪）
    def fang_xiang_pan_chang_an_zhua_pai_lu_xiang(self):
        return self.fang_xiang_set('长按', '短按', '抓拍录像')

    #方向盘长按无
    def fang_xiang_pan_chang_an_wu(self):
        return self.fang_xiang_set('长按', '短按', '无')

    #后视镜倒车自动下翻开
    def hou_shi_jing_dao_che_zi_dong_xia_fan_on(self):
        return self.hou_shi_jin_ctrl('后视镜倒车自动下翻开', '后视镜倒车自动下翻关')

    #后视镜倒车自动下翻关
    def hou_shi_jing_dao_che_zi_dong_xia_fan_off(self):
        return self.hou_shi_jin_ctrl('后视镜倒车自动下翻关', '后视镜倒车自动下翻开')

    #后视镜锁车自动折叠开
    def hou_shi_jing_suo_che_zi_dong_zhe_die_on(self):
        return self.hou_shi_jin_ctrl('后视镜锁车自动折叠开', '后视镜锁车自动下翻关')

    #后视镜锁车自动折叠关
    def hou_shi_jing_suo_che_zi_dong_zhe_die_off(self):
        return self.hou_shi_jin_ctrl('后视镜锁车自动折叠关', '后视镜锁车自动折叠开')

    #洗车模式控制
    def xi_che_mod(self, mod: str):
        if self.CatCtrl('车辆控制', '洗车模式', True, ["车门锁", "儿童锁", '方向盘']):
            time.sleep(0.4)
            if self.div(text='退出').exists:
                self.div(text='退出').click()
                time.sleep(0.3)
                self.CatCtrl('车辆控制', '洗车模式', True, ["车门锁", "儿童锁", '方向盘'])
                time.sleep(0.3)
            if self.div(text=mod).exists:
                self.div(text=mod).click()
                time.sleep(0.2)
                self.div(text='开始洗车').click()
                logger.info(f"{mod}模式开启成功")
                return True
            else:
                logger.error(f"未找到{mod}模式！")
                return False
        else:
            logger.error(f"{mod}失败！")
            return False


    #车辆模式控制
    def CatModCtrl(self, mod: str):
        if self.CatCtrl("驾驶", '驾驶模式'):
            time.sleep(0.2)
            if pos := FindButton(f'{mod}开'):
                touch(pos)
                logger.info(f"{mod}开启成功！")
                return True
            elif pos := FindButton(f'{mod}关'):
                logger.info(f"已经为{mod}状态！")
                return True
            else:
                logger.error(f"{mod}按键未找到")
                return False

    #车外灯光控制
    def LightCtrl(self, part: str, area: str, mod: str, click_mod: str = "text", sweep_down: bool = False, sweep_name: list= None):
        if self.CatCtrl("灯光", part):
            time.sleep(0.2)
            if self.CatCtrl("灯光", area, sweep_down,  sweep_name, None, area):
                time.sleep(0.2)
                #以文本点击
                if click_mod == "text":
                    if self.div(text=mod).exists:
                        self.div(text=mod).click()
                        logger.info(f"{mod}按键点击成功！")
                        return 1
                    else:
                        logger.error(f"{mod}未找到")
                        return 0
                # 图片点击，
                else:
                    if click_button(mod):
                        logger.info(f"{mod}按键点击成功！")
                        return 1
                logger.warning(f"{mod}按键要进一步处理,请等待...")
                return 2
            else:
                logger.error(f"{area}区域未找到")
                return 0
        else:
            logger.error(f"{part}部分未找到")
            return 0

    #车内灯光控制
    def In_Light_Ctrl(self, part: str, area: str, mod: str, click_mod: str = "text", sweep_down: bool = False, sweep_name: list = None, click_area: str = "text"):
        if self.CatCtrl("灯光", part):
            time.sleep(0.2)
            if self.CatCtrl("灯光", area, sweep_down,  sweep_name, None, None if click_area == "text" else "picture"):
                time.sleep(0.2)
                #以文本点击
                if click_mod == "text":
                    if self.div(text=mod).exists:
                        self.div(text=mod).click()
                        logger.info(f"{mod}按键点击成功！")
                        return 1
                    else:
                        logger.error(f"{mod}未找到")
                        return 0
                #图片点击，
                else:
                    if click_button(mod):
                        logger.info(f"{mod}按键点击成功！")
                        return 1
                logger.warning(f"{mod}按键要进一步处理,请等待...")
                return 2
            else:
                logger.error(f"{area}区域未找到")
                return 0
        else:
            logger.error(f"{part}部分未找到")
            return 0

    """
    辅助驾驶模块
    """
    #主动安全面板
    def zhu_don_an_quan_mian_ban(self):
        return self.CatCtrl("辅助驾驶", "主动安全")

    #主动安全控制
    def zhu_don_an_quan_ctrl(self, target_text: str, sweep_down: bool = False, target_pic: str = None, untarget_pic: str = None):
        if not self.check_text('主动安全')[0]:
            logger.error('未进入主动安全面板')
            return False
        for i in range(6):
            #文本操控
            if target_text:
                if self.div(text=target_text).exists:
                    self.div(text=target_text).click()
                    logger.info(f"{target_text}按键点击成功！")
                    return True, f"{target_text}按键点击成功！"
            #图片操控
            else:
                ret = self.switchs(target_pic, untarget_pic,False)
                if ret == 1:
                    logger.info(f"{target_pic}按键点击成功！")
                    return True
                elif ret == 2:
                    logger.warning(f'目前已经为{target_pic}转态')
                    return True

            if sweep_down:
                self.sweep_page_down()
            else:
                self.sweep_page_up()
            time.sleep(0.5)
        logger.error(f"未找到{target_text}") if target_text else logger.error(f"{target_pic}操作失败")
        return False

    #车道偏离预警 (关、预警、预警+纠偏)
    def che_dao_pian_li_yu_jin(self,mod: str):
        if self.zhu_don_an_quan_mian_ban():
            time.sleep(0.2)
            return self.zhu_don_an_quan_ctrl('预警+纠偏')


    """
    声音模块
    """
    #进入***模块
    def MusicCtrl(self, mod_name: str):
        if self.ying_yong_yu_fu_wu():
            time.sleep(0.2)
            self.click_text('应用中心')
            time.sleep(0.2)
            if self.div(text = mod_name):
                self.div(text = mod_name).click()
                logger.info(f"进入{mod_name}成功！")
                time.sleep(0.3)
                if self.div(text='推荐').exists:
                    self.div(text='推荐').click()
                    time.sleep(0.3)
                for i in range(2):
                    if pos := FindButton('是否播放'):
                        touch(pos)
                        time.sleep(0.3)
                    else:
                        break

                if pos:=FindButton('广播切回'):
                    touch(pos)
                return True
            #下滑
            for i in range(2):
                self.sweep_down()
                time.sleep(0.5)
                if self.div(text=mod_name):
                    self.div(text=mod_name).click()
                    logger.info(f"进入{mod_name}成功！")
                    return True
            #上划
            for i in range(2):
                self.sweep_up()
                time.sleep(0.5)
                if self.div(text=mod_name):
                    self.div(text=mod_name).click()
                    logger.info(f"进入{mod_name}成功！")
                    return True
            logger.error(f"未找到{mod_name}！")
            return False
        logger.error("未找到应用中心！")
        return False


    # #开关控制
    def SwitchCtrl(self, mod: str, un_mod: str):
        if self.CatCtrl('车辆控制', '车锁'):
            time.sleep(0.2)
            if not self.div(text='车窗').exists:
                self.sweep_page_up()
                time.sleep(0.2)
            if self.switchs(mod, un_mod):
                return True
            return False
    # #开关控制

    #主驾迎宾控制
    def ying_bin_ctrl(self, mod: str, un_mod: str):
        if self.CatCtrl('车辆控制', '主驾座椅迎宾', True, ["车门锁", "儿童锁"]):
            time.sleep(0.2)
            if pos := FindButton(mod):
                touch(pos)
                logger.info(f'{mod}操作成功！')
                return True
            elif FindButton(un_mod):
                logger.warning(f'目前已为{mod}！')
                return True
        else:
            logger.error("未找到主驾座椅迎宾按键")
            return False

    #自动雨刮灵敏度控制
    def zi_dong_yu_gua_ling_min_du_ctrl(self, mod: str):
        if self.zi_dong_yu_gua_ling_min_du():
            time.sleep(0.2)
            if self.div(text=mod).exists:
                self.div(text=mod).click()
                logger.info(f'自动雨刮灵敏度为{mod}')
                return True
            logger.error(f'自动雨刮灵敏度设为{mod}未找到')
            return False
        else:
            logger.error('自动雨刮灵敏度未找到')
            return False
    """
       车辆控制模块
    """
    #车辆控制面板
    def che_liang_kon_zhi_mian_ban(self):
        return self.CatCtrl('车辆控制', '车辆控制')

    #检查车模
    def check_che_mo_xian_shi(self):
        if self.CatCtrl('灯光', '灯光'):
            if self.che_liang_kon_zhi_mian_ban():
                time.sleep(0.2)
                if FindButton('车模'):
                    logger.info('已显示车模')
                    return True,  '已显示车模'
        logger.error('未显示车模')
        return False, '未显示车模'

    #获取车辆颜色
    def hou_qu_che_liang_yan_se(self):
        if self.CatCtrl('灯光', '灯光'):
            if self.CatCtrl('车辆控制', '车辆控制'):
                time.sleep(0.2)
                if FindButton('白色车'):
                    logger.info('车辆为白色。')
                    return True, '车辆为白色。'
                elif FindButton('黑色车'):
                    logger.info('车辆为黑色。')
                    return True, '车辆为黑色。'
                else:
                    logger.error('未匹配到车辆颜色')
                    return False, '未匹配到车辆颜色'

    #主驾座椅迎宾开
    def zhu_jia_zuo_yi_ying_bin_on(self):
       return self.ying_bin_ctrl("主驾座椅迎宾开", '主驾座椅迎宾关')

    # 主驾座椅迎宾关
    def zhu_jia_zuo_yi_ying_bin_off(self):
       return self.ying_bin_ctrl("主驾座椅迎宾关", '主驾座椅迎宾开')

    #后备箱高度记忆
    def hou_bei_xiang_gao_du_ji_yi(self):
        return self.CatCtrl('车辆控制', '后备箱高度记忆', True, ["车门锁", "儿童锁"])

    #哨兵模式
    def shao_bing_mo_shi(self):
        return self.CatCtrl('车辆控制', '哨兵模式', True, ["车门锁", "儿童锁"])

    #自动雨刮灵敏度
    def zi_dong_yu_gua_ling_min_du(self):
        return self.CatCtrl('车辆控制', '自动雨刮灵敏度', True, ["车门锁", "儿童锁"])

    #自动雨刮灵敏度低
    def zi_dong_yu_gua_ling_min_du_di(self, mod: str):
        return self.zi_dong_yu_gua_ling_min_du_ctrl('低')

    #自动雨刮灵敏度中
    def zi_dong_yu_gua_ling_min_du_zhon(self, mod: str):
        return self.zi_dong_yu_gua_ling_min_du_ctrl('中')

    #自动雨刮灵敏度高
    def zi_dong_yu_gua_ling_min_du_gao(self, mod: str):
        return self.zi_dong_yu_gua_ling_min_du_ctrl('高')

    #加油口
    def jia_you_kou(self):
        return self.CatCtrl('车辆控制', "加油口")

    #加油口开
    def jia_you_kou_on(self):
        logger.info('未开发函数，加油口开')
        return True, '未开发函数，加油口开'

    #加油口关
    def jia_you_kou_off(self):
        logger.info('未开发函数，加油口关')
        return True, '未开发函数，加油口关'

    #检查加油口开
    def check_jia_you_kou_on(self):
        logger.info('未开发函数，检查加油口开')
        return True, '未开发函数，检查加油口开'

    #检查加油口关
    def check_jia_you_kou_off(self):
        logger.info('未开发函数，检查加油口关')
        return True, '未开发函数，检查加油口关'

    #后备箱
    def hou_bei_xiang(self):
        return self.CatCtrl('车辆控制', "后备箱")

    #车窗
    def che_chuang(self):
        return self.CatCtrl('车辆控制', '车窗')

    #车门状态 （主驾车门开/主驾车门关/左后车门开/左后车门关/副驾车门开/副驾车门关/右后车门开/右后车门关）
    def check_che_men_zhuang_tai(self, mod: str):
        if self.CatCtrl('灯光', '灯光'):
            time.sleep(0.5)
            if self.CatCtrl('车辆控制', '车辆控制'):
                time.sleep(1)
                if '左后' in mod:
                    self.div.swipe(1100, 400, 600, 400, 0.5)
                    time.sleep(0.5)
                elif '副驾' in mod:
                    self.div.swipe(600, 400, 1100, 400, 0.5)
                    time.sleep(0.5)
                elif '右后' in mod:
                    self.div.swipe(600, 400, 1100, 400, 0.5)
                    time.sleep(0.5)
                    self.div.swipe(600, 400, 1100, 400, 0.5)
                    time.sleep(0.5)
                if FindButton(mod):
                    logger.info(f'{mod}成功！')
                    return True
                logger.error(f'{mod}失败！')
                return False
            logger.error('未找到车辆控制菜单')
            return False
        logger.error('未找到灯光菜单')
        return False

    #检查车模左侧状态(车模充电口关闭/车模后视镜折叠/车模后视镜展开)
    def check_che_mo_zuo_ce(self, mod: str):
        if self.CatCtrl('灯光', '灯光'):
            time.sleep(0.5)
            if self.CatCtrl('车辆控制', '车辆控制'):
                time.sleep(1)
                self.div.swipe(1100, 400, 600, 400, 0.5)
                time.sleep(0.5)
                if FindButton(mod):
                    logger.info(f'{mod}成功！')
                    return True
        logger.error(f'{mod}失败！')
        return False

    """
      车窗细节控制
    """

    #车窗全开
    def che_chuang_all_open(self):
        return self.che_chuang_ctrl('全开')

    #检查车窗全开
    def check_che_chuang_all_open(self):
        logger.info('待完成函数')
        return True, '待完成函数'

    #车窗通风
    def che_chuang_ton_feng(self):
        return self.che_chuang_ctrl('通风')

    #检查车窗通风
    def check_che_chuang_ton_feng(self):
        logger.info('待完成函数')
        return True, '待完成函数'

    #车窗全关
    def che_chuang_all_close(self):
        return self.che_chuang_ctrl('全关')

    #检查车窗全关
    def check_che_chuang_all_close(self):
        logger.info('待完成函数')
        return True, '待完成函数'

    #遮阳帘
    def zhe_yang_lian(self):
        return self.CatCtrl('车辆控制', "遮阳帘")

    #后视镜折叠
    def hou_shi_jing_zhe_die(self):
        return self.SwitchCtrl("后视镜折叠", "后视镜展开")

    #后视镜展开
    def hou_shi_jing_zhan_kai(self):
        return self.SwitchCtrl("后视镜展开", "后视镜折叠")

    #车门锁开
    def che_men_suo_on(self):
        if self.SwitchCtrl('车门锁开', '车门锁关'):
            start_time = time.time()
            while time.time() - start_time < 20:
                if FindButton('车门锁关'):
                    return True
            logger.error('车门锁开动作超时')
            return False
        return False

    #车门锁关
    def che_men_suo_off(self):
        if self.SwitchCtrl('车门锁关', '车门锁开'):
            start_time = time.time()
            while time.time() - start_time < 20:
                if FindButton('车门锁开'):
                    return True
            logger.error('车门锁关动作超时')
            return False
        return False

    #远离闭锁开
    def yuan_li_bi_suo_on(self):
        return self.yuan_li_bi_suo_area('远离闭锁开','远离闭锁关', True)

    # 远离闭锁关
    def yuan_li_bi_suo_off(self):
        return self.yuan_li_bi_suo_area('远离闭锁关', '远离闭锁开', False)

    # 近车自动解锁开
    def jin_che_zi_dong_jie_suo_on(self):
        return self.yuan_li_bi_suo_area('近车自动解锁开', '近车自动解锁关', False)

    #近车自动解锁关
    def jin_che_zi_dong_jie_suo_off(self):
        return self.yuan_li_bi_suo_area('近车自动解锁关', '近车自动解锁开', False)

    # 主驾解锁保护开
    def zhu_jia_jie_suo_bao_hu_on(self):
        return self.yuan_li_bi_suo_area('主驾解锁保护开', '主驾解锁保护关', False)

    # 主驾解锁保护关
    def zhu_jia_jie_suo_bao_hu_off(self):
        return self.yuan_li_bi_suo_area('主驾解锁保护关', '主驾解锁保护锁开', False)

    #离车上锁自动关闭车窗开
    def shang_suo_zi_dong_guan_bi_che_chuang_on(self):
        return self.yuan_li_bi_suo_area('上锁自动关闭车窗开','上锁自动关闭车窗关', True)

    #离车上锁自动关闭车窗关
    def shang_suo_zi_dong_guan_bi_che_chuang_off(self):
        return self.yuan_li_bi_suo_area('上锁自动关闭车窗关', '上锁自动关闭车窗开', False)

    # 上锁自动关闭遮阳帘开
    def shang_suo_zi_dong_guan_bi_zhe_yang_lian_on(self):
        return self.yuan_li_bi_suo_area('上锁自动关闭遮阳帘开', '上锁自动关闭遮阳帘关', False)

    # 上锁自动关闭遮阳帘关
    def shang_suo_zi_dong_guan_bi_zhe_yang_lian_off(self):
        return self.yuan_li_bi_suo_area('上锁自动关闭遮阳帘关', '上锁自动关闭遮阳帘开', False)

    #进入洗车面板
    def xi_che_mian_ban(self):
        return self.CatCtrl('车辆控制', '洗车模式', True, ["车门锁", "儿童锁"])

    #常规洗车
    def chuang_guei_xi_che(self):
        return self.xi_che_mod('常规洗车')

    #传送带洗车
    def chuan_song_dai_xi_che(self):
        if self.xi_che_mod('传送带洗车'):
            if FindButton('退出'):
                return True
            logger.error('条件不满足，进入传送带洗车失败！')
        return False

    #车辆下电
    def che_liang_xia_dian(self):
        if self.div(text="访客模式").exists:
            self.div(text="访客模式").click()
            time.sleep(0.1)
        if self.CatCtrl('车辆控制', '车辆下电', True, ["车门锁", "儿童锁"]):
            time.sleep(0.2)
            if self.div(text="车辆下电").exists:
                self.div(text="车辆下电").click()
                time.sleep(0.2)
                if self.div(text='下电').exists:
                    self.div(text='下电').click()
                    time.sleep(0.4)
                    if self.check_screen_is_on():
                        logger.info(f"车辆下电成功")
                        return True
                else:
                    logger.error(f"未找到下电按键！")
                    return False
            else:
                logger.error(f"未找到车辆下电按键！")
                return False
        else:
            logger.error(f"车辆下电失败！")
            return False

    #退出洗车模式
    def tui_chu_xi_che_mo_shi(self):
        if pos := FindButton("退出"):
            touch(pos)
            logger.info("退出洗车模式成功")
            return True
        elif FindButton("洗车模式"):
            if self.CatCtrl('车辆控制', '洗车模式', True, ["车门锁", "儿童锁"]):
                time.sleep(0.2)
                self.div(text='退出').click()
                logger.info("退出洗车模式成功")
                return True
            return False
        else:
            logger.warning("未进入洗车模式，无需退出")
            return True

    #大灯延时关闭控制    mod: "关"、"15秒"、"30秒"、"60秒"
    def da_deng_yan_shi_guan_bi_ctrl(self, mod: str):
        if self.LightCtrl("车外灯光", '秒', mod, 'text', True, ["车灯控制", '近灯光照射距离']):
            logger.info(f'大灯延时关闭设置为{mod}成功')
            return True
        logger.error(f'大灯延时关闭设置为{mod}失败')
        return True

    """
      座椅
    """

    #主驾座椅加热开启（挡位不确定）
    def zhu_jia_zuo_yi_jia_re(self):
        return self.zuo_yi_ctrl('座椅加热', '主驾座椅加热')

    #主驾座椅加热温度控制
    def zhu_jia_zuo_yi_jia_re_wen_du_kong_zhi(self):
        return self.zuo_yi_ctrl('座椅加热', '主驾座椅加热', "ctrl")

    # 主驾座椅加热关闭
    def zhu_jia_zuo_yi_jia_re_off(self):
        return self.zou_yi_dang_wei_ctrl('座椅加热', '主驾座椅加热', 'off')

    #副驾座椅加热
    def fu_jia_zuo_yi_jia_re(self):
        return self.zuo_yi_ctrl('座椅加热', '副驾座椅加热')

    #方向盘加热
    def fang_xiang_pan_jia_re(self):
        return self.zuo_yi_ctrl('座椅加热', '方向盘加热')

    #主驾座椅通风
    def zhu_jia_zuo_yi_tong_feng(self):
        return self.zuo_yi_ctrl('座椅通风', '主驾座椅通风')

    #主驾座椅通风大小控制
    def zhu_jia_zuo_yi_tong_feng_da_xiao_kong_zhi(self):
        return self.zuo_yi_ctrl('座椅通风', '主驾座椅通风', 'ctrl')

    #副驾座椅通风
    def fu_jia_zuo_yi_tong_feng(self):
        return self.zuo_yi_ctrl('座椅通风', '副驾座椅通风')

    #副驾座椅通风大小控制
    def fu_jia_zuo_yi_tong_feng_da_xiao_kong_zhi(self):
        return self.zuo_yi_ctrl('座椅通风', '副驾座椅通风', 'ctrl')
    """
       空调
    """
    #空调
    def kon_tiao(self):
        self.div.click(961, 1025)
        logger.info(f'进入空调面板成功！')
        return True

    #进入空调面板
    def goto_kon_tiao(self):
        if self.div(text='后排空调').exists:
            self.div.click(961,1025)
            time.sleep(0.3)
            self.div.click(961, 1025)
            logger.info(f'空调进入成功！')
            return True
        else:
            if self.kon_tiao():
                logger.info(f'空调进入成功！')
                return True
        logger.info(f'空调进入失败！')
        return False


    #空调单位控制【(740,100)第一档坐标，加一档 x+60】
    def kon_tiao_dang_wei_ctrl(self, dang_wei: int):
        time.sleep(0.3)
        if not self.div(text='后排空调').exists:
            if not self.goto_kon_tiao():
                logger.error('空调挡位点击失败！')
                return False
        self.div.click(740+60*(dang_wei-1),100)
        logger.info(f'空调{dang_wei}点击成功！')
        time.sleep(1)
        return True


    #空调自动模式开
    def kon_tiao_zi_dong(self):
        # return self.kon_tiao_ctrl("空调自动模式开", "空调自动模式关2")
        if self.goto_kon_tiao():
            time.sleep(0.5)
            if self.div(text="自动").exists:
                self.div.click(770, 909)
                logger.info(f"空调自动模式开启成功")
                return True
        logger.error('空调自动模式开启失败')
        return False

    #空调温度设为HI
    def kon_tiao_weng_du_HI(self,mod: str):
        flag = False
        if mod == 'right':
            for i in range(15):
                self.div.swipe(1808, 340, 1808, 550, 0.1)
                if i > 3:
                    current = self.get_cureen_weng_du(mod)
                    #print(f'当前温度为{current}')
                    if current == 31.0:
                        logger.info(f'空调{mod}温度设置为HI成功')
                        return True, f'空调{mod}温度设置为HI成功'
                time.sleep(0.1)
        elif mod == 'left':
            for i in range(15):
                self.div.swipe(114, 340, 114, 550, 0.1)
                if i > 3:
                    current = self.get_cureen_weng_du(mod)
                    #print(f'当前温度为{current}')
                    if current == 31.0:
                        logger.info(f'空调{mod}温度设置为HI成功')
                        return True, f'空调{mod}温度设置为HI成功'
                time.sleep(0.1)
        else:
            logger.error('请输入正确的参数！right/left')
            return False, '请输入正确的参数！right/left'
        logger.error(f'空调{mod}温度设为HI失败')
        return False

    #空调温度设为LO
    def kon_tiao_weng_du_LO(self,mod: str):
        if mod == 'right':
            for i in range(20):
                self.div.swipe(1808, 500, 1808, 300, 0.1)
                if i > 3:
                    current = self.get_cureen_weng_du(mod)
                    if current == 16.0:
                        logger.info(f'空调{mod}温度设置为LO成功')
                        return True, f'空调{mod}温度设置为LO成功'
                time.sleep(0.1)
        elif mod == 'left':
            for i in range(20):
                self.div.swipe(114, 500, 114, 300, 0.1)
                if i > 3:
                    current = self.get_cureen_weng_du(mod)
                    if current == 16.0:
                        logger.info(f'空调{mod}温度设置为LO成功')
                        return True, f'空调{mod}温度设置为LO成功'
                time.sleep(0.1)
        else:
            logger.error('请输入正确的参数！right/left')
            return False,'请输入正确的参数！right/left'
        logger.error(f'空调{mod}温度设为LO失败')
        return False

    # 获取当前空调温度
    def get_cureen_weng_du(self,mod):
        current_str = None
        current_weng_du = 0
        for i in range(3):
            ele_list = self.get_screen_text()
            if not self.check_text('后排空调',False)[0]:
                self.goto_kon_tiao()
            for k in range(len(ele_list)):
                if ('°' in ele_list[k]) or ('LO' in ele_list[k]) or ('HI' in ele_list[k]):
                    if mod == 'left':
                        current_str = ele_list[k]
                    else:
                        current_str = ele_list[k+1]
                    break
            if current_str != None:
                if current_str == 'HI':
                    current_weng_du = 31.0
                elif current_str == 'LO':
                    current_weng_du = 16.0
                else:
                    current_weng_du = float(current_str[:4])
                logger.info(f'当前{mod}温度为{current_weng_du}')
                return current_weng_du
            time.sleep(1)
        logger.error('当前不在空调主界面')
        return 0

    #空调开关控制
    def kon_tiao_switch_ctr(self,mod,un_mod):
        if self.goto_kon_tiao():
            time.sleep(0.2)
            self.div.click(500, 500)
            if pos := FindButton(mod):
                touch(pos)
                logger.info(f'{mod}成功')
                return True
            #print(f'{mod}未找到')
        if self.goto_kon_tiao():
            if FindButton(un_mod):
                logger.warning(f'已经为{mod}状态')
                return True
            logger.error(f'{mod}失败')
            return False
        logger.error('空调面板打开失败')
        return False

    #空调吹脸开
    def kon_tiao_chuei_lian_on(self):
        return self.kon_tiao_switch_ctr('空调吹脸开', '空调吹脸关')

    #空调吹脸关
    def kon_tiao_chuei_lian_off(self):
        return self.kon_tiao_switch_ctr('空调吹脸关', '空调吹脸开')

    #空调吹脚开
    def kon_tiao_chuei_jiao_on(self):
        return self.kon_tiao_switch_ctr('空调吹脚开', '空调吹脚关')

    #空调吹脚关
    def kon_tiao_chuei_jiao_off(self):
        return self.kon_tiao_switch_ctr('空调吹脚关', '空调吹脚开')


    # 空调吹窗开
    def kon_tiao_chuei_chuang_on(self):
        return self.kon_tiao_switch_ctr('空调吹窗开', '空调吹窗关')

    # 空调吹窗关
    def kon_tiao_chuei_chuang_off(self):
        return self.kon_tiao_switch_ctr('空调吹窗关', '空调吹窗开')

    # 改变空调温度
    def chang_weng_du(self, target_weng_du: float, current_weng_du:  float, mod):
        logger.info(f'{target_weng_du} {current_weng_du}')
        if mod == 'right':
            if current_weng_du > target_weng_du:
                count = int((current_weng_du-target_weng_du)*10/5)
                #print('count = ',count)
                # 110, 348 左上  ，左下114, 547
                # 1808, 348 右上    1808, 547 右下
                for i in range(count):
                    self.div.click(1808, 547)
                    time.sleep(1)

                current_weng_du = self.get_cureen_weng_du(mod)
                #print(current_weng_du)
                if current_weng_du == target_weng_du:
                    return True, "温度设置成功"

                for num in range(30):
                    print('30次')
                    current_weng_du = self.get_cureen_weng_du(mod)
                    if not current_weng_du:
                        return False, "温度设置失败"
                    if current_weng_du != target_weng_du:
                        self.div.click(1808, 547)
                        time.sleep(1)
                    elif current_weng_du == target_weng_du:
                        return True, "温度设置成功"
            else:
                count = int((target_weng_du - current_weng_du)*10/5)
                #print(count)
                for i in range(count):
                    self.div.click(1808, 348)
                    time.sleep(1)

                current_weng_du = self.get_cureen_weng_du(mod)
                #print(current_weng_du)
                if current_weng_du == target_weng_du:
                    return True, "温度设置成功"

                for num in range(30):
                    current_weng_du = self.get_cureen_weng_du(mod)
                    if not current_weng_du:
                        return False, "温度设置失败"
                    if current_weng_du != target_weng_du:
                        self.div.click(1808, 348)
                        time.sleep(1)
                    elif current_weng_du == target_weng_du:
                        return True, "温度设置成功"
        else:
            if current_weng_du > target_weng_du:
                count = int((current_weng_du - target_weng_du)*10/5)
                # 110, 348 左上  ，左下114, 547
                # 1808, 348 右上    1808, 547 右下
                for i in range(count):
                    self.div.click(114, 547)
                    time.sleep(1)

                current_weng_du = self.get_cureen_weng_du(mod)
                if current_weng_du == target_weng_du:
                    return True, "温度设置成功"

                for num in range(30):
                    current_weng_du = self.get_cureen_weng_du(mod)
                    if not current_weng_du:
                        return False, "温度设置失败"
                    if current_weng_du != target_weng_du:
                        self.div.click(114, 547)
                        time.sleep(1)
                    elif current_weng_du == target_weng_du:
                        return True, "温度设置成功"
            else:
                count = int((target_weng_du - current_weng_du)*10/5)
                for i in range(count):
                    self.div.click(110, 348)
                    time.sleep(1)

                current_weng_du = self.get_cureen_weng_du(mod)
                if current_weng_du == target_weng_du:
                    return True, "温度设置成功"

                for num in range(30):
                    current_weng_du = self.get_cureen_weng_du(mod)
                    if not current_weng_du:
                        return False, "温度设置失败"
                    if current_weng_du != target_weng_du:
                        self.div.click(110, 348)
                        time.sleep(1)
                    elif current_weng_du == target_weng_du:
                        return True, "温度设置成功"
        return False, '温度设置失败'

    # 空调温度控制
    def kon_tiao_weng_du_ctrl(self, weng_du: float, mod: str):
        self.kon_tiao()
        target_weng_du = 0
        if weng_du == 'HI':
            target_weng_du_num = 31.0
        elif weng_du == 'LO':
            target_weng_du_num = 16.0
        else:
            target_weng_du_num = weng_du

        current_weng_du = float(self.get_cureen_weng_du(mod))
        if not current_weng_du:
            return False, "温度设置失败"
        sta, msg = self.chang_weng_du(target_weng_du_num, current_weng_du, mod)
        if sta:
            logger.info(f'{msg}')
            return True
        logger.error(f'{msg}')
        return False

    #右侧温度设置
    def kon_tiao_right_weng_du(self, weng_du: float):
        return self.kon_tiao_weng_du_ctrl(weng_du, 'right')
    #左侧温度设置
    def kon_tiao_left_weng_du(self, weng_du: float):
        return self.kon_tiao_weng_du_ctrl(weng_du, 'left')
    #空调一档
    def kon_tiao_zi_dang_wei_1(self):
        return self.kon_tiao_dang_wei_ctrl(1)

    #空调二档
    def kon_tiao_zi_dang_wei_2(self):
        return self.kon_tiao_dang_wei_ctrl(2)

    #空调三档
    def kon_tiao_zi_dang_wei_3(self):
        return self.kon_tiao_dang_wei_ctrl(3)

    #空调四档
    def kon_tiao_zi_dang_wei_4(self):
        return self.kon_tiao_dang_wei_ctrl(4)

    #空调五档
    def kon_tiao_zi_dang_wei_5(self):
        return self.kon_tiao_dang_wei_ctrl(5)

    #空调六档
    def kon_tiao_zi_dang_wei_6(self):
        return self.kon_tiao_dang_wei_ctrl(6)

    #空调七档
    def kon_tiao_zi_dang_wei_7(self):
        return self.kon_tiao_dang_wei_ctrl(7)

    #空调八档
    def kon_tiao_zi_dang_wei_8(self):
        return self.kon_tiao_dang_wei_ctrl(8)

    #空调九档
    def kon_tiao_zi_dang_wei_9(self):
        return self.kon_tiao_dang_wei_ctrl(9)

    #空调开
    def kon_tiao_on(self):
        return self.kon_tiao_ctrl('空调打开', '空调关闭')

    #空调关
    def kon_tiao_off(self):
        return self.kon_tiao_ctrl('空调关闭', '空调打开')

    #空调外循环
    def kong_tiao_wai_xun_huan(self):
        return self.kon_tiao_xun_huan('空调外循环', ['空调自动循环', '空调内循环'])

    # 空调自动循环
    def kong_tiao_zi_dong_xun_huan(self):
        return self.kon_tiao_xun_huan('空调自动循环', ['空调外循环', '空调内循环'])

    # 空调内循环
    def kong_tiao_nei_xun_huan(self):
        return self.kon_tiao_xun_huan('空调内循环', ['空调外循环', '空调自动循环'])

    #显示耗能曲线
    def neng_hao_qu_xian(self):
        ret = self.CatCtrl('能量', '能耗曲线', True, ["反向供电", ""])
        time.sleep(0.5)
        return ret

    #离车不下电开
    def li_che_bu_xia_dian_on(self):
        if self.CatCtrl('能量', '离车不下电', True, ["反向供电", ""]):
            time.sleep(0.2)
            if (ret := self.switchs('离车不下电开', '离车不下电关')):
                if ret == 2:
                    return True
                time.sleep(0.2)
                if self.div(text='开启').exists:
                    self.div(text='开启').click()
                    logger.info("离车不下电开启成功")
                    return True
                logger.error("开启未找到,离车不下电开启失败")
                return False
        logger.error("离车不下电文本未找到！")
        return False

    #离车不下电关
    def li_che_bu_xia_dian_off(self):
        if self.CatCtrl('能量', '离车不下电', True, ["反向供电", ""]):
            time.sleep(0.2)
            if self.switchs('离车不下电关', '离车不下电开'):
                return True
            return False
    #超级省电模式面板
    def chao_ji_sheng_dian_mo_shi_mian_ban(self):
        if self.CatCtrl('能量', "超级省电模式"):
            time.sleep(0.2)
            if self.switchs('超级省电模式开', '超级省电模式关'):
                return True
            return False
        logger.error('超级省电模式文本为找到！')
        return False

    #超级省电模式开启点击(先调sheng_dian_mo_shi_mian_ban)
    def chao_ji_sheng_dian_mo_shi_on(self):
        time.sleep(0.2)
        if pos := FindButton('红开启按键'):
            touch(pos)
            logger.info("超级省电模式开启点击成功！")
            return True
        logger.error("超级省电模式开启点击失败！")
        return False

    # 超级省电模式取消点击(先调sheng_dian_mo_shi_mian_ban)
    def chao_ji_sheng_dian_mo_shi_qu_xiao(self):
        time.sleep(0.2)
        if self.div(text='取消').exists:
            self.div(text='取消').click()
            logger.info("超级省电模式取消点击成功！")
            return True
        logger.error("超级省电模式取消点击失败！")
        return False
    #超级省电模式关
    def chao_ji_sheng_dian_mo_shi_off(self):
        if self.CatCtrl('能量', "超级省电模式"):
            time.sleep(0.2)
            if self.switchs('超级省电模式关', '超级省电模式开'):
                return True
            return False
        logger.error('超级省电模式文本为找到！')
        return False

    #充电限值
    def chong_dian_xian_zhi(self):
        if self.CatCtrl('能量', "充电保护"):
            time.sleep(0.3)
            if self.div(text="充电限值").exists:
                self.div(text='充电限值').click()
                logger.info('充电限值显示成功！')
                return True
            else:
                logger.error('充电限值按键未找到！')
                return False
        else:
            logger.error('充电保护按键未找到！')
            return False

    #充电保护
    def chong_dian_bao_hu(self):
        return self.CatCtrl('能量', "充电保护")

    #车内电源延时下电开
    def che_nei_dian_yuan_yan_shi_xia_dian_on(self, setting: bool = False):
        if self.CatCtrl('能量', "能量"):
            time.sleep(0.2)
            if (ret := self.switchs('车内电源延时下电开', '车内电源延时下电关')):
                if ret == 2:
                    return True
                if self.div(text='开启').exists:
                    self.div(text='开启').click()
                    if not setting:
                        time.sleep(0.2)
                        if self.div(text='确定').exists:
                            self.div(text='确定').click()
                            logger.info('车内电源延时下电开启成功！')
                            return True
                        logger.error('确定未找到,车内电源延时下电开启失败！')
                        return False
                    logger.info('车内电源延时下电开启成功！')
                    return True
        logger.error('车内电源延时下电未找到！')
        return False

    #车内电源延时下电关
    def che_nei_dian_yuan_yan_shi_xia_dian_off(self):
        if self.CatCtrl('能量', "能量"):
            time.sleep(0.2)
            if self.switchs('车内电源延时下电关', '车内电源延时下电开'):
                return True
            return False

    #充电限值条拖动
    def chong_dian_xian_zhi_tiao_tuo_dong(self):
        if self.chong_dian_xian_zhi():
            time.sleep(0.3)
            pos = 580 #1324
            while pos<1330:
                pos += 10
                self.div.click(pos,560)
            if FindButton('99%') or FindButton('100%'):
                self.div.click(1450, 560)
                if self.div(text='充电限值').exists:
                    self.div(text='充电限值').click()
                    logger.info("充电限值条拖动正常")
                    return True
            else:
                logger.error("充电限值条拖动异常")
                return False
        else:
            logger.error("充电限值条拖动异常")
            return False

    # 充电限值控制
    def chong_dian_xian_zhi_ctrl(self, mod: str):
        if self.chong_dian_xian_zhi():
            time.sleep(0.2)
            if self.div(text=mod).exists:
                self.div(text=mod).click()
                logger.info(f'充电限值{mod}点击成功！')
                return True
        logger.error(f'充电限值{mod}点击失败！')
        return False

    #充电限值确定
    def chong_dian_xian_zhi_que_ding(self):
        return self.chong_dian_xian_zhi_ctrl('确定')

    #充电限值取消
    def chong_dian_xian_zhi_qu_xiao(self):
        return self.chong_dian_xian_zhi_ctrl('取消')

    #预约充电时间
    def yu_yue_chong_dian_shi_jian(self):
        return self.CatCtrl('能量', "预约充电时间")
    """
    系统模块
    """
   #续航里程显示模式(公里、英里、CLTC、WLTC、综合)
    def xu_hang_li_cheng_xian_shi_mo_shi(self, mod: str = None):
        if mod:
            if self.CatCtrl('系统', "单位与续航里程显示模式", True, ["隐私", ""], '系统'):
                time.sleep(0.2)
                if self.click_part_text(mod):
                    logger.info(f'续航里程显示模式{mod}点击成功！')
                    return True
                logger.error(f'续航里程显示模式{mod}点击失败！')
                return False
            logger.error('进入续航里程显示面板失败！')
            return False
        else:
            return self.CatCtrl('系统', "单位与续航里程显示模式", True, ["隐私", ""], '系统')

    #我的SHA
    def wo_de_SHA_mian_ban(self):
        if self.CatCtrl('智慧助手', '智慧助手'):
            if self.CatCtrl('系统', "系统", False, None, '系统'):
                if self.click_part_text('我的'):
                    logger.info('进入我的SHA面板成功！')
                    return True
        logger.error('进入我的SHA面板失败！')
        return False

    #获取车辆信息（车架编号/车牌号）
    def huo_qu_che_liang_xin_xi(self, name: str):
        time.sleep(0.2)
        if self.check_text('尚界')[0]:
            text_list = self.get_screen_text()
            che_pai = ''
            che_jia = ''
            for num, ele in enumerate(text_list):
                if ele == '车架编号':
                    che_pai = text_list[num+1]

                if "SH" in ele and '尚界' not in ele:
                    che_jia = ele

            if name == '车牌号':
                logger.info(f'{name}获取成功：{che_pai}')
                return True, che_pai
            elif name == '车架编号':
                logger.info(f'{name}获取成功：{che_jia}')
                return True, che_jia
        logger.error('未进入我的SHA面板')
        return False , '未进入我的SHA面板'

    #系统连点并同意
    def xi_ton_ton_yi(self):
        if self.CatCtrl('系统', "系统", False, None, '系统', 'picture'):
            time.sleep(0.2)

            if pos := FindButton('系统'):
                for i in range(15):
                    touch(pos)
                if self.div(text='同意').exists:
                    self.div(text='同意').click()
                    # 等待维修与检测显示
                    start = time.time()
                    while time.time() - start < 10:
                        if self.div(text='维修与检测').exists:
                            break
                    logger.info('系统显示成功！')
                    return True
                logger.error('同意未找到！')
        logger.error('系统显示失败！')
        return False

    #车辆信息显示（IVI）
    def che_liang_xin_xi_xian_shi_mian(self, them: str):
        if self.xi_ton_ton_yi():
            time.sleep(0.2)
            if self.div(text='车辆信息显示').exists:
                self.div(text='车辆信息显示').click()
                time.sleep(0.3)
                for i in range(6):
                    text_list = self.get_screen_text()
                    for num, ele in enumerate(text_list):
                        if them in ele:
                            if len(text_list) > num+1:
                                text = text_list[num+1]
                                logger.info(f'{them}获取成功：{text}')
                                return True, text
                            else:
                                logger.error(f'目标元素和预期不同数组越界')
                                return False, f'目标元素和预期不同数组越界'
                    if i<3:
                        self.sweep_down()
                        time.sleep(0.2)
                    else:
                        self.sweep_up()
                        time.sleep(0.2)
                logger.error(f'{them}未找到！')
                return False,f'{them}未找到！'
            logger.error(f'车辆信息显示未找到！')
            return False, '车辆信息显示未找到！'

    #获取其他版本号（TBOX）
    def hou_qu_qi_ta_ban_ben_hao(self, mod: str):
        if self.xi_ton_ton_yi():
            time.sleep(0.2)
            if self.div(text='车辆信息显示').exists:
                self.div(text='车辆信息显示').click()
                time.sleep(0.3)
                for i in range(3):
                    if self.div(text='其他版本号').exists:
                        self.div(text='其他版本号').click()
                        start_time = time.time()
                        while time.time() - start_time < 10:
                            if self.div(text='参数版本号').exists:
                                logger.info('其他版本号面板打开成功！')
                                break
                        for k in range(9):
                            text_list = self.get_screen_text(False)
                            for index, ele in enumerate(text_list):
                                if mod in ele:
                                    logger.info(f'{mod}的版本为{text_list[index+1]}')
                                    return True, text_list[index+1]
                            self.sweep_page_down()
                            time.sleep(0.3)
                    self.sweep_page_down()
                    time.sleep(0.5)
        logger.error('获取其他版本号失败！')
        return False, '获取其他版本号失败！'


    #权限管理面板(权限、应用)
    def quan_xian_guan_li_mian_ban(self, mod: str):
        if self.CatCtrl('系统', "权限管理", True, ['隐私', '隐私'], '系统'):
            time.sleep(0.2)
            if self.div(text=mod).exists:
                self.div(text=mod).click()
                logger.info(f'权限管理面板{mod}点击成功！')
                return True
            logger.error(f'权限管理面板{mod}点击失败！')
            return False
        logger.error('权限管理未找到！')
        return False

    #维修模式开
    def wei_xiu_mo_shi_on(self):
        if self.xi_ton_ton_yi():
            time.sleep(0.2)
            if self.switchs('维修模式开', '维修模式关'):
                return True
            return False
        logger.error('维修模式开失败！')
        return False

    #维修模式关
    def wei_xiu_mo_shi_off(self):
        if self.xi_ton_ton_yi():
            if (ret := self.switchs('维修模式关', '维修模式开')):
                if ret == 2:
                    return True
                time.sleep(0.2)
                if self.div(text='退出').exists:
                    self.div(text='退出').click()
                    logger.info('维修模式关成功！')
                    return True
        logger.error('维修模式关失败！')
        return False

    #检测控制
    def jian_ce_ctrl(self,enum_name: str, mod: str, start: str = '开始检测'):
        time.sleep(0.2)
        if self.div(text='车辆检测').exists:
            self.div(text='车辆检测').click()
            time.sleep(0.2)
            if self.div(text=enum_name).exists:
                self.div(text=enum_name).click()
                time.sleep(0.2)
                if self.div(text=mod).exists:
                    self.div(text=mod).click()
                    if start and self.div(text=start).exists:
                        self.div(text=start).click()
                        logger.info(f'{mod}检测点击成功！')
                        return True
                logger.error(f'{mod}未找到，{mod}检测点击失败')
                return False
            logger.error(f'{enum_name}未找到，{mod}检测点击失败')
            return False
        logger.error(f'车辆检测未找到，{mod}检测点击失败')
        return False

    #GPS检测开启
    def GPS_jian_ce_kai_qi(self):
        if self.jian_ce_ctrl('设备检测', 'GPS'):

            if self.div(text='允许本次使用').exists:
                self.div(text='允许本次使用').click()
            logger.info("GPS检测开启成功！")
            return True
        logger.error('GPS检测超时，开启失败！')
        return False

    #语言和时间面板：
    def yu_yan_he_shi_jian_mian_ban(self):
        if self.div(text='English').exists:
            logger.info('语言和时间面板已进入！')
            return True
        #中文版
        if self.CatCtrl('系统', "语言和时间", True, ['隐私', '语言和时间'], '系统'):
            return True

        #英文版
        if not click_button('设置'):
            if click_button('主界面'):
                time.sleep(0.3)
                click_button('设置')
            else:
                logger.error('主界面未找到,语言和时间面板进入失败.')
                return False
        time.sleep(0.3)
        for i in range(3):
            if self.div(text='System').exists:
                self.div(text='System').click()
                time.sleep(0.2)
                self.sweep_page_down()
                time.sleep(0.3)
                if self.click_part_text('Language'):
                    logger.info('语言和时间面板已进入！')
                    return True
                break
            self.sweep_down()
            time.sleep(0.3)
        logger.error('语言和时间面板进入失败！')
        return False

    #语言和时间设置（中文、English、12、24）
    def yu_yan_he_shi_jian_set(self, mod):
        time.sleep(0.2)
        if self.div(text='English').exists or self.yu_yan_he_shi_jian_mian_ban():
            time.sleep(0.2)
            if type(mod) == int:
                mod = str(mod)
            if self.click_part_text(mod):
                logger.info(f'{mod}设置成功！')
                return True,f'{mod}设置成功！'
            logger.error(f'{mod}设置失败！')
            return False,f'{mod}设置失败！'
        logger.error('语言和时间面板未进入失败！')
        return False,f'语言和时间面板未进入失败！'

    #系统更新面板
    def xi_ton_geng_xin_mian_ban(self):
        return self.CatCtrl('系统', "系统更新", False, None, '系统')

    #系统重置面板
    def xi_ton_chong_zhi_mian_ban(self):
        return self.CatCtrl('系统', "重置", False, None, '系统')

    #权限管理(权限/应用, 查看目标 )
    def quan_xian_guan_li(self, mod: str, target: str):
        if self.CatCtrl('系统', "权限管理", False, None, '系统'):
            time.sleep(0.2)
            if self.div(text=mod).exists:
                self.div(text=mod).click()
                time.sleep(0.2)
                count = 2
                if mod == '应用':
                    count = 8
                for i in range(count):
                    if self.div(text=target).exists:
                        self.div(text=target).click()
                        logger.info(f'{target}权限管理点击成功！')
                        return True
                    self.sweep_page_down()
                    time.sleep(0.3)
                logger.error(f'{target}权限管理未找到，{target}权限管理点击失败！')
                return False
        logger.error('权限管理面板进入失败！')
        return False

    #检查权限(禁止/仅使用期间允许/每次使用询问)
    def check_quan_xian(self, target: str):
        if FindButton(target):
            logger.info(f'当前为{target}权限！')
            return True
        logger.error(f'当前权限不为{target}权限！')
        return False

    #检查禁止权限
    #获取权限
    def huo_qu_quan_xian(self):
        if FindButton('仅使用期间允许'):
            logger.info('获取相机权限成功,<仅使用期间允许>')
            return True,'仅使用期间允许'
        elif FindButton('每次使用询问'):
            logger.info('获取相机权限成功,<每次使用询问>')
            return True,'每次使用询问'
        elif FindButton('禁止'):
            logger.info('获取相机权限成功,<禁止>')
            return True,'禁止'
        else:
            logger.error('获取相机权限失败！')
            return False,'获取权限失败！'

    #改变权限
    def change_quan_xian(self, change: str):
        if change == '每次使用询问':
            self.div.click(1846, 530)
        elif change == '仅使用期间允许':
            self.div.click(1846, 626)
        elif change == '禁止':
            self.div.click(846, 722)
        else:
            logger.error('权限选项不存在！')
            return False
        time.sleep(0.2)
        if self.div(text='仍然拒绝').exists:
            self.div(text='仍然拒绝').click()
        logger.info(f'权限已改变为{change}点击成功！')
        return True


    #获取照相模块机权限（相机，每次使用询问、仅使用期间允许、禁止）    (1846, 530) (1846, 626) (1846, 722)
    def zhao_xian_ji_quan_xian(self, mod: str, change: str = None):
        if self.quan_xian_guan_li('权限', '相机'):
            time.sleep(0.2)
            if pos := FindButton(mod):
                touch(pos)
                time.sleep(0.2)
                if change:
                    sta, ret = self.huo_qu_quan_xian()
                    if sta:
                        return self.change_quan_xian(change), ret
                    return sta, ret
                else:
                    return self.huo_qu_quan_xian()

    """
      驾驶模块
    """
    #驾驶菜单的下部分控制
    #mod_agine_pic_click 是否进行二次点击
    def JiaShiDownCtrl(self, mod: str , mod_agine_pic_click: bool = True):
        if self.CatCtrl("驾驶", "车身稳定性系统", True, ['驾驶模式', '场景辅助'], "驾驶") and \
            self.CatCtrl("驾驶", mod, True, ['驾驶模式', '场景辅助'], "驾驶"):
            # mod是否进行二次点击
            if mod_agine_pic_click:
                time.sleep(0.2)
                if click_button(mod):
                    logger.info(f"进入{mod}成功！")
                    return True
            return True
        logger.info(f"进入{mod}式失败！")
        return False

    #拖车模式
    def tuo_che_mo_shi(self):
        if self.JiaShiDownCtrl("拖车模式", False):
            time.sleep(0.2)
            if (pos := self.switchs('拖车模式开', '拖车模式关')):
                if pos == 2:
                    return True
                if pos := FindButton("开启按键"):
                    touch(pos)
                    logger.info('拖车模式开启成功！')
                    return True
        logger.error("前提条件不满足，未弹出开启按键！")
        return False

    #辅助场景区域
    def fu_zhu_chang_jin(self, mod: str, un_mod: str):
        if self.JiaShiDownCtrl('车身稳定性系统', False):
            time.sleep(0.2)
            if self.switchs(mod, un_mod):
                return True
        logger.error(f"{mod}模式失败！")
        return False

    #陡坡缓降开
    def dou_po_huan_jiang_on(self):
        if self.fu_zhu_chang_jin('陡坡缓降开', '陡坡缓降关'):
            return True
        return False

    #检查陡坡缓降开
    def check_dou_po_huan_jiang_on(self):
        time.sleep(0.2)
        if FindButton('陡坡缓降开'):
            logger.error('陡坡缓降开启失败')
            return False
        logger.info('陡坡缓降开启成功！')
        return True

    #车身稳定性系统关
    def che_shen_wen_ding_xing_xi_ton_off(self):
        if self.fu_zhu_chang_jin('车身稳定性系统关', '车身稳定性系统开'):
            return True
        return False

    #检查车身稳定性系统关
    def check_che_shen_wen_ding_xing_xi_ton_off(self):
        time.sleep(0.2)
        if FindButton('车身稳定性系统关'):
            logger.error('车身稳定性系统关闭失败！')
            return True
        logger.info('车身稳定性系统关闭成功！')
        return False

    #退出拖车模式
    def tuei_chu_tuo_che_mo_shi(self):
        if self.JiaShiDownCtrl("拖车模式", False):
            time.sleep(0.2)
            if self.switchs('拖车模式关', '拖车模式开'):
                return True
        logger.error("退出拖车模式失败！")
        return False

    #电子手刹开
    def dian_zi_shou_sha_on(self):
        if self.JiaShiDownCtrl("电子手刹", False):
            time.sleep(0.2)
            if (pos := self.switchs('电子手刹开', '电子手刹关')):
                if pos == 2:
                    return True
                time.sleep(3)
                if FindButton('电子手刹关'):
                    logger.info('电子手刹开启成功！')
                    return True
        logger.error("前提条件不满足，电子手刹开启失败！")
        return False

    #电子手刹关
    def dian_zi_shou_sha_off(self):
        if self.JiaShiDownCtrl("电子手刹", False):
            time.sleep(0.2)
            if (pos := self.switchs('电子手刹关', '电子手刹开')):
                if pos == 2:
                    return True
                time.sleep(3)
                if FindButton('电子手刹开'):
                    logger.info('电子手刹关闭成功！')
                    return True
        logger.error("前提条件不满足，电子手刹关闭失败！")
        return False

    # 路面辅助模式面板
    def lu_mian_fu_zhu_mo_shi_mian_ban(self):
        return self.JiaShiDownCtrl("路面辅助模式")

    #路面辅助模式--湿滑模式
    def shi_hua_mo_shi(self):
        if self.JiaShiDownCtrl("路面辅助模式"):
            time.sleep(0.2)
            return self.switchs('湿滑模式开', '湿滑模式关')
        return False

    # 路面辅助模式--雪地模式
    def xue_di_mo_shi(self):
        if self.JiaShiDownCtrl("路面辅助模式"):
            time.sleep(0.2)
            return self.switchs('雪地模式开', '雪地模式关')
        return False


    #疲劳分神监测面板
    def pi_lao_fen_shen_jian_ce_mian_ban(self):
        return self.JiaShiDownCtrl('疲劳分神监测', False)

    #疲劳监测开
    def pi_lao_jian_ce_on(self):
        time.sleep(0.2)
        if self.switchs('疲劳监测开', '疲劳监测关'):
            return True
        return False

    #疲劳监测关
    def pi_lao_jian_ce_off(self):
        time.sleep(0.2)
        if self.switchs('疲劳监测关', '疲劳监测开'):
            return True
        return False

    #分神监测开
    def fen_shen_jian_ce_on(self):
        time.sleep(0.2)
        if self.switchs('分神监测开', '分神监测关'):
            return True
        return False

    #分神监测关
    def fen_shen_jian_ce_off(self):
        time.sleep(0.2)
        if self.switchs('分神监测关', '分神监测开'):
            return True
        return False

    #驾驶中间模块控制开关
    def jia_shi_mid_ctrl(self, mod: str, un_mod: str):
        if self.div(text='场景辅助').exists:
            self.sweep_page_up()
            time.sleep(0.2)
        if self.CatCtrl("驾驶", "减速缓行", True, ['驾驶模式', '场景辅助']) and self.CatCtrl("驾驶", '自动驻车', True,
                                                                                             ['驾驶模式', '场景辅助']):
            if self.switchs(mod, un_mod):
                return True
            return False
        logger.error(f'{mod}按键未找到！')
        return False

    # 减速缓行开
    def jian_su_huan_xing_on(self):
        return self.jia_shi_mid_ctrl('减速缓行开', '减速缓行关')

    # 减速缓行关
    def jian_su_huan_xing_off(self):
        return self.jia_shi_mid_ctrl('减速缓行关', '减速缓行开')

    #自动驻车开
    def zi_dong_zhu_che_on(self):
        return self.jia_shi_mid_ctrl('自动驻车开','自动驻车关')

    #自动驻车关
    def zi_dong_zhu_che_off(self):
        return self.jia_shi_mid_ctrl('自动驻车关','自动驻车开')

    # 舒适制动开
    def shu_shi_zhi_dong_on(self):
        return self.jia_shi_mid_ctrl('舒适制动开', '舒适模制动关')

    #检查舒适制动开
    def check_shu_shi_zhi_dong_on(self):
        time.sleep(0.2)
        if FindButton('舒适制动开'):
            logger.info('舒适制动开启失败！')
            return True
        logger.error('舒适制动开启成功！')
        return False

    #检查自动驻车开
    def check_zi_dong_zhu_che_on(self):
        time.sleep(0.2)
        if FindButton('自动驻车开'):
            logger.info('自动驻车开启失败！')
            return True
        logger.error('自动驻车开启成功！')
        return False

    #节能模式
    def jie_neng_mo_shi(self):
        return self.CatModCtrl("节能模式")

    #舒适模式
    def shu_shi_mo_shi(self):
        return self.CatModCtrl("舒适模式")

    #运动模式
    def yun_dong_mo_shi(self):
        return self.CatModCtrl("运动模式")

    #个性化模式
    def ge_xing_hua_mo_shi(self, click_ok: bool = True):
        if self.CatModCtrl("个性化模式"):
            if self.div(text='个性化').exists:
                self.div(text='个性化').click()
                time.sleep(0.2)
                if click_ok and self.div(text='确定').exists:
                    self.div(text='确定').click()
            return True
        return False

    #打开个性化面板
    def ge_xing_hua_mian_ban(self):
        if self.ge_xing_hua_mo_shi():
            if self.div(text='个性化').exists:
                self.div(text='个性化').click()
                logger.info("打开个性化面板成功！")
                return True
        logger.error("打开个性化面板失败！")
        return False

    #个性化面板内部控制（区分区域，下滑参数，是否用坐标点击）
    def ge_xing_hua_mian_ban_ctrl(self, area_name: str, mod, sweep_down: bool = False, zou_biao: str = False):
        mod_dict = {
            '标准1': (960, 300),
            '标准2': (960, 524),
            '标准3': (773, 748),
        }
        if self.div(text='转向模式').exists:
            if not self.div(text=area_name).exists:
                if sweep_down:
                    self.sweep_page_down()
                    time.sleep(0.4)
                else:
                    self.sweep_page_up()
                    time.sleep(0.4)
            if zou_biao:
                self.div.click(mod_dict[mod][0], mod_dict[mod][1])
            else:
                if self.div(text=mod).exists:
                    self.div(text=mod).click()
            logger.info(f"{mod}模式点击成功！")
            return True
        logger.error(f"未进入个性化面板,进入{mod}模式失败")
        return False

    #制动回收强度高(能量回收)
    def zhi_dong_hu_shuo_qing_du_gao(self):
        #判断 减速缓行 模式是不是关的
        if self.jian_su_huan_xing_off():
            if self.ge_xing_hua_mian_ban():
                time.sleep(0.2)
                if self.ge_xing_hua_mian_ban_ctrl('高', '高', True):
                    time.sleep(0.2)
                    if self.div(text='确定').exists:
                        self.div(text='确定').click()
                        logger.info('制动回收强度高点击成功！')
                        return True
                logger.error('制动回收强度高点击失败！')
                return False
        else:
            logger.error("减速缓刑模式没有关闭，无法切换 制动的强度为高")


    #制动回收强度标准(能量回收)
    def zhi_dong_hu_shuo_qing_du_biao_zhuen(self):
        if self.jian_su_huan_xing_off():
            if self.ge_xing_hua_mian_ban():
                time.sleep(0.2)
                if self.ge_xing_hua_mian_ban_ctrl('高', '标准3', True, True):
                    time.sleep(0.2)
                    if self.div(text='确定').exists:
                        self.div(text='确定').click()
                        logger.info('制动回收强度标准点击成功！')
                        return True
                logger.error('制动回收强度标准点击失败！')
                return False
        else:
            logger.error("减速缓刑模式没有关闭，无法切换 制动的强度为 标准")

    #检查能量回收标准\高的切换
    def check_zhi_dong_hu_shuo_qing_du_gai_bain(self):
        if self.zhi_dong_hu_shuo_qing_du_biao_zhuen():
            time.sleep(0.2)
            if self.ge_xing_hua_mian_ban():
                time.sleep(0.2)
                self.sweep_page_down()
                time.sleep(0.5)
                if FindButton('制动回收标准'):
                    logger.info('切换为能量回收标准成功')
                    if self.zhi_dong_hu_shuo_qing_du_gao():
                        time.sleep(0.2)
                        if self.ge_xing_hua_mian_ban():
                            time.sleep(0.2)
                            self.sweep_page_down()
                            time.sleep(0.5)
                            if FindButton('制动回收高'):
                                logger.info('切换为能量回收高成功')
                                logger.info('能量回收高和标准来回切换成功')
                                return True, '能量回收高和标准来回切换成功'
        logger.error('能量回收高和标准来回切换失败')
        return False, '能量回收高和标准来回切换失败'



    """
      灯光模块
    """
    #灯光主开关关闭
    def deng_guang_zhu_kai_guan_off(self):
        if self.LightCtrl("车外灯光", '车灯控制', "关闭"):
            logger.info("灯光主开关关闭成功！")
            return True
        logger.error("灯光主开关关闭失败！")
        return False

    #灯光主开关为auto（自动）
    def deng_guang_zhu_kai_guan_auto(self):
        if self.LightCtrl("车外灯光", '车灯控制', "自动"):
            logger.info("灯光主开关设为自动成功！")
            return True
        logger.error("灯光主开关设为自动失败！")
        return False

    #打开位置灯
    def wei_zhi_deng_on(self):
        if (tmp := self.LightCtrl("车外灯光", '车灯控制', "位置灯开", "picture")):
            if tmp == 1:
                return True
            elif tmp == 2:
                time.sleep(0.2)
                if FindButton('位置灯关'):
                    logger.info("位置灯关已经开启了")
                    return True
                else:
                    logger.error("打开位置灯失败！")
                    return False
        else:
            logger.error("打开位置灯失败！")
            return False

    #检查位置灯状态
    def check_wei_zhi_deng_status(self):
        logger.info('未完成函数，检查位置灯状态')
        return True, '未完成函数，检查位置灯状态'

    #打开近光灯
    def jin_guang_deng_on(self):
        if tmp := self.LightCtrl("车外灯光", '车灯控制', "近光灯开", "picture"):
            if tmp == 1:
                return True
            elif tmp == 2:
                time.sleep(0.2)
                if FindButton('近光灯关'):
                    logger.info("近光灯关已经开启了")
                    return True
                else:
                    logger.error("打开近光灯失败！")
                    return False
        else:
            logger.error("打开近光灯失败！")
            return False

    # 检查近光灯开
    def check_jin_guang_deng_on(self, msg: bool = True):
        if self.CatCtrl('车辆控制', '车辆控制'):
            if self.CatCtrl('灯光','灯光'):
                if FindButton('近光灯开图标'):
                    logger.info("车模近光灯已开启") if msg else None
                    return True, '车模近光灯已开启'
        logger.error("车模近光开启失败") if msg else None
        return False, '车模近光开启失败'

    #检查近光灯关闭
    def check_jin_guang_deng_off(self):
        if not self.check_jin_guang_deng_on(False)[0]:
            logger.info('近光灯关闭成功')
            return True, '近光灯关闭成功'
        logger.error('近光灯未关闭')
        return False, '近光灯未关闭'

    # 检查远光灯开
    def check_yuan_guang_deng_on(self, msg: bool = True):
        if self.CatCtrl('车辆控制', '车辆控制'):
            if self.CatCtrl('灯光','灯光'):
                if FindButton('远光灯开图标'):
                    logger.info("车模远光灯已开启") if msg else None
                    return True, '车模远光灯已开启'
        logger.error("车模远光开启失败") if msg else None
        return False, '车模远光开启失败'

    #检查远光灯关闭
    def check_yuan_guang_deng_off(self):
        if not self.check_yuan_guang_deng_on(False)[0]:
            logger.info('远光灯关闭成功')
            return True, '远光灯关闭成功'
        logger.error('远光灯未关闭')
        return False, '远光灯未关闭'

    # 打开后雾灯
    def hou_wu_deng_on(self):
        ret = self.LightCtrl("灯光", '车灯控制', "后雾灯开", 'picture')
        if ret == 1:
            logger.info("后雾灯打开成功！")
            return True
        elif ret == 2:
            if FindButton('后雾灯关'):
                logger.info("后雾灯已打开")
                return True
        logger.error("后雾灯打开失败！")
        return False

    # 关闭后雾灯
    def hou_wu_deng_off(self):
        ret = self.LightCtrl("灯光", '车灯控制', "后雾灯关", 'picture')
        if ret == 1:
            logger.info("后雾灯关闭成功！")
            return True
        elif ret == 2:
            if FindButton('后雾灯开'):
                logger.info("后雾灯已关闭")
                return True
        logger.error("后雾灯关闭失败！")
        return False

    # 大灯延时
    def da_deng_yan_shi_guan_bi_15s(self):
        return self.da_deng_yan_shi_guan_bi_ctrl('15秒')

    def da_deng_yan_shi_guan_bi_30s(self):
        return self.da_deng_yan_shi_guan_bi_ctrl('30秒')

    def da_deng_yan_shi_guan_bi_60s(self):
        return self.da_deng_yan_shi_guan_bi_ctrl('60秒')

    def da_deng_yan_shi_guan_bi_off(self):
        return self.da_deng_yan_shi_guan_bi_ctrl('关')
    """
      车内灯光
    """
    #车内灯光面板打开
    def che_nei_deng_guang_mian_ban(self):
        return self.CatCtrl('灯光', '车内灯光')

    #检查车内灯光面板打开
    def check_che_nei_deng_guang_mian_ban(self):
        if self.div(text='极光').exists or self.div(text='灯光效果').exists:
            logger.info('车内灯光面板打开成功')
            return True

    #车内灯光点击主题
    def zhu_ti(self):
        return self.In_Light_Ctrl("车内灯光", "主题", "主题")

    #车内灯光极光主题按钮
    def ji_guang_zhu_ti(self):
        return self.In_Light_Ctrl("车内灯光", "主题", "极光", 'picture', False, None)

    #车内灯篝火光主题按钮
    def gou_huo_zhu_ti(self):
        return self.In_Light_Ctrl("车内灯光", "主题", "篝火", 'picture', False, None)

    #车内灯光晨曦主题按钮
    def chen_xi_zhu_ti(self):
        return self.In_Light_Ctrl("车内灯光", "主题", "晨曦", 'picture', False, None)

    #车内灯光月影主题按钮
    def yue_ying_zhu_ti(self):
        return self.In_Light_Ctrl("车内灯光", "主题", "月影", 'picture', False, None)

    #氛围灯开
    def fen_wei_deng_on(self):
        if self.CatCtrl('灯光', '车内灯光'):
            time.sleep(0.4)
            self.sweep_page_up()
            time.sleep(0.3)
            return self.switchs('氛围灯开', '氛围灯关')
        logger.error('氛围灯打开失败,未找到车内灯光！')
        return False

    #氛围灯关
    def fen_wei_deng_off(self):
        if self.CatCtrl('灯光', '车内灯光'):
            time.sleep(0.4)
            self.sweep_page_up()
            time.sleep(0.3)
            return self.switchs('氛围灯关', '氛围灯开')
        logger.error('氛围灯关闭失败,未找到车内灯光！')
        return False

    #氛围灯自定义按钮
    def fen_wei_deng_zi_ding_yi(self):
        return self.In_Light_Ctrl("车内灯光", "自定义", '自定义')

    #氛围灯环绕光按钮
    def fen_wei_deng_huan_rao_guang(self):
        return self.In_Light_Ctrl("车内灯光", "自定义", '环绕光')

    #氛围灯点缀光按钮
    def fen_wei_deng_dian_zhuei_guang(self):
        return self.In_Light_Ctrl("车内灯光", "自定义", '点缀光')

    #氛围灯同步
    def fen_wei_deng_ton_bu(self):
        return self.In_Light_Ctrl("车内灯光", "同步", '同步')

    #氛围灯音乐律动
    def fen_wei_deng_yin_yue_lu_dong(self):
        return self.In_Light_Ctrl("车内灯光", "音乐律动", '音乐律动', "text", True, ["点缀光", "灯光设置"])

    #氛围灯静止
    def fen_wei_deng_jing_zhi(self):
        return self.In_Light_Ctrl("车内灯光", "静止", '静止', "text", True, ["点缀光", "灯光设置"])

    def feng_wei_deng_down_ctrl(self, mod: str):
        if self.CatCtrl("灯光", "车内灯光"):
            time.sleep(0.2)
            if pos := FindButton(mod):
                touch(pos)
                logger.info(f'{mod}操作成功！')
                return True
            self.sweep_page_down()
            time.sleep(0.2)
            if pos := FindButton(mod):
                touch(pos)
                logger.info(f'{mod}操作成功！')
                return True
            self.sweep_page_down()
            time.sleep(0.2)
            if pos := FindButton(mod):
                touch(pos)
                logger.info(f'{mod}操作成功！')
                return True
        logger.error(f'{mod}按键未找到！')
        return False

    #照明灯自动开启开
    def zhao_ming_deng_zi_dong_kai_qi_on(self):
        return self.feng_wei_deng_down_ctrl('照明灯自动开启开')

    #照明灯自动开启关
    def zhao_ming_deng_zi_dong_kai_qi_off(self):
        return self.feng_wei_deng_down_ctrl('照明灯自动开启关')

    #场景灯效开
    def chang_jing_deng_xiao_on(self):
        return self.feng_wei_deng_down_ctrl('场景灯效开')

    #场景灯效关
    def chang_jing_deng_xiao_off(self):
        return self.feng_wei_deng_down_ctrl('场景灯效关')

    #近光灯照射距离近
    def jin_guang_deng_zhao_she_ju_li_jin(self):
        return self.In_Light_Ctrl("车外灯光", "近", '近', "text", True, ["智慧灯光", "大灯延时关闭"])

    #近光灯照射距离较近
    def jin_guang_deng_zhao_she_ju_li_jiao_jin(self):
        return self.In_Light_Ctrl("车外灯光", "较近", '较近', "text", True, ["智慧灯光", "大灯延时关闭"])

    #近光灯照射距离较远
    def jin_guang_deng_zhao_she_ju_li_jiao_yuan(self):
        return self.In_Light_Ctrl("车外灯光", "较远", '较远', "text", True, ["智慧灯光", "大灯延时关闭"])

    # 近光灯照射距离远
    def jin_guang_deng_zhao_she_ju_li_yuan(self):
        return self.In_Light_Ctrl("车外灯光", "较远", '远', "text", True, ["智慧灯光", "大灯延时关闭"])

    #远光灯智能调节开
    def yuan_guang_deng_zhi_neng_tiao_jie_on(self):
        if self.CatCtrl("灯光", "车外灯光"):
            time.sleep(0.2)
            self.sweep_page_down()
            time.sleep(0.4)
            return self.switchs('远光灯智能调节开', '远光灯智能调节关')


    #远光灯智能调节关
    def yuan_guang_deng_zhi_neng_tiao_jie_off(self):
        if self.CatCtrl("灯光", "车外灯光"):
            time.sleep(0.2)
            self.sweep_page_down()
            time.sleep(0.4)
            return self.switchs('远光灯智能调节关', '远光灯智能调节开')
    """
    显示模块
    """

    #显示模块控制
    def xian_shi_ctrl(self, mod: str, sweep_down: bool = False, sweep_names: list = None):
        return self.CatCtrl('显示', mod, sweep_down, sweep_names)

    #桌面壁纸 （本地壁纸、更多壁纸）
    def bi_zhi_ctrl(self, mod: str):
        if self.xian_shi_ctrl('桌面'):
            time.sleep(0.2)
            if self.div(text=mod).exists():
                self.div(text=mod).click()
                time.sleep(2)
                logger.info(f'{mod}点击操作成功！')
                return True
            logger.error(f'{mod}按键未找到！')
            return False
        logger.error('桌面按键未找到！')
        return False

    #萌宠壁纸开
    def meng_chong_bi_zhi_on(self):
        if self.bi_zhi_ctrl('更多壁纸'):
            start_time = time.time()
            while time.time() - start_time < 8:
                if self.div(text='萌宠壁纸').exists:
                    if self.switchs('熊猫壁纸开','熊猫壁纸关'):
                        logger.info('萌宠壁纸开启成功')
                        return True
                    logger.error('萌宠壁纸开启失败')
                    return False
            logger.error('壁纸选择超时')
            return False
    #检查熊猫壁纸开
    def check_meng_chong_bi_zhi_on(self):
        if FindButton('熊猫壁纸关'):
            logger.info('熊猫壁纸已开启')
            return True,  '熊猫壁纸已开启'

    #显示模式自适应
    def zi_shi_yin_mo_shi(self):
        if self.xian_shi_ctrl('显示模式'):
            ele = self.div(text='显示模式')
            if ele.exists():
                x, y = ele.center()
                self.div.click(x-440, y+95)
                logger.info('显示模式自适应模式点击成功')
                return True
        logger.error('显示模式自适应模式点击失败')
        return True

    #显示模式深色
    def shen_se_mo_shi(self):
        return self.xian_shi_ctrl('深色')

    #显示模式浅色
    def qian_se_mo_shi(self):
        return self.xian_shi_ctrl('浅色')

    #亮度控制
    def lian_du_ctrl(self, mod: str, un_mod: str):
        if self.xian_shi_ctrl('高级显示设置', True, ['显示模式', '亮度']):
            if pos := FindButton(mod):
                x, y = pos
                pos = (x+230, y)
                touch(pos)
                logger.info(f'{mod}操作成功！')
                return True
            elif FindButton(un_mod):
                logger.warning(f'目前已经为{mod}状态！')
                return True
            logger.error(f'{mod}操作失败')
            return False

    #中控自动亮度开
    def zhon_kong_zi_don_liang_du_on(self):
        return self.lian_du_ctrl('中控自动亮度开', '中控自动亮度关')

    #中控自动亮度关
    def zhon_kong_zi_don_liang_du_off(self):
        return self.lian_du_ctrl('中控自动亮度关', '中控自动亮度开')

    #仪表盘自动亮度开
    def yi_biao_pan_zi_don_liang_du_on(self):
        return self.lian_du_ctrl('仪表盘自动亮度开', '仪表盘自动亮度关')

    #仪表盘自动亮度关
    def yi_biao_pan_zi_don_liang_du_off(self):
        return self.lian_du_ctrl('仪表盘自动亮度关', '仪表盘自动亮度开')

    #仪表面板
    def yi_biao_mian_ban(self):
        return self.xian_shi_ctrl('仪表')

    #仪表主题控制
    def yi_biao_zhu_ti_ctrl(self, mod: str):
        time.sleep(0.2)
        if self.div(text='仪表主题').exists:
            if self.div(text=mod).exists:
                self.div(text=mod).click()
                logger.info(f'仪表主题{mod}点击成功！')
                return True
        logger.error(f'未进入仪表面板，仪表主题{mod}点击失败！')
        return False

    #仪表主题场景
    def yi_biao_zhu_ti_chang_jing(self):
        return self.yi_biao_zhu_ti_ctrl('场景')

    #仪表主题地图
    def yi_biao_zhu_ti_di_tu(self):
        return self.yi_biao_zhu_ti_ctrl('地图')

    #应用仪表主题
    def yin_yon_yi_biao_zhu_ti(self):
        return self.yi_biao_zhu_ti_ctrl('应用')

    #中控屏亮度
    def zhong_kon_lian_du(self, target):
        return self.volume_ctrl('中控屏', target) if self.CatCtrl('显示', '高级显示设置', True, ['显示模式', '亮度']) else False

    #仪表亮度
    def yi_biao_lian_du(self, target):
        return self.volume_ctrl('仪表盘', target) if self.CatCtrl('显示', '高级显示设置', True, ['显示模式', '亮度']) else False

    """
      收音机模块
    """

    #进入收音机
    def shou_yin_ji(self):
        return self.MusicCtrl('收音机')

    #进入USB音乐
    def USB_yin_yue(self):
        return self.MusicCtrl('USB 音乐')

    #进入华为音乐
    def hua_wei_yin_yue(self):
        return self.MusicCtrl('音乐')

    #进入蓝牙音乐
    def lan_ya_yin_yue(self):
        return self.MusicCtrl('蓝牙音乐')

    #音乐播放模式（单曲循环/顺序播放/列表播放/随机播放）
    def yin_yue_bo_fang_mod(self, mod: str = '单曲循环'):
        if pos := FindButton('广播切回'):
            touch(pos)
        for i in range(4):
            if FindButton(mod):
                logger.info(f'{mod}点击成功')
                return True, f'{mod}点击成功'
            self.div.click(1833, 933)
            time.sleep(0.3)
        logger.error(f'{mod}点击失败')
        return False, f'{mod}点击失败'

    #检测播放模式（单曲循环/顺序播放/列表播放/随机播放）
    def check_yin_yue_bo_fang_mod(self,mod):
        if pos := FindButton('广播切回'):
            touch(pos)
        if FindButton(mod):
            logger.info(f'{mod}成功')
            return True, f'{mod}成功'
        logger.error(f'{mod}失败')
        return False, f'{mod}失败'

    # 键盘输入
    def jian_pan_shu_ru(self, text: str):
        time.sleep(0.2)
        if pos := FindButton('键盘放大'):
            touch(pos)
        else:
            logger.info("键盘已经在放大的模式")

        if pos := FindButton('语音按键'):
            x, y = pos
            if x > 500:
                click_button('键盘分布')
                time.sleep(0.2)
            if self.switchs('中文键盘', '英文键盘'):
                # self.div(resourceId="com.huawei.vassistantcar:id/et_keyword").send_keys("你好")
                for ele in list(text):
                    self.div.click(jian_pan_dict[ele][0], jian_pan_dict[ele][1])
                    time.sleep(0.3)
                # 输入内容点击

                if pos := FindButton('键盘缩小'):
                    a, b = pos
                    time.sleep(1)
                    self.div.click(a + 95, b - 5)
                    logger.info('输入完毕')
                    return True
            logger.error('键盘输入失败')
            return False
        logger.error('未进入键盘主面板,键盘输入失败')
        return False

    #搜索控制（从搜索图标开始点击）  pic为要不要点击搜索图标
    def sou_suo_ctrl(self, text :str, mod: str = '搜索'):
        if mod and click_button(mod):
            time.sleep(0.2)
            #打开键盘
            self.div.click(230, 153)
            time.sleep(0.4)
            if self.jian_pan_shu_ru(text):
                time.sleep(0.2)
                if click_button('进行搜索'):
                    time.sleep(5)
                    #随机点击
                    #self.div.click(500, 500)
                    logger.info('搜索点击成功')
                    return True
        logger.error('搜索失败')
        return False

    #电台搜索
    def dian_tai_sou_suo(self, text: str):
        if self.shou_yin_ji():
            time.sleep(0.2)
            if click_button('广播切回'):
                time.sleep(0.2)
            return self.sou_suo_ctrl(text)
        logger.error('收音机进入失败')
        return False

    #调频广播
    def tiao_ping_guang_bo(self):
        if self.shou_yin_ji():
            time.sleep(0.2)
            if pos := FindButton('调频广播'):
                touch(pos)
            return True
        return False


    #网络电台
    def shou_yin_ji_mod(self, mod: str):
        if self.shou_yin_ji():
            time.sleep(0.2)
            if pos:= FindButton(mod):
                touch(pos)
                logger.info(f'{mod}点击成功')
            return True
        return False

    #网络广播
    def wang_luo_guang_bo(self):
        if self.shou_yin_ji_mod('网络广播'):
            if FindButton("广播切回"):
                logger.warning("已经进入了网络广播")
                return True
            elif self.bo_fang_yi_ge():
                logger.info('网络广播进入成功')
                return True
        else:
            logger.info('网络广播进入失败')
            return False

    #检查尚未登录弹框
    def check_shang_wei_deng_lu(self):
        if self.shou_cang():
            time.sleep(0.2)
            if FindButton('尚未登录'):
                logger.info('收藏时,尚未登录弹框已经跳出')
                return True
        logger.error('收藏时,尚未登录弹框未跳出')
        return False

    #调频广播
    def tiao_pin_guang_bo(self):
        if pos := FindButton('广播切回'):
            touch(pos)
            time.sleep(0.2)
        return self.shou_yin_ji_mod('调频广播')

    #网络广播，播放一个
    def bo_fang_yi_ge(self):
        time.sleep(0.2)
        if pos := FindButton('广播切回'):
            touch(pos)
            time.sleep(0.2)
        self.div.click(309, 708)
        time.sleep(0.3)
        if FindButton('广播切回'):
            logger.info("网络广播，播放一个成功")
            return True
        logger.error('网络广播，播放一个失败')
        return False

    #音乐界面切回
    def yin_yue_jie_mian_qie_huei(self, check_text: str):
        if self.hua_wei_yin_yue():
            if self.check_text(check_text)[0]:
                logger.info("音乐界面切回操作成功")
                return True, "音乐界面切回操作成功"
        logger.error("界面切回操作失败")
        return False, "界面切回操作失败"

    #音乐退出检测
    def yin_yue_tuei_chu_check(self):
        last_list = self.get_screen_text()
        if self.click_picture('主界面'):
            time.sleep(0.2)
            if self.jing_ru_yin_yue():
                time.sleep(0.4)
                cur_list = self.get_screen_text()
                if len(cur_list)>5 and len(last_list)>5:
                    for i in range(5):
                        if cur_list[i] != last_list[i]:
                            logger.error('退出后进入的不是同一个音乐')
                            return False,'退出后进入的不是同一个音乐'
                    logger.info('退出后进入的是同一个音乐')
                    return True,'退出后进入的是同一个音乐'
            logger.error('退出后进入的不是同一个音乐')
            return False,'退出后进入的不是同一个音乐'

    #音乐搜索
    def yin_yue_sou_suo(self, text: str):
        if self.hua_wei_yin_yue():
            time.sleep(0.2)
            if pos := FindButton('广播切回'):
                touch(pos)
                time.sleep(0.2)
            #确保在主界面
            for k in range(2):
                if pos := FindButton('是否播放'):
                    touch(pos)
                    time.sleep(0.3)
                else:
                    break
            flag = self.sou_suo_ctrl(text)
            logger.info('音乐搜索成功') if flag else logger.error('音乐搜索失败')
            return flag
        logger.error('华为音乐进入失败，音乐搜索失败')
        return False

    #进入一首音乐,音乐详情界面
    def jing_ru_yin_yue(self):
        if self.yin_yue_jie_mian_qie_huei('空间音频'):
            self.div.click(87, 933)
            time.sleep(0.3)
            if FindButton('广播切回'):
                logger.info("进入一首音乐成功")
                return True, "进入一首音乐成功"
        logger.error("未找到空间音频,进入一首音乐失败")
        return False, "进入一首音乐失败"

    def check_jing_ru_yin_yue(self):
        time.sleep(0.3)
        if FindButton('广播切回'):
            logger.info("进入一首音乐成功")
            return True, "进入一首音乐成功"
        logger.error("未找到空切回按键,进入一首音乐失败")
        return False, "进入一首音乐失败"

    #上一曲
    def shang_yi_qu(self):
        time.sleep(0.3)
        if click_button("上一曲"):
            logger.info("上一曲点击成功！")
            return True
        logger.error("上一曲点击失败！")
        return False

    #下一曲
    def xia_yi_qu(self):
        time.sleep(0.3)
        if click_button("下一曲"):
            logger.info("下一曲点击成功！")
            return True
        logger.error("下一曲点击失败！")
        return False


    #收音机暂停
    def zan_tin(self):
        #if self.shou_yin_ji():
        if (pos := FindButton('暂停')):
            touch(pos)
            logger.info("收音机暂停成功！")
            return True
        elif FindButton('开始'):
            logger.warning("收音机已暂停！")
            return True
        logger.error("收音机暂停失败！")
        return False

    #收音机播放
    def bo_fang(self):
        #if self.shou_yin_ji():
        time.sleep(0.4)
        if (pos := FindButton('开始')):
            touch(pos)
            logger.info("收音机播放成功！")
            return True
        elif FindButton('暂停'):
            logger.warning("收音机正在播放！")
            return True
        logger.error("收音机播放失败！")
        return False

    #音乐暂停
    def yin_yue_zan_tin(self):
        if (pos:=FindButton('广播切回')):
            touch(pos)
        if (pos := FindButton('音乐暂停')):
            touch(pos)
            logger.info("音乐暂停成功！")
            return True
        elif FindButton('音乐播放'):
            logger.warning("音乐已暂停！")
            return True
        logger.error("音乐暂停失败！")
        return False

    #音乐播放
    def yin_yue_bo_fang(self):
        if (pos:=FindButton('广播切回')):
            touch(pos)
        time.sleep(0.4)
        if (pos := FindButton('音乐播放')):
            touch(pos)
            logger.info("音乐播放成功！")
            return True
        elif FindButton('音乐暂停'):
            logger.warning("音乐正在播放！")
            return True
        logger.error("音乐播放失败！")
        return False

    #收音机收藏
    def shou_cang(self):
        self.ying_yong_yu_fu_wu()
        self.goto_ruan_jian('收音机')

        flag = False
        if pos := FindButton('收藏'):
            touch(pos)
            flag = True
            logger.info("收藏点击成功！")

        else:
            if self.check_shuo_cang():
                logger.warning("已经收藏！")
                flag = True
        if flag:
            if self.div(text='取消').exists:
                self.div(text='取消').click()
            return True
        logger.error("收藏点击失败！")
        return False

    #取消收藏
    def qu_xiao_shou_cang(self):
        if self.switchs('取消收藏', '收藏'):
            return True
        return False

    #音乐收藏
    def yin_yue_shou_cang(self):
        if (pos := FindButton('广播切回')):
            touch(pos)
        return self.switchs('音乐收藏', '音乐取消收藏')

    #音乐取消收藏
    def yin_yue_qu_xiao_shou_cang(self):
        if pos := FindButton('广播切回'):
            touch(pos)
        return self.switchs('音乐取消收藏','音乐收藏')

    """
    应用与服务模块
    """
    #应用与服务面板
    def ying_yong_yu_fu_wu(self):
        if (pos := FindButton('应用与服务')):
            touch(pos)
            logger.info('应用与服务进入成功！')
            return True
        else:
            click_button("主界面")
            if (pos := FindButton('应用与服务')):
                touch(pos)
                logger.info('应用与服务进入成功！')
                return True
            logger.error('应用与服务进入失败！')
            return False

    #进入指定软件APP
    def goto_ruan_jian(self, ruan_jian_name: str):
        if self.ying_yong_yu_fu_wu():
            time.sleep(0.2)
            self.click_text('应用中心')
            time.sleep(0.2)
            if self.click_part_text(ruan_jian_name, False):
                logger.info(f"进入{ruan_jian_name}成功！")
                return True
            #下滑
            for i in range(2):
                self.sweep_down()
                time.sleep(0.5)
                if self.click_part_text(ruan_jian_name, False):
                    logger.info(f"进入{ruan_jian_name}成功！")
                    return True
            #上划
            for i in range(2):
                self.sweep_up()
                time.sleep(0.5)
                if self.click_part_text(ruan_jian_name, False):
                    logger.info(f"进入{ruan_jian_name}成功！")
                    return True
            logger.error(f"未找到{ruan_jian_name}！")
            return False
        logger.error("未找到应用中心！")
        return False

    #座舱管家
    def zuo_chang_guan_jia(self):
        return self.goto_ruan_jian('座舱管家')

    #qq音乐
    def qq_yin_yue_mian_ban(self):
        if self.goto_ruan_jian('QQ音乐'):
            time.sleep(0.2)
            if self.div(text='同意').exists:
                self.div(text='同意').click()
            time.sleep(2)
            if self.div(text='会员登入').exists:
                self.div.click(200, 500)
            for i in range(3):
                if pos := FindButton('是否播放'):
                    touch(pos)
                    time.sleep(0.3)
                else:
                    break
            return True

    #qq音乐指定面板(菜单，操作)
    def qq_yin_yue_zhi_ding_main_ban(self, area: str, mod: str):
        if self.qq_yin_yue_mian_ban():
            if self.div(text='会员登入').exists:
                self.div.click(200,500)
                time.sleep(0.2)
            if self.div(text=area).exists:
                self.div(text=area).click()
                time.sleep(0.2)
                if self.div(text=mod).exists:
                    self.div(text=mod).click()
                    logger.info(f'QQ音乐{area}的{mod}功能点击成功！')
                    return True
        logger.error(f'QQ音乐{area}的{mod}功能点击失败！')
        return False

    #qq音乐隐私政策
    def qq_yin_yue_yin_si(self):
        if self.qq_yin_yue_zhi_ding_main_ban('我的', '设置'):
            time.sleep(0.4)
            if self.div(text='关于').exists:
                self.div(text='关于').click()
                time.sleep(0.4)
                if pos := FindButton('隐私政策'):
                    touch(pos)
                    logger.info('QQ音乐隐私政策点击成功！')
                    return True
        logger.error('QQ音乐隐私政策点击失败！')
        return False

    #应用市场
    def ying_yong_shang_chang(self):
        if self.goto_ruan_jian('应用市场'):
            time.sleep(0.3)
            if pos:=(FindButton('是否播放')):
                touch(pos)
            time.sleep(0.2)
            logger.info('应用市场进入成功！')
            return True
        logger.error('应用市场进入失败！')
        return False

    #下载软件
    def xia_zai_app(self, app_name: str):
        if self.ying_yong_shang_chang():
            time.sleep(0.2)
            for i in range(6):
                if self.click_part_text(app_name, False):
                    time.sleep(0.5)
                    if self.div(text='打开').exists:
                        logger.info(f'软件已经安装了。')
                        return True
                    if pos:=(FindButton('下载')):
                        touch(pos)
                        logger.info(f'正在下载{app_name}请等待...')
                        start_time = time.time()
                        while time.time()-start_time<20:
                            if self.div(text='打开').exists:
                                logger.info(f'软件安装完成。')
                                return True
                        logger.error(f'下载{app_name}失败,安装超时！')
                        return False
                    logger.error(f'下载{app_name}失败，未找到下载按钮！')
                    return False
                if i < 3:
                    self.sweep_page_down()
                else:
                    self.sweep_page_up()
                time.sleep(0.3)
            logger.error(f'未找到{app_name}！')
            return False

    """
     智慧场景模块
    """
    def chang_jing_mod_ctr(self, enum_name: str, name: str, func_mod: str = None, func_mod_text: bool = True):
        #坐标字典
        func_dict = {
            '休憩': (640, 150),
            '冥想': (959, 150),
            '呼吸': (1279, 150)
        }

        if self.CatCtrl(enum_name, name):
            time.sleep(0.2)
            if self.div(text='知道了').exists:
                self.div(text='知道了').click()
            #无子功能
            if not func_mod:
                logger.info(f'{enum_name}开启成功！')
                return True
            #子功能文字
            elif func_mod_text:
                if self.div(text=func_mod).exists:
                    self.div(text=func_mod).click()
                    logger.info(f'{name}的{func_mod}功能点击成功！')
                    return True
                logger.error(f'{name}的{func_mod}功能点击失败！')
                return False
            #子功能图片/坐标
            else:
                self.div.click(func_dict[func_mod][0], func_dict[func_mod][1])
                logger.info(f'{name}的{func_mod}功能点击成功！')
                return True
        else:
            logger.error(f'{name}界面调出失败！')
            return False

    #小憩模式
    def xiao_qi_mo_shi(self):
        if self.chang_jing_mod_ctr("智慧场景", "小憩模式", '休憩', False):
            if self.div(text='开始').exists:
                self.div(text='开始').click()
                logger.info("小憩模式开启点击成功！")
                time.sleep(0.3)
                if self.div(text='继续').exists:
                    self.div(text='继续').click()
                    time.sleep(0.2)
                if not self.div(text='开始').exists:
                    logger.info("小憩模式开启成功！")
                    return True
                else:
                    logger.error("无法进入小憩模式，正在进行其他模式")
                    return False
        logger.error("小憩模式开启失败！")
        return False

    #退出小憩模式
    def tuei_chu_xiao_qi_mo_shi(self):
        if self.chang_jing_mod_ctr("智慧场景", "小憩模式"):
            time.sleep(0.3)
            if self.div(text='结束').exists:
                self.div(text='结束').click()
                logger.info("小憩模式退出成功！")
                return True
            logger.error("可能未开启小憩模式,退出失败！")
            return False
        else:
            logger.error(f'小憩模式界面调出失败！')
            return False

    #关怀模式(关怀模式一但开启，无法调出主界面)
    def guan_huai_mo_shi(self):
        if self.chang_jing_mod_ctr("智慧场景", "关怀模式"):
            if self.div(text='开启').exists:
                self.div(text='开启').click()
                logger.info("关怀模式点击成功！")
                time.sleep(0.5)
                if self.div(text='继续').exists:
                    self.div(text='继续').click()
                    time.sleep(0.5)
                if (not self.div(text='').exists) or self.div(text='长按退出').exists:
                    logger.info("关怀模式开启成功！")
                    return True
                else:
                    logger.error("无法进入关怀模式，正在进行其他模式")
                    return False
        logger.error("关怀模式开启失败！")
        return False

    #退出关怀模式(关怀模式一但开启，无法调出主界面)
    def tuei_chu_guan_huai_mo_shi(self):
        time.sleep(0.4)
        if self.div(text='长按退出').exists:
            self.div(text='长按退出').long_click(3.5)
            logger.info("退出关怀模式成功！")
            return True
        logger.error("可能未开启关怀模式,退出失败！")
        return True

    #露营模式
    def lu_ying_mo_shi(self):
        return self.chang_jing_mod_ctr("智慧场景", "露营模式")

    #退出露营模式
    def tuei_chu_lu_ying_mo_shi(self):
        return self.chang_jing_mod_ctr("智慧场景", "露营模式", '结束露营')

    """
    车辆状况模块
    """
    # 检测胎压显示
    def check_tai_ya(self):
        if self.CatCtrl('车辆状况', '车辆状况'):
            time.sleep(2)
            if FindButton('胎压'):
                logger.info('胎压显示成功！')
                return True, '胎压显示成功！'
        logger.error('胎压显示失败！')
        return False, '胎压显示失败！'

    #检测胎压警告
    def check_tai_ya_jing_gao(self):
        logger.info('未完成函数，检测胎压警告')
        return True, '未完成函数，检测胎压警告'

    #检测胎压警告提示
    def check_tai_ya_jing_gao_ti_shi(self):
        logger.info('未完成函数，检测胎压警告提示')
        return True, '未完成函数，检测胎压警告提示'


    #点击道路救援
    def dao_lu_jiu_yuan(self):
        return self.CatCtrl("车辆状况", "道路救援")

    #点击呼叫
    def hu_jiao(self):
        time.sleep(0.2)
        if self.div(text='呼叫').exists:
            self.div(text='呼叫').click()
            logger.info('呼叫点击成功！')
            return True
        logger.error('呼叫点击失败！')
        return False

    #电话挂断
    def gua_duan_dian_hua(self):
        if (pos := FindButton('挂断')):
            touch(pos)
            logger.info('电话挂断点击成功！')
            return True
        logger.error("条件不满足，电话挂断点击失败！")
        return False
    #点击道路救援弹框
    def dian_hua_jie_mian(self):
        if (pos := FindButton('进入电话')):
            touch(pos)
            logger.info("点击道路救援弹框成功！")
            return True
        logger.error('条件不满足，点击道路救援弹框失败！')
        return False

    #维修检测面板
    def wei_xiu_jian_ce_mian_ban(self):
        return self.CatCtrl('车辆状况', '维修检测')

    #雨刮维修模式开
    def yu_gua_wei_xiu_mo_shi_on(self):
        if self.wei_xiu_jian_ce_mian_ban():
            time.sleep(0.2)
            if self.switchs('雨刮维修模式开', '雨刮维修模式关'):
                return True
        logger.error('雨刮维修模式开启失败！')
        return False

    #雨刮维修模式关
    def yu_gua_wei_xiu_mo_shi_off(self):
        if self.wei_xiu_jian_ce_mian_ban():
            time.sleep(0.2)
            if (ret := self.switchs('雨刮维修模式关', '雨刮维修模式开')):
                if ret == 2:
                    return True
                time.sleep(0.2)
                if self.div(text='确定').exists:
                    self.div(text='确定').click()
                    logger.info('雨刮模式关闭成功！')
                    return True
                logger.error('未找到确定按键,雨刮模式关闭失败！')
                return False
        logger.error('雨刮维修模式开启失败！')
        return False

    #断高压模式开
    def duan_gao_ya_mo_shi_on(self):
        if self.CatCtrl('车辆状况', '维修检测'):
            time.sleep(0.2)
            if (ret := self.switchs('断高压开', '断高压关')):
                if ret == 2:
                    return True
                time.sleep(0.3)
                if self.div(text='开启').exists:
                    self.div(text='开启').click()
                    logger.info('断高压模式开启成功！')
                    return True
            logger.error('断高压模式开启失败！')
            return False
        logger.error('维修检测未找到！')
        return False

    # 断高压模式关
    def duan_gao_ya_mo_shi_off(self):
        if self.CatCtrl('车辆状况', '维修检测'):
            time.sleep(0.2)
            if self.switchs('断高压关', '断高压开'):
                return True
            return False
        logger.error('维修检测未找到！')
        return False

    #默认节能驾驶模式开
    def mo_ren_jie_neng_jia_shi_mo_shi_on(self):
        if self.CatCtrl('车辆状况', '维修检测'):
            time.sleep(0.2)
            if (ret := self.switchs('默认节能驾驶模式开', '默认节能驾驶模式关')):
                if ret==2:
                    return True
                time.sleep(0.3)
                if self.div(text='确定').exists:
                    self.div(text='确定').click()
                    logger.info('默认节能驾驶模式开启成功！')
                    return True
            logger.error('默认节能驾驶模式开启失败！')
            return False
        logger.error('维修检测未找到！')
        return False

    # 默认节能驾驶模式关
    def mo_ren_jie_neng_jia_shi_mo_shi_off(self):
        if self.CatCtrl('车辆状况', '维修检测'):
            time.sleep(0.2)
            if self.switchs('默认节能驾驶模式关', '默认节能驾驶模式开'):
                return True
            return False
        logger.error('维修检测未找到！')
        return False

    #距离下次保养面板
    def ju_li_xia_ci_bao_yan_mian_ban(self):
        return self.CatCtrl('车辆状况', '距离下次保养')

    #已伴您行驶面板
    def yi_ban_nin_xing_shi_mian_ban(self):
        return self.CatCtrl('车辆状况', '已伴您行驶')
    """
      连接模块
    """
    #热点密码
    def re_dian_mi_ma(self):
        if self.re_dian_mian_ban():
            time.sleep(0.2)
            if self.div(text='确定').exists:
                self.div(text='确定')
                time.sleep(0.2)
            if self.div(text='密码').exists:
                self.div(text='密码').click()
                time.sleep(0.2)
                for i in range(10):
                    self.click_pos(1260, 820)
                    time.sleep(0.3)
                x = 330  #1260
                y = 820
                for i in range(7):
                    self.click_pos(x, y)
                    x += 100
                    time.sleep(0.5)
                self.click_pos(1700,870)
                time.sleep(0.3)
                self.click_pos(1750,870)
                time.sleep(0.3)
                if self.div(text='确定').exists:
                    self.div(text='确定').click()
                    logger.info('密码设置成功')
                    return True
            logger.error('密码设置失败！')
            return False
        logger.error('未找到热点密码设置面板！')
        return False

    #获取热点信息
    def get_re_dian_xing_xi(self):
        if self.re_dian_mian_ban():
            time.sleep(0.2)
            text_list = self.get_screen_text(False)
            re_dian_name = ''
            re_dian_pass = ''
            for index, text in enumerate(text_list):
                if '名称' in text:
                    re_dian_name = text_list[index + 1]
                    logger.info(f'热点名称：{re_dian_name}')
                if '密码' in text:
                    re_dian_pass = text_list[index + 1]
                    logger.info(f'热点密码：{re_dian_pass}')
            if re_dian_name and re_dian_pass:
                return True, f'热点名称：{re_dian_name},热点密码：{re_dian_pass}'
            logger.error('未找到热点名称和密码！')
            return False, '未找到热点名称和密码！'
        logger.error('未找到热点设置面板！')
        return False, '未找到热点设置面板！'

    #连接模块控制（）
    def lian_jie_ctrl(self, area: str, mod: str = None, un_mod: str = None, switch: bool = True):
        if self.CatCtrl("连接", area):
            time.sleep(0.2)
            if area == "运营商":
                self.sweep_page_down()
                time.sleep(0.4)
            if switch:
                if self.switchs(mod, un_mod):
                    return True
                return False
            else:
                logger.info(f'{area}文字点击成功！')
                return True
        logger.error(f'{area}未找到！')
        return False

    #蓝牙开
    def lan_ya_on(self):
        return self.lian_jie_ctrl('蓝牙', '蓝牙开', '蓝牙关')

    #蓝牙关
    def lan_ya_off(self):
        return self.lian_jie_ctrl('蓝牙', '蓝牙关', '蓝牙开')

    #WLAN开（wifi）
    def WLAN_on(self):
        return self.lian_jie_ctrl('WLAN', 'WLAN开', 'WLAN关')

    #WLAN关(wifi)
    def WLAN_off(self):
        return self.lian_jie_ctrl('WLAN', 'WLAN关', 'WLAN开')

    #检查wifi连接
    def check_wifi_lian_jie(self):
        time.sleep(2)
        if FindButton('wifi已连'):
            logger.info('wifi已连接！')
            return True
        else:
            logger.error('wifi未连接！')
            return False

    #检查蓝牙连接
    def check_lan_ya_lian_jie(self):
        logger.info("未实现函数，检查蓝牙连接")
        return True, '未实现函数，检查蓝牙连接'

    #热点开
    def re_dian_on(self):
        if self.lian_jie_ctrl('互联与服务', '热点开', '热点关'):
            time.sleep(2)
            return True
        return False

    #热点关
    def re_dian_off(self):
        if self.lian_jie_ctrl('互联与服务', '热点关', '热点开'):
            time.sleep(1)
            return True
        return False

    #打开热点面板
    def re_dian_mian_ban(self):
        return self.CatCtrl('连接', '热点')
    #无线充电开
    def wu_xian_chong_dian_on(self):
        return self.lian_jie_ctrl('无线充电', '无线充电开', '无线充电关')

    #无线充电关
    def wu_xian_chong_dian_off(self):
        return self.lian_jie_ctrl('无线充电', '无线充电关', '无线充电开')

    #华为分享开
    def hua_wei_fen_xiang_on(self):
        return self.lian_jie_ctrl('华为分享', '华为分享开', '华为分享关')

    #华为分享关
    def hua_wei_fen_xiang_off(self):
        if self.lian_jie_ctrl('华为分享', '华为分享关', '华为分享开'):
            time.sleep(0.2)
            if self.div(text='同意').exists:
                self.div(text='同意').click()
            if self.div(text='知道了').exists:
                self.div(text='知道了').click()
            return True
        return False

    #超级终端面板
    def chao_ji_zhon_duan_mian_ban(self):
        return self.lian_jie_ctrl('超级终端', None, None, False)

    #中国移动开
    def zhong_guo_yi_dong_on(self):
        return self.lian_jie_ctrl('运营商', '中国移动开', '中国移动关')

    #中国电信开
    def zhong_guo_dian_xin_on(self):
        return self.lian_jie_ctrl('运营商', '中国电信开', '中国电信关')

    """
    声音模块
    """
    #声音模块控制
    def sheng_yin_ctrl(self, area: str, switch: bool = False, mod: str = None, un_mod: str = None, sweep_down: bool=False, sweep_names: Optional[list] = None):
        if self.CatCtrl("声音", area, sweep_down, sweep_names):
            time.sleep(0.2)
            if area == "提示音":
                self.sweep_page_down()
                time.sleep(0.4)
            if switch:
                if self.switchs(mod, un_mod):
                    return True
                return False
            else:
                logger.info(f'{area}文字点击成功！')
                return True
        logger.error(f'{area}未找到！')
        return False

    #环绕模式臻致原声
    def zhen_zhi_yuan_sheng(self):
        return self.sheng_yin_ctrl('臻致原声')

    #环绕模式音乐厅
    def yin_yue_ting(self):
        return self.sheng_yin_ctrl('音乐厅')

    #环绕模式影院
    def ying_yuan(self):
        return self.sheng_yin_ctrl('影院')

    #音效均衡面板
    def yin_xiao_jun_heng_mian_ban(self):
        return self.sheng_yin_ctrl('音效均衡', False, None, None, True, ['环绕模式', '功能设置'])

    #面板控制(面板的特征文字/图片，操作模式，是否位开关，反模式)
    def mian_ban_ctrl(self, check_goto_main_ban: str, mod: str, check_type: str = 'text', switch: bool = False, un_mod: str = None, fail_msg: str = None):
        flag = False
        if check_type == 'text':
            if self.div(text=check_goto_main_ban).exists:
                flag = True
        else:
            if FindButton(check_goto_main_ban):
                flag = True
        if flag:
            #按键操作
            if switch:
                if self.switchs(mod, un_mod):
                    return True
                return False
            #单一文字操作
            else:
                if self.div(text=mod).exists:
                    self.div(text=mod).click()
                    logger.info(f'{mod}点击成功！')
                    return True
                logger.error(f'未找到{mod}！')
                return False
        logger.error(fail_msg) if fail_msg else logger.error(f'未进入特定的面板界面，{mod}点击失败')
        return False

    #音效醇享经典
    def yin_xiao_chuen_xiang_jing_dian(self):
        return self.mian_ban_ctrl('高音', '醇享经典')

    #音效极致人声
    def yin_xiao_ji_zhi_ren_sheng(self):
        return self.mian_ban_ctrl('高音', '极致人声')

    #音效婉约轻柔
    def yin_xiao_wan_yue_qing_rou(self):
        return self.mian_ban_ctrl('高音', '婉约轻柔')

    #音效动感流行
    def yin_xiao_don_gan_liu_xing(self):
        return self.mian_ban_ctrl('高音', '动感流行')

    #音效自定义
    def yin_xiao_zi_din_yi(self):
        return self.mian_ban_ctrl('高音', '自定义')

    #声浪模拟面板
    def sheng_lang_mo_ni_mian_ban(self):
        return self.sheng_yin_ctrl('声浪模拟', False, None, None, True, ['环绕模式', '功能设置'])

    #声浪模拟开
    def sheng_lang_mo_ni_on(self):
        if self.sheng_lang_mo_ni_mian_ban():
            time.sleep(0.2)
            if self.switchs('声浪模拟开', '声浪模拟关'):
                return True
            return False
        logger.error('未进入音效面板，声浪模拟开启失败！')
        return False

    #声浪模拟关
    def sheng_lang_mo_ni_off(self):
        if self.sheng_lang_mo_ni_mian_ban():
            time.sleep(0.2)
            if self.switchs('声浪模拟关', '声浪模拟开'):
                return True
            return False
        logger.error('未进入音效面板，声浪模拟关闭失败！')
        return False

    #声浪模拟控制
    def lang_sheng_mo_ni_ctrl(self, mod: str):
        if self.sheng_lang_mo_ni_mian_ban():
            time.sleep(0.2)
            if self.mian_ban_ctrl('声浪模拟关', mod, 'picture', False, None, f'声浪模拟开未开启，{mod}开启失败！'):
                if self.div(text=mod).exists:
                    self.div(text=mod).click()
                    logger.info(f'{mod}点击成功！')
                    return True
            return False
        logger.error(f'未进入音效面板，{mod}开启失败！')
        return False

    #燃擎动力
    def ran_qing_dong_li(self):
        return self.lang_sheng_mo_ni_ctrl('燃擎动力')

    #时空旅行
    def shi_kon_lv_xi(self):
        return self.lang_sheng_mo_ni_ctrl('时空旅行')

    #空谷幽涧
    def kon_gu_you_jian(self):
        return self.lang_sheng_mo_ni_ctrl('空谷幽涧')

    #来电提示面板
    def lai_dian_ti_shi_mian_ban(self):
        return self.sheng_yin_ctrl('来电提示音', False, None, None, True, ['功能设置', '提示音'])

    #来电提示音控制
    def lai_dian_ti_shi_yin_ctrl(self, mod: str):
        if self.lai_dian_ti_shi_mian_ban():
            time.sleep(0.2)
            if self.mian_ban_ctrl('高', mod , 'text', False, None, f'未进入来电提示面板，来电提示音{mod}设置失败！'):
                if self.div(text=mod).exists:
                    self.div(text=mod).click()
                    logger.info(f'来电提示音{mod}点击成功！')
                    return True
                logger.error(f'未找到来电提示音{mod}！')
                return False
            return False
        logger.error(f'未进入来电提示面板，来电提示音{mod}设置失败！')
        return False

    #来电提示音高
    def lai_dian_ti_shi_yin_gao(self):
        return self.lai_dian_ti_shi_yin_ctrl('高')

    #来电提示音中
    def lai_dian_ti_shi_yin_zhong(self):
        return self.lai_dian_ti_shi_yin_ctrl('中')

    #来电提示音低
    def lai_dian_ti_shi_yin_di(self):
        return self.lai_dian_ti_shi_yin_ctrl('低')

    #低速提示音面板
    def di_su_ti_shi_yin_mian_ban(self):
        return self.sheng_yin_ctrl('低速提示音', False, None, None, True, ['功能设置', '提示音'])

    #低速提示音开(mod = 森林、海洋、星辰)
    def di_su_ti_shi_yin_on(self, mod: str):
        if self.di_su_ti_shi_yin_mian_ban():
            time.sleep(0.2)
            if self.switchs('低速提示音开', '低速提示音关'):
                if self.click_part_text(mod):
                    logger.info(f'低速提示音{mod}点击成功！')
                    return True
            logger.error(f'低速提示音{mod}点击失败！')
            return False
        logger.error('未进入音效面板，低速提示音开启失败！')
        return False

    #检查低速提示音开(mod = 森林关、海洋关、星辰关、不填)
    def check_di_su_ti_shi_yin_on(self, mod: str = None):
        time.sleep(0.5)
        if self.di_su_ti_shi_yin_mian_ban():
            if mod:
                if FindButton('低速提示音关') and FindButton(mod):
                    logger.info(f'低速提示音{mod}模式已开启！')
                    return True, f'低速提示音{mod}模式已开启！'
                logger.error(f'低速提示音{mod}模式开启失败！')
                return False, f'低速提示音{mod}模式开启失败！'
            else:
                if FindButton('低速提示音关'):
                    logger.info('低速提示音已开启！')
                    return True
                logger.error('低速提示音未开启！')
                return False

    # 低速提示音关
    def di_su_ti_shi_yin_off(self):
        if self.di_su_ti_shi_yin_mian_ban():
            time.sleep(0.2)
            if self.switchs('低速提示音关', '低速提示音开'):
                return True
            return False
        logger.error('未进入音效面板，低速提示音关闭失败！')
        return False

    #后座安全带提示音开
    def hou_zuo_an_quan_dai_ti_shi_yin_on(self):
        if self.sheng_yin_ctrl('后座安全带提示音', False, None, None, True, ['功能设置', '提示音']):
            time.sleep(0.2)
            self.sweep_page_down()
            time.sleep(0.7)
            if self.switchs('后座安全带提示音开', '后座安全带提示音关'):
                return True
        logger.error('后座安全带提示音开启失败！')
        return False

    #后座安全带提示音关
    def hou_zuo_an_quan_dai_ti_shi_yin_off(self):
        if self.sheng_yin_ctrl('后座安全带提示音', False, None, None, True, ['功能设置', '提示音']):
            time.sleep(0.2)
            self.sweep_page_down()
            time.sleep(0.7)
            if self.switchs('后座安全带提示音关', '后座安全带提示音开'):
                if self.div(text='确定').exists:
                    self.div(text='确定').click()
                    logger.info('后座安全带提示音关闭成功！')
                    return True
            else:
                logger.error('后座安全带提示音关闭失败！')
        return False

    #触摸提示音开
    def chu_mo_ti_shi_yin_on(self):
        if self.sheng_yin_ctrl('触摸提示音', False, None, None,  True, ['功能设置', '提示音']):
            time.sleep(0.2)
            self.sweep_page_down()
            time.sleep(0.7)
            if self.switchs('触摸提示音开', '触摸提示音关'):
                return True
        logger.error('触摸提示音开启失败！')
        return False

    #触摸提示音关
    def chu_mo_ti_shi_yin_off(self):
        if self.sheng_yin_ctrl('触摸提示音', False, None, None,  True, ['功能设置', '提示音']):
            time.sleep(0.2)
            self.sweep_page_down()
            time.sleep(0.7)
            if self.switchs('触摸提示音关', '触摸提示音开'):
                return True
        logger.error('触摸提示音关闭失败！')
        return False

    """
    智慧助手模块
    """
    #我的小艺面板
    def wo_de_xiao_yi_mian_ban(self):
        return self.CatCtrl('智慧助手', '我的小艺')

    #自定义唤醒词
    def zi_ding_yi_huan_xing_ci(self, text:str):
        time.sleep(0.2)
        if self.div(text='自定义唤醒词').exists:
            self.div(text='自定义唤醒词').click()
            if self.click_part_text('默认唤醒词', False):
                if self.jian_pan_shu_ru(text):
                    time.sleep(0.2)
                    if self.div(text='确定').exists:
                        self.div(text='确定').click()
                        time.sleep(0.2)
                        if self.div(text='知道了').exists:
                            logger.info('自定义唤醒词设置成功！')
                            return True
            elif self.div(text='删除').exists:
                self.div(text='删除').click()
                time.sleep(0.2)
                if self.div(text='删除').exists:
                    self.div(text='删除').click()
                    time.sleep(0.2)
                    return self.zi_ding_yi_huan_xing_ci(text)
        logger.error('自定义唤醒词设置失败')
        return False

    #删除自定义唤醒词
    def shan_chu_zi_ding_yi_huan_xing_ci(self):
        if self.wo_de_xiao_yi_mian_ban():
            time.sleep(0.2)
            if self.div(text='自定义唤醒词').exists:
                self.div(text='自定义唤醒词').click()
                time.sleep(0.2)
                if self.div(text='删除').exists:
                    self.div(text='删除').click()
                    time.sleep(0.2)
                    if self.div(text='删除').exists:
                        self.div(text='删除').click()
                        logger.info('删除自定义唤醒词成功')
                        return True
        logger.error('删除自定义唤醒词失败')
        return False


    #智慧聆听面板
    def zhi_huei_ling_ting_mian_ban(self):
        return self.CatCtrl('智慧助手', '智慧聆听')

    #智慧聆听控制
    def zhi_huei_ling_ting_ctrl(self, mod: str):
        if self.zhi_huei_ling_ting_mian_ban():
            time.sleep(0.2)
            if self.mian_ban_ctrl('关闭', mod):
                return True
            return False
        logger.error(f'未进入智慧聆听面板，智慧聆听设置为{mod}失败！')
        return False

    #智慧聆听关闭
    def zhi_huei_ling_ting_off(self):
        if self.zhi_huei_ling_ting_ctrl('关闭'):
            time.sleep(0.2)
            if self.div(text='关闭').exists:
                self.div(text='关闭').click()
                return True
        return False

    # 智慧聆听10秒
    def zhi_huei_ling_ting_10s(self):
        return self.zhi_huei_ling_ting_ctrl('10 秒')

    # 智慧聆听20秒
    def zhi_huei_ling_ting_20s(self):
        return self.zhi_huei_ling_ting_ctrl('20 秒')

    # 智慧聆听30秒
    def zhi_huei_ling_ting_30s(self):
        return self.zhi_huei_ling_ting_ctrl('30 秒')

    # 智慧聆听60秒
    def zhi_huei_ling_ting_60s(self):
        return self.zhi_huei_ling_ting_ctrl('60 秒')
    """
    视频
    """
    #华为视频
    def hua_wei_shi_pin(self):
        if self.ying_yong_yu_fu_wu():
            if self.div(text='应用中心').exists:
                self.div(text='应用中心').click()
            for i in range(2):
                time.sleep(0.5)
                if self.div(text='华为视频').exists:
                    self.div(text='华为视频').click()
                    time.sleep(0.2)
                    if self.div(text='继续使用').exists:
                        self.div(text='继续使用').click()
                    logger.info('华为视频进入成功！')
                    return True
                self.sweep_page_up()
        logger.error('华为视频进入失败！')
        return False

    #华为视频首页
    def hua_wei_shi_pin_shou_ye(self):
        if self.hua_wei_shi_pin():
            time.sleep(0.3)
            for i in range(3):
                if pos := FindButton('是否播放'):
                    touch(pos)
                    time.sleep(1)
                else:
                    break
        if self.div(text='精选').exists:
            self.div(text='精选').click()
            logger.info('进入华为视频首页成功')
            return True
        logger.error('进入华为视频首页失败！')
        return False


    #进入水龙吟
    def hua_wei_shi_pin_bo_fang_yi_ge_shi_pin(self, name:str, ping_yin_name: str):
        flag = False
        # if self.check_text(name):
        #     for i in range(2):
        #         if FindButton('是否播放'):
        #             logger.warning('已经有一个视频在播放任务中...')
        #             flag = True
        #         self.click_part_text(name)
        #         time.sleep(0.5)
        if self.sou_suo_ctrl(ping_yin_name,'视频搜索'):
            # for i in range(3):
            #     if FindButton('是否播放'):
            #         logger.warning('已经有一个视频在播放任务中...')
            #         time.sleep(1)
            #         flag = True
            time.sleep(0.5)
            if self.click_part_text(name):
                flag = True
                time.sleep(0.5)
        start = time.time()
        logger.info('广告检查')
        while time.time() - start < 70:
            if not self.check_text('广告', False)[0]:
                logger.info('广告播放完毕！')
                break
        if flag:
            return True
        logger.error(f'未找到{name}视频！')
        return False

    #视频选集
    def shi_pin_xuan_ji(self, num: int):
        if self.shi_ping_xiao_ping():
            time.sleep(0.3)
            if self.click_part_text('集'):
                time.sleep(0.3)
                text_list = self.get_screen_text()
                for ele in text_list:
                    if str(num) == ele:
                        if self.click_picture(ele):
                            logger.info(f'选集成功,播放的{num}集')
                            return True
                    elif str(num+1) == ele:
                        logger.info(f'正在播放的{num}集')
                        return True
        logger.error('小平、选集列表未找到,视频选集失败！')
        return False

    #倍速表
    def shi_pin_bei_su_biao(self):
        for i in range(2):
            self.div.click(500, 500)
            time.sleep(0.2)
            if (pos := FindButton('倍速表')):
                touch(pos)
                time.sleep(0.2)
                if self.click_part_text('播放'):
                    time.sleep(0.2)
                    if self.div(text='1.0X').exists:
                        logger.info('倍速播放界面成功跳出！')
                        return True,'倍速播放界面成功跳出！'
                logger.error('倍速播放界面未跳出！')
                return False,'倍速播放界面未跳出！'
        logger.error('未找到倍速播放倍速表图标！')
        return False,'未找到倍速播放倍速表图标！'

    def check_shi_pin_bei_su_biao(self):
        if self.div(text='1.0X').exists:
            logger.info('倍速播放界面检测通过！')
            return True, '倍速播放界面检测通过！'
        logger.error('倍速播放界面未跳出！')
        return False, '倍速播放界面未跳出！'

    #开关通用函数(空调开关要在中途点击)
    def switchs(self, mod: str, un_mod, msg: bool = True, is_kon_tiao: bool = False):
        if (pos := FindButton(mod)):
            touch(pos)
            logger.info(f'{mod}操作成功！') if msg else logger.info(f'')
            return 1
        if is_kon_tiao:
            self.div.click(500, 500)
            self.goto_kon_tiao()
            self.div.click(500,500)
        if FindButton(un_mod):
            logger.warning(f'目前已经为{mod}状态！') if msg else logger.info(f'')
            return 2
        logger.error(f'{mod}操作失败') if msg else logger.info(f'')
        return 0

    #视频开关
    def shi_pin_ctrl(self,mod: str, un_mod):
        for i in range(3):
            self.click_pos(500, 500)
            self.click_pos(500, 500)
            time.sleep(2)
            if '暂停' in mod and not self.screen_change():
                return True
            elif '播放' in mod and self.screen_change():
                return True

        return False

    #视频播放
    def shi_pin_bo_fang(self):
        if self.shi_pin_ctrl('视频播放', '视频暂停'):
            logger.info('视频播放成功')
            return True
        logger.error('视频播放失败')
        return True

    #视频暂停
    def shi_pin_zan_tin(self):
        if self.shi_pin_ctrl('视频暂停', '视频播放'):
            logger.info('视频暂停成功')
            return True
        logger.error('视频暂停失败')
        return True

    #前提在播放界面中
    def shi_pin_bei_su_ctrl(self, mod: str):
        self.div.click(160, 931) # 进度条0:00位置
        time.sleep(0.2)
        self.div.click(160, 931) # 进度条0:00位置
        time.sleep(0.2)
        if self.shi_pin_bei_su_biao()[0]:
            if self.click_part_text(mod):
                return True, f'{mod}倍速操作成功！'
        return False, f'{mod}倍速操作失败！'

    #全屏
    def shi_ping_quan_ping(self):
        self.div.click(1064, 933)
        time.sleep(0.2)
        self.div.click(1064, 933)
        logger.info('全屏操作成功！')
        time.sleep(1)
        return True, '全屏操作成功！'

    #小平
    def shi_ping_xiao_ping(self):
        self.shi_ping_quan_ping()
        self.div.click(81, 44)
        time.sleep(0.2)
        self.div.click(81, 44)
        logger.info('小平操作成功！')
        return True, '小平操作成功！'

    #视频倍速0.75
    def shi_pin_bei_su_0_75(self):
        return self.shi_pin_bei_su_ctrl('0.75X')

    # 视频倍速1
    def shi_pin_bei_su_1(self):
        return self.shi_pin_bei_su_ctrl('1.0X')

    # 视频倍速1.25
    def shi_pin_bei_su_1_25(self):
        return self.shi_pin_bei_su_ctrl('1.25X')

    # 视频倍速1.5
    def shi_pin_bei_su_1_5(self):
        return self.shi_pin_bei_su_ctrl('1.5X')

    # 视频倍速2.0
    def shi_pin_bei_su_2(self):
        return self.shi_pin_bei_su_ctrl('2.0X')

    #检查视频倍速
    def check_shi_pin_bei_su(self, text:str):
        if self.shi_ping_quan_ping()[0]:
            time.sleep(0.5)
            self.div.click(500, 500)
            time.sleep(0.2)
            if self.check_text(text)[0]:
                logger.info(f'{text}倍速开启成功！')
                #切回小平
                if self.shi_ping_xiao_ping()[0]:
                    time.sleep(1)
                    self.shi_ping_xiao_ping()
                time.sleep(1)
                return True, f'{text}倍速开启成功！'
        if self.shi_ping_xiao_ping()[0]:
            time.sleep(0.4)
            self.shi_ping_xiao_ping()
        logger.error(f'{text}倍速开启失败')
        return False, f'{text}倍速开启失败'

    #检查视频倍速0.75
    def check_shi_pin_bei_su_0_75(self):
        return self.check_shi_pin_bei_su('0.75X')

    #检查视频倍速1.0
    def check_shi_pin_bei_su_1(self):
        return self.check_shi_pin_bei_su('1.0X')

    # 检查视频倍速1.25
    def check_shi_pin_bei_su_1_25(self):
        return self.check_shi_pin_bei_su('1.25X')
    #检查视频倍速1.5
    def check_shi_pin_bei_su_1_5(self):
        return self.check_shi_pin_bei_su('1.5X')

    #检查视频倍速2.0
    def check_shi_pin_bei_su_2(self):
        return self.check_shi_pin_bei_su('2.0X')

    #视频拖动
    def shi_pin_tuo_don(self):
        self.div.swipe(160, 931, 500, 931, 2)
        logger.info('视频拖动操作成功！')
        return True, '视频拖动操作成功！'

    def shi_pin_tuo_don_run(self):
        task = threading.Thread(target=self.shi_pin_tuo_don)
        task.start()
        time.sleep(0.5)
        text_list = self.get_screen_text()
        global task_flag
        task_flag = False
        for num,ele in enumerate(text_list):
            if '/' in ele:
                if ':' in text_list[num+1] and ':' in text_list[num-1]:
                    task_flag = True
                    break
        task.join()
        return True
    def check_shi_pin_tuo_don(self):
        if task_flag:
            logger.info('视频拖动检测通过！')
            return True
        logger.error('视频拖动检测通过！')
        return False

    """
     反馈检测
    """
    #检查是否进入收音机
    def check_shou_yin_ji(self):
        if FindButton('进入收音机？') or FindButton('广播切回'):
            logger.info('进入收音机的操作成功！')
            return True
        logger.error('进入收音机的操作失败！')
        return True

    #检查广播播放暂停（点击暂停后马上检查）
    def check_bo_fang_zan_tin(self):
        if FindButton('开始'):
            logger.info('暂停播放成功！')
            return True
        logger.error('播放未暂停')
        return False

    #检查广播播放开始（点击开始后马上检查）
    def check_bo_fang_kai_shi(self):
        if FindButton('暂停'):
            logger.info('开始播放成功！')
            return True
        logger.error('播放未开始')
        return False

    #检查是否收藏
    def check_shuo_cang(self):
        if FindButton('取消收藏'):
            logger.info('收藏成功！')
            return True
        logger.error('收藏失败')
        return False

    #检查取消收藏
    def check_qu_xiao_shuo_cang(self):
        if FindButton('收藏'):
            logger.info('取消收藏成功！')
            return True
        logger.error('取消收藏失败')
        return False

     #检查屏幕变化
    def screen_change(self, threshold=2100000, img1_path="screenshot1.png", img2_path="screenshot2.png", mod: str = '视频', func = None):
        """
        连续两次截图并对比差异

        参数:
            d: 已连接的uiautomator2设备对象
            threshold: 变化阈值，超过此值判定为变化
            img1_path: 第一张截图保存路径
            img2_path: 第二张截图保存路径

        返回:
            bool: 两张截图是否有显著变化
        """
        try:
            time.sleep(0.2)
            # 截取第一张图
            self.div.screenshot(img1_path)
            if mod == '视频':
                time.sleep(4)
            elif mod == '广播':
                if type(func) == str:
                    try:
                        from . import edge
                    except ImportError:
                        if __package__ in {None, ""}:  # fallback when running as a script
                            print('edge导入except')
                            import edge  # type: ignore
                        else:
                            raise
                    if func == 'right' or func == 'left':
                        ret = edge.roll_ctrl(func)
                        logger.info(f'方控操作检测结果：{ret}')
                    else:
                        ret = edge.send_speak(func)
                        logger.info(f'语音操作检测结果：{ret}')
                    time.sleep(1)
                else:
                    func()
            # 截取第二张图
            self.div.screenshot(img2_path)

            # 读取并比较两张图片
            with Image.open(img1_path) as img1, Image.open(img2_path) as img2:
                # 转换为numpy数组
                arr1 = np.array(img1)
                arr2 = np.array(img2)

                # 计算差异总和
                diff_sum = np.abs(arr1 - arr2).sum()
                logger.info(f'图片差异{diff_sum}')
                # 根据阈值判断是否有显著变化
                return diff_sum > threshold
        finally:
            pass
            # # 确保最后删除临时图片
            # if os.path.exists(img1_path):
            #     os.remove(img1_path)
            # if os.path.exists(img2_path):
            #     os.remove(img2_path)

    #对比图片是否相同
    def check_picture_equal(self, image1_name, image2_name, threshold=500,):
        try:
            # 获取当前脚本文件的绝对路径
            script_path = os.path.abspath(__file__)

            # 获取当前脚本所在的目录（父目录）
            script_dir = os.path.dirname(script_path) + '\\'
            image1_path = script_dir + image1_name + '.png'
            image2_path = script_dir + image2_name + '.png'
            # 读取并比较两张图片
            with Image.open(image1_path) as img1, Image.open(image2_path) as img2:
                # 转换为numpy数组
                arr1 = np.array(img1)
                arr2 = np.array(img2)

                # 计算差异总和
                diff_sum = np.abs(arr1 - arr2).sum()

                # 根据阈值判断是否有显著变化
                if diff_sum < threshold:
                    logger.info('图片相同！')
                    return True
                logger.error('图片不同！')
                return False
        except Exception as e:
            logger.error(str(e))
            return False
        finally:
            pass
            # 确保最后删除临时图片
            if os.path.exists(image1_path):
                os.remove(image1_path)
            if os.path.exists(image2_path):
                os.remove(image2_path)
    #截屏
    def jie_ping(self, picture_name):
        try:
            # 获取当前脚本文件的绝对路径
            script_path = os.path.abspath(__file__)

            # 获取当前脚本所在的目录（父目录）
            script_dir = os.path.dirname(script_path) + '\\'
            image1_path = script_dir + picture_name + '.png'
            #airtest 截图
            snapshot(image1_path)
            logger.info(f'截屏成功！保存在 {image1_path}')
            return True
        except Exception as e:
            logger.error('截屏失败',str(e))
            return False

    #账号登入
    def deng_ru(self):
        import edge
        if self.huo_qu_deng_ru_er_wei_ma_jie_ping():
            time.sleep(0.3)
            if self.execute_adb_push():
                logger.info('二维码发送成功')
                if edge.lan_ya('10')[0]:
                    logger.info('登入请求发送成功')
                    return True
                logger.error('登入请求发送失败')
                return False
            logger.error('二维码发送失败')
            return False
        logger.error('获取二维码失败')
        return False

    #退出登入
    def tuei_chu_deng_ru(self):
        #头像位置
        if self.div(text='取消').exists:
            self.div(text='取消').click()
            time.sleep(0.4)
        self.div.click(88, 44)

        if self.div(text='取消').exists:
            logger.info('目前没有账号登录！')
            return True
        if self.div(text='退出登录').exists:
            self.div(text='退出登录').click()
            time.sleep(0.4)
            if self.div(text='退出').exists:
                self.div(text='退出').click()
            elif self.div(text='保留').exists:
                self.div(text='保留').click()
            else:
                logger.error('未检测到退出的二次弹框，退出登录失败。')
                return False, '未检测到退出登录的二次弹框，退出登录失败。'

            time.sleep(0.5)
            t = time.time()
            while time.time() - t < 10:
                if not self.check_text('正在切换', False)[0]:
                    logger.info('退出登录成功！')
                    return True, '退出登录成功！'
            logger.error('退出登录超时！')
            return False, '退出登录超时！'
        logger.error('未检测到退出登录的按键，退出登录失败。')
        return False, '未检测到退出登录的按键，退出登录失败。'

    #下拉菜单
    def xia_la_cai_dan(self):
        self.div.swipe(500, 10, 500, 100, 0.2)
        time.sleep(0.2)
        if self.check_text('自定义')[0]:
            logger.info('菜单已打开！')
            return True
        logger.error('菜单打开失败！')
        return False

    #检查视频是否播放
    def check_shi_pin_bo_fang(self):
        if self.screen_change():
            logger.info('播放中...')
            return True
        logger.error('播放失败')
        return False

    #检查音乐下一曲
    def check_yin_yue_xia_yi_qu(self, func = None):
        #没进入主界面无需暂停
        #self.zan_tin()
        time.sleep(0.2)
        if not func:
            func = self.xia_yi_qu
        if self.screen_change(2100000,"screenshot1.png","screenshot2.png","广播", func):
            logger.info("音乐下一曲成功！")
            return True
        logger.error("音乐下一曲失败！")
        return False

    #检查音乐上一曲
    def check_yin_yue_shang_yi_qu(self, func = None):
        #self.zan_tin()
        time.sleep(0.2)
        if not func:
            func = self.shang_yi_qu
        if self.screen_change(2100000,"screenshot1.png","screenshot2.png","广播", func):
            logger.info("音乐上一曲成功！")
            return True
        logger.error("音乐上一曲失败！")
        return False

    #检查广播上一曲
    def check_guang_bo_shang_yi_qu(self, func = None):
        #self.zan_tin()
        #time.sleep(0.2)
        if not func:
            func = self.shang_yi_qu
        if self.screen_change(2100000,"screenshot1.png","screenshot2.png","广播", func):
            logger.info("广播上一曲成功！")
            return True
        logger.error("广播上一曲失败！")
        return False

    #检查广下一曲
    def check_guang_bo_xia_yi_qu(self, func = None):
        #没进入主界面无需暂停,下一会自动播放，照成大的屏幕差异
        # self.zan_tin()
        # time.sleep(1.5)
        if not func:
            func = self.xia_yi_qu
        if self.screen_change(2100000,"screenshot1.png","screenshot2.png","广播", func):
            logger.info("广播下一曲成功！")
            return True
        logger.error("广播下一曲失败！")
        return False

    #检查视频暂停
    def check_shi_pin_zan_tin(self):
        if not self.screen_change():
            logger.info('暂停中...')
            return True
        logger.error('暂停失败')
        return False

    #检验音量是否为0
    def check_yin_liang_wei_0(self):
        time.sleep(0.1)
        if FindButton('音量0'):
            logger.info('音量为0')
            return True
        if (pos := FindButton('音量')):
            touch(pos)
            time.sleep(0.3)
            if FindButton('音量0'):
                logger.info('音量为0')
                return True
        logger.error('音量不为0')
        return False

    #检验音量是否为100
    def check_yin_liang_wei_100(self):
        time.sleep(0.1)
        if FindButton('音量100'):
            logger.info('音量为100')
            return True
        if (pos := FindButton('音量')):
            touch(pos)
            time.sleep(0.3)
            if FindButton('音量100'):
                logger.info('音量为100')
                return True
        logger.error('音量不为100')
        return False

    #检查车辆是否重新上电
    def check_chong_xin_shang_dian(self):
        return self.check_shang_dian()

    #检查车辆是否下电
    def check_xia_dian(self):
        time.sleep(2)
        for i in range(3):
            is_screen_on = self.div.info.get("screenOn", False)
            if not is_screen_on:
                logger.info('车辆下电成功,屏幕已熄灭')
                return True
            time.sleep(2)
            logger.warning('大屏下电检测重试...')
        logger.error('屏幕已点亮,车辆下电失败')
        return False

    #检查车辆是否上电
    def check_shang_dian(self):
        time.sleep(2)
        for i in range(3):
            is_screen_on = self.div.info.get("screenOn", False)
            if is_screen_on:
                logger.info('车辆上电成功,屏幕已点亮')
                return True
            time.sleep(2)
            logger.warning('大屏上电检测重试...')
        logger.error('屏幕熄灭,车辆上电失败')
        return False

    #检查能耗曲线是否弹出
    def check_hao_neng_qu_xian(self):
        time.sleep(0.2)
        if self.div(text='总平均能耗').exists or self.div(text='总平均电耗').exists:
            logger.info("总平均能耗曲线弹出成功！")
            return True
        logger.error("总平均能耗曲线弹出失败！")
        return False

    #检查续航里程是否弹出
    def check_xu_hang_li_cheng_xian_shi(self):
        time.sleep(0.2)
        if self.div(text='仪表盘距离单位').exists:
            self.div(text='仪表盘距离单位').click()
            logger.info("续航里程弹出成功！")
            return True
        logger.error("续航里程弹出失败！")
        return False

    # 检查是否是洗车模式
    def check_xi_che_mo_shi(self):
        if FindButton("退出") or FindButton('洗车模式'):
            logger.info("处于洗车模式中")
            self.div(text='退出').click()
            logger.info("把洗车模式退出了......")
            return True
        logger.error("没进入洗车模式")
        return False

    #检查超级省电面板
    def check_chao_ji_sheng_dian_mian_ban(self):
        pos = FindButton("红开启按键")
        if pos:
            logger.info('超级省电面板调出成功！')
            return pos
        logger.info('超级省电面板调出失败！')
        return False

    #检查是否进入超级省电模式
    def check_chao_ji_sheng_dian_mo_shi_on(self, msg: bool = True):
        if FindButton('超级省电模式检查'):
            logger.info('进入超级省电模式成功！') if msg else logger.info('')
            return True
        logger.error('进入超级省电模式失败！') if msg else logger.info('')
        return False

    #检查是否退出超级省电模式
    def check_chao_ji_sheng_dian_mo_shi_off(self):
        if not self.check_chao_ji_sheng_dian_mo_shi_on(False):
            logger.info('超级省电模式关闭！')
            return True
        logger.error('超级省电模式未关闭！')
        return True

    #检查驾驶模式为灰色（ 要先掉yun_dong_mo_shi（））
    def check_jia_shi_mo_shi_disable(self):
        if not FindButton("运动模式关"):
            logger.info('驾驶模式已经置灰')
            return True
        logger.error('驾驶模式未置灰')
        return False

    #检查道路救援弹框
    def check_dao_lu_jiu_yuan_kuan(self):
        time.sleep(0.2)
        if FindButton('进入电话'):
            logger.info('道路救援弹框弹出成功！')
            return True
        logger.error('道路救援弹框弹出失败！')
        return False

    #检查是否进入BCALL页面
    def check_bcall_yue_mian(self):
        time.sleep(0.2)
        if self.div(text='挂断').exists:
            logger.info('进入BCALL页面成功！')
            return True
        logger.error('进入BCALL页面失败！')
        return False

    #检查电话是否接通（无delay10s）
    def check_dian_hua_jie_ton(self):
        if not self.div(text="正在拨号").exists:
            logger.info('电话接通成功！')
            return True
        logger.error('电话接通失败！')
        return False

    #检查是否中国移动开启
    def check_zhong_guo_yi_don(self):
        if FindButton("中国移动关"):
            logger.info('中国移动开启成功！')
            return True
        logger.error('中国移动开启失败！')
        return False

    #检查是否中国电信开启
    def check_zhong_guo_dian_xin(self):
        if FindButton("中国电信关"):
            logger.info('中国电信开启成功！')
            return True
        logger.error('中国电信开启失败！')
        return False

    #检查GPS检测反馈
    def check_GPS_fang_kuei(self):
        start = time.time()
        while time.time() - start < 20:
            if self.div(text='展开').exists:
                self.div(text='展开').click()
                time.sleep(0.2)
                if FindButton('GPS反馈'):
                    logger.info('GPS检测反馈成功！')
                    return True
                logger.error('GPS检测反馈失败！')
        logger.error('为找到展开,GPS检测反馈失败！')
        return False

    #检查减速缓行是否打开
    def check_jian_su_huan_xing_on(self):
        if FindButton('减速缓行关'):
            logger.info('减速缓行已打开！')
            return True
        logger.error('减速缓行未打开！')
        return False

    # 检查减速缓行是否关闭
    def check_jian_su_huan_xing_off(self):
        if FindButton('减速缓行开'):
            logger.info('减速缓行已关闭！')
            return True
        logger.error('减速缓行未关闭！')
        return False

    #个性化面板检测控制
    def check_ge_xing_mian_ban_ctrl(self, mod: str):
        time.sleep(0.2)
        flag = False
        if FindButton(mod):
            logger.info(f'{mod}打开成功！')
            flag = True
        else:
            logger.error(f'{mod}打开失败！')
        if self.div(text='确定').exists:
            self.div(text='确定').click()
        return flag
    #检查制动回收高
    def check_zhi_dong_huei_shou_gao(self):
        return self.check_ge_xing_mian_ban_ctrl('制动回收高')

    #检查制动回收标准
    def check_zhi_dong_huei_shou_biao_zhuen(self):
        return self.check_ge_xing_mian_ban_ctrl('制动回收标准')

    #检查维修检测是否开启
    def check_wei_xiu_mo_shi_on(self):
        if self.div(text='知道了'):
            self.div(text='知道了').click()
            time.sleep(0.2)
        if FindButton('维修模式关'):
            logger.info('维修检测已打开！')
            return True
        logger.error('维修检测未打开！')
        return False

    #检测除霜是否打开
    def check_qian_chu_shuang_on(self):
        if self.check_kon_tiao_on():
            logger.info('前除霜开启成功')
            return True
        logger.error('前除霜未开启！')
        return False
    #检查空调是否打开
    def check_kon_tiao_on(self):
        if self.goto_kon_tiao() and FindButton('空调关闭'):
            logger.info('空调已打开！')
            return True
        logger.error('空调未打开！')
        return False


    #检查屏幕是否点亮
    def check_screen_is_on(self):
        is_screen_on = self.div.info.get("screenOn", False)
        if is_screen_on:
            logger.info('屏幕已经点亮')
            return (True,'屏幕已经点亮，电源为run')
        else:
            logger.info('屏幕未点亮')
            return (False,'屏幕未点亮')

    #检查测辆变化
    def check_yin_liang_bian_hua(self):
        if FindButton('音量图标'):
            logger.info('音量改变。')
            return True, '音量改变。'
        logger.error('音量未改变。')
        return False, '音量未改变。'

    #检查文本
    def check_text(self, text: str, msg: bool = True):
        text_list = self.get_screen_text(False)
        for ele in text_list:
            if text in ele:
                logger.info(f'{text}文本找到了！') if msg else None
                return True, f'{text}已显示,{ele}'
        logger.error(f'{text}文本未找到！{text_list}') if msg else None
        return False, f'{text}文本未找到！{text_list}'

    #点击文本
    def click_text(self, text: str):
        if self.div(text=text).exists:
            self.div(text=text).click()
            logger.info(f'{text}已点击！')
            return True, f'{text}已点击！'
        logger.error(f'{text}未找到！')
        return False, f'{text}未找到！'

   #检查电台搜索
    def check_dian_tai_sou_suo(self,text: str):
        return self.check_text(text)

    #检查电台模式FM/AM
    def check_dian_tai_mod(self, text: str):
        if self.div(text=text).exists:
            logger.info(f'{text}模式已打开！')
            return True, f'{text}模式已打开！'
        logger.error(f'{text}模式未打开！')
        return False, f'{text}模式未打开！'

    #检查电台节目
    def check_dian_tai_jie_mu(self):
        text_list = self.get_screen_text()
        for index,ele in enumerate(text_list):
            if '-' in ele and ':' in ele:
                name = text_list[index-1]
                t = ele
                logger.info(f'网络电{name} : {t}节目搜索到了！')
                return True, f'网络电{name} : {t}节目搜索到了！'
        return False, f'网络电台节目未找到!{text_list}'

    #检查播放界面
    def check_bo_fang_jie(self):
        self.div.click(500,500)
        time.sleep(0.2)
        if FindButton('是否播放'):
            logger.info('在播放界面中')
            return True, '在播放界面中'
        for i in range(2):
            self.div.click(500,500)
            time.sleep(0.5)
            if self.check_text('当前播放时间')[0]:
                logger.info('在播放界面中')
                return True, '在播放界面中'

        logger.error('未在播放界面中')
        return False, '未在播放界面中'

    #滑动测试
    def sweep_tmp(self):  #(620, 344)，
        #下拉框
        self.div.swipe(600, 1, 600, 800, 0.5)

    #检查热点是否打开
    def check_re_dian_tu_biao(self):
        if FindButton('热点图标'):
            logger.info('热点已打开！')
            return True
        logger.error('热点未打开！')
        return False

    #获取登入二维码
    def huo_qu_deng_ru_er_wei_ma_jie_ping(self):
        #头像位置
        self.div.click(88, 44)
        if self.div(text='切换账号').exists:
            self.div(text='切换账号').click()
        time.sleep(0.2)

        if not self.check_text('APP')[0]:
            logger.error('未跳转到登入界面')
            return False, '未跳转到登入界面'
        # 假设 all_views 是你获取的所有元素列表（即你提供的元素集合）
        all_views = self.div.xpath("//*").all()

        # 二维码目标中心坐标 用FindButton() 定位
        target_x, target_y = 272, 292
        # 用于存储匹配到的二维码元素
        qrcode_element = None
        # 允许的坐标误差（可根据实际调整，建议 5-10 像素，避免因元素边缘计算导致偏差）
        max_error = 20

        #刷新二维码
        self.div.click(272, 292)
        time.sleep(0.5)

        # 遍历所有元素，找到中心坐标最接近目标的元素
        for view in all_views:
            # 获取当前元素的中心坐标（从元素的描述中提取 x 和 y）
            # 元素描述格式如 <XMLElement ['android.widget.ImageView' center:(275, 294)]>
            view_desc = str(view)
            # 提取 center:(x, y) 中的 x 和 y（通过字符串分割实现）
            if "center:(" in view_desc:
                # 分割得到 "x, y)" 部分，再处理为数字
                center_part = view_desc.split("center:(")[1].split(")")[0]
                view_x, view_y = map(int, center_part.split(","))

                # 计算当前元素与目标坐标的误差
                x_error = abs(view_x - target_x)
                y_error = abs(view_y - target_y)

                # 若误差在允许范围内，判定为目标元素（二维码）
                if x_error <= max_error and y_error <= max_error:
                    qrcode_element = view
                    print(f"找到二维码元素：{view_desc}")
                    break

        # 定位到元素后，即可执行截图
        if qrcode_element:
            # 获取元素的边界坐标 (x1, y1, x2, y2) —— 比中心坐标更适合裁剪   bounds边界
            bounds = qrcode_element.bounds  # DeviceXMLElement 支持 bounds 属性
            #print(bounds) #   (179, 198, 371, 390)
            # 截取全屏（使用设备对象 d，需确保 self 中已初始化 d，如 self.d = u2.connect()）
            full_screen_img = self.div.screenshot()  # 返回 PIL.Image 对象
            # 裁剪二维码区域（bounds 是 (x1,y1,x2,y2)，直接传入 crop 裁剪）
            qrcode_img = full_screen_img.crop(bounds)
            # 自定义路径保存（支持任意路径）
            qrcode_img.save("login.jpg")
            logger.info(f"二维码截图已保存至：login.jpg")
            return True
        else:
            logger.error("未找到匹配坐标的二维码元素，请检查坐标或误差范围")
            return False

    #删除日期工具/app
    def shan_chu_ri_qi_gon_ju(self, name: str = '星期', app: bool = False):
        flag = True
        if not self.div(text='应用与服务').exists:
            click_button('主界面')
        time.sleep(0.2)
        for k in range(5):
            #初步定位
            all_views = self.div.xpath("//*").all()
            for views in all_views:
                if views.text and name in views.text:
                    flag = False
                    #再次右划确保大控件完全显示
                    self.right_sweep_gon_ju_lan()
                    time.sleep(0.5)
                    # 长按
                    self.div.long_click(400, 882, 1)
                    time.sleep(2)
                    #重新定位控件
                    all_views2 = self.div.xpath("//*").all()
                    for views2 in all_views2:
                        if views2.text and name in views2.text:
                            #开始删除
                            x1,y1,x2,y2 = views2.bounds
                            #print(x2, y1)
                            if app:
                                x = x2 - 13
                                y = y1 + 7
                            else:
                                time.sleep(0.5)
                                if pos:=FindButton(name):
                                    touch(pos)
                            #print(x, y)
                            time.sleep(0.5)
                            if not self.check_text(name,False)[0]:
                                logger.info(f'已删除{name}工具')
                                return True, f'已删除{name}工具'
                            logger.error(f'删除{name}失败！')
                            return False, f'删除{name}失败！'
            #右滑工具栏
            self.right_sweep_gon_ju_lan()
            time.sleep(0.5)
        if flag:
            logger.warning('指定的目标不在工具栏中，无需删除')
            return True, '指定的目标不在工具栏中，无需删除'
        logger.error(f'删除{name}工具失败！')
        return False, f'删除{name}工具失败！'

    #检查工具栏文本（text）
    def check_gong_ju_lan_text(self, text: str, msg: bool = True):
        if not self.div(text='应用与服务').exists:
            click_button('主界面')
        time.sleep(0.2)
        for k in range(3):
            if self.check_text(text, False)[0]:
                if msg:
                    logger.info(f'已找到{text}工具！')
                return True
            #右滑工具栏
            self.right_sweep_gon_ju_lan()
            time.sleep(0.5)
        if msg:
            logger.error(f'未找到{text}工具！')
        return False

    #检查删除工具栏
    def check_shan_chu_gon_ju_lan(self, text: str):
        if self.check_gong_ju_lan_text(text, False):
            logger.error(f'已找到{text}工具,删除失败！')
            return False
        logger.info(f'已删除{text}工具！')
        return True

    #添加工具栏
    def tian_jia_gon_ju_lans(self, name: str):
        time.sleep(0.2)
        if self.div(text='应用中心').exists:
            click_button('主界面')
        if self.div(text='添加').exists:
            self.div(text='添加').click()
        else:
            # 长按
            self.div.long_click(400, 882, 1)
            time.sleep(2)
            if self.div(text='添加').exists:
                self.div(text='添加').click()
            else:
                logger.error('未找到添加按钮！')
                return False, '添加工具栏失败！'
        time.sleep(1)
        if self.click_part_text('服务中心'):
            time.sleep(0.3)
            #第一个控件日期的坐标
            if self.click_part_text(name):
                time.sleep(0.3)
                if self.click_part_text(name):
                    time.sleep(1)
                    if self.div(text='完成').exists:
                        self.div(text='完成').click()
                        logger.info(f'添加{name}工具栏成功！')
                        return True, f'添加{name}工具栏成功！'
            logger.error('未找到完成文本！')
            return False, '未找到完成文本！'
        logger.error(f'未找到服务中心,添加{name}工具栏失败！')
        return False, f'未找到服务中心,添加{name}工具栏失败！！'

    #添加剩余里程工具栏
    def tian_jia_shen_yu_li_cheng(self, name: str):
        time.sleep(0.2)
        if self.div(text='应用中心').exists:
            click_button('主界面')
            time.sleep(0.2)
        if self.div(text='添加').exists:
            self.div(text='添加').click()
        else:
            # 长按
            self.div.long_click(400, 882, 1)
            time.sleep(2)
            if self.div(text='添加').exists:
                self.div(text='添加').click()
            else:
                logger.error('未找到添加按钮！')
                return False, '添加工具栏失败！'
        time.sleep(1)
        if self.click_part_text('服务中心'):
            time.sleep(0.3)
            #第一个控件日期的坐标
            if self.click_part_text(name):
                time.sleep(0.3)
                if self.click_part_text_index(name,2):
                    time.sleep(1)
                    if self.div(text='完成').exists:
                        self.div(text='完成').click()
                        logger.info(f'添加{name}工具栏成功！')
                        return True, f'添加{name}工具栏成功！'
            logger.error('未找到完成文本！')
            return False, '未找到完成文本！'
        logger.error(f'未找到服务中心,添加{name}工具栏失败！')
        return False, f'未找到服务中心,添加{name}工具栏失败！！'

    #添加app
    def tian_jia_app(self, app: str):
        time.sleep(0.2)
        if self.div(text='添加').exists:
            self.div(text='添加').click()
        else:
            # 长按
            self.div.long_click(400, 882, 1)
            time.sleep(2)
            if self.div(text='添加').exists:
                self.div(text='添加').click()
            else:
                logger.error('未找到添加按钮！')
                return False, '添加工具栏失败！'
        time.sleep(1)
        if self.click_part_text('应用中心'):
            if self.div(text=app).exists:
                self.div(text=app).click()
                time.sleep(0.5)
                self.div(text='完成').click()
                logger.info('添加app成功！')
                return True, '添加app成功！'
            logger.error('未找到app！')
            return False, '未找到app！'


    #运行函数
    def run(self, main_function, check_function = None, run_count: int = 3, main_arg: str ='None', check_arg: str ='None'):
        ret = None
        data = {}
        task_name = main_function.__name__
        for i in range(run_count):
            if check_function:
                if main_arg != 'None':
                    main_function(main_arg)
                else:
                    main_function()
                time.sleep(0.4)
                if check_arg != 'None':
                    ret = check_function(check_arg)
                else:
                    ret = check_function()
                if type(ret) != tuple:
                    ret = (ret,)
                data['ok'] = ret[0]
                data['detail'] = ''
                if ret[0]:
                    if len(ret) > 1:
                        data['detail'] = ret[1]
                    logger.info(f'**************本次任务通过 ({task_name})**************')
                    return data
                else:
                    time.sleep(2)
                    logger.warning(f'({task_name})-第{i + 1}次尝试失败,开始重试！')
            else:
                if main_arg != 'None' and check_arg != 'None':
                    ret = main_function(main_arg, check_arg)
                elif main_arg != 'None':
                    ret = main_function(main_arg)
                else:
                    ret = main_function()
                if type(ret) != tuple:
                    ret = (ret,)
                data['ok'] = ret[0]
                data['detail'] = ''
                if ret[0]:
                    if len(ret) > 1:
                        data[''] = ret[1]
                    logger.info(f'**************本次任务通过 ({task_name})**************')
                    return data
                else:
                    time.sleep(2)
                    logger.warning(f'({task_name})-第{i + 1}次尝试失败,开始重试！')
        logger.error(f'************尝试次数已用完任务失败({task_name}),返回数据:{data}************')
        return data

    #获取象
    def get_dev(self):
        return self.div

    #获取屏幕文本
    def get_screen_text(self, msg: bool = True):
        all_views = self.div.xpath("//*").all()  # 获取所有控件
        screen_texts = [view.text for view in all_views if view.text]  # 过滤空文本
        print("屏幕所有文本：", screen_texts) if msg else None
        return screen_texts

    #点击部分文本
    def click_part_text(self, target_text, msg: bool = True):
        try:
            all_views = self.div.xpath("//*").all()  # 获取所有控件
            # 筛选出文本匹配的非空控件 (部分文本匹配)
            #print(all_views)
            kong_jian_text = []
            for view in all_views:
                if view.text:
                    kong_jian_text.append(view.text)
            #logger.info(f'控件文本：{kong_jian_text}')
            target_views = [view for view in all_views if view.text and (target_text in view.text)]
            if target_views:
                # 假设取第一个匹配的控件点击（可根据需求调整）
                logger.info(f'点击了{ target_views[0].text}控件')
                target_views[0].click()
                logger.info(f"已点击文本为 '{target_text}' 的控件") if msg else None
                return True
            else:
                logger.error(f"未找到文本为 '{target_text}' 的控件") if msg else None
                return False
        except Exception as e:
            logger.error(f"点击部分文本时出错：{str(e)}")
            return False

    #点击部分文本
    def click_part_text_index(self, target_text, index: int = 1,msg: bool = True):
        try:
            index = index - 1
            all_views = self.div.xpath("//*").all()  # 获取所有控件
            # 筛选出文本匹配的非空控件 (部分文本匹配)
            #print(all_views)
            kong_jian_text = []
            for view in all_views:
                if view.text:
                    kong_jian_text.append(view.text)
            logger.info(f'控件文本：{kong_jian_text}')
            target_views = [view for view in all_views if view.text and (target_text in view.text)]
            if target_views:
                # 假设取第一个匹配的控件点击（可根据需求调整）
                logger.info(f'点击了{ target_views[0].text}控件')
                max = len(target_views)
                target_views[max if max < index else index].click()
                logger.info(f"已点击文本为 '{target_text}' 的控件") if msg else None
                return True
            else:
                logger.error(f"未找到文本为 '{target_text}' 的控件") if msg else None
                return False
        except Exception as e:
            logger.error(f"点击部分文本时出错：{str(e)}")
            return False, f"点击部分文本时出错：{str(e)}"

    #获取音量和亮度
    def hou_qu_yin_lian(self, mod):
        text_list = self.get_screen_text(False)
        for index, ele in enumerate(text_list):
            if mod == '中控屏' or mod == '仪表盘' or mod == '动力电池电量维持目标':
                if ele == mod and index+2 < len(text_list):
                    if '%' in text_list[index+2]:
                        return text_list[index+2]
            else:
                if ele == mod and index+1 < len(text_list):
                    if '%' in text_list[index+1]:
                        return text_list[index+1]
        return False

    #音量控制
    def volume_ctrl(self, mod, target_percent):
        value = self.hou_qu_yin_lian(mod)
        if not value:
            logger.info(f'获取{mod}音量失败！')
            return False
        int_value = int(value.replace('%', ''))
        slider = None
        flag = target_percent
        if mod == '动力电池电量维持目标':
            slider = self.div(
                resourceId="com.huawei.hwcarcontrol:id/charge_limit_seek_bar",
            )
            if target_percent >= 59:
                target_percent += 1
        else:
            slider = self.div(
                resourceId="com.android.settings:id/car_slider",
                description=value
            )
        if not slider.exists:
            print(f"未找到 {mod} 音量条")
            return

        # 1. 点击激活并等待响应（确保滑块处于可交互状态）
        slider.click()
        self.div.sleep(0.6)  # 延长等待，确保系统准备就绪

        # 2. 获取滑块实际边界并计算精确范围
        bounds = slider.info["bounds"]
        left, right = bounds["left"], bounds["right"]
        top, bottom = bounds["top"], bounds["bottom"]

        # 关键：通过实际滑动范围计算精确比例（解决像素-百分比映射误差）
        total_pixel = right - left  # 滑块总像素长度
        percent_per_pixel = 0
        if mod == '动力电池电量维持目标':
            percent_per_pixel = 50.0 / total_pixel  # 每像素对应的百分比
        else:
            percent_per_pixel = 100.0 / total_pixel  # 每像素对应的百分比
        # 有效滑动范围（去除两端各5%的无效区域）
        valid_start_pixel = left + int(total_pixel * 0.05)
        valid_end_pixel = right - int(total_pixel * 0.05)

        # 3. 计算初始滑动的起点和终点（第一次粗调）
        current_percent = int_value
        start_pixel = valid_start_pixel + int((current_percent / 100) * (valid_end_pixel - valid_start_pixel))
        target_pixel = valid_start_pixel + int((target_percent / 100) * (valid_end_pixel - valid_start_pixel))
        center_y = (top + bottom) // 2

        # 4. 第一次滑动（粗调，接近目标值）
        total_duration = 1.5  # 单位：秒（明确为秒，避免混淆）
        steps = 8  # 更多步数提高均匀性
        step_duration = total_duration / steps
        for i in range(steps):
            x1 = start_pixel + (target_pixel - start_pixel) * i // steps
            x2 = start_pixel + (target_pixel - start_pixel) * (i + 1) // steps
            # Y轴微小偏移（±1像素），平衡随机性和精度
            y1 = center_y + (1 if i % 2 == 0 else -1)
            y2 = center_y + (1 if (i + 1) % 2 == 0 else -1)
            self.div.swipe(x1, y1, x2, y2, duration=step_duration)

            if self.div(text='确定').exists:
                self.div(text='确定').click()

        # 5. 二次校准（解决1-4%偏差，核心步骤）
        self.div.sleep(0.8)  # 等待滑动生效并更新UI
        # 获取滑动后的实际百分比（从description读取）
        updated_desc = self.hou_qu_yin_lian(mod)
        updated_percent = int(updated_desc.replace("%", ""))
        logger.info(f'{mod}初调{updated_percent}')

        # 计算偏差并微调
        bias = target_percent - updated_percent
        if abs(bias) > 0:
            # 偏差对应的像素（基于之前的精确比例）
            bias_pixel = int(bias / percent_per_pixel)
            # 微调滑动（短距离，高速度，避免过度响应）
            self.div.swipe(
                valid_start_pixel + int((updated_percent / 100) * (valid_end_pixel - valid_start_pixel)),
                center_y+1,
                valid_start_pixel + int((updated_percent / 100) * (valid_end_pixel - valid_start_pixel)) + bias_pixel,
                center_y-1,
                duration=0.3  # 300毫秒快速微调
            )
            self.div.sleep(0.5)

        if self.div(text='确定').exists:
            self.div(text='确定').click()

        # 获取滑动后的实际百分比（从description读取）
        updated_desc = self.hou_qu_yin_lian(mod)
        updated_percent = int(updated_desc.replace("%", ""))
        if mod == '动力电池电量维持目标':
            target_percent = flag
        if updated_percent == target_percent:
            logger.info(f'已调节{mod}音量至{target_percent}%')
            return True
        else:
            logger.error(f'调节{mod}音量失败！')
            return False
    #音量面板
    def yin_lian_mian_ban(self):
        if self.CatCtrl('声音', '导航', True, ['功能设置', '音量']) and self.CatCtrl('声音', '媒体', True, ['功能设置', '音量']):
            logger.info('音量控制面板打开成功')
            return True
        logger.error('音量控制面板打开失败')
        return False

    #导航音量
    def dao_hang_yin_lian(self, target):
        return self.volume_ctrl('导航', target) if self.yin_lian_mian_ban() else False

    #智慧语音音量
    def zhi_huei_yu_yin_yin_lian(self, target):
        return self.volume_ctrl('智慧语音', target) if self.yin_lian_mian_ban() else False

    #媒体音量
    def mei_tie_yin_lian(self, target):
        return self.volume_ctrl('媒体', target) if self.yin_lian_mian_ban() else False

    #通话音量
    def ton_hua_yin_lian(self, target):
        return self.volume_ctrl('通话', target) if self.yin_lian_mian_ban() else False

    #检查音量变化(音量增加/音量减少, 小艺语音)
    def check_yin_lian_bian_hua(self, mod: str, arg: str = 'None'):
        from edge import send_speak
        if self.yin_lian_mian_ban():
            time.sleep(0.4)
            value1 = self.hou_qu_yin_lian('媒体')
            if type(value1) == str:
                value1 = int(value1.replace('%', ''))
            else:
                logger.error('媒体音量获取失败')
                return False,'媒体音量获取失败'
            #播放语音
            send_speak(arg)
            time.sleep(1)

            value2 = self.hou_qu_yin_lian('媒体')
            if type(value2) == str:
                value2 = int(value2.replace('%', ''))
            else:
                logger.error('媒体音量获取失败')
                return False, '媒体音量获取失败'
            #print(f'value2: {value2}')
            if '音量增加' in mod:
                if value1 < value2:
                    logger.info(f'{mod}音量已增加至{value2}')
                    return True,f'{mod}音量已增加至{value2}'
                else:
                    logger.error(f'{mod}失败')
                    return False,f'{mod}失败'
            else:
                if value1 > value2:
                    logger.info(f'{mod}音量已减少至{value2}')
                    return True,f'{mod}音量已减少至{value2}'
                else:
                    logger.error(f'{mod}失败')
                    return False,f'{mod}失败'
        logger.error('进入面板失败')
        return False

    """
    下拉框模块
    """
    # 自定义下拉框面板
    def sweep_xia_la_kuan(self):
        self.div.swipe(600, 1, 600, 800, 0.5)
        return True

    #获取截图图片
    def hou_qu_jie_tu(self, picture_name):
        self.div.click(250,800)
        time.sleep(0.5)
        return self.jie_ping(picture_name)

    #休眠
    def my_sleep(self, times: float):
        logger.info(f'开始休眠{times}秒')
        time.sleep(times)
        logger.info(f'休眠结束{times}秒')
        return True

    def adb_connect(self,device_addr: str = '192.168.8.48:43449') -> bool:
        """
        执行 adb connect 连接远程设备
        :param device_addr: 设备地址（如 192.168.8.48:36327）
        :return: 连接成功返回 True，失败返回 False
        """
        # 确定 adb 命令路径
        adb_cmd = "adb"
        if sys.platform == "win32":
            adb_cmd = "adb.exe"
            # 未配置环境变量时手动指定 adb 路径（示例）
            # adb_cmd = r"D:\android-sdk\platform-tools\adb.exe"

        # 构建 connect 命令
        cmd = [adb_cmd, "connect", device_addr]
        print(f"\n[连接设备] 执行命令：{' '.join(cmd)}")

        try:
            # 执行连接命令
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                shell=False,
                encoding="utf-8",
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            stdout, stderr = process.communicate(timeout=10)  # 连接超时设为10秒
            return_code = process.returncode

            # 校验连接结果（adb connect 成功输出含 "connected to"）
            if return_code == 0 and "connected to" in stdout:
                logger.info(f"设备连接成功：{stdout.strip()}")
                return device_addr
            elif "successfully" in stdout:
                logger.info(f"设备已连接：{stdout.strip()}")
                return device_addr
            else:
                logger.error(f"设备连接失败：{stderr.strip() if stderr else stdout.strip()}")
                return False
        except Exception as e:
            process.kill()
            logger.error(f"连接设备异常：{str(e)}")
            return False

    def execute_adb_push(self, remote_path: str = "/sdcard/Pictures/Screenshots", device_addr: str = '192.168.8.48:43449'):
        import edge
        """
        先连接设备（可选），再执行 adb push 命令
        :param local_path: 本地文件路径
        :param remote_path: 设备目标路径
        :param device_addr: 设备地址（如 192.168.8.48:43449），None 则使用已连接设备
        :return: 执行结果字典
        """
        local_path = os.path.dirname(os.path.abspath(__file__)) + '/' + 'login.jpg'

        #获取设备
        if device_addr := edge.get_adb_port():
            logger.info(f'获取到adb设备：{device_addr}')
        else:
            logger.error('未获取到adb设备')
            edge.release_adb_port()
            return False

        # 1. 先连接设备（如果指定了地址）
        device = None
        if device_addr:
            device = self.adb_connect(device_addr)
            if not device:
                raise RuntimeError(f"设备 {device_addr} 连接失败，无法执行 push 命令")
            # 短暂等待连接稳定
            time.sleep(1)

        # 2. 校验本地文件是否存在
        local_path = Path(local_path).resolve()
        if not local_path.exists():
            raise FileNotFoundError(f"本地文件不存在：{local_path}")

        # 3. 构建 adb push 命令
        adb_cmd = "adb" if sys.platform != "win32" else "adb.exe"
        cmd = [adb_cmd,  "-s", device, "push", str(local_path), remote_path]
        logger.info(f"\n[推送文件] 执行命令：{' '.join(cmd)}")

        try:
            # 执行 push 命令（超时设为5分钟）
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                shell=False,
                encoding="utf-8",
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            stdout, stderr = process.communicate(timeout=300)
            return_code = process.returncode

            # 处理执行结果
            result = {
                "code": return_code,
                "stdout": stdout.strip(),
                "stderr": stderr.strip()
            }

            if return_code == 0:
                logger.info(f"adb push 执行成功：{result['stdout']}")
                return True
            else:
                logger.error(f"adb push 执行失败（退出码：{return_code}）：{result['stderr']}")
                return False
        except Exception as e:
            process.kill()
            logger.error(f"push 命令执行异常：{str(e)}")
            return False
        finally:
            edge.release_adb_port()

    #异步任务
    def yi_bu_ren_wu(self, task_name: str = None):
        msg = None
        msg = f'异步任务，"{task_name}"任务执行推迟到下一步' if task_name else '异步任务,任务执行推迟到下一步'
        logger.info(msg)
        return True, msg

    #同步任务
    def ton_bu_ren_wu(self, task_name: str = None):
        msg = None
        msg = f'同步任务，"{task_name}"任务执行推迟到下一步' if task_name else '同步任务,任务执行推迟到下一步'
        logger.info(msg)
        return True, msg

    #图片检测
    def check_picture(self, picture_name):
        if FindButton(picture_name):
            logger.info(f'检测到了{picture_name}图片，功能开启成功')
            return True
        logger.error(f'未检测到{picture_name}图片，功能开启失败')
        return False

    #图片点击
    def click_picture(self, picture_name):
        if pos := FindButton(picture_name):
            touch(pos)
            logger.info(f'点击了{picture_name}图片')
            return True
        logger.error(f'未点击到{picture_name}图片')
        return False

    # 110, 348 左上  ，左下114, 547
    # 1808, 348 右上    1808, 547 右下
    #坐标点击实验
    def click_tmp(self):
        self.div.click(1750,870)  # z = 300,820    870    0(1700,870)


# def test():
#     # 获取当前脚本文件的绝对路径
#     script_path = os.path.abspath(__file__)
#     print("当前脚本路径：", script_path)
#
#     # 获取当前脚本所在的目录（父目录）
#     script_dir = os.path.dirname(script_path)
#     print("当前脚本所在目录：", script_dir)

# 4. 主函数
if __name__ == "__main__":


    tmp = ScreenButton()
    # tmp.get_screen_text()

    # tmp.jie_ping('test1')
    # tmp.goto_she_zhi()
    # tmp.jie_ping('test2')
    # tmp.check_picture_equal('test1', 'test2')

    #tmp.volume_ctrl("动力电池电量维持目标",80)
    #tmp.yi_bu_ren_wu('ss')
    #tmp.kon_tiao_zi_dang_wei_9()
    #单曲循环/顺序播放/列表播放/随机播放）
    # tmp.yin_yue_zan_tin()
    # tmp.jing_ru_yin_yue()
    # tmp.yin_yue_tuei_chu_check()
    #tmp.click_tmp()
    # tmp.hua_wei_yin_yue()
    # time.sleep(2)
    # tmp.yin_yue_sou_suo('mingrizuobiao')
    # tmp.check_text('明日坐标')
    # time.sleep(2)
    # tmp.ton_bu_ren_wu()
    # time.sleep(2)
    # tmp.click_picture('明日坐标')
    #tmp.shi_pin_xuan_ji(1)
    #tmp.click_part_text('1')
    #print(tmp.check_text('广告'))
    #tmp. guan_huai_mo_shi()
    # tmp.sweep_xia_la_kuan()
    # tmp.click_part_text('截图')
    #tmp.shan_chu_ri_qi_gon_ju('车管家',True)
    #tmp.tian_jia_app('车管家')
    # tmp.shan_chu_ri_qi_gon_ju('剩余里程')
    # tmp.tian_jia_gon_ju_lans('剩余里程')

    # tmp.shan_chu_ri_qi_gon_ju('车管家',True)
    # tmp.tian_jia_app('车管家')
    #
    # tmp.shan_chu_ri_qi_gon_ju('kWh')
    # tmp.check_shan_chu_gon_ju_lan('kWh')
    #
    # tmp.tian_jia_shen_yu_li_cheng('能量卡片')
    #
    # tmp.check_gong_ju_lan_text('kWh')
    #FindButton('kWh')
    #tmp.xia_zai_app('网易云')
    #tmp.re_dian_mi_ma()
    #tmp.yuan_guang_deng_zhi_neng_tiao_jie_off()
    #tmp.goto_she_zhi()
    # FindButton('设置')
    # FindButton('应用与服务')
    #tmp.goto_she_zhi()
    #tmp.xiao_qi_mo_shi()
    # tmp.goto_she_zhi()
    # FindButton('设置')
    #tmp.deng_ru()

    #tmp.shang_yi_qu()
    #time.sleep(2)
    #tmp.tuei_chu_deng_ru()
    #tmp.check_shang_wei_deng_lu()
    #print(tmp.hou_qu_yin_lian('通话'))
    #tmp.deng_ru()
    #tmp.wang_luo_guang_bo()
    # if tmp.div(text='网络广播').exists:
    #     print('ok')
    #print(tmp.screen_change(2100000))
    #tmp.shi_pin_zan_tin()
    #tmp.shi_pin_bo_fang()
    # tmp.click_part_text('开始')
    #
    # tmp.self.ying_yong_yu_fu_wu()

























