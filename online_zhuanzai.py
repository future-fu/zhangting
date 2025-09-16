#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2022/4/25 17:33
# @Author  : Future Fu
# @FileName: online_zhuanzai.py

import os, sys
import pandas as pd
import tushare as ts
import pymysql
import datetime
from sqlalchemy import create_engine
import efinance as ef
import time

import online_qq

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


# 取时间范围
class JudjeTime(object):
    def __init__(self, start, end):
        self.start = str(start)
        self.end = str(end)

    def judje(self):
        n_time = datetime.datetime.now()  # 获取当前时间
        print(n_time)
        start = datetime.datetime.strptime(str(datetime.datetime.now().date()) + self.start, '%Y-%m-%d%H:%M')
        print(start)
        end = datetime.datetime.strptime(str(datetime.datetime.now().date()) + self.end, '%Y-%m-%d%H:%M')
        print(end)
        if n_time > start and n_time < end:
            return True
        else:
            return False


def stock_info():
    #   >>> ef.stock.get_latest_quote(['600519','300750'])
    # ['代码', '名称', '涨跌幅', '最新价', '最高', '最低', '今开', '涨跌额', '换手率', '量比', '动态市盈率', '成交量', '成交额', '昨日收盘', '总市值', '流通市值', '市场类型']
    #         股票代码  股票名称   涨跌幅      最新价      最高      最低      今开    涨跌额   换手率    量比   动态市盈率     成交量           成交额    昨日收盘            总市值           流通市值 市场类型
    #     0  600519  贵州茅台  0.59  1700.04  1713.0  1679.0  1690.0  10.04  0.30  0.72   43.31   37905  6.418413e+09  1690.0  2135586507912  2135586507912   沪A
    #     1  300750  宁德时代  0.01   502.05   529.9   480.0   480.0   0.05  1.37  1.75  149.57  277258  1.408545e+10   502.0  1169278366994  1019031580505   深A
    file_res = 'C://work/pythoncoding/zhangting/data/online_res.csv'
    file_data = open(file_res, 'w+', encoding='utf-8')
    li = ['110053', '110079', '113055', '113050', '128034','113516']
    str1 = ''
    with open(file_res, mode='r', encoding='utf-8') as f:
        for line in f.readlines():
            str1 += line
    print(str1)
    content = str(str1)
    if ('done' not in content):
        for row in li:
            s1 = ef.stock.get_latest_quote([row])
            # s1 =  ef.stock.get_latest_quote(['600519'])

            print(list(s1.values))

            zuori_shoupan = s1['昨日收盘'].values[0]
            jinkai = s1['今开'].values[0]
            zuigao = s1['最高'].values[0]
            zhangdiefu = s1['涨跌幅'].values[0]

            if (((jinkai - zuori_shoupan) < 0
                 and zhangdiefu < -0.5
                 and (zuigao - zuori_shoupan) < 1)
                    or zhangdiefu < -0.2):
                # if ((jinkai - zuori_shoupan) < 0 and zhangdiefu < -1):
                print("shang")
                print('buy'
                      , s1['名称'].values[0]
                      , s1['代码'].values[0]
                      , s1['昨日收盘'].values[0]
                      , s1['今开'].values[0]
                      , s1['最高'].values[0]
                      , s1['涨跌幅'].values[0]
                      , file=file_data)
                online_qq.run('test')


def sleep_time(time_hour, time_min, time_second):
    return time_hour * 3600 + time_min * 60 + time_second


def run_stock():
    num = 0
    second = sleep_time(0, 0, 60)
    n_time = datetime.datetime.now()  # 获取当前时间
    print(n_time)
    start = datetime.datetime.strptime(str(datetime.datetime.now().date()) + "09:25", '%Y-%m-%d%H:%M')
    print(start)
    end = datetime.datetime.strptime(str(datetime.datetime.now().date()) + "14:30", '%Y-%m-%d%H:%M')
    print(end)
    if n_time > start and n_time < end:
        while True:
            num = num + 1
            # 休眠时间，单位：秒
            time.sleep(second)
            stock_info()

            # 执行次数
            # if num == 5:
            #     break

def run_stock2():
    while True:
        time_now = time.strftime("%H:%M", time.localtime())  # 刷新

        li=["09:24"
            ,"09:26"
            ,"09:31"
            ,"09:35"
            ,"09:40"
            ,"09:45"
            ,"09:50"
            ,"10:00"
            ,"10:20"
            ,"10:30"
            ,"11:00"
            ,"11:20"
            ,"13:05"
            ,"13:30"
            ,"14:00"
            ,"14:30"
            , "18:23"
            ]
        for row in li:
            if(time_now==row):
                # 要执行的代码
                stock_info()
                time.sleep(61)  # 停止执行61秒，防止反复运行程序。


if __name__ == '__main__':
    run_stock2()
