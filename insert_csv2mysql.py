#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# @Time    : 2022/5/12 17:59
# @Author  : Future Fu
# @FileName: insert_csv2mysql.py

import os, sys
import pandas as pd
import tushare as ts
import pymysql
import datetime
from sqlalchemy import create_engine
import efinance as ef
import csv

def insert_csv2mysql():
    str1 = ''
    str2 = """ INSERT INTO `test01`.`stock_tj` (`code`, `dt`) VALUES  """
    file_name = 'C:\\future\个人\\20211111.csv'
    with open(file_name, mode='r', encoding='utf-8') as f:
        for line in f.readlines():
            str1 += str2 + line.split(',')[0]
    print(str1)


def load_csv_mysql2(time_str):
    file_name = time_str + '_tj_rs.csv'
    file_res = 'C:\work\pythoncoding\zhangting\ddl\\1.csv'

    insert_sql = """
     INSERT INTO stock_zz (
     `name`  
, `code`  
, `dt`  
,   `open`  
,    `trade`  
,     `high`  
,      `low`  
,   `volume`  
,   `amount`  
, `zhengfu`  
, `changepercent`  
, `zuori_shoupan`  
  ) values (%s,%s,%s,%s,%s
  ,%s,%s,%s,%s,%s
  ,%s,%s)


    """

    with open(file_res, 'r', encoding='utf-8') as f:
        text = f.readlines()
        li = []
        for item in text:
            data = item.strip().split(' ')
            print(data)
            if data.__len__() > 0:
                li.append(tuple(data))
        print(li)
        cursor.executemany(insert_sql, li)

    db.commit()
    cursor.close()
    db.close()


if __name__ == '__main__':
    insert_csv2mysql()
