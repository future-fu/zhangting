import requests
import json
import time
import schedule
import logging
from bs4 import BeautifulSoup
from datetime import datetime
# from summarize import summarize_text

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='cls_bot.log'
)
logger = logging.getLogger(__name__)

# 飞书配置
FEISHU_WEBHOOK = "https://open.feishu.cn/open-apis/bot/v2/hook/b563aa8c-8842-4b15-9969-be1bed37de50"


def fetch_cls_news():
    """爬取财联社网站的核心新闻"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get("https://www.cls.cn/", headers=headers, timeout=10)
        response.raise_for_status()  # 检查请求是否成功

        soup = BeautifulSoup(response.text, 'html.parser')
        # 提取新闻标题和链接（需要根据实际网页结构调整选择器）
        news_items = []
        for item in soup.select('.news-item'):  # 示例选择器，需要根据实际情况修改
            title_elem = item.select_one('.title')
            content_elem = item.select_one('.content')

            if title_elem and content_elem:
                title = title_elem.text.strip()
                content = content_elem.text.strip()

                # 对内容进行总结（调用总结模块）
                # summary = summarize_text(content)

                news_items.append({
                    'title': title,
                    'original_content': content,
                    'summary': content
                })
        print(news_items)
        return news_items[:5]  # 返回前5条新闻

    except Exception as e:
        logger.error(f"爬取新闻失败: {e}")
        return []


def send_to_feishu(news_items):
    """将新闻发送到飞书"""
    if not news_items:
        logger.info("没有新闻内容可发送")
        return

    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H:%M:%S")

    # 构建飞书消息格式
    msg_content = {
        "title": f"财联社新闻摘要 ({date_str})",
        "text": f"**更新时间**: {time_str}\n\n"
    }

    for i, news in enumerate(news_items, 1):
        msg_content["text"] += f"### {i}. {news['title']}\n"
        msg_content["text"] += f"**摘要**: {news['summary']}\n\n"
        msg_content["text"] += f"*原文*: {news['original_content'][:100]}...\n\n"

    payload = {
        "msg_type": "post",
        "content": {
            "post": {
                "zh_cn": msg_content
            }
        }
    }

    try:
        response = requests.post(
            FEISHU_WEBHOOK,
            headers={'Content-Type': 'application/json'},
            data=json.dumps(payload),
            timeout=10
        )
        response.raise_for_status()
        logger.info("飞书消息发送成功")
    except Exception as e:
        logger.error(f"飞书消息发送失败: {e}")


def job():
    """定时任务执行函数"""
    logger.info("开始执行定时任务")
    news = fetch_cls_news()
    send_to_feishu(news)
    logger.info("定时任务执行完成")


def main():
    """主函数，设置定时任务并启动调度"""
    logger.info("财联社新闻摘要机器人已启动")

    # 设置定时任务
    schedule.every().day.at("09:00").do(job)
    schedule.every().day.at("13:00").do(job)
    schedule.every().day.at("16:00").do(job)

    # 启动调度
    while True:
        schedule.run_pending()
        time.sleep(60)  # 每分钟检查一次是否有待执行的任务


if __name__ == "__main__":
    # main()
    job()