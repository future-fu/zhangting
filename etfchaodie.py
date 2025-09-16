import akshare as ak
import pandas as pd

# 1. 全市场实时行情（东财，已含成交量）
df = ak.stock_zh_a_spot_em()

# 2. 剔除 ST/*ST/退市
df = df[~df['名称'].str.contains('ST|退', na=False)]

# 3. 循环：逐股取 90 日最高
drop_list = []
for _, row in df.iterrows():
    code = row['代码']
    try:
        hist = ak.stock_zh_a_hist(symbol=code, period='daily', adjust='qfq')
        if len(hist) < 90:
            continue
        high90 = hist['最高'].tail(90).max()
        close  = row['最新价']
        drop   = (high90 - close) / high90
        if drop > 0.25:
            drop_list.append({
                '代码'  : code,
                '名称'  : row['名称'],
                '跌幅'  : round(drop*100, 2),
                '成交量': row['成交量'],
                '最新价': close,
                '90日高': high90
            })
    except Exception as e:
        print('skip', code, e)
        continue

# 4. 转 DF 并按成交量倒序
result = (pd.DataFrame(drop_list)
            .sort_values('成交量', ascending=False)
            .reset_index(drop=True))

# 5. 打印/保存
print(result.head(50))          # 看前 50
result.to_csv('top25_drop.csv', index=False, encoding='utf-8-sig')