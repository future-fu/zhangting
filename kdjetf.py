import pandas as pd
import talib
import yfinance as yf
import requests
from datetime import datetime, timedelta

# 飞书机器人的Webhook URL
FEISHU_WEBHOOK_URL = 'https://open.feishu.cn/open-apis/bot/v2/hook/b563aa8c-8842-4b15-9969-be1bed37de50'

def download_etf_data(ticker, start_date, end_date):
    data = yf.download(ticker, start=start_date, end=end_date)
    return data

def calculate_kdj(data):
    high = data['High']
    low = data['Low']
    close = data['Close']

    slowk, slowd = talib.STOCH(high, low, close, fastk_period=9, slowk_period=3, slowk_matype=0, slowd_period=3, slowd_matype=0)

    # 计算慢速J值
    slowj = 3 * slowk - 2 * slowd

    data['K'] = slowk
    data['D'] = slowd
    data['J'] = slowj
    return data

def detect_golden_cross(data):
    signals = []
    for i in range(1, len(data)):
        if data['K'].iloc[i] > data['D'].iloc[i] and data['K'].iloc[i-1] <= data['D'].iloc[i-1]:
            signals.append('Golden Cross')
        else:
            signals.append(None)
    data['Signal'] = signals
    return data

def send_feishu_message(message):
    headers = {'Content-Type': 'application/json'}
    payload = {
        "msg_type": "text",
        "content": {
            "text": message
        }
    }
    response = requests.post(FEISHU_WEBHOOK_URL, json=payload, headers=headers)
    if response.status_code == 200:
        print("Message sent successfully")
    else:
        print(f"Failed to send message: {response.text}")

def main():
    tickers = ['159726',
'562510',
'159822',
'159327',
'159322',
'515710',
'159707',
'515210',
'159768',
'159699',
'159640',
'159883',
'561360',
'513400',
'516550',
'512170',
'515150',
'159890',
'562030',
'512700',
'159974',
'159993',
'510230',
'516160',
'159813',
'159959',
'515980',
'512930',
'588320',
'588230',
'159658',
'159852',
'159855',
'561120',
'159663',
'560280',
'159998',
'159530',
'517770',
'159583',
'515260',
'159609',
'515920',
'159857',
'516010']  # 示例ETF代码列表
    end_date = datetime.now().strftime('%Y-%m-%d')
    start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')

for ticker in tickers:
        etf_data = download_etf_data(ticker, start_date, end_date)
        etf_data_with_kdj = calculate_kdj(etf_data)
        final_data = detect_golden_cross(etf_data_with_kdj)

        if 'Golden Cross' in final_data['Signal'].values:
            last_signal_index = final_data.index[final_data['Signal'] == 'Golden Cross'].tolist()[-1]
            last_signal_date = last_signal_index.strftime('%Y-%m-%d').item()
            message = f"Golden Cross detected for {ticker} on {last_signal_date}"
            send_feishu_message(message)

if __name__ == "__main__":
    main()


