import requests
import json

def send_lark_message(webhook_url, message, title=None):
    """
    通过飞书机器人webhook发送消息
    
    参数:
        webhook_url: 飞书机器人webhook地址
        message: 要发送的消息内容
        title: 消息标题(可选)
    """
    headers = {
        'Content-Type': 'application/json'
    }
    
    payload = {
        "msg_type": "text",
        "content": {
            "text": message
        }
    }
    
    # 如果需要富文本消息，可以使用以下格式
    # payload = {
    #     "msg_type": "post",
    #     "content": {
    #         "post": {
    #             "zh_cn": {
    #                 "title": title,
    #                 "content": [
    #                     [{"tag": "text", "text": message}]
    #                 ]
    #             }
    #         }
    #     }
    # }
    
    response = requests.post(
        webhook_url,
        headers=headers,
        data=json.dumps(payload)
    )
    
    return response.json()

# 使用示例
if __name__ == "__main__":
    # 替换为你的飞书机器人webhook地址
    WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/b563aa8c-8842-4b15-9969-be1bed37de50"
    
    # 发送简单文本消息
    result = send_lark_message(WEBHOOK_URL, "这是一条测试消息")
    print(result)
