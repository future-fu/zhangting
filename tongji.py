#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2022/3/21 16:53
# @Author  : Future Fu
# @FileName: tongji.py

import os, sys

import pandas as pd
import tushare as ts
import pymysql
import datetime
from sqlalchemy import create_engine
import efinance as ef
import csv

# 打开数据库连接
db = pymysql.connect(host="localhost", user="root", passwd="123456", database="test01")
# 使用cursor()方法获取操作游标
cursor = db.cursor()


#读取zt当日的涨停价 和 跌到-10点后的反弹价
def stock_info(time_str):

    # select_sql="""
    # select * from stock where  created>= """+"'"+ oneDayAgo + "'"
    select_sql ="select * from stock_tj"
    cursor.execute(select_sql)
    # 查看表里所有数据
    data = cursor.fetchall()
    ##  股票代码  股票名称   涨跌幅      最新价      最高      最低      今开    涨跌额   换手率    量比   动态市盈率     成交量           成交额    昨日收盘            总市值           流通市值 市场类型
    ##0  600519  贵州茅台  0.59  1700.04  1713.0  1679.0  1690.0  10.04  0.30  0.72   43.31   37905  6.418413e+09  1690.0  2135586507912  2135586507912   沪A


    # for row in data:
    #   series = ef.stock.get_latest_quote(str(row[3]))
    #   print(series['量比'],series)

    file_name = time_str + '_tj_rs.csv'
    file_res = 'C://work/pythoncoding/zhangting/data/tongji/' + file_name

    file_data = open(file_res, 'w+', encoding='utf-8')
    #      股票名称    股票代码          日期         主力净流入       小单净流入         中单净流入         大单净流入        超大单净流入  主力净流入占比  小单流入净占比  中单流入净占比  大单流入净占比  超大单流入净占比      收盘价   涨跌幅
    #     0    贵州茅台  600519  2021-03-04 -3.670272e+06  -2282056.0  5.952143e+06  1.461528e+09 -1.465199e+09    -0.03    -0.02     0.04    10.99    -11.02  2013.71 -5.05
    #
    for row in data:
      print(row[1].rjust(6,'0'),row[2],row[3],row[4])
      series1 = ef.stock.get_quote_history(row[1].rjust(6,'0'))
      series2 = ef.stock.get_history_bill(row[1].rjust(6,'0'))
      series3 = ef.stock.get_latest_quote(row[1].rjust(6,'0'))
      if time_str==row[2] :
       s1= series1[(series1['日期']==row[2])]
       s2= series2[(series2['日期']==row[2])]
       print(  s1['日期'].values[0]
            ,s1['股票名称'].values[0]
            ,s1['股票代码'].values[0]
            ,s1['开盘'].values[0]
            ,s1['收盘'].values[0]
            ,s1['最高'].values[0]
            ,s1['最低'].values[0]
            ,s1['涨跌幅'].values[0]
            ,s1['换手率'].values[0]
            ,series3['量比'].values[0]
            ,s2['主力净流入'].values[0]
            ,s2['主力净流入占比'].values[0]
            ,1
            ,file=file_data)
      else :
          s1 = series1[(series1['日期'] == time_str)]
          s2 = series2[(series2['日期'] == time_str)]
          print(s1['日期'].values[0]
                , s1['股票名称'].values[0]
                , s1['股票代码'].values[0]
                , s1['开盘'].values[0]
                , s1['收盘'].values[0]
                , s1['最高'].values[0]
                , s1['最低'].values[0]
                , s1['涨跌幅'].values[0]
                , s1['换手率'].values[0]
                , series3['量比'].values[0]
                , s2['主力净流入'].values[0]
                , s2['主力净流入占比'].values[0]
                , 1
                , file=file_data)


def load_csv_mysql(time_str):
    file_name = time_str + '_tj_rs.csv'
    file_res = 'C://work/pythoncoding/zhangting/data/tongji/' + file_name

    insert_sql="""
     INSERT INTO stock_tj_rs (
  `dt` ,
  `code` ,
  `name`,
  `open` ,
  `close` ,
  `high` ,
  `low` ,
  `changepercent` ,
  `turnoverratio` ,
  `liangbi` ,
  `zuli_jin_liuru` ,
  `zuli_jin_liuru_zhanbi` ,
  amount
  ) values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
    
    
    """

    with open(file_res, 'r', encoding='utf-8') as f:
        text=f.readlines()
        li=[]
        for item in text:
           data=item.strip().split(' ')
           print(data)
           if data.__len__()>0 :
               li.append(tuple(data))
        print(li)
        cursor.executemany(insert_sql,li)

    db.commit()
    cursor.close()
    db.close()

def load_csv_mysql2():
    file_res = 'C:\work\pythoncoding\zhangting\ddl\\1.csv'

    insert_sql = """
     INSERT INTO stock_zz (
     `name`  
, `code`  
, `dt`  
,   `open`  
,    `trade`  
,     `high`  
,      `low`  
,   `volume`  
,   `amount`  
, `zhengfu`  
, `changepercent`  
,`zhangdieamount`
, `zuori_shoupan`  
  ) values (%s,%s,%s,%s,%s
  ,%s,%s,%s,%s,%s
  ,%s,%s,%s)


    """

    with open(file_res, 'r', encoding='utf-8') as f:
        text = f.readlines()
        li = []
        for item in text:
            data = item.strip().split(',')
            print(data)
            if data.__len__() > 0:
                li.append(tuple(data))
        print(li)
        cursor.executemany(insert_sql, li)

    db.commit()
    cursor.close()
    db.close()



if __name__ == '__main__':
    # time_str=str(datetime.date.today())
    time_str='2022-03-22'
    # stock_info(time_str)
    # load_csv_mysql(time_str)
    load_csv_mysql2()