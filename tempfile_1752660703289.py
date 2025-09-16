import yfinance as yf
import pandas as pd
import numpy as np

# 定义ETF列表（示例）
etf_list = ['513060', '512170']

# 获取单个ETF的历史数据
def get_etf_data(symbol, period='1y', interval='1d'):
    df = yf.download(symbol, period=period, interval=interval)
    df.dropna(inplace=True)
    return df

# 计算KDJ指标
def calculate_kdj(df, n=14):
    low_min = df['Low'].rolling(window=n).min()
    high_max = df['High'].rolling(window=n).max()

    df['%K'] = 100 * (df['Close'] - low_min) / (high_max - low_min)
    df['%D'] = df['%K'].rolling(window=3).mean()
    return df

# 判断KDJ是否出现金叉
def is_kdj_golden_cross(df):
    df['kdj_golden_cross'] = np.where((df['%K'].shift(1) < df['%D'].shift(1)) &
                                      (df['%K'] > df['%D']), True, False)
    return df

# 主函数：遍历ETF并输出金叉信号
def check_kdj_cross_for_etfs(etfs):
    results = {}
    for etf in etfs:
        try:
            df = get_etf_data(etf)
            df = calculate_kdj(df)
            df = is_kdj_golden_cross(df)
            if df.iloc[-1]['kdj_golden_cross']:
                results[etf] = "出现KDJ金叉"
            else:
                results[etf] = "未出现KDJ金叉"
        except Exception as e:
            results[etf] = f"错误: {e}"
    return results

# 执行检查
if __name__ == '__main__':
    signals = check_kdj_cross_for_etfs(etf_list)
    print("ETF的KDJ金叉信号结果如下：")
    for etf, signal in signals.items():
        print(f"{etf}: {signal}")
