import baostock as bs
import pandas as pd
import numpy as np
import datetime
import time


# 初始化baostock连接
def init_baostock():
    lg = bs.login()
    if lg.error_code != '0':
        print(f"登录失败: {lg.error_msg}")
        return False
    return True


# 获取所有ETF列表
def get_etf_list():
    etf_list = []

    # 获取上交所ETF
    rs = bs.query_all_stock(day=datetime.datetime.now().strftime("%Y-%m-%d"))
    print(rs)
    print(rs.get_row_data())
    while (rs.error_code == '0') & rs.next():
        item = rs.get_row_data()
        # 筛选ETF，上交所ETF代码以51开头，深交所以159或15开头
        if (item[0].startswith('51') or item[0].startswith('159') or item[0].startswith('15')) and item[0].endswith(
                'OF'):
            etf_list.append({
                'code': item[0],
                'name': item[2]
            })
    print(f"获取ETF列表成功，共 {len(etf_list)} 只")
    print(etf_list)
    return etf_list


# 获取ETF的日线数据
def get_etf_daily_data(code, days=60):
    end_date = datetime.datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.datetime.now() - datetime.timedelta(days=days)).strftime("%Y-%m-%d")

    rs = bs.query_history_k_data_plus(
        code,
        "date,open,high,low,close,volume",
        start_date=start_date,
        end_date=end_date,
        frequency="d",
        adjustflag="3"  # 不复权
    )

    data_list = []
    while (rs.error_code == '0') & rs.next():
        data_list.append(rs.get_row_data())

    if not data_list:
        return None

    df = pd.DataFrame(data_list, columns=rs.fields)
    # 转换数据类型
    df['open'] = df['open'].astype(float)
    df['high'] = df['high'].astype(float)
    df['low'] = df['low'].astype(float)
    df['close'] = df['close'].astype(float)
    df['volume'] = df['volume'].astype(float)
    df['date'] = pd.to_datetime(df['date'])

    return df


# 计算KDJ指标
def calculate_kdj(df, n=9, m1=3, m2=3):
    # 计算RSV值
    df['lowest_low'] = df['low'].rolling(window=n, min_periods=1).min()
    df['highest_high'] = df['high'].rolling(window=n, min_periods=1).max()
    df['rsv'] = (df['close'] - df['lowest_low']) / (df['highest_high'] - df['lowest_low']) * 100

    # 计算K值、D值
    df['k'] = df['rsv'].ewm(alpha=1 / m1, adjust=False).mean()
    df['d'] = df['k'].ewm(alpha=1 / m2, adjust=False).mean()
    # 计算J值
    df['j'] = 3 * df['k'] - 2 * df['d']

    return df


# 检查是否出现金叉
def check_golden_cross(df, days=10):
    # 只检查最近10天的数据
    if len(df) < days:
        return False, None

    recent_df = df.tail(days)

    # 寻找金叉：K线从下向上穿过D线
    for i in range(1, len(recent_df)):
        prev_k = recent_df.iloc[i - 1]['k']
        prev_d = recent_df.iloc[i - 1]['d']
        curr_k = recent_df.iloc[i]['k']
        curr_d = recent_df.iloc[i]['d']

        # 金叉条件：前一天K < D，当前K > D
        if prev_k < prev_d and curr_k > curr_d:
            cross_date = recent_df.iloc[i]['date']
            return True, cross_date

    return False, None


# 发送信号（这里只是打印，实际应用中可以替换为邮件、短信等）
def send_signal(etf_code, etf_name, cross_date):
    print(f"=== 金叉信号 ===")
    print(f"ETF代码: {etf_code}")
    print(f"ETF名称: {etf_name}")
    print(f"金叉日期: {cross_date.strftime('%Y-%m-%d')}")
    print(f"信号时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("===============\n")


# 主函数
def main():
    if not init_baostock():
        return

    print(f"开始检查ETF金叉信号... {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    etf_list = get_etf_list()
    print(f"共获取到 {len(etf_list)} 只ETF，开始逐个检查...")

    golden_cross_etfs = []

    for i, etf in enumerate(etf_list):
        # 每检查20个ETF休息1秒，避免请求过于频繁
        if i % 20 == 0 and i > 0:
            time.sleep(1)

        print(f"检查第 {i + 1}/{len(etf_list)} 只: {etf['code']} {etf['name']}", end='\r')

        # 获取60天数据用于计算KDJ
        df = get_etf_daily_data(etf['code'], 60)
        if df is None or len(df) < 20:  # 数据不足20天的跳过
            continue

        # 计算KDJ
        df = calculate_kdj(df)

        # 检查最近10天是否有金叉
        has_cross, cross_date = check_golden_cross(df, 10)

        if has_cross:
            golden_cross_etfs.append({
                'code': etf['code'],
                'name': etf['name'],
                'cross_date': cross_date
            })
            # 发送信号
            send_signal(etf['code'], etf['name'], cross_date)

    print("\n检查完成!")
    print(f"共发现 {len(golden_cross_etfs)} 只ETF在最近10天内出现KDJ金叉")

    # 退出baostock
    bs.logout()


if __name__ == "__main__":
    main()
