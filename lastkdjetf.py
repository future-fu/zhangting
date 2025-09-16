#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import akshare as ak, pandas as pd, requests, datetime as dt, time

# ---------- 配置 ----------
loc1 = {
    '516160': '新能源ETF', '159857': '光伏ETF', '159609': '光伏龙头ETF', '515980': '人工智能ETF',
    '159583': '通信设备ETF', '588320': '双创50ETF增强', '515260': '电子ETF', '512930': 'AI人工智能ETF',
    '159640': '碳中和龙头ETF', '159855': '影视ETF', '159890': '云计算ETF', '159663': '机床ETF',
    '159322': '黄金股票ETF基金', '159530': '机器人ETF易方达', '516010': '游戏ETF', '588230': '科创200ETF',
    '515920': '智能消费ETF', '159327': '半导体设备ETF基金', '159813': '半导体ETF', '159658': '数字经济ETF',
    '512170': '医疗ETF', '517770': '游戏传媒ETF', '159998': '计算机ETF', '561120': '家电ETF',
    '159852': '软件ETF', '516550': '农业ETF', '159822': '新经济ETF', '562030': '信创ETF基金',
    '159726': '恒生红利ETF', '159883': '医疗器械ETF', '515150': '一带一路ETF', '159699': '恒生消费ETF',
    '560280': '工程机械ETF', '562510': '旅游ETF', '159959': '央企ETF', '561360': '石油ETF',
    '515210': '钢铁ETF', '159993': '证券ETF龙头', '159768': '房地产ETF', '513400': '道琼斯ETF',
    '515710': '食品ETF', '159707': '地产ETF', '159974': '央企创新ETF', '510230': '金融ETF',
    '512700': '银行ETF南方'
}

new_loc = {('sz' + k if k.startswith('1') else 'sh' + k): v for k, v in loc1.items()}
TICKERS = list(new_loc.keys())
FEISHU_WEBHOOK = 'https://open.feishu.cn/open-apis/bot/v2/hook/b563aa8c-8842-4b15-9969-be1bed37de50'

INTERVAL = 10 * 60            # 10 分钟（秒）
sent_today = set()            # 当日已发送集合

# ---------- 工具 ----------
def is_trade_time():
    t = dt.datetime.now().time()
    return (dt.time(9, 15) <= t <= dt.time(11, 30)) or (dt.time(13) <= t <= dt.time(15))

def send(msg: str):
    requests.post(FEISHU_WEBHOOK, json={"msg_type": "text", "content": {"text": msg}}, timeout=10)

def kdj_gold(code: str) -> tuple[bool, float]:
    df = ak.fund_etf_hist_sina(code).reset_index()
    df.rename(columns={'Date': 'date', 'date': 'date'}, inplace=True)
    df = df.sort_values('date')
    low9 = df['low'].rolling(9).min()
    high9 = df['high'].rolling(9).max()
    rsv = (df['close'] - low9) / (high9 - low9) * 100
    k = rsv.ewm(alpha=1/3, adjust=False).mean()
    d = k.ewm(alpha=1/3, adjust=False).mean()
    j = 3 * k - 2 * d
    t = df.assign(K=k, D=d, J=j).tail(2)
    gold = (t.iloc[0].K < t.iloc[0].D) and (t.iloc[1].K > t.iloc[1].D)
    return gold, t.iloc[-1].J

# ---------- 主循环 ----------
def main_loop():
    global sent_today
    while True:
        now = dt.datetime.now()
        # 每天 00:00 清空已发送集合
        if now.time() < dt.time(0, 1):
            sent_today.clear()

        if is_trade_time():
            for code in TICKERS:
                if code in sent_today:        # 当天已推送就跳过
                    continue
                try:
                    is_cross, j_val = kdj_gold(code)
                    base_code = code[2:]      # 去掉 sz/sh
                    if is_cross:
                        send(f'💹 KDJ 金叉 {now.strftime("%m-%d %H:%M")} {code} {loc1[base_code]}  J={j_val:.2f}')
                        sent_today.add(code)
                    elif j_val < 0:
                        send(f'📉 J<0 关注 {now.strftime("%m-%d %H:%M")} {code} {loc1[base_code]}  J={j_val:.2f}')
                        sent_today.add(code)
                except Exception as e:
                    print(f"[{now}] {code} 异常：{e}")
                time.sleep(0.3)  # 限速

            # 精确等到下一个 10 分钟整点
            next_tick = now.timestamp() + INTERVAL
            time.sleep(max(0, next_tick - dt.datetime.now().timestamp()))
        else:
            time.sleep(60)   # 非交易时段，每分钟检查一次


def yanzhen():
    print('=============', dt.datetime.now(), '=============')
    for code in TICKERS:
        is_cross, j_val = kdj_gold(code)
        print(f' {code}  J={j_val:.2f}  金叉={is_cross}')
        if is_cross:
            send(f'💹 KDJ 金叉 {code} {loc1[code[2:]]}  J={j_val:.2f} ')
        else:
            print(dt.datetime.now(), '无金叉')
        if j_val < 0:
            send(f'📉 j小于0关注 {code} {loc1[code[2:]]}  J={j_val:.2f} ')


if __name__ == '__main__':
    yanzhen()
    main_loop()