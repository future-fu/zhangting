import efinance as ef
import pandas as pd
import pymysql
from sqlalchemy import create_engine
import time


# 数据库配置
db_config = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': 'ABCabc123',
    'database': 'stock'
}

connection = pymysql.connect(
    host='localhost',
    port=3306,
    user='root',
    password='ABCabc123',
    database='stock'
)

def truncate_table(table_name):

        with connection.cursor() as cursor:
            # 执行 TRUNCATE 命令
            sql = f"TRUNCATE TABLE {table_name};"
            cursor.execute(sql)
        connection.commit()


def get_latest_quote(stock_name):
    # 获取股票最新报价
    quote = ef.stock.get_latest_quote(stock_name)
    # 将结果转换为 DataFrame
    df = pd.DataFrame(quote)
    return df
# 获取单只股票日 K 行情数据
def get_quote_history(stock_name):
        # 获取股票最新报价
        quote = ef.stock.get_quote_history(stock_name)
        # 将结果转换为 DataFrame
        df = pd.DataFrame(quote)
        return df
def write_to_mysql(df, table_name, db_config):
    # 创建数据库连接
    connection_string = f"mysql+pymysql://{db_config['user']}:{db_config['password']}@{db_config['host']}:{db_config['port']}/{db_config['database']}"
    engine = create_engine(connection_string)

    # 将 DataFrame 写入 MySQL 数据库
    df.to_sql(table_name, con=engine, if_exists='append', index=False)

# 示例：获取并写入股票最新报价
def stock_info():
    stock_names1 = ['浪莎股份', '集泰股份', '中铝国际', '利通电子', '合兴股份', '慈文传媒', '上证指数',
                    '丰立智能', '宝通科技', '固高科技', '台基股份', '创业板指数',
                    '佳合科技', '胜业电气', '五新隧装', '方大新材', '汉鑫科技', '晨光电缆', '北证50']
    stock_names2 = ['杭银转债', '青农转债', '齐鲁转债', '南银转债']
    stock_names = stock_names1+stock_names2
    df = get_latest_quote(stock_names)
    write_to_mysql(df, 'stock_quotes', db_config)


if __name__ == '__main__':
    while True:
        truncate_table('stock_quotes')
        stock_info()
        time.sleep(10)
