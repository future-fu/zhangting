# 涨停股票数据爬取器

这是一个用于爬取A股涨停股票数据的Python项目。

## 功能特点

- 爬取指定日期范围内的涨停股票数据
- 将数据保存到CSV文件和SQLite数据库中
- 支持命令行参数指定起止日期

## 使用方法

```bash
python limitup.py [开始日期] [结束日期]
```

日期格式为YYYYMMDD，例如：

```bash
python limitup.py 20210901 20210930
```

如果未指定日期，则默认从2016年2月1日开始到当前日期。

## 文件说明

- [limitup.py](file:///D:/aliyunpan/zhangting/limitup.py): 主程序文件
- data/: 数据存储目录
- data/stock.db: SQLite数据库文件
- data/stock.csv: CSV格式数据文件

## 新功能开发

此分支(feature/new-feature)正在开发以下新功能：
- 增加跌停股票数据爬取功能
- 提供更详细的数据分析报告
- 支持导出到Excel格式文件

## 依赖库

- requests
- pandas
- tushare
- sqlite3

## 许可证

MIT License