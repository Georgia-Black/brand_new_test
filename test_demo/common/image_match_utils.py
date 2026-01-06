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
def match_template_with_saved_screenshot(template_img_path, saved_screenshot_path, similarity_threshold=0.8):
    """
    模板图片与方法1保存的中控截图进行匹配，返回匹配结果和匹配度
    :param template_img_path: 模板图片的路径（str，相对/绝对路径均可）
    :param saved_screenshot_path: 方法1返回的截图绝对路径（str）
    :param similarity_threshold: 匹配度阈值（0-1，默认0.8，大于等于该值视为匹配成功）
    :return: (match_result, max_similarity)
             match_result: 布尔值，True=匹配成功，False=匹配失败
             max_similarity: 浮点型，最大匹配度（0-1之间，保留4位小数）
    """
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


def crop_full_screenshot(d, left, top, right, bottom, save_path=None):
    """
    全屏截图后按指定坐标裁剪图片
    :param d: uiautomator2的设备连接实例（已初始化）
    :param left: 裁剪区域左侧横坐标
    :param top: 裁剪区域顶部纵坐标
    :param right: 裁剪区域右侧横坐标
    :param bottom: 裁剪区域底部纵坐标（纠正：你写的button应为bottom）
    :param save_path: 裁剪后图片的保存路径（可选，为None时不保存，返回Image对象）
    :return: 裁剪后的PIL.Image对象
    """
    # 1：获取全屏截图的PIL Image对象（内存中，不落地保存）
    full_screen_img = d.screenshot()
    print(f"全屏截图尺寸：{full_screen_img.size}（宽x高）")

    # 2：校验裁剪参数合法性（避免无效裁剪）
    if left >= right or top >= bottom:
        raise ValueError("裁剪参数错误！必须满足 left < right 且 top < bottom")
    screen_width, screen_height = full_screen_img.size
    if right > screen_width or bottom > screen_height:
        raise ValueError(f"裁剪参数超出屏幕范围！屏幕尺寸：宽{screen_width}，高{screen_height}")

    # 3：执行裁剪（核心：crop接收元组 (left, top, right, bottom)）
    # WARNING：PIL的crop方法参数顺序严格对应 左、上、右、下，与传入参数一致
    cropped_img = full_screen_img.crop((left, top, right, bottom))
    print(f"裁剪后图片尺寸：{cropped_img.size}（宽x高）")

    # 步骤4：如果指定保存路径，就保存裁剪后的图片
    if save_path is not None:
        cropped_img.save(save_path)
        print(f"裁剪后的图片已保存至：{save_path}")

    # 返回裁剪后的Image对象，方便后续进一步处理（如二次裁剪、OCR等）
    return cropped_img


if __name__ == "__main__":
    sleep(1)
    # 步骤1：调用方法1，保存中控截图并获取截图路径
    saved_screen_path = capture_screen_and_save()

    # 步骤2：仅当截图保存成功时，调用方法2进行模板匹配
    if saved_screen_path is not None:
        # 替换为你的模板图片实际路径
        my_template_path = r"D:\brand_new\brand_new_test\test_demo\resources\pics\jinkens_demo.png"

        # 调用方法2，传入模板路径和截图路径，自定义匹配阈值（如0.95）
        match_res, similarity_degree = match_template_with_saved_screenshot(
            template_img_path=my_template_path,
            saved_screenshot_path=saved_screen_path,
            similarity_threshold=0.95
        )

        # 打印最终结果
        print(f"\n最终匹配结果：{'成功' if match_res else '失败'}")
        print(f"最终匹配度：{similarity_degree}")
