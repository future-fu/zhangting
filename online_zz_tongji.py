#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2022/5/12 16:59
# @Author  : Future Fu
# @FileName: online_zz_tongji.py

import os, sys
import smtplib
from email.mime.text import MIMEText
from email.header import Header
import os, threading, time
import yeji
import time, datetime
import efinance as ef
import pandas as pd
import requests  # 新增 requests 库用于发送 HTTP 请求


def send_to_feishu(*args):
    """
    将多个字符串拼接成一条消息，并推送到飞书机器人。
    :param args: 多个字符串参数，将被拼接成一条消息。
    """
    message = '\n'.join(args)  # 将多个字符串用换行符连接
    webhook_url = "https://open.feishu.cn/open-apis/bot/v2/hook/b563aa8c-8842-4b15-9969-be1bed37de50"  # 替换为你的 Webhook URL
    headers = {"Content-Type": "application/json"}
    data = {
        "msg_type": "text",
        "content": {
            "text": message
        }
    }
    response = requests.post(webhook_url, json=data, headers=headers)
    if response.status_code == 200:
        print("消息推送成功")
    else:
        print(f"消息推送失败: {response.status_code}, {response.text}")


def stock_info():
    file_res = 'data/online_zz_tongji_res.csv'
    stock_names1 = ['上海物贸',  '壶化股份','森林包装','浙富控股','一心堂','航宇微','德赛西威','倍加洁','新通联','中岩大地','上证指数',
                    '通源石油', '大宏立','特锐德','江天化学','创业板指数',
                     '柏星龙','科力股份','慧为智能','西磁科技','万达轴承','国义招标','华光源海','北证50']
    stock_names2 = ['青农转债']
    stock_names = stock_names1 + stock_names2
    # 写入表头
    with open(file_res, 'w+', encoding='utf-8') as file_data:
        print('时间','股票名称', '股票代码', '涨跌幅', '最新价', '昨日收盘', '今开', '最高', '最低', '开盘涨幅', '最高涨幅','最低跌幅','换手率', file=file_data)
    print(time.strftime("%H:%M:%S", time.localtime()))
    list1 = []
    try:
        # 一次性获取所有股票数据
        all_data = ef.stock.get_latest_quote(stock_names)

        with open(file_res, 'a', encoding='utf-8') as file_data:
            for index, row in all_data.iterrows():
                name = row['名称']
                code = row['代码']
                zhangdiefu = row['涨跌幅']
                latest_price = row['最新价']
                zuori_shoupan = row['昨日收盘']
                jinkai = row['今开']
                zuigao = row['最高']
                zuidi=row['最低']

                if zuori_shoupan == 0:
                    kaipan_zhangfu = 0.0
                    zuigao_zhangfu = 0.0
                else:
                    kaipan_zhangfu = round((jinkai - zuori_shoupan) / zuori_shoupan * 100,2)
                    zuigao_zhangfu = round((zuigao - zuori_shoupan) / zuori_shoupan * 100,2)
                    zuidi_diefu = round((zuidi-zuori_shoupan ) / zuori_shoupan * 100,2)

                print(time.strftime("%H:%M:%S", time.localtime()),name, code, zhangdiefu, latest_price, zuori_shoupan, jinkai, zuigao, row['最低'],
                      kaipan_zhangfu, zuigao_zhangfu,zuidi_diefu,row['换手率'], file=file_data)
                print(name, code, zhangdiefu, latest_price, zuori_shoupan, jinkai, zuigao, row['最低'],
                      kaipan_zhangfu, zuigao_zhangfu,zuidi_diefu,row['换手率'])

                # 示例：将每条股票信息推送到飞书机器人
                if name in stock_names2 and  zhangdiefu <-0.5:
                 list1.append([name, code, zhangdiefu, latest_price, zuori_shoupan, jinkai, zuigao, row['最低'],
                              kaipan_zhangfu, zuigao_zhangfu,zuidi_diefu])

        print(list1)
        list2=[time.strftime("%Y-%m-%d %H:%M:%S", time.localtime()),'股票名称', '股票代码', '涨跌幅', '最新价', '昨日收盘', '今开', '最高', '最低', '开盘涨幅', '最高涨幅', '最低跌幅']

        # if len(list1)>0:
        #     # send_to_feishu(str[list2])
        #     send_to_feishu(str(list1))
        #     #time.sleep(60)
    except Exception as e:
        print(f"获取股票数据失败: {e}")



if __name__ == '__main__':
    while True:
        stock_info()
        time.sleep(10)
