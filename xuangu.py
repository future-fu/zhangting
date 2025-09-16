import akshare as ak
import pandas as pd
from datetime import datetime, timedelta

def get_stock_data(code, days=90):
    """获取指定天数内的股票数据"""
    end_date = datetime.now().strftime("%Y%m%d")
    start_date = (datetime.now() - timedelta(days=days*2)).strftime("%Y%m%d")  # 放宽时间范围确保数据量
    df = ak.stock_zh_a_hist(symbol=code, period="daily", start_date=start_date, end_date=end_date)
    return df.tail(days) if len(df) >= days else None

def filter_stocks():
    # 获取全市场非ST股票
    all_stocks = ak.stock_info_a_code_name()
    valid_stocks = all_stocks[~all_stocks["名称"].str.contains("ST")]

    results = []

    for _, stock in valid_stocks.iterrows():
        code = stock["代码"]
        name = stock["名称"]

        # 获取最近90天数据
        df = get_stock_data(code)
        if df is None:
            continue

        # 条件1: 涨停次数>2
        zt_count = df[df["涨跌幅"] >= 9.9].shape[0]
        if zt_count <= 2:
            continue

        # 条件2: 存在一字涨停
        yizi_zt = df.apply(lambda x: (x["涨跌幅"] >= 9.9) and
                          (x["开盘"] == x["最高"] == x["最低"] == x["收盘"]), axis=1).any()
        if not yizi_zt:
            continue

        # 条件3: 价格回撤>30%
        max_price = df["最高"].max()
        current_close = df.iloc[-1]["收盘"]
        if (max_price - current_close)/max_price <= 0.3:
            continue

        # 条件4: 非连续三年亏损（需要财务接口支持）
        # 此处需接入财务数据，示例代码暂留空

        # 获取市盈率
        pe = ak.stock_a_indicator_lg(symbol=code).iloc[0]["市盈率"]

        results.append({
            "代码": code,
            "名称": name,
            "涨停次数": zt_count,
            "最高价": max_price,
            "当前价": current_close,
            "市盈率": pe
        })

    # 按市盈率降序排序
    return pd.DataFrame(results).sort_values("市盈率", ascending=False)

if __name__ == "__main__":
    selected = filter_stocks()
    print("筛选结果：")
    print(selected.to_string(index=False))

