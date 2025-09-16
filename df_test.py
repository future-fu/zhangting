#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2021/10/3 23:25
# @Author  : Future Fu
# @FileName: df_test.py

import os, sys
import tushare as ts
import pandas as pd
import datetime
import akshare as ak

if __name__ == '__main__':
    frame = ts.get_k_data('300162', start='2021-10-08', end='2021-10-09')
    resMax=max(list(frame['high'].values))
    resMin=min(list(frame['low'].values))

    print(resMin,resMax)

    new = '2018-01-31'
    '''每月一号+1天'''

    new = (datetime.datetime.strptime(new, "%Y-%m-%d") + datetime.timedelta(days=1))
    print(new.strftime("%Y-%m-%d"))

    print('percent1: {:.2%}, percent2: {:.1%}'.format(42 / 50, 42 / 100))

    print(str(new)+' {:.2%}'.format(42 / 100))


    #业绩预告
    stock_em_yjyg_df = ak.stock_em_yjyg(date="20210630")
    stock_em_yjyg_df.to_csv('./data/stock_em_yjyg_df.csv')
    #机构持股数详情
    # stock_institute_hold_detail_df = ak.stock_institute_hold_detail(stock="000898", quarter="20212")
    # print(stock_institute_hold_detail_df)
    # stock_institute_hold_detail_df.to_csv('./data/stock_institute_hold_detail_df.csv')

    stock_fund_stock_holder_df = ak.stock_fund_stock_holder(stock="000898")
    print(stock_fund_stock_holder_df['截止日期']=='2021-06-30')