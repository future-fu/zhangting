#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import pandas as pd
import efinance as ef
from sqlalchemy import create_engine
import datetime
import pymysql

# 数据库配置
db_config = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'ABCabc123',
    'database': 'stock'
}

# 创建数据库连接
# ... existing code ...
# Replace mysql+mysqldb with mysql+pymysql
engine = create_engine(f"mysql+pymysql://{db_config['user']}:{db_config['password']}@{db_config['host']}:{db_config['port']}/{db_config['database']}?charset=utf8")
# ... existing code ...

def get_and_write_latest_quote(stock_name, table_name=None):
    # 如果没有提供表名，自动生成一个基于日期的表名
    with engine.connect() as connection:
        cursor = connection.connection.cursor()  # 这里获取的是 pymysql 的 cursor
        # 执行 SQL 语句
        cursor.execute("SELECT 1")
        result = cursor.fetchone()
        print(result)
        cursor.close()
    if table_name is None:
        today = datetime.datetime.now().strftime("%Y%m%d")
        table_name = f'latest_quotes_{today}'

    # 获取最新报价
    df = ef.stock.get_latest_quote(stock_name)
    print(df)
    # 将数据写入数据库
    df.to_sql(table_name, engine, if_exists='append', index=False)

# 示例调用
stock_name = '600519'  # 请替换为实际的股票名称
get_and_write_latest_quote(stock_name)
