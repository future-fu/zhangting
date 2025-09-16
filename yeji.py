#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2021/5/12 16:52
# @Author  : Future Fu
# @FileName: t3.py

import pandas as pd
import tushare as ts

import datetime

import csv
import os
import efinance as ef
import akshare as ak

from itertools import islice


## 打印所有的3季度预告
def print_full(x):
    pd.set_option('display.max_rows', len(x))
    pd.set_option('display.max_columns', None)
    print(x)
    pd.reset_option('display.max_rows')


def max_util(array_list):
    max_value = array_list[0]
    for i in range(1, len(array_list)):
        if max_value < array_list[i]:
            max_value = array_list[i]
    # print("最大值是：{}".format(max_value))
    max_value


def range_handle(x):
    str1 = list(map(float, x.replace('%', '').split('~')))
    return max(str1)


def csv_handle(file_name):
    file_res = 'C://aliyunpan/zhangting/data/res.csv'
    file_res_today = 'C://aliyunpan/zhangting/data/res_today.csv'

    range_list = []
    today_str = datetime.datetime.today() - datetime.timedelta(90)
    today_str0 = datetime.datetime.today() - datetime.timedelta(0)
    todayAgo = today_str0.strftime("%Y-%m-%d")
    threeDayAgo = today_str.strftime("%Y-%m-%d")
    print(threeDayAgo)
    attention = """ 切记！当天大盘较稳才出手！！！1000%以上组合买。
 0） 鸡血：    历史规律，开盘价入手的业绩预增大于400的，均有超10点的钱赚，最高68%
 1） 优先级：  发布日期最新>大盘行情稳>高景气行业>业绩增幅越大>上年同期每股收益越高>市值越大 
 2) 买入策略： 分三次买入法，优先级
     a) 跳空高开高走，开盘抢筹（挂5点建仓）
     b) 低开高走或平开均线下建仓
     c) 高开低走急跌亏损，尾盘[-5，-8]回补，[-5，-1]不补 
     d) 跌停封死一律不补仓 
 3) 止盈策略： 
     a） 符合预期盈利 : 次日挂5-7点卖半仓，尾盘平走或高走，半仓留着第三日高开出
     b)  不符合预期亏损： 次日结合版块，版块涨，补1/3；版块跌，不补。       
 4) 止损策略： 耐心持股，成本一定要比当日开盘价低。历史不存在亏损。
 
 =======财务自由====季度业绩====共同富裕=========
日期，代码，名称，业绩预增，类型，同期每股收益，行业，市值（亿），[当日开盘价，当日起最低价，次日起最高价]，是否盈利（次日起最高价-当日开盘价）,是否盈利（次日起最低价-当日开盘价）    """

    with open(file_name, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        print(type(reader))
        data = open(file_res, 'w+', encoding='utf-8')
        data_today = open(file_res_today, 'w+', encoding='utf-8')
        print(attention, file=data)
        print(attention, file=data_today)
        # 业绩选股
        for row in islice(reader, 1, None):
            range_list.append(float(range_handle(str(row[6]))))
            if (float(range_handle(str(row[6]))) > 1000 and row[4] >= threeDayAgo):
                ##行业，市值，个股基本信息
                series = ef.stock.get_base_info(row[1])
                ##千股千评 ，接口比较卡
                # stock_em_comment_df = ak.stock_em_comment()

                # comment_df = stock_em_comment_df[
                #     stock_em_comment_df['代码'].isin([row[1]])]

                # series['所处行业'] = series['所处行业'].apply(str)
                ## 获取股票的收盘价
                pre_today_str = (datetime.datetime.strptime(row[4], "%Y-%m-%d") + datetime.timedelta(days=1))
                pre_today = pre_today_str.strftime("%Y-%m-%d")

                frame = ts.get_k_data(row[1], start=row[4], end=todayAgo)
                print(min(list(frame['low'].values)))
                # resMax = max(list(frame['high'].values))
                resMin = '-' if len(list(frame['low'].values))<1 else min(list(frame['low'].values))
                resClose = (list(frame['close'].values))
                resOpen =  '-' if len(list(frame['low'].values))<1 else (list(frame['open'].values))[0]
                # resOpenMin=min(list(frame['open'].values))
                sucess = '-'
                ciri_resMax = '-'
                print(row[1],pre_today, todayAgo)
                if (len(resClose) > 1):
                    ciri_zuigaojia = ts.get_k_data(row[1], start=pre_today, end=todayAgo)
                    ciri_resMax = max(list(ciri_zuigaojia['high'].values))
                    # ciri_resMin = max(list(ciri_zuigaojia['low'].values))
                    if (ciri_resMax != '-'):
                        sucess = ('获利(最高)|' if (ciri_resMax - resOpen > 0) else '亏损(最高)|') + '{:.2%}'.format(
                            (ciri_resMax - resOpen) / resOpen)
                    if (resMin != '-'):
                        sucess_min = ('获利(最低)|' if (resMin - resOpen > 0) else '亏损(最低)|') + '{:.2%}'.format(
                            (resMin - resOpen) / resOpen)
                    # sucess=sucess+'{:.2%}'.format((ciri_resMax-resOpen) / resOpen)

                print(row[4]
                      , 'A' + row[1]
                      , row[2].ljust(4, ' ')
                      , int(range_handle(str(row[6])))
                      , row[3]
                      , row[5]
                      , series['所处行业']
                      , int(round(float(series['总市值']) / 100000000, 0))
                      # , comment_df['机构参与度'].values
                      #, resOpen
                      #, str(resClose)
                      , '[' +str(resOpen)+','+ str(resMin) + ',' + str(ciri_resMax) + ']'
                      , sucess
                      , sucess_min
                      , file=data)
            if (float(range_handle(str(row[6]))) > 100):
                print(row[4], 'A' + row[1], row[2], int(range_handle(str(row[6]))), row[3], row[5], file=data_today)
        print(max(range_list))
        # 个股基本信息
        for row in islice(reader, 1, None):
            range_list.append(float(range_handle(str(row[6]))))
            if (float(range_handle(str(row[6]))) > 200 and row[4] >= threeDayAgo):
                series = ef.stock.get_base_info(row[1])
                # series['所处行业'] = series['所处行业'].apply(str)
                print(row[2], series['所处行业'], float(series['总市值']) / 100000000, file=data)


def forecast_q(year,q):
    ## 调用业绩预测接口
    df = ts.forecast_data(year, q)
    file_name = str(datetime.date.today()) + '_Astock.csv'
    file_name2 = str(datetime.date.today()) + '_yeji.csv'
    df.to_csv('./data/' + file_name)

    # ZhangTing_df = df[(df["changepercent"]>9.5) & (df["changepercent"]<10.5) ]
    ##过滤
    # ZhangTing_df = df[(df["range"] > '1000')]
    #ZhangTing_df = df[(float(range_handle(str(df["range"]))) > 1000)]
    #print_full(ZhangTing_df)
    df.to_csv('./data/' + file_name2)
    ## 结果写到文件
    csv_handle('./data/' + file_name2)


def creat_file(file):
    if os.path.exists(file):
        with open(file, mode='r', encoding='utf-8') as ff:
            print(ff.readlines())
    else:
        with open(file, mode='w', encoding='utf-8') as ff:
            print("文件创建成功！")


def profit_q(q):
    df = ts.get_profit_data(2021, 3)
    file_name2 = str(datetime.date.today()) + '_lirun.csv'
    # ZhangTing_df = df[(df["changepercent"]>9.5) & (df["changepercent"]<10.5) ]
    ZhangTing_df = df[(df["code"] in ('002574'))]
    # ZhangTing_df = df[(float(range_handle(str(df["range"]))) > 500)]
    print_full(ZhangTing_df)
    ZhangTing_df.to_csv('./data/' + file_name2)


def file_to_str():
    str1 = ''
    with open('C://aliyunpan/zhangting/data/res.csv', mode='r', encoding='utf-8') as ff:
        str1 += ff.readlines()
    return str1


def efinance_func(stock_code):
    # 股票代码
    # stock_code = '600519'
    # 获取股票的一些基本信息(返回 pandas.Series)
    file_name = str(datetime.date.today()) + '_jibenxinxi.csv'
    series = ef.stock.get_base_info(stock_code)
    series['所处行业'] = series['所处行业'].apply(str)
    # print(series['所处行业'].head())
    print(series['所处行业'].head(1))
    print(float(series['总市值']) / 100000000)

    series.to_csv('./data/' + file_name)


##行业分类

def hangye():
    file_res_hangye = 'C://aliyunpan/zhangting/data/res_hangye.csv'
    # zhangting_data =  'C:/work/pythoncoding/zhangting/data/2021-10-01_zhangting.csv'
    zhangting_data = 'C://aliyunpan/zhangting/data/2021-10-01_Astock.csv'
    with open(zhangting_data, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        print(type(reader))
        data = open(file_res_hangye, 'w+', encoding='utf-8')
        for row in islice(reader, 1, None):
            series = ef.stock.get_base_info(row[1])
            # series['所处行业'] = series['所处行业'].apply(str)
            print(row[1], row[2], series['所处行业'], file=data)


## 千股千评
def qianguiqianping():
    file_name = str(datetime.date.today()) + '_stock_em_comment.csv'
    stock_em_comment_df = ak.stock_em_comment()
    print(type(stock_em_comment_df))
    comment_df = stock_em_comment_df[
        stock_em_comment_df['代码'].isin(['002092', '002574', '603167', '002759', '002922', '002411', '002472'])]
    comment_df.to_csv('./data/' + file_name)


if __name__ == '__main__':
    print(range_handle('10%~100%'))
    ## 季度：1,2,3,4

    # forecast_q(3)
    forecast_q(2022,1)
    # efinance_func(['000859'])
    # hangye()
