#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import akshare as ak, pandas as pd, requests, datetime as dt
import efinance as ef

# ===== 自己填 =====

print(ak.fund_etf_hist_sina('sh516800'))
# print(ef.fund.get_quote_history('516800'))

# ==================
import akshare as ak
import pandas as pd

def kdj_gold(code: str) -> tuple[bool, float]:
    df = ak.fund_etf_hist_sina(code)
    df = df.reset_index()
    df.rename(columns={'Date': 'date', 'date': 'date'}, inplace=True)
    if 'date' not in df.columns:
        raise RuntimeError('akshare 返回结构变化，请检查字段：' + str(df.columns.tolist()))

    df = df.sort_values('date')

    # 计算 RSV
    low9 = df['low'].rolling(9).min()
    high9 = df['high'].rolling(9).max()
    rsv = (df['close'] - low9) / (high9 - low9) * 100

    # 初始化 K 和 D 为 50（通达信默认）
    k = pd.Series(50.0, index=rsv.index)
    d = pd.Series(50.0, index=rsv.index)

    # 递推计算 K 和 D
    for i in range(1, len(rsv)):
        if pd.notna(rsv.iloc[i]):
            k.iloc[i] = (2 / 3) * k.iloc[i - 1] + (1 / 3) * rsv.iloc[i]
            d.iloc[i] = (2 / 3) * d.iloc[i - 1] + (1 / 3) * k.iloc[i]

    j = 3 * k - 2 * d

    # 取最近 2 行
    t = df.assign(K=k, D=d, J=j).dropna().tail(2)
    if len(t) < 2:
        return False, float('nan')

    gold = (t.iloc[0].K < t.iloc[0].D) and (t.iloc[1].K > t.iloc[1].D)
    return gold, round(t.iloc[-1].J, 3)

print(kdj_gold('sh512880'))
print(kdj_gold('sh512800'))
print(kdj_gold('sh515030'))
print(kdj_gold('sz159807'))
print(kdj_gold('sz159807'))

# //(np.False_, np.float64(-11.003)) --83.498
# (np.False_, np.float64(49.61)) --42.674
