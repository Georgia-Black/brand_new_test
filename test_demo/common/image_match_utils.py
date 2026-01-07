from time import sleep
import cv2
import os
import time
import uiautomator2 as u2

d = u2.connect()
if d(text='系统').exists:
    print('mmm')

    # 先获取截图对象，再调用save方法保存（灵活，可先处理再保存）
    screen_img = d.screenshot()
    screen_img.save("screen_2.png")  # 保存到当前目录


# 方法1：截取当前中控（屏幕）截图，保存到默认路径 test_demo/resources/screenshot
def capture_screen_and_save():
    """
    截取当前全屏截图，保存到指定默认目录
    :return: 截图的绝对路径（str），保存失败返回None
    """
    # 定义默认保存目录
    default_screenshot_dir = r"test_demo\resources\screenshot"
    print(default_screenshot_dir)
    try:
        # 1. 自动创建目录（若不存在则创建，避免路径不存在报错）
        # os.makedirs(default_screenshot_dir, exist_ok=True)

        # 2. 生成唯一文件名（时间戳命名，防止截图被重复覆盖）
        time_stamp = time.strftime("%Y%m%d_%H%M%S", time.localtime())
        screenshot_filename = f"control_screen_{time_stamp}.png"
        print(screenshot_filename)

        # 3. 拼接完整的保存路径（仅兼容Windows系统格式）
        project_name = r"D:\brand_new\brand_new_test"
        default_screenshot_dir = default_screenshot_dir.rstrip("\\")
        screenshot_abs_path = fr"{project_name}\{default_screenshot_dir}\{screenshot_filename}"
        print(screenshot_abs_path)

        # 4. 截取全屏并保存
        screen_img = d.screenshot()  # 获取全屏截图（PIL.Image对象）
        screen_img.save(screenshot_abs_path)  # 保存到指定路径

        print(f"中控截图保存成功！路径：{screenshot_abs_path}")
        return screenshot_abs_path  # 返回截图路径，供方法2调用
    except Exception as e:
        print(f"中控截图保存失败！错误信息：{e}")
        return None


# 方法2：传入模板图片路径，与方法1保存的截图进行模板匹配
def match_template_with_saved_screenshot(target_pic_name, saved_screenshot_path, similarity_threshold=0.8):
    """
    模板图片与方法1保存的中控截图进行匹配，返回匹配结果和匹配度
    :param template_img_path: 模板图片的路径（str，相对/绝对路径均可）
    :param saved_screenshot_path: 方法1返回的截图绝对路径（str）
    :param similarity_threshold: 匹配度阈值（0-1，默认0.8，大于等于该值视为匹配成功）
    :return: (match_result, max_similarity)
             match_result: 布尔值，True=匹配成功，False=匹配失败
             max_similarity: 浮点型，最大匹配度（0-1之间，保留4位小数）
    """
    src_dir = r"D:\brand_new\brand_new_test\test_demo\resources\pictures"
    # target_pic_name = ""
    template_img_path = os.path.join(src_dir, f"{target_pic_name}.png")
    try:
        # 1. 校验输入路径是否有效
        if not isinstance(template_img_path, str) or not isinstance(saved_screenshot_path, str):
            raise TypeError("模板路径和截图路径必须为字符串类型！")

        if not os.path.exists(template_img_path):
            raise FileNotFoundError(f"模板图片不存在！路径：{template_img_path}")

        if not os.path.exists(saved_screenshot_path):
            raise FileNotFoundError(f"方法1保存的截图不存在！路径：{saved_screenshot_path}")

        # 2. 读取保存的中控截图并预处理（转为灰度图，减少计算量）
        screen_img = cv2.imread(saved_screenshot_path, cv2.IMREAD_GRAYSCALE)
        if screen_img is None:
            raise ValueError(f"无法读取中控截图！路径：{saved_screenshot_path}")

        # 3. 读取模板图片并预处理（转为灰度图）
        template_img = cv2.imread(template_img_path, cv2.IMREAD_GRAYSCALE)
        if template_img is None:
            raise ValueError(f"无法读取模板图片！路径：{template_img_path}")

        # 4. 校验模板尺寸是否超过截图尺寸（模板更大则无法匹配）
        screen_h, screen_w = screen_img.shape[:2]
        template_h, template_w = template_img.shape[:2]

        if template_h > screen_h or template_w > screen_w:
            print("匹配失败！模板图片尺寸大于中控截图尺寸")
            return (False, 0.0)

        # 5. 执行模板匹配（使用TM_CCOEFF_NORMED，匹配效果稳定，结果范围0-1）
        match_result = cv2.matchTemplate(screen_img, template_img, cv2.TM_CCOEFF_NORMED)
        # 获取最大匹配度和对应位置
        min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(match_result)
        max_similarity = round(max_val, 4)  # 保留4位小数，提升可读性

        # 6. 判断是否匹配成功
        match_flag = max_similarity >= similarity_threshold

        # 打印匹配信息
        if match_flag:
            print(f"模板匹配成功！最大匹配度：{max_similarity}（阈值：{similarity_threshold}）")
        else:
            print(f"模板匹配失败！最大匹配度：{max_similarity}（阈值：{similarity_threshold}）")

        return (match_flag, max_similarity)
    except Exception as e:
        print(f"模板匹配异常！错误信息：{e}")
        return (False, 0.0)


def crop_full_screenshot(d, x1, y1, x2, y2, save_pic_name):
    """
    裁剪全屏截图并保存
    :param d: 设备对象
    :param x1: 左上角x坐标
    :param y1: 左上角y坐标
    :param x2: 右下角x坐标
    :param y2: 右下角y坐标
    :param save_pic_name: 保存的文件名（不带扩展名）
    """
    # 1. 基础保存文件夹（用原始字符串 r"" 避免转义）
    base_dir = r"D:\brand_new\brand_new_test\test_demo\resources\pictures"

    # 2. 拼接完整路径（自动加 .png 扩展名，避免转义）
    # 方式1：用 os.path.join 自动处理路径分隔符（推荐）
    save_path = os.path.join(base_dir, f"{save_pic_name}.png")
    # 方式2：或用双反斜杠
    # save_path = f"{base_dir}\\{save_pic_name}.png"

    # 3. 确保文件夹存在
    if not os.path.exists(base_dir):
        os.makedirs(base_dir)

    # 4. 截取并裁剪图片（你的原有逻辑）
    screenshot = d.screenshot()  # 获取设备截图
    cropped_img = screenshot.crop((x1, y1, x2, y2))

    # 5. 保存图片（此时路径已无转义字符）
    cropped_img.save(save_path)
    print(f"图片保存成功：{save_path}")
    return save_path


if __name__ == "__main__":
    match_res, similarity_degree = match_template_with_saved_screenshot(
        template_img_path="radio_fm_87",
        saved_screenshot_path=crop_full_screenshot(d, 300, 250, 1500, 1000, save_pic_name="radio_fm_87"),
        similarity_threshold=0.95
    )
