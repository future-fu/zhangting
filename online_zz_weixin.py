#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2022/5/19 20:01
# @Author  : Future Fu
# @FileName: online_zz_weixin.py

import os, sys


import itchat

@itchat.msg_register(itchat.content.TEXT)
def text_reply(msg):
    return msg.text

itchat.auto_login()
itchat.run()
