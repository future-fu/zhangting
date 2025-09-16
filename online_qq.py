# coding:utf-8
import smtplib
from email.mime.text import MIMEText
from email.header import Header
import os, threading, time
import yeji
import time, datetime
import efinance as ef

class Mail:
    def __init__(self):
        # 第三方 SMTP 服务

        self.mail_host = "smtp.qq.com"  # 设置服务器:这个是qq邮箱服务器，直接复制就可以
        self.mail_pass = "uzalcdtwrbfybjjg"  # 刚才我们获取的授权码
        self.sender = '344600595@qq.com'  # 你的邮箱地址
        # self.receivers = ['344600595@qq.com','385276421@qq.com','903319210@qq.com','15076011251@163.com','707483449@qq.com','564277093@qq.com','maominzzt@163.com']  # 收件人的邮箱地址，可设置为你的QQ邮箱或者其他邮箱，可多个
        self.receivers = ['344600595@qq.com', 'future_fcy@163.com']  # 收件人的邮箱地址，可设置为你的QQ邮箱或者其他邮箱，可多个

    def send(self,code):
        str1 = ''
        with open('C://work/pythoncoding/zhangting/data/online_res.csv', mode='r', encoding='utf-8') as f:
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


def dinshi():
    curTime = time.strftime("%Y-%M-%D", time.localtime())  # 记录当前时间
    execF = False
    ncount = 0

    def execTask():
        # 具体任务执行内容
        mail = Mail()
        mail.send()
        print("execTask executed!")

    def timerTask():
        global execF
        global curTime
        global ncount
        if execF is False:
            execTask()  # 判断任务是否执行过，没有执行就执行
            execF = True
        else:  # 任务执行过，判断时间是否新的一天。如果是就执行任务
            desTime = time.strftime("%Y-%M-%D", time.localtime())
            if desTime > curTime:
                execF = False  # 任务执行执行置值为
                curTime = desTime
        ncount = ncount + 1
        timer = threading.Timer(5, timerTask)
        timer.start()
        print("定时器执行%d次" % (ncount))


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


if __name__ == '__main__':
    JudjeTime("00:30", "12:00").judje()
    n_time = datetime.datetime.now()  # 时间戳
    ret = datetime.datetime.strftime(n_time, '%Y-%m-%d %H:%M:%S')
    print(type(ret))  # str
    ret1 = datetime.datetime.strptime(str(n_time.date()), '%Y-%m-%d')
    ret3 = datetime.datetime.strptime(ret, '%Y-%m-%d %H:%M:%S')
    print(type(ret3))  # datetime
    print(ret1)


def sleep_time(time_hour, time_min, time_second):
    return time_hour * 3600 + time_min * 60 + time_second


def run_online():
    mail = Mail()
    num = 0
    second = sleep_time(0, 0, 120)
    # JudjeTime("19:21", "20:00").judje()

    n_time = datetime.datetime.now()  # 获取当前时间
    print(n_time)
    start = datetime.datetime.strptime(str(datetime.datetime.now().date()) + "09:21", '%Y-%m-%d%H:%M')
    print(start)
    end = datetime.datetime.strptime(str(datetime.datetime.now().date()) + "14:30", '%Y-%m-%d%H:%M')
    print(end)
    if n_time > start and n_time < end:

        while True:
            num = num + 1
            # 休眠时间，单位：秒
            time.sleep(second)
            # 取文档包含的成功字符串
            str1 = ''
            file_name = 'C://work/pythoncoding/zhangting/data/online_res.csv'
            with open(file_name, mode='r', encoding='utf-8') as f:
                for line in f.readlines():
                    str1 += line
            print(str1)
            content = str(str1)
            print('ready')
            if (content.__contains__('buy')):
                print('buy')
                mail.send()
                # 提示之后,把文档内容标记成done
                with open(file_name, 'r', encoding='UTF-8') as file:
                    # 使用 read() 函数读取文件内容并将它们存储在一个新变量中
                    data = file.read()
                    # 使用 replace() 函数搜索和替换文本
                    data = data.replace('buy', 'done')

                    # 以只写模式打开我们的文本文件以写入替换的内容
                    with open(file_name, 'w', encoding='UTF-8') as file:
                        # 在我们的文本文件中写入替换的数据
                        file.write(data)
                # 执行次数
                if num == 2:
                    break



def stock_info():
    #   >>> ef.stock.get_latest_quote(['600519','300750'])
    # ['代码', '名称', '涨跌幅', '最新价', '最高', '最低', '今开', '涨跌额', '换手率', '量比', '动态市盈率', '成交量', '成交额', '昨日收盘', '总市值', '流通市值', '市场类型']
    #         股票代码  股票名称   涨跌幅      最新价      最高      最低      今开    涨跌额   换手率    量比   动态市盈率     成交量           成交额    昨日收盘            总市值           流通市值 市场类型
    #     0  600519  贵州茅台  0.59  1700.04  1713.0  1679.0  1690.0  10.04  0.30  0.72   43.31   37905  6.418413e+09  1690.0  2135586507912  2135586507912   沪A
    #     1  300750  宁德时代  0.01   502.05   529.9   480.0   480.0   0.05  1.37  1.75  149.57  277258  1.408545e+10   502.0  1169278366994  1019031580505   深A
    file_res = 'C://work/pythoncoding/zhangting/data/online_res.csv'
    file_data = open(file_res, 'w+', encoding='utf-8')
    li = ['110053', '110079', '113055', '113050', '128034','113516']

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
                run('test',s1['名称'].values[0])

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
            , "19:16"
            ]
        for row in li:
            if(time_now==row):
                # 要执行的代码
                stock_info()
                time.sleep(61)  # 停止执行61秒，防止反复运行程序。

## 定时执行发邮件
if __name__ == '__main__':
    run_stock2()
    # run_online()
# run('online')
