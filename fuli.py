import akshare as ak
import pandas as pd
import talib
import numpy as np
from datetime import datetime, timedelta

# 飞书机器人发送函数
def send_feishu_message(webhook_url, title, content):
    import requests
    payload = {
        "msg_type": "post",
        "content": {
            "post": {
                "zh_cn": {
                    "title": title,
                    "content": [[{"tag": "text", "text": content}]]
                }
            }
        }
    }
    requests.post(webhook_url, json=payload)

# 获取A股列表
def get_stock_list():
    return ak.stock_zh_a_spot_em()

# 获取个股日线
def get_daily(code):
    return ak.stock_zh_a_hist(symbol=code, period="daily", adjust="qfq")

# 获取基本面
def get_fina(code):
    try:
        return ak.stock_individual_info_em(symbol=code)
    except:
        return None

# 判断是否一字板或T字板
def is_limit_up_type(df):
    last = df.iloc[-1]
    if last['收盘'] == last['最高'] == last['最低']:
        return '一字板'
    elif last['开盘'] == last['最低'] and last['收盘'] == last['开盘']:
        return 'T字板'
    return None

# 主逻辑
def select_stocks():
    df = get_stock_list()
    results = []

    for _, row in df.head(100).iterrows():  # 先跑100只测试
        code = row['代码']
        name = row['名称']
        try:
            hist = get_daily(code)
            if len(hist) < 90:
                continue

            # 跌幅判断
            max_price_90 = hist['最高'].max()
            current_price = hist['收盘'].iloc[-1]
            drop_rate = (max_price_90 - current_price) / max_price_90
            if not (0.25 <= drop_rate <= 0.30):
                continue

            # 涨停类型判断
            limit_type = is_limit_up_type(hist)
            if not limit_type:
                continue

            # 基本面过滤
            info = get_fina(code)
            if info is None:
                continue
            if 'ST' in name:
                continue

            # 技术信号：KDJ金叉
            close = hist['收盘'].values
            high = hist['最高'].values
            low = hist['最低'].values
            K, D, J = talib.STOCH(high, low, close)
            if not (K[-1] > D[-1] and K[-2] <= D[-2]):
                continue

            # 加入结果
            results.append({
                '代码': code,
                '名称': name,
                '跌幅': f"{drop_rate:.2%}",
                '涨停类型': limit_type,
                '现价': current_price
            })

        except Exception as e:
            print(f"跳过 {code}: {e}")
            continue

    return pd.DataFrame(results)

# 主函数
if __name__ == "__main__":
    selected = select_stocks()
    if not selected.empty:
        msg = selected.to_string(index=False)
        print("选中个股：\n", msg)

        # 飞书机器人Webhook地址（替换成你自己的）
        webhook = "https://open.feishu.cn/open-apis/bot/v2/hook/b563aa8c-8842-4b15-9969-be1bed37de50"
        send_feishu_message(
            webhook,
            title="🎯 今日复利策略选股结果",
            content=msg
        )
    else:
        print("未选出个股")