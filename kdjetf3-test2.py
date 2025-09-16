import akshare as ak
import pandas as pd
import numpy as np

# 步骤1：获取ETF的历史数据
# 这里以沪深300ETF（代码：sh510300）为例
etf_code = "sh512880"
etf_data = ak.fund_etf_hist_sina(symbol=etf_code)
etf_data['date'] = pd.to_datetime(etf_data['date'])
etf_data.set_index('date', inplace=True)

# 步骤2：计算RSV值
n = 9  # 周期为9日
etf_data['high_n'] = etf_data['high'].rolling(window=n).max()
etf_data['low_n'] = etf_data['low'].rolling(window=n).min()
etf_data['rsv'] = (etf_data['close'] - etf_data['low_n']) / (etf_data['high_n'] - etf_data['low_n']) * 100

# 步骤3：计算K值、D值和J值
etf_data['k'] = etf_data['rsv'].ewm(com=2).mean()
etf_data['d'] = etf_data['k'].ewm(com=2).mean()
etf_data['j'] = 3 * etf_data['k'] - 2 * etf_data['d']

# 打印结果
print(etf_data[['close', 'rsv', 'k', 'd', 'j']].tail())


