#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2021/12/16 17:17
# @Author  : Future Fu
# @FileName: zhangting_lundong.py

import pandas as pd
import tushare as ts
import pymysql
import datetime
from sqlalchemy import create_engine
import efinance as ef

# 打开数据库连接
db = pymysql.connect(host="localhost", user="root", passwd="123456", database="test01")
# 使用cursor()方法获取操作游标
cursor = db.cursor()

today_str = datetime.datetime.today() - datetime.timedelta(4)
today_str1 = datetime.datetime.today() - datetime.timedelta(1)
today_str0 = datetime.datetime.today() - datetime.timedelta(0)
todayAgo = today_str0.strftime("%Y-%m-%d")
threeDayAgo = today_str.strftime("%Y-%m-%d")
oneDayAgo = today_str1.strftime("%Y-%m-%d")

def pymysql_conn():


    insert_sql = "insert into test01(id, name, phone) values(3, '骑着乌龟赶猪', 35)"
    cursor.execute(insert_sql)
    db.commit()
    cursor.execute("select * from test01")
 # 查看表里所有数据

    data = cursor.fetchall()

    print(data)  # 关闭数据库连接 db.close()

# 更新开盘价到数据库 stock
def update_conn():



    update_sql = "update  stock SET buy_open=  " + "18.5555"+" where code = "+"603759"
    cursor.execute(update_sql)
    db.commit()

# 插入到数据库

def insert_conn():
    db_name = str(datetime.date.today()).replace('-', '') + '_stock'
    insert_sql = """
    INSERT INTO stock (
  `index` ,
  `code` ,
  `name`,
  `changepercent` ,
  `trade` ,
  `open` ,
  `high` ,
  `low` ,
  `settlement` ,
  `volume` ,
  `turnoverratio` ,
  `amount` ,
  `per`,
  `pb`,
  `mktcap` ,
  `nmc` )
   SELECT
  `index` ,
  `code` ,
  `name`,
  `changepercent` ,
  `trade` ,
  `open` ,
  `high` ,
  `low` ,
  `settlement` ,
  `volume` ,
  `turnoverratio` ,
  `amount` ,
  `per`,
  `pb`,
  CONVERT(`mktcap`/10000.0,DECIMAL)  ,
  `nmc`
  FROM """+db_name+""" 
    WHERE high=trade
    AND per>10
    AND per<500
    AND CONVERT(`mktcap`/10000.0,DECIMAL)>40
     AND CONVERT(`mktcap`/10000.0,DECIMAL)<1000
     AND turnoverratio > 2.9
     AND turnoverratio < 25
     AND changepercent <19.9
    """
    cursor.execute(insert_sql)
    db.commit()

# 添加zt票到数据库
def zhangting_file():
    df = ts.get_today_all()
    file_name2 = str(datetime.date.today()) + '_zhangting.csv'
    db_name=str(datetime.date.today()).replace('-','') + '_stock'
    # ZhangTing_df = df[(df["changepercent"]>9.5) & (df["changepercent"]<10.5) ]
    ZhangTing_df = df[(df["changepercent"]>9.9)]


    print_full(ZhangTing_df)
    ZhangTing_df.to_csv('./data/' + file_name2)

    conn = create_engine('mysql+mysqldb://root:123456@localhost:3306/test01?charset=utf8')
    ZhangTing_df.to_sql(db_name,conn)



def print_full(x):
    pd.set_option('display.max_rows', len(x))
    pd.set_option('display.max_columns', None)
    print(x)
    pd.reset_option('display.max_rows')

def find_stock():
    select_sql=''
    cursor.execute("select * from stock")
    # 查看表里所有数据

    data = cursor.fetchall()

    print(data)  # 关闭数据库连接 db.close()

#读取zt当日的涨停价 和 跌到-10点后的反弹价
def stock_info():

    # select_sql="""
    # select * from stock where  created>= """+"'"+ oneDayAgo + "'"
    select_sql ="select * from stock"
    cursor.execute(select_sql)
    # 查看表里所有数据

    data = cursor.fetchall()
    ##  股票代码  股票名称   涨跌幅      最新价      最高      最低      今开    涨跌额   换手率    量比   动态市盈率     成交量           成交额    昨日收盘            总市值           流通市值 市场类型
    ##0  600519  贵州茅台  0.59  1700.04  1713.0  1679.0  1690.0  10.04  0.30  0.72   43.31   37905  6.418413e+09  1690.0  2135586507912  2135586507912   沪A


    # for row in data:
    #   series = ef.stock.get_latest_quote(str(row[3]))
    #   print(series['量比'],series)


    file_res = 'C://work/pythoncoding/zhangting/data/zhangting_res.csv'
    file_data = open(file_res, 'w+', encoding='utf-8')
    #      股票名称    股票代码          日期         主力净流入       小单净流入         中单净流入         大单净流入        超大单净流入  主力净流入占比  小单流入净占比  中单流入净占比  大单流入净占比  超大单流入净占比      收盘价   涨跌幅
    #     0    贵州茅台  600519  2021-03-04 -3.670272e+06  -2282056.0  5.952143e+06  1.461528e+09 -1.465199e+09    -0.03    -0.02     0.04    10.99    -11.02  2013.71 -5.05
    #
    for row in data:
      series2 = ef.stock.get_quote_history(str(row[3]))
      s1= series2[(series2['日期']=='2022-02-14')]
      print(s1['股票名称'].values[0]
            ,s1['股票代码'].values[0]
            ,s1['开盘'].values[0]
            ,s1['收盘'].values[0]
            ,s1['涨跌幅'].values[0]
            ,file=file_data)

#        >>> ef.stock.get_quote_history('600519')
#         股票名称    股票代码          日期       开盘       收盘       最高       最低     成交量           成交额    振幅   涨跌幅    涨跌额    换手率
#     0     贵州茅台  600519  2001-08-27   -89.74   -89.53   -89.08   -90.07  406318  1.410347e+09 -1.10  0.92   0.83  56.83
#



if __name__ == '__main__':
    #pymysql_conn()
    # zhangting_file()
    stock_info()

    # update_conn()
    # insert_conn()





