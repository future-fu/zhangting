import tushare as ts
import pandas as pd

# 设置Tushare API Token
ts.set_token('930efb4c5bde11cb617474c0c23344e6480076782f77d38bd146861a')  # 替换为你的Tushare API Token
pro = ts.pro_api()

# 获取主流ETF列表
def get_etf_list():
    etf_list = pro.fund_basic(market='E')
    return etf_list[['ts_code', 'name']]

# 获取ETF的历史行情数据
def get_etf_data(ts_code, start_date, end_date):
    df = pro.fund_daily(ts_code=ts_code, start_date=start_date, end_date=end_date)
    return df

# 计算KDJ指标
def calculate_kdj(df):
    low_min = df['low'].rolling(window=9).min()
    high_max = df['high'].rolling(window=9).max()
    df['slow_k'] = 100 * (df['close'] - low_min) / (high_max - low_min)
    df['slow_d'] = df['slow_k'].rolling(window=3).mean()
    return df

# 计算MACD指标
def calculate_macd(df):
    df['macd_diff'], df['macd_dea'], df['macd_bar'] = ts.get_macd(df['close'], fastperiod=12, slowperiod=26, signalperiod=9)
    return df

# 判断KDJ金叉
def is_kdj_golden_cross(df):
    return (df['slow_k'].shift(1) < df['slow_d'].shift(1)) & (df['slow_k'] > df['slow_d'])

# 判断MACD金叉
def is_macd_golden_cross(df):
    return (df['macd_diff'].shift(1) < df['macd_dea'].shift(1)) & (df['macd_diff'] > df['macd_dea'])

# 选股公式
def select_etfs(etf_list, start_date, end_date):
    selected_etfs = []
    for index, row in etf_list.iterrows():
        ts_code = row['ts_code']
        try:
            df = get_etf_data(ts_code, start_date, end_date)
            if len(df) < 30:  # 确保有足够的数据计算指标
                continue
            df = calculate_kdj(df)
            df = calculate_macd(df)
            kdj_cross = is_kdj_golden_cross(df)
            macd_cross = is_macd_golden_cross(df)
            if kdj_cross.iloc[-1] and macd_cross.iloc[-1]:  # 检查最近一天是否满足条件
                selected_etfs.append({'ts_code': ts_code, 'name': row['name']})
        except Exception as e:
            print(f"Error processing {ts_code}: {e}")
    return pd.DataFrame(selected_etfs)

# 主函数
def main():
    start_date = '20230101'
    end_date = '20231231'
    etf_list = get_etf_list()
    selected_etfs = select_etfs(etf_list, start_date, end_date)
    print("满足KDJ金叉和MACD金叉的ETF：")
    print(selected_etfs)

if __name__ == '__main__':
    main()
