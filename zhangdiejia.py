import tushare as ts

# 初始化 tushare
ts.set_token('930efb4c5bde11cb617474c0c23344e6480076782f77d38bd146861a')
pro = ts.pro_api()

# 获取昨天的涨跌家数
df = pro.daily(ts_code='000001.SZ', start_date='20240803', end_date='20240803')
print(df)
up_count = len(df[df['change'] > 0])
down_count = len(df[df['change'] < 0])

# 输出结果
print('昨天的涨跌家数：')
print('上涨家数：', up_count)
print('下跌家数：', down_count)

