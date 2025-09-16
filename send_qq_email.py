import smtplib
from email.mime.text import MIMEText

# 你的信息
smtp_server = 'smtp.qq.com'
smtp_port = 465
user = '344600595@qq.com'  # 如 123456789@qq.com
password = 'whcbkuxirlqpbihg'  # 不是QQ密码，是“设置”-“账户”-“生成授权码”

# 收件人
receiver = 'future_fcy@163.com'

# 构造邮件内容
msg = MIMEText('你好，这是一封用Python发送的邮件！', 'plain', 'utf-8')
msg['From'] = user
msg['To'] = receiver
msg['Subject'] = 'Python 邮件发送测试'

# 发送邮件
server = smtplib.SMTP_SSL(smtp_server, smtp_port)
server.login(user, password)
server.sendmail(user, [receiver], msg.as_string())
server.quit()
print("邮件发送成功！")