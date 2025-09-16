#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2021/10/1 16:02
# @Author  : Future Fu
# @FileName: jijinchigu.py

import os, sys

from typing import List, Union, Dict
import requests
import pandas as pd
import re


def get_public_dates(fund_code: str) -> List[str]:
    """
    获取基金持仓的公开日期

    Parameters
    ----------
    fund_code : str
        基金代码

    Returns
    -------
    List[str]
        公开持仓的日期列表
    """

    headers = {
        'Connection': 'keep-alive',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/87.0.4280.141 Safari/537.36 Edg/87.0.664.75',
        'Accept': '*/*',
        'Referer': 'http://fund.eastmoney.com/data/fundranking.html',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6',
    }
    params = (
        ('FCODE', fund_code),
        ('MobileKey', '3EA024C2-7F22-408B-95E4-383D38160FB3'),
        ('OSVersion', '14.3'),
        ('appVersion', '6.3.8'),
        ('cToken', 'a6hdhrfejje88ruaeduau1rdufna1e--.6'),
        ('deviceid', '3EA024C2-7F22-408B-95E4-383D38160FB3'),
        ('passportid', '3061335960830820'),
        ('plat', 'Iphone'),
        ('product', 'EFund'),
        ('serverVersion', '6.3.6'),
        ('version', '6.3.8'),
    )

    json_response = requests.get(
        'https://fundmobapi.eastmoney.com/FundMNewApi/FundMNIVInfoMultiple', headers=headers, params=params).json()
    if json_response['Datas'] is None:
        return []
    return json_response['Datas']


def to_numeric(o: object) -> Union[str, float, int]:
    """
    尽可能地将对象转为数字

    Parameters
    ----------
    o : object
        任意 object

    Returns
    -------
    Union[str, float, int]
        字符串、小数或者整数
    """
    if not re.findall('\d', str(o)):
        return o
    try:
        if str(o).isalnum():
            o = int(o)
        else:
            o = float(o)
    except:
        pass
    return o


def get_inverst_postion(fund_code: str,
                        year: str) -> Dict[str, pd.DataFrame]:
    """
    根据基金代码跟年份获取基金持仓信息

    Parameters
    ----------
    fund_code : str
        基金代码
    year : str
        年份

    Returns
    -------
    Dict[str, DataFrame]

    """

    params = [
        ('type', 'jjcc'),
        ('code', fund_code),
        ('topline', '10'),
        ('year', year),
        ('month', f'12,9,6,3'),

    ]

    response = requests.get(
        'http://fundf10.eastmoney.com/FundArchivesDatas.aspx', params=params)

    params = tuple(params)
    text = response.text.replace("'", '"')
    tables = pd.read_html(text)
    dates = re.findall('\d{4}-\d{2}-\d{2}', text)
    if len(tables) == 0:
        return dict()
    dfs: Dict[str, pd.DataFrame] = dict()
    for date, df in zip(dates, tables):
        df: pd.DataFrame
        df['股票代码'] = df['股票代码'].apply(lambda x: str(x).rjust(6, '0'))
        df['占净值比例'] = df['占净值比例'].apply(lambda x: x.replace('%', ''))
        df['年份'] = year
        ignore = ['序号', '最新价', '相关资讯', '涨跌幅']
        for column in df.columns:
            if column == '股票代码':
                continue
            df[column] = df[column].apply(to_numeric)
            for c in ignore:
                if c in column:
                    del df[column]
                    break
        dfs[date] = df
    return dfs


if __name__ == "__main__":

    # 6 位基金代码
    fund_code = '513330'
    # 创建 excel 文件
    writer = pd.ExcelWriter(f'{fund_code}.xlsx')
    # 获取基金公开持仓日期
    public_dates = get_public_dates(fund_code)
    public_years = sorted(set([x.split('-')[0]
                               for x in public_dates]), reverse=True)
    # 遍历全部公开日期，获取该日期公开的持仓信息
    for year in public_years:
        dfs = get_inverst_postion(fund_code, year)
        for date, df in dfs.items():
            # 季度
            quarter = int(date.split('-')[1])//3
            df.to_excel(writer, index=None,
                        sheet_name=f'{year} 年 第 {quarter} 季度')
            print(f'{year} 年 第 {quarter} 季度 的持仓信息获取成功')
    # 保存 excel 文件
    writer.save()
    print(f'{fund_code} 的历史持仓信息已保存到文件 {fund_code}.xlsx 中')