#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2022/4/26 19:18
# @Author  : Future Fu
# @FileName: online_yinhang.py


import smtplib
from email.mime.text import MIMEText
from email.header import Header

import time, datetime
import efinance as ef

class Mail:
    def __init__(self):
        # 第三方 SMTP 服务

        self.mail_host = "smtp.qq.com"  # 设置服务器:这个是qq邮箱服务器，直接复制就可以
        self.mail_pass = "uzalcdtwrbfybjjg"  # 刚才我们获取的授权码
        self.sender = '344600595@qq.com'  # 你的邮箱地址
        # self.receivers = ['344600595@qq.com','385276421@qq.com','903319210@qq.com','15076011251@163.com','707483449@qq.com','564277093@qq.com','maominzzt@163.com']  # 收件人的邮箱地址，可设置为你的QQ邮箱或者其他邮箱，可多个
        self.receivers = ['344600595@qq.com', 'future_fcy@163.com','cindy_fq@163.com']  # 收件人的邮箱地址，可设置为你的QQ邮箱或者其他邮箱，可多个

    def send(self,code):
        str1 = ''
        with open('D://work/python/pythoncoding/zhangting/data/online_res.csv', mode='r', encoding='utf-8') as f:
            for line in f.readlines():
                str1 += line
        print('content:'+str1)
        content = str(str1)
        print(content)
        message = MIMEText(content, 'plain', 'utf-8')

        message['From'] = Header("Common Prosperity", 'utf-8')
        message['To'] = Header("qq邮箱", 'utf-8')

        subject = 'BUY '+code  # 发送的主题，可自由填写
        message['Subject'] = Header(subject, 'utf-8')
        try:
            smtpObj = smtplib.SMTP_SSL(self.mail_host, 465)
            smtpObj.login(self.sender, self.mail_pass)
            smtpObj.sendmail(self.sender, self.receivers, message.as_string())
            smtpObj.quit()

            print('邮件发送成功')
        except smtplib.SMTPException as e:
            print('邮件发送失败')

def run(type,code):
    mail = Mail()
    if (type == 'online'):
        while True:
            time_now = time.strftime("%H:%M", time.localtime())  # 刷新

            if time_now == "07:00":  # 设置要执行的时间
                # 要执行的代码
                mail.send()
                time.sleep(61)  # 停止执行61秒，防止反复运行程序。
            elif time_now == "12:00":  # 设置要执行的时间:
                # 要执行的代码
                mail.send()
                time.sleep(61)  # 停止执行61秒，防止反复运行程序。
            elif time_now == "20:05":  # 设置要执行的时间:
                # 要执行的代码
                mail.send()
                time.sleep(61)  # 停止执行61秒，防止反复运行程序。
            elif time_now == "23:00":  # 设置要执行的时间:
                # 要执行的代码
                print(time_now)
                mail.send()
                time.sleep(61)  # 停止执行61秒，防止反复运行程序。
    else:
        mail.send(code)

def stock_info():
    #   >>> ef.stock.get_latest_quote(['600519','300750'])
    # ['代码', '名称', '涨跌幅', '最新价', '最高', '最低', '今开', '涨跌额', '换手率', '量比', '动态市盈率', '成交量', '成交额', '昨日收盘', '总市值', '流通市值', '市场类型']
    #         股票代码  股票名称   涨跌幅      最新价      最高      最低      今开    涨跌额   换手率    量比   动态市盈率     成交量           成交额    昨日收盘            总市值           流通市值 市场类型
    #     0  600519  贵州茅台  0.59  1700.04  1713.0  1679.0  1690.0  10.04  0.30  0.72   43.31   37905  6.418413e+09  1690.0  2135586507912  2135586507912   沪A
    #     1  300750  宁德时代  0.01   502.05   529.9   480.0   480.0   0.05  1.37  1.75  149.57  277258  1.408545e+10   502.0  1169278366994  1019031580505   深A
    file_res = 'D://future/python/pythoncoding/zhangting/data/online_res.csv'
    file_data = open(file_res, 'w+', encoding='utf-8')
    li = ['杭银转债', '青农转债', '齐鲁转债', '南银转债','齐鲁转债','常银转债']

    for row in li:
            s1 = ef.stock.get_latest_quote([row])
            # s1 =  ef.stock.get_latest_quote(['600519'])

            print(list(s1.values))

            zuori_shoupan = s1['昨日收盘'].values[0]
            jinkai = s1['今开'].values[0]
            zuigao = s1['最高'].values[0]
            zhangdiefu = s1['涨跌幅'].values[0]
            print((zuigao - zuori_shoupan)/zuori_shoupan * 100)
            if (((jinkai - zuori_shoupan) <= 0
                 and zhangdiefu < -0.5
                 and (zuigao - zuori_shoupan)/zuori_shoupan * 100 < 0)
                    or zhangdiefu < -0.5 ):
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
                run('test',s1['名称'].values[0])

def run_stock2():
    while True:
        time_now = time.strftime("%H:%M", time.localtime())  # 刷新

        li=["09:24"
            ,"09:26"
            ,"09:30"
            ,"09:31"
            ,"09:32"
            ,"09:34"
            ,"09:36"
            ,"09:38"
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
            , "17:52"
            ]
        for row in li:
            if(time_now==row):
                # 要执行的代码
                stock_info()
                time.sleep(61)  # 停止执行61秒，防止反复运行程序。

## 定时执行发邮件
if __name__ == '__main__':
    run_stock2()