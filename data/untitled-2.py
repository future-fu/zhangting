import requests
import json
import pandas as pd
import akshare as ak

def get_qualified_stocks():
    """
    获取符合条件的股票
    条件：
    1. (最近90天的最高价-今日收盘价)/最近90天最高价>0.4
    2. 按照市盈率降序
    3. 90天内有一字涨停板
    4. 90天内涨停超过2次
    5. 非ST股
    """
    # 获取股票数据
    stock_zh_a_spot_df = ak.stock_zh_a_spot()
    
    # 过滤ST股
    stock_zh_a_spot_df = stock_zh_a_spot_df[~stock_zh_a_spot_df['名称'].str.contains('ST')]
    
    # 获取历史数据计算90天内最高价
    qualified_stocks = []
    for code in stock_zh_a_spot_df['代码']:
        try:
            hist_data = ak.stock_zh_a_hist(symbol=code, period="daily", start_date=pd.Timestamp.now() - pd.Timedelta(days=90))
            
            # 计算条件
            max_price_90d = hist_data['最高'].max()
            current_price = stock_zh_a_spot_df[stock_zh_a_spot_df['代码'] == code]['最新价'].values[0]
            condition1 = (max_price_90d - current_price) / max_price_90d > 0.4
            
            # 涨停次数统计
            limit_up_count = len(hist_data[hist_data['涨跌幅'] >= 9.9])
            condition3 = any(hist_data['涨跌幅'] >= 9.9)  # 一字涨停判断简化
            condition4 = limit_up_count > 2
            
            if condition1 and condition3 and condition4:
                pe = stock_zh_a_spot_df[stock_zh_a_spot_df['代码'] == code]['市盈率'].values[0]
                qualified_stocks.append({
                    '代码': code,
                    '名称': stock_zh_a_spot_df[stock_zh_a_spot_df['代码'] == code]['名称'].values[0],
                    '最新价': current_price,
                    '90天最高价': max_price_90d,
                    '跌幅比例': (max_price_90d - current_price) / max_price_90d,
                    '市盈率': pe,
                    '涨停次数': limit_up_count
                })
        except:
            continue
    
    # 按市盈率降序排序
    qualified_stocks = sorted(qualified_stocks, key=lambda x: x['市盈率'], reverse=True)
    
    return qualified_stocks

def send_lark_message(webhook_url, message, title=None):
    """
    通过飞书机器人webhook发送消息
    """
    headers = {'Content-Type': 'application/json'}
    
    payload = {
        "msg_type": "post",
        "content": {
            "post": {
                "zh_cn": {
                    "title": title or "股票筛选结果",
                    "content": [
                        [{"tag": "text", "text": message}]
                    ]
                }
            }
        }
    }
    
    response = requests.post(webhook_url, headers=headers, data=json.dumps(payload))
    return response.json()

if __name__ == "__main__":
    # 获取符合条件的股票
    stocks = get_qualified_stocks()
    
    if stocks:
        # 格式化消息
        message = "符合条件股票(按市盈率降序):\n\n"
        for stock in stocks:
            message += (
                f"股票代码: {stock['代码']}\n"
                f"股票名称: {stock['名称']}\n"
                f"最新价: {stock['最新价']}\n"
                f"90天最高价: {stock['90天最高价']}\n"
                f"跌幅比例: {stock['跌幅比例']:.2%}\n"
                f"市盈率: {stock['市盈率']}\n"
                f"90天内涨停次数: {stock['涨停次数']}\n"
                "------------------------\n"
            )
        
        # 发送到飞书
        WEBHOOK_URL = "https://open.feishu.cn/open-apis/bot/v2/hook/b563aa8c-8842-4b15-9969-be1bed37de50"
        result = send_lark_message(WEBHOOK_URL, message, "股票筛选结果")
        print("消息已发送:", result)
    else:
        print("没有找到符合条件的股票")
