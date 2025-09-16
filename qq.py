# coding:utf-8
import smtplib
from email.mime.text import MIMEText
from email.header import Header
import os,threading,time
import yeji

class Mail:
    def __init__(self):
        # 第三方 SMTP 服务

        self.mail_host = "smtp.qq.com"  # 设置服务器:这个是qq邮箱服务器，直接复制就可以
        self.mail_pass = "whcbkuxirlqpbihg"  # 刚才我们获取的授权码
        self.sender = '344600595@qq.com'  # 你的邮箱地址
        # self.receivers = ['344600595@qq.com','385276421@qq.com','903319210@qq.com','15076011251@163.com','707483449@qq.com','564277093@qq.com','maominzzt@163.com']  # 收件人的邮箱地址，可设置为你的QQ邮箱或者其他邮箱，可多个
        self.receivers = ['344600595@qq.com','future_fcy@163.com']  # 收件人的邮箱地址，可设置为你的QQ邮箱或者其他邮箱，可多个

    def send(self):
        # yeji.forecast_q(2022,1)
        str1 = ''
        with open('D:\\aliyunpan\zhangting\data\\res.csv', mode='r', encoding='utf-8') as f:
            for line in f.readlines():
                str1 += line
        print(str1)
        content = str(str1)
        print(content)
        message = MIMEText(content, 'plain', 'utf-8')

        message['From'] = Header("Common Prosperity", 'utf-8')
        message['To'] = Header("qq邮箱", 'utf-8')

        subject = 'Financial Freedom'  # 发送的主题，可自由填写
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


def run(type):
    mail = Mail()
    mail.send()
    if(type=='online'):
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
        mail.send()

## 定时执行发邮件
if __name__ == '__main__':
    run('test')
    run('online')



