import time
import os
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

import time
import os
import base64
import hashlib
import requests
import webbrowser


def capture_screenshot(url, screenshot_path="screenshot.png"):
    """
    打开指定网页并截取全屏截图
    :param url: 要访问的网页URL
    :param screenshot_path: 截图保存路径
    :return: 截图保存路径，如果失败则返回None
    """
    try:
        # 配置Chrome选项
        chrome_options = Options()
        # 使用本地浏览器，不启用无头模式以便查看操作
        chrome_options.add_argument('--headless')  # 如果需要后台运行可以取消注释
        chrome_options.add_argument('--start-maximized')  # 最大化窗口
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--no-sandbox')

        # 初始化WebDriver
        driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=chrome_options
        )

        # 打开网页
        print(f"正在打开网页: {url}")
        driver.get(url)

        # 等待页面加载完成（根据实际情况调整等待时间）
        time.sleep(10)  # 简单等待，也可以使用更智能的WebDriverWait

        # 滚动页面以确保所有动态内容加载
        last_height = driver.execute_script("return document.body.scrollHeight")
        while True:
            # 滚动到底部
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            # 等待新内容加载
            time.sleep(2)
            # 计算新的页面高度
            new_height = driver.execute_script("return document.body.scrollHeight")
            # 如果高度不再变化，说明滚动到底部
            if new_height == last_height:
                break
            last_height = new_height

        # 执行长截图
        print(f"正在进行网页长截图...")
        # 使用Chrome的内置命令进行全页面截图
        full_page_screenshot = driver.execute_cdp_cmd(
            "Page.captureScreenshot",
            {"captureBeyondViewport": True, "fromSurface": True}
        )

        # 将截图数据保存为文件
        with open(screenshot_path, "wb") as f:
            f.write(base64.b64decode(full_page_screenshot["data"]))

        print(f"网页长截图已保存至: {screenshot_path}")

        # 关闭浏览器
        driver.quit()

        return screenshot_path

    except Exception as e:
        print(f"截图过程中发生错误: {str(e)}")
        return None


def send_to_wechat_robot(robot_webhook, image_path):
    """将图片发送到企业微信机器人（修复格式错误）"""
    try:
        if not os.path.exists(image_path):
            print(f"图片文件不存在: {image_path}")
            return False

        # 读取图片并进行Base64编码
        with open(image_path, "rb") as f:
            image_data = f.read()
            base64_data = base64.b64encode(image_data).decode('utf-8')
            md5_hash = hashlib.md5(image_data).hexdigest()

        # 构造符合企业微信API要求的JSON数据
        payload = {
            "msgtype": "image",
            "image": {
                "base64": base64_data,
                "md5": md5_hash
            }
        }

        # 发送请求（注意是JSON格式，不是multipart/form-data）
        print("正在发送图片到企业微信机器人...")
        headers = {'Content-Type': 'application/json'}
        response = requests.post(robot_webhook, json=payload, headers=headers)
        result = response.json()

        if result.get("errcode") == 0:
            print("图片发送成功")
            return True
        else:
            print(f"图片发送失败: {result.get('errmsg')}")
            print(f"错误代码: {result.get('errcode')}")
            return False

    except Exception as e:
        print(f"发送过程中发生错误: {str(e)}")
        return False


def main():
    # 配置参数
    # target_url = "http://ddx.gubit.cn/block.php"  # 替换为你要截图的网页
    target_url = "https://www.iwencai.com/unifiedwap/result?w=%E8%BF%9160%E5%A4%A9%E6%9C%89%E4%B8%80%E5%AD%97%E6%B6%A8%E5%81%9C%E6%9D%BF%E6%88%96%E8%80%85T%E5%AD%97%E6%9D%BF%EF%BC%8Cpe%3E0,%E9%9D%9Est&querytype=stock"  # 替换为你要截图的网页
    screenshot_path = "web_screenshot.png"  # 截图保存路径
    # 替换为你的企业微信机器人Webhook（的企微）
    wechat_robot_webhook = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=2ec4a54c-d439-4209-8be8-fd954fae9931"

    # 1. 截取网页截图
    screenshot = capture_screenshot(target_url, screenshot_path)
    if not screenshot:
        print("无法完成截图，程序退出")
        return

    # 2. 发送截图到企业微信机器人
    send_to_wechat_robot(wechat_robot_webhook, screenshot)




if __name__ == "__main__":
    main()
