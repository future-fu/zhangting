#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2022/4/27 13:29
# @Author  : Future Fu
# @FileName: history_zz.py

import os, sys
import time, datetime
import efinance as ef


def handle_per_day(start_time, step, partition_num):
    # 参数days=1（天+1） 可以换成 minutes=1（分钟+1）、seconds=1（秒+1）
    # startTime = '20190711'  # 输入一个时间，此是个字符串
    # endTime = '2019-07-11 15:35'
    for i in range(partition_num):
        end_time = (datetime.datetime.strptime(start_time, "%Y%m%d") + datetime.timedelta(
            days=step)).strftime("%Y%m%d")
        # print(start_time, end_time)
        print('alter table {0} add range  PARTITION "{1}" <= VALUES < "{2}";'.format(table_name, start_time, end_time))
        start_time = end_time


def stock_info(start_time, step, partition_num):
    #   >>> ef.stock.get_quote_history(['600519','300750'])
    #  >>> stock_df.keys()
    #     dict_keys(['300750', '600519'])
    #     >>> stock_df['600519']
    #         股票名称    股票代码          日期       开盘       收盘       最高       最低     成交量           成交额    振幅   涨跌幅    涨跌额    换手率
    #     0     贵州茅台  600519  2001-08-27   -89.74   -89.53   -89.08   -90.07  406318  1.410347e+09 -1.10  0.92   0.83  56.83
    file_res = 'C://work/pythoncoding/zhangting/data/history_res.csv'
    file_data = open(file_res, 'w+', encoding='utf-8')
    li = ['110053', '110079', '113055', '113050', '128034', '113516']
    l2 = ['20220425', '20220426']
    # s2 = ef.stock.get_quote_history(li, beg='20220425', end='20231201')
    # print(str(s2))
    # print(s2.keys())
    # s3 = s2['110053']

    # for row1 in l2:
    str1 = ''
    # for i in l2:
    for i in range(partition_num):
        for row in li:
            end_time = (datetime.datetime.strptime(start_time, "%Y%m%d") + datetime.timedelta(
                days=step)).strftime("%Y%m%d")
            # for i in range(0, s3['最高'].values.size-1):
            s2 = ef.stock.get_quote_history(li, beg=start_time, end='20231201')
            s1 = s2[row]
            print(s1)
            print(s1['最高'].values)
            print(s1['最高'].values.size)

            zuori_shoupan = (s1['最高'].values[0] - s1['最低'].values[0]) / s1['振幅'].values[0] * 100

            print(zuori_shoupan)

            jinkai = s1['开盘'].values[0]
            zuigao = s1['最高'].values[0]
            zhangdiefu = s1['涨跌幅'].values[0]
            print((zuigao - zuori_shoupan) / zuori_shoupan * 100)
            zuida_zhengfu = round((zuigao - zuori_shoupan) / zuori_shoupan * 100, 2)
            kaipan_zhengfu = round((jinkai - zuori_shoupan) / zuori_shoupan * 100, 2)
            # if kaipan_zhengfu < 1:
            # print('buy'
            #       , s1['股票名称'].values[0]
            #       , s1['股票代码'].values[0]
            #       , s1['日期'].values[0]
            #       , s1['开盘'].values[0]
            #       , s1['收盘'].values[0]
            #       , s1['最高'].values[0]
            #       , s1['最低'].values[0]
            #       , zuori_shoupan
            #       , s1['涨跌幅'].values[0]
            #       , kaipan_zhengfu
            #       , zuida_zhengfu
            #       , file=file_data)
            str1 += str('buy'
                        + ' ' + s1['股票名称'].values[0]
                        + ' ' + s1['股票代码'].values[0]
                        + ' ' + s1['日期'].values[0]
                        + ' ' + str(s1['开盘'].values[0])
                        + ' ' + str(s1['收盘'].values[0])
                        + ' ' + str(s1['最高'].values[0])
                        + ' ' + str(s1['最低'].values[0])
                        + ' ' + str(zuori_shoupan)
                        + ' ' + str(s1['涨跌幅'].values[0])
                        + ' ' + str(kaipan_zhengfu)
                        + ' ' + str(zuida_zhengfu)
                        + '\n'
                        )
            start_time = end_time
    print(str1, file=file_data)


def stock_info2(start_time):
    file_res = 'C://work/pythoncoding/zhangting/data/history_res_'+start_time+'.csv'
    file_data = open(file_res, 'w+', encoding='utf-8')
    li = ['110053', '110079', '113055', '113050', '128034', '113516','110080','128123','113530','127012']
    for row in li:
        s2 = ef.stock.get_quote_history(li, beg=start_time, end='20231201')
        s1 = s2[row]
        print(s1)
        print(s1['最高'].values)
        print(s1['最高'].values.size)

        for i in range(len(s1)):
                row = s1.iloc[i].values.tolist()
                zuori_shoupan = (s1['最高'].values[0] - s1['最低'].values[0]) / s1['振幅'].values[0] * 100
                zuori_shoupan1 = (s1['最高'].values[0] - s1['最低'].values[0]) / s1['振幅'].values[0] * 100

                print(zuori_shoupan)

                jinkai = s1['开盘'].values[0]
                zuigao = s1['最高'].values[0]
                zhangdiefu = s1['涨跌幅'].values[0]
                print((zuigao - zuori_shoupan) / zuori_shoupan * 100)
                zuida_zhengfu = round((zuigao - zuori_shoupan) / zuori_shoupan * 100, 2)
                kaipan_zhengfu = round((jinkai - zuori_shoupan) / zuori_shoupan * 100, 2)

                print(row

                      , file=file_data)


if __name__ == '__main__':
    # stock_info('20220401', 1, 3)
    stock_info2('20220101')
