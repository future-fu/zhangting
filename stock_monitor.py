import time
import random
from datetime import datetime, timedelta

# 模拟获取股票最新价格数据的函数
def get_latest_stock_price(stock_code):
    # 这里只是一个模拟，实际应用中需要替换为真实的API调用
    return random.uniform(0, 100)

# 发送消息到飞书的函数
def send_to_feishu(message):
    # 实际应用中需要替换为真实的飞书机器人Webhook URL
    print(f"Sending to Feishu: {message}")

# 股票监控主函数
def monitor_stocks(stock_codes, check_interval=60, decline_threshold=0.01, cooldown_period=300):
    last_notification_time = {}

    while True:
        for code in stock_codes:
            current_price = get_latest_stock_price(code)
            # 假设上一次的价格是随机生成的
            previous_price = get_latest_stock_price(code)
            
            if previous_price == 0:
                continue  # 避免除以零的情况

            # 计算跌幅
            decline = (previous_price - current_price) / previous_price

            # 检查是否满足通知条件
            if decline > decline_threshold:
                now = datetime.now()
                last_time = last_notification_time.get(code, None)

                # 如果这是第一次触发或冷却期已过
                if last_time is None or (now - last_time) > timedelta(seconds=cooldown_period):
                    message = f"Stock {code} has declined more than {decline_threshold * 100:.2f}% at {now.strftime('%Y-%m-%d %H:%M:%S')}"
                    send_to_feishu(message)
                    last_notification_time[code] = now  # 更新最后通知时间

        # 等待一段时间后再次检查
        time.sleep(check_interval)

if __name__ == "__main__":
    # 示例股票代码列表
    stocks_to_monitor = ["000001.SZ", "600000.SH", "300750.SZ", "601318.SH"]
    
    # 开始监控
    monitor_stocks(stocks_to_monitor)