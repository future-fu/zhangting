from function import *
from decimal import Decimal, ROUND_HALF_UP

def cal_gz(df):
    cond = df['股票名称'].str.contains('ST')
    df['涨停价'] = df['前收盘价'] * 1.1
    df['跌停价'] = df['前收盘价'] * 0.9
    df.loc[cond, '涨停价'] = df['前收盘价'] * 1.05
    df.loc[cond, '跌停价'] = df['前收盘价'] * 0.95

    # 2020年8月3日之后涨跌停规则有所改变
    # 新规的科创板
    new_rule_kcb = (df['交易日期'] > pd.to_datetime('2020-08-03')) & df['股票代码'].str.contains('sh68')
    # 新规的创业板
    new_rule_cyb = (df['交易日期'] > pd.to_datetime('2020-08-03')) & df['股票代码'].str.contains('sz30')
    # 北交所条件
    cond_bj = df['股票代码'].str.contains('bj')

    # 科创板 & 创业板
    df.loc[new_rule_kcb | new_rule_cyb, '涨停价'] = df['前收盘价'] * 1.2
    df.loc[new_rule_kcb | new_rule_cyb, '跌停价'] = df['前收盘价'] * 0.8

    # 北交所
    df.loc[cond_bj, '涨停价'] = df['前收盘价'] * 1.3
    df.loc[cond_bj, '跌停价'] = df['前收盘价'] * 0.7

    # 四舍五入
    df['涨停价'] = df['涨停价'].apply(
        lambda x: float(Decimal(x * 100).quantize(Decimal('1'), rounding=ROUND_HALF_UP) / 100))
    df['跌停价'] = df['跌停价'].apply(
        lambda x: float(Decimal(x * 100).quantize(Decimal('1'), rounding=ROUND_HALF_UP) / 100))

    # 判断是否一字涨停
    df['一字涨停'] = False
    df.loc[df['最低价'] >= df['涨停价'], '一字涨停'] = True
    # 判断是否一字跌停
    df['一字跌停'] = False
    df.loc[df['最高价'] <= df['跌停价'], '一字跌停'] = True
    # 判断是否开盘涨停
    df['开盘涨停'] = False
    df.loc[df['开盘价'] >= df['涨停价'], '开盘涨停'] = True
    # 判断是否开盘跌停
    df['开盘跌停'] = False
    df.loc[df['开盘价'] <= df['跌停价'], '开盘跌停'] = True

    # ===计算复权价===
    df = rehabilitation(df)
    # ===MACD计算===
    df['EMA12'] = df['收盘价'].ewm(span=12, adjust=False).mean()
    df['EMA26'] = df['收盘价'].ewm(span=26, adjust=False).mean()
    # 计算DIF
    df['DIF'] = df['EMA12'] - df['EMA26']
    # 计算DEA
    df['DEA'] = df['DIF'].ewm(span=9, adjust=False).mean()
    # 计算MACD柱
    df['MACD'] = 2 * (df['DIF'] - df['DEA'])
    con1 = df['MACD'] > 0
    con2 = df['MACD'] < 0

    # ===KDJ计算===
    df['high_n'] = df['最高价'].rolling(window=9, min_periods=1).max()
    df['low_n'] = df['最低价'].rolling(window=9, min_periods=1).min()
    df['RSV'] = ((df['收盘价'] - df['low_n']) / (df['high_n'] - df['low_n'])) * 100
    df['K'] = df['RSV'].ewm(alpha=1 / 3, adjust=False).mean()
    df['D'] = df['K'].ewm(alpha=1 / 3, adjust=False).mean()
    df['J'] = df['K'] * 3 - df['D'] * 2
    con3 = (df['K'] > df['D']) & (df['K'].shift(1) <= df['D'].shift(1))
    con4 = (df['K'] < df['D']) & (df['K'].shift(1) >= df['D'].shift(1))

    con5 = df['DIF'] > 0
    con6 = df['DEA'] > 0
    con7 = df['DIF'] < 0
    con8 = df['DEA'] < 0
    
    # 共振1
    df.loc[ con1 & con3, 'signal'] = 1
    df.loc[ con2 & con4, 'signal'] = 0
    
    # # 共振2
    # df.loc[ con3 & con5 & con6, 'signal'] = 1
    # df.loc[ con4 & con7 & con8, 'signal'] = 0
    # 
    # # 共振3
    # df.loc[ con1 & con3 & con5 & con6, 'signal'] = 1
    # df.loc[ con2 & con4 & con7 & con8, 'signal'] = 0
    return df
