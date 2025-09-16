import time
import random


class StockMonitor:
    def __init__(self):
        # 存储股票最后触发时间 {股票代码: 最后触发时间戳}
        self.last_trigger_time = {}
        # 存储股票上一次价格 {股票代码: 上一次价格}
        self.last_prices = {}

    def monitor_stocks(self, stock_codes):
        """监控股票列表，触发条件时发送信号"""
        while True:
            current_time = time.time()

            for stock_code in stock_codes:
                # 获取当前价格（模拟实现，实际需替换为真实数据源）
                current_price = self.get_stock_price(stock_code)

                # 初始化记录
                if stock_code not in self.last_prices:
                    self.last_prices[stock_code] = current_price
                    continue

                # 计算价格变化
                prev_price = self.last_prices[stock_code]
                price_change = prev_price - current_price

                # 检查触发条件
                if price_change > 1:  # 跌幅大于1点
                    # 检查冷却时间（5分钟）
                    if stock_code not in self.last_trigger_time or \
                            current_time - self.last_trigger_time[stock_code] >= 300:
                        # 发送信号（此处打印代替实际发送）
                        print(f"[信号] {time.strftime('%H:%M:%S')} {stock_code} 下跌 {price_change:.2f}点 "
                              f"({prev_price:.2f} -> {current_price:.2f})")

                        # 更新最后触发时间
                        self.last_trigger_time[stock_code] = current_time

                # 更新最新价格记录
                self.last_prices[stock_code] = current_price

            # 监控间隔（可根据需要调整）
            time.sleep(1)

    def get_stock_price(self, stock_code):
        """模拟获取股票实时价格（实际使用时替换为真实数据接口）"""
        # 随机波动：-0.5到+0.5之间
        if stock_code not in self.last_prices:
            return random.uniform(50, 100)  # 初始随机价格

        # 基于上一次价格生成新价格
        return self.last_prices[stock_code] + random.uniform(-0.5, 0.5)


# 使用示例
if __name__ == "__main__":
    # 股票代码数组
    stock_codes = ['杭银转债', '青农转债', '齐鲁转债', '南银转债','齐鲁转债','常银转债']

    monitor = StockMonitor()
    try:
        print("启动股票监控系统...")
        print("监控股票:", ', '.join(stock_codes))
        print("=" * 50)
        monitor.monitor_stocks(stock_codes)
    except KeyboardInterrupt:
        print("\n监控已停止")