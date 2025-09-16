import itchat
from apscheduler.schedulers.blocking import BlockingScheduler
import time


# 发送信息
def send_msg():
    user_info = itchat.search_friends(name='cookie')
    if len(user_info) > 0:
        user_name = user_info[0]['UserName']
        itchat.send_msg('test22！', toUserName=user_name)

def send_msg1():
    user_info = itchat.search_friends(name='区钧亮')
    if len(user_info) > 0:
        user_name = user_info[0]['UserName']
        itchat.send_msg('臭弟弟，起床学习啦', toUserName=user_name)

def after_login():
    print("test")
    for i in range(0,30):
        sched.add_job(send_msg, 'cron', year=2020, month=12, day=11, hour=16, minute=21, second=i)
    print("test")
    sched.start()


def after_logout():
    sched.shutdown()


if __name__ == '__main__':
    sched = BlockingScheduler()
    itchat.auto_login( hotReload=True,loginCallback=after_login, exitCallback=after_login)
    itchat.run()