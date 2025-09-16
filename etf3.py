import baostock as bs
import pandas as pd
import requests

def get_etf_daily(code, start_date, end_date):
    lg = bs.login()
    rs = bs.query_history_k_data_plus(
        code,
        "date,open,high,low,close",
        start_date=start_date,
        end_date=end_date,
        frequency="d",
        adjustflag="2"
    )
    data_list = []
    while (rs.error_code == '0') & rs.next():
        data_list.append(rs.get_row_data())
    bs.logout()
    df = pd.DataFrame(data_list, columns=rs.fields)
    df[['open', 'high', 'low', 'close']] = df[['open', 'high', 'low', 'close']].astype(float)
    return df

def calculate_kdj(df, n=9):
    df['Low_n'] = df['low'].rolling(window=n, min_periods=1).min()
    df['High_n'] = df['high'].rolling(window=n, min_periods=1).max()
    df['RSV'] = (df['close'] - df['Low_n']) / (df['High_n'] - df['Low_n']) * 100
    df['K'] = df['RSV'].ewm(com=2).mean()
    df['D'] = df['K'].ewm(com=2).mean()
    df['J'] = 3 * df['K'] - 2 * df['D']
    return df

def has_kdj_golden_cross(df, days=10):
    df = df.tail(days+1).reset_index()
    for i in range(1, len(df)):
        prev_k = df.loc[i-1, 'K']
        prev_d = df.loc[i-1, 'D']
        curr_k = df.loc[i, 'K']
        curr_d = df.loc[i, 'D']
        if prev_k < prev_d and curr_k > curr_d:
            return True
    return False

def send_to_feishu(etf_name, webhook_url):
    data = {
        "msg_type": "text",
        "content": {"text": f"ETF出现金叉: {etf_name}"}
    }
    requests.post(webhook_url, json=data)

# 配置
etf_list = [
    {'code': '510050.SH', 'name': '上证50ETF'},
    {'code': '510300.SH', 'name': '沪深300ETF'},
    {'code': '510500.SH', 'name': '中证500ETF'},
    {'code': '159915.SZ', 'name': '创业板ETF'},
    {'code': '512660.SH', 'name': '军工ETF'},
    {'code': '512480.SH', 'name': '半导体ETF'},
    {'code': '512170.SH', 'name': '医疗ETF'},
    {'code': '518880.SH', 'name': '黄金ETF'}
]
webhook = "https://open.feishu.cn/open-apis/bot/v2/hook/b563aa8c-8842-4b15-9969-be1bed37de50"
end_date = pd.Timestamp.now().strftime('%Y-%m-%d')
start_date = (pd.Timestamp.now() - pd.Timedelta(days=30)).strftime('%Y-%m-%d')

for etf in etf_list:
    df = get_etf_daily(etf['code'], start_date, end_date)
    df = calculate_kdj(df)
    if has_kdj_golden_cross(df, days=10):
        send_to_feishu(etf['name'], webhook)