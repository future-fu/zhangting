import baostock as bs
import pandas as pd
import numpy as np
import datetime
import time

# 自定义ETF列表 - 在这里添加你想要监控的ETF
CUSTOM_ETF_LIST = [
    {'code': '510050.SH', 'name': '上证50ETF'},
    {'code': '510300.SH', 'name': '沪深300ETF'},
    {'code': '510500.SH', 'name': '中证500ETF'},
    {'code': '159915.SZ', 'name': '创业板ETF'},
    {'code': '512660.SH', 'name': '军工ETF'},
    {'code': '512480.SH', 'name': '半导体ETF'},
    {'code': '512170.SH', 'name': '医疗ETF'},
    {'code': '518880.SH', 'name': '黄金ETF'},
    # 可以根据需要添加更多ETF
]


# 初始化baostock连接
def init_baostock():
    lg = bs.login()
    if lg.error_code != '0':
        print(f"登录失败: {lg.error_msg}")
        return False
    return True


# 获取ETF的日线数据，增加重试机制
def get_etf_daily_data(code, days=60, max_retries=3):
    end_date = datetime.datetime.now().strftime("%Y-%m-%d")
    start_date = (datetime.datetime.now() - datetime.timedelta(days=days)).strftime("%Y-%m-%d")

    retries = 0
    while retries < max_retries:
        try:
            rs = bs.query_history_k_data_plus(
                code,
                "date,open,high,low,close,volume",
                start_date=start_date,
                end_date=end_date,
                frequency="d",
                adjustflag="3"  # 不复权
            )
            print(rs.get_row_data())

            if rs.error_code != '0':
                print(f"  获取数据错误: {rs.error_msg}，将重试...")
                retries += 1
                time.sleep(1)
                continue

            data_list = []
            while rs.next():
                data_list.append(rs.get_row_data())

            if not data_list:
                return None, f"未获取到任何数据（日期范围: {start_date} 至 {end_date}）"

            df = pd.DataFrame(data_list, columns=rs.fields)
            print(df)
            # 转换数据类型
            numeric_columns = ['open', 'high', 'low', 'close', 'volume']
            for col in numeric_columns:
                df[col] = pd.to_numeric(df[col], errors='coerce')

            df['date'] = pd.to_datetime(df['date'], errors='coerce')

            # 检查数据完整性
            if df.isnull().any().any():
                null_count = df.isnull().sum().sum()
                return df.dropna(), f"数据包含 {null_count} 个缺失值，已自动清理"

            return df, "数据获取成功"

        except Exception as e:
            print(f"  数据获取异常: {str(e)}，将重试...")
            retries += 1
            time.sleep(1)

    return None, f"超过最大重试次数（{max_retries}次），无法获取有效数据"


# 计算KDJ指标
def calculate_kdj(df, n=9, m1=3, m2=3):
    # 计算RSV值
    df['lowest_low'] = df['low'].rolling(window=n, min_periods=1).min()
    df['highest_high'] = df['high'].rolling(window=n, min_periods=1).max()

    # 避免除以零的情况
    range_diff = df['highest_high'] - df['lowest_low']
    df['rsv'] = np.where(
        range_diff == 0,
        50,  # 当最高价等于最低价时，RSV设为50
        (df['close'] - df['lowest_low']) / range_diff * 100
    )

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
        return False, None, f"数据不足{days}天（实际{len(df)}天）"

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
            return True, cross_date, "发现金叉信号"

    return False, None, f"最近{days}天内未发现金叉"


# 发送信号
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

    print(f"开始检查自定义ETF列表的金叉信号... {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    etf_list = CUSTOM_ETF_LIST
    print(f"共获取到 {len(etf_list)} 只自定义ETF，开始逐个检查...\n")

    golden_cross_etfs = []
    failed_etfs = []

    for i, etf in enumerate(etf_list):
        # 控制请求频率
        if i % 5 == 0 and i > 0:
            print("等待1秒，控制请求频率...\n")
            time.sleep(1)

        print(f"检查第 {i + 1}/{len(etf_list)} 只: {etf['code']} {etf['name']}")

        # 获取60天数据用于计算KDJ
        df, data_msg = get_etf_daily_data(etf['code'], 60)
        print(f"  {data_msg}")

        if df is None:
            failed_etfs.append({
                'code': etf['code'],
                'name': etf['name'],
                'reason': data_msg
            })
            print(f"  无法继续检查，跳过该ETF\n")
            continue

        # 检查数据量是否足够
        required_days = 20
        if len(df) < required_days:
            failed_etfs.append({
                'code': etf['code'],
                'name': etf['name'],
                'reason': f"数据量不足（仅{len(df)}天，至少需要{required_days}天）"
            })
            print(f"  数据量不足，无法计算KDJ指标，跳过检查\n")
            continue

        # 计算KDJ
        try:
            df = calculate_kdj(df)
            print(f"  KDJ指标计算完成")
        except Exception as e:
            failed_etfs.append({
                'code': etf['code'],
                'name': etf['name'],
                'reason': f"KDJ计算失败: {str(e)}"
            })
            print(f"  KDJ指标计算失败: {str(e)}，跳过检查\n")
            continue

        # 检查最近10天是否有金叉
        has_cross, cross_date, cross_msg = check_golden_cross(df, 10)
        print(f"  {cross_msg}")

        if has_cross:
            golden_cross_etfs.append({
                'code': etf['code'],
                'name': etf['name'],
                'cross_date': cross_date
            })
            # 发送信号
            send_signal(etf['code'], etf['name'], cross_date)
        else:
            print()  # 空行分隔

    print("\n===== 检查总结 =====")
    print(f"共检查 {len(etf_list)} 只ETF")
    print(f"发现金叉信号: {len(golden_cross_etfs)} 只")
    print(f"检查失败/数据不足: {len(failed_etfs)} 只")

    if failed_etfs:
        print("\n失败详情:")
        for etf in failed_etfs:
            print(f"  {etf['code']} {etf['name']}: {etf['reason']}")

    # 退出baostock
    bs.logout()


if __name__ == "__main__":
    main()
