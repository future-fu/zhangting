import pymysql

# 数据库连接配置
db_config = {
    'host': 'localhost',
    'user': 'your_username',
    'password': 'your_password',
    'database': 'your_database',
    'port': 3306
}

def connect_to_database():
    """
    连接到MySQL数据库
    """
    try:
        connection = pymysql.connect(**db_config)
        print("成功连接到数据库")
        return connection
    except pymysql.MySQLError as e:
        print(f"数据库连接失败: {e}")
        return None

def create_stock_table(connection):
    """
    创建存储股票信息的表（如果不存在）
    """
    try:
        with connection.cursor() as cursor:
            create_table_sql = """
            CREATE TABLE IF NOT EXISTS stocks (
                id INT AUTO_INCREMENT PRIMARY KEY,
                symbol VARCHAR(10) NOT NULL,
                name VARCHAR(100) NOT NULL,
                price DECIMAL(10, 2) NOT NULL,
                market_cap DECIMAL(20, 2),
                date DATE
            )
            """
            cursor.execute(create_table_sql)
            connection.commit()
            print("股票表已创建或已存在")
    except pymysql.MySQLError as e:
        print(f"创建表失败: {e}")

def add