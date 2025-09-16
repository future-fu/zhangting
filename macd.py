import akshare as ak
import pandas as pd
import numpy as np

# 定义计算MACD的函数
def calculate_macd(data, short_period=12, long_period=26, signal_period=9):
    # 计算指数移动平均(EMA)
    short_ema = data.ewm(span=short_period, adjust=False).mean()
    long_ema = data.ewm(span=long_period, adjust=False).mean()
    # 计算MACD线
    macd_line, signal_line = short_ema - long_ema, data['signal_line']
    histogram = macd_line - signal_line

    # 计算信号线
    signal_line = histogram.rolling(window=signal_period).mean()

    return macd_line, signal_line

# 定义生成交易信号的函数
def generate_signals(data, macd_line, signal_line):
    buy_signals = (signal_line > macd_line) & (signal_line.shift(1) <= macd_line.shift(1))
    sell_signals = (signal_line < macd_line) & (signal_line.shift(1) >= macd_line.shift(1))

    return buy_signals, sell_signals

# 获取A股实时行情数据
# 这里以"上证指数"为例，你可以替换成你感兴趣的股票代码
stock_code = "sh.000231"
df = ak.stock_zh_a_spot_em(stock_code)
df1=ak.stock_zh_a_spot_em()

# 根据返回的DataFrame的列名来获取收盘价
close_column = 'close'  # 假设返回的DataFrame中包含名为'close'的列
if close_column not in df.columns:
    raise ValueError(f"The column 'close' does not exist in the returned DataFrame. Available columns are: {df.columns}")

# 计算MACD
macd_line, signal_line = calculate_macd(df[close_column])

# 生成交易信号
buy_signals, sell_signals = generate_signals(df[close_column], macd_line, signal_line)

# 将交易信号添加到原始数据
df['buy_signal'] = buy_signals.astype(int)
df['sell_signal'] = sell_signals.astype(int)

# 打印结果
print(df[['buy_signal', 'sell_signal']])