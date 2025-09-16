#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2021/9/18 14:39
# @Author  : Future Fu
# @FileName: yeji_20210918.py

import os, sys

import akshare as ak
import datetime
import pandas as pd
#
# stock_financial_analysis_indicator_df = ak.stock_financial_analysis_indicator(stock="002092")
# stock_financial_analysis_indicator_df.to_csv('data/s1.txt')

# stock_em_account_df = ak.stock_em_account()
# stock_em_account_df.to_csv('data/stock_em_account_df.txt')
if __name__ == '__main__':
    file_name = str(datetime.date.today()) + '_stock_em_comment.csv'
    stock_em_comment_df = ak.stock_em_comment()
    print(type(stock_em_comment_df))
    comment_df = stock_em_comment_df[
        stock_em_comment_df['代码'].isin(['002092'])]
    comment_df.to_csv('./data/' + file_name)
    print(comment_df['机构参与度'].values)
