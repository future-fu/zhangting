'''
策略名称：
小市值日线交易策略
运行周期:
日线
策略流程：
盘前将中小板综成分股中st、停牌、退市的股票过滤得到股票池
盘中换仓，始终持有当日流通市值最小的股票（涨停标的不换仓）。
'''
# 导入函数库
import pandas as pd
import numpy as np
import time
from decimal import Decimal
import math


# 初始化
def initialize(context):
    set_benchmark('000300.XSHG')
    # 股票池
    # g.index = '563300.SS' #中小板综
    # #股票池
    g.index = '399303.SZ'  # 国证2000
    # 清仓判断指数
    # g.clear_index = '399303.SZ'
    # 持有股票数量
    g.buy_stock_count = 5
    # 需要剔除指定的股票
    g.exclude_stocks = ['300373.SZ', '301393.SZ', '600508.SS', '600927.SS', '002416.SZ', '601187.SS', '001258.SZ',
                        '002761.SZ']
    # 购入股票金额
    g.value = 30000

    g.is_trade_flag = is_trade()
    if g.is_trade_flag:
        pass
    else:
        # 设置回测条件
        set_backtest()

    # 设置回测条件


def set_backtest():
    set_limit_mode('UNLIMITED')
    set_fixed_slippage(fixedslippage=0.01)
    # 将佣金费率设置为万分之0.854，将最低手续费设置为0元
    set_commission(commission_ratio=0.0000854, min_commission=0.1)

    # 设置底仓
    # pos={}
    # pos['sid'] = "000100.SZ"
    # pos['amount'] = "10000"
    # pos['enable_amount'] = "10000"
    # pos['cost_basis'] = "8.916"
    # set_yesterday_position([pos])


# 盘前处理
def before_trading_start(context, data):
    g.position_last_map = []
    g.stock_list = get_Ashares()
    # g.stock_list = get_index_stocks(g.index)
    # 获取股票的状态ST、停牌、退市
    st_status = get_stock_status(g.stock_list, 'ST')
    halt_status = get_stock_status(g.stock_list, 'HALT')
    delisting_status = get_stock_status(g.stock_list, 'DELISTING')

    # 将三种状态的股票剔除当日的股票池
    for stock in g.stock_list.copy():
        if st_status[stock] or halt_status[stock] or delisting_status[stock]:
            g.stock_list.remove(stock)

    count = 0
    flag = False
    # 获取财务数据尝试5次
    while count < 5:
        if get_df(context):
            log.info('本次获取财务数据成功')
            flag = True
            break
        else:
            count += 1
            time.sleep(60)
    if not flag:
        g.handle_data_flag = False
        log.info('本次获取财务数据不成功，请检查数据')
    else:
        g.handle_data_flag = True


# 盘中处理
def handle_data(context, data):
    if not g.handle_data_flag:
        count = 0
        flag = False
        while count < 5:
            if get_df(context):
                log.info('本次获取财务数据成功')
                flag = True
                break
            else:
                count += 1
                time.sleep(60)

        if not flag:
            g.handle_data_flag = False
            log.info('本次获取财务数据不成功，今日不执行')
            return

    # get_valuation_df(context)
    position_last_close_init(context)
    get_trade_stocks(context, data)
    trade(context, data)


def need_clear(context, data, security):
    # security = g.clear_index
    # 获取历史日K线数据
    h = get_history(50, '1d', field=['close', 'volume'], security_list=security, fq='dypre', include=False)
    close_data = h['close'].values
    # 获取最新价
    current_price = data[security].close
    # 合成最新K线序列
    close_data = np.concatenate((close_data, np.array(list([current_price]))), axis=0)
    # 获取5日、10日均线
    ma5 = get_MA(close_data, 5)
    ma10 = get_MA(close_data, 10)
    log.debug('stock {} , ma5：{}, ma10: {},'.format(security, ma5, ma10))

    macdDIF_data, macdDEA_data, macd_data = get_MACD(close_data, 12, 26, 9)
    dif = macdDIF_data[-1]
    dea = macdDEA_data[-1]
    macd = macd_data[-1]

    log.debug('stock {} ,dif：{:.2f}, dea：{:.2f}, macd：{:.2f}'.format(security, dif, dea, macd))
    # 如果五日均线小于十日均线 MACD死叉
    if ma5 < ma10 and dif < dea and ma10 / ma5 > 1.03:
        return 2  # 均线macd死叉且 10日均线比5日大3个点， 清仓
    elif ma5 >= ma10 and dif >= dea:
        return 1  # 均线和macd金叉 买入
    else:
        return 0  # 其他情况不动


# 获取MA函数
def get_MA(close_array, num):
    MA = close_array[-num:].mean()
    return round(MA, 2)


def transfer_positions(positions_dict):
    # 创建一个新的字典，用于存储转换后的数据
    new_positions_dict = {}
    # 遍历原始字典，并进行转换
    for stock_code, position in positions_dict.items():
        # 使用 Position 对象的 sid 属性作为新字典的键
        new_positions_dict[
            position.sid] = position  # 或者您可以选择只存储某些属性，如 new_positions_dict[position.sid] = position.amount

    # 打印转换后的字典
    # print(new_positions_dict)
    return new_positions_dict


def trade(context, data):
    # 卖出
    for stock in g.position_last_map:
        if stock not in g.check_to_buy_stocks and stock not in g.check_to_hold_stocks:
            if g.is_trade_flag:
                positions = transfer_positions(get_positions(stock))
                amount = positions.get(stock).amount
                order_market(stock, -amount, 0, limit_price=1.0)
            else:
                order_target_value(stock, 0)
    if g.is_trade_flag:
        log.info("休眠开始")
        # 让进程休眠 10 秒
        time.sleep(10)
        log.info("休眠结束，程序继续执行")

    # 买入
    position_last_close_init(context)
    stocks = list(set(g.check_to_buy_stocks) - set(g.position_last_map))
    log.info('实际买入股票：{}，持有股票数量 {}'.format(stocks, len(g.position_last_map)))

    if len(stocks) > 0:
        count = len(stocks)
        amount = context.portfolio.cash / count
        amount = min(amount, g.value)
        limit_amount = max(amount, g.value)
        log.debug('cash {} amount：{}，count {}'.format(context.portfolio.cash, amount, count))
        if g.is_trade_flag:
            for stock in stocks:
                current_price = data[stock].price
                shares = int(math.floor(amount / current_price // 100)) * 100
                limit_price = round(limit_amount / shares, 2)
                order_market(stock, shares, 0, limit_price)
        else:
            for stock in stocks:
                order_target_value(stock, amount)

    if g.is_trade_flag:
        # 构建 HTML 格式的邮件正文
        combined_log = """ 

            小市值策略今日操作
            本次要买入股票:  %s
            本次要清仓股票:  %s 
            本次不操作股票:  %s 

        """ % (
            g.check_to_buy_stocks,
            g.check_to_sell_stocks,
            g.check_to_hold_stocks
        )

        send_email('344600595@qq.com', ['344600595@qq.com', 'future_fcy@163.com']
                   , 'whcbkuxirlqpbihg', info=combined_log, subject='小市值策略今日操作')


# 获取市值数据函数
def get_df(context):
    try:

        yesterday = get_trading_day(-1)
        current_date = str(yesterday)
        if yesterday.month <= 4:
            current_date = str(yesterday.replace(year=yesterday.year - 1, month=12, day=30))
        elif yesterday.month == 7 or yesterday.month == 8:
            current_date = str(yesterday.replace(month=6, day=30))
        # elif yesterday.hour == 0:
        # current_date =  str(yesterday.replace(day=yesterday.day-1))

        # 获取收入表数据
        income_statement_df = get_fundamentals(g.stock_list, 'income_statement', fields=['net_profit'],
                                               date=current_date.replace('-', ''))

        filtered_stocks_df = income_statement_df[income_statement_df['net_profit'] > 0]
        g.win_stock_list = list(filtered_stocks_df.index)

        if len(g.win_stock_list) < 3000:
            log.warn("总数量 {} ,盈利股票数量 {} ，获取财务数据不完整，尝试去年12月数据".format(len(g.stock_list),
                                                                                              len(g.win_stock_list)))
            current_date = str(yesterday.replace(year=yesterday.year - 1, month=12, day=30))
            # 获取收入表数据
            income_statement_df = get_fundamentals(g.stock_list, 'income_statement', fields=['net_profit'],
                                                   date=current_date.replace('-', ''))

            filtered_stocks_df = income_statement_df[income_statement_df['net_profit'] > 0]
            g.win_stock_list = list(filtered_stocks_df.index)

            if len(g.win_stock_list) < 3000:
                log.warn("盈利股票数量 {} 去年12月财务数据也不完整，今日不操作".format(len(g.win_stock_list)))
                g.handle_data_flag = False
                return False

        log.info(
            "current_date {} 总数量 {} ,盈利股票数量 {}".format(current_date, len(g.stock_list), len(g.win_stock_list)))
        # log.info("income_statement_df {}".format(income_statement_df.head()))
        get_valuation_df(context)
        return True
    except:
        return False


def get_valuation_df(context):
    current_date = str(get_trading_day(-1))

    # 获取估值数据
    valuation_df = get_fundamentals(g.win_stock_list, 'valuation', fields=['total_value', 'a_floats', 'float_value'],
                                    date=current_date)

    filtered_stocks_df = valuation_df[valuation_df['total_value'] > 500000000]

    sorted_df = filtered_stocks_df.sort_values(by='float_value')

    g.tail_stocks = list(sorted_df.head(g.buy_stock_count).index)
    log.info("current_date {} 市值最小股票 {}".format(current_date, g.tail_stocks))


# 获取买入股票池（涨停股不参与换仓）
def get_trade_stocks(context, data):
    # 持仓涨停股
    hold_up_limit_stock = get_limit_stock(context, g.position_last_map)
    log.info('持仓涨停股：%s' % hold_up_limit_stock)

    g.check_to_buy_stocks = []
    g.check_to_sell_stocks = []
    g.check_to_hold_stocks = hold_up_limit_stock

    # 遍历股票代码列表
    check_out_lists = []
    for stock_code in g.tail_stocks:
        # 判断是否需要清仓
        clear = need_clear(context, data, stock_code)
        if clear == 2:
            g.check_to_sell_stocks.append(stock_code)
        elif clear == 1:
            g.check_to_buy_stocks.append(stock_code)
        else:  # clear == 0
            g.check_to_hold_stocks.append(stock_code)

    log.info('本次要买入股票: %s' % g.check_to_buy_stocks)
    log.info('本次要清仓股票: %s' % g.check_to_sell_stocks)
    log.info('本次不操作股票: %s' % g.check_to_hold_stocks)


# 生成昨日持仓股票列表
def position_last_close_init(context):
    g.position_last_map = [
        position.sid
        for position in context.portfolio.positions.values()
        if position.amount != 0
    ]

    log.info('实际持仓股票: %s' % g.position_last_map)
    for exclude_stock in g.exclude_stocks:
        if exclude_stock in g.position_last_map:
            g.position_last_map.remove(exclude_stock)

    # 获取估值数据
    valuation_df = get_fundamentals(g.position_last_map, 'valuation', fields=['total_value', 'a_floats', 'float_value'],
                                    date=str(get_trading_day(-1)))
    filtered_stocks_df = valuation_df[valuation_df['float_value'] < 2000000000]

    g.position_last_map = list(filtered_stocks_df.index)
    log.info('持仓股票（过滤流通市值超过20亿）: %s' % g.position_last_map)


# 保留小数点两位
def replace(x):
    y = Decimal(x)
    y = float(str(round(x, 2)))
    return y


# 获取涨停和跌停状态的股票
def get_limit_stock(context, stock_list):
    if g.is_trade_flag:
        # 用来存放涨停的股票代码
        limit_up_stocks = []
        # 遍历股票代码列表
        for stock_code in stock_list:
            # 使用check_limit函数检查股票是否涨停
            limit_status = check_limit(stock_code)

            # 判断股票是否涨停
            if limit_status == 1:  # 根据PTrade的API文档，1表示涨停哦
                log.info('%s 已经涨停' % stock_code)
                limit_up_stocks.append(stock_code)  # 如果是涨停的股票，就把它加入到涨停股票列表中

        # 返回涨停的股票代码列表
        return limit_up_stocks
    else:
        # 日级别回测获取涨停和跌停状态的股票
        today_date = context.blotter.current_dt.strftime("%Y%m%d")
        st_status = get_stock_status(stock_list, 'ST')
        out_info = {'up_limit': [], 'down_limit': []}
        history = get_history(5, '1d', ['close', 'volume'], stock_list, fq='dypre', include=True)
        history = history.swapaxes("minor_axis", "items")

        def get_limit_rate(stock, ST_flag=True, date=None):
            rate = 0.1
            # 科创板为20%
            if stock[:2] == '68':
                rate = 0.2
            # 创业板2020年8月24日之前为10%，之后为20%
            elif stock[0] == '3' and date >= '20200824':
                rate = 0.2
            # 非科创和非创业板的股票在st状态下为5%
            elif stock[0] != '3' and stock[:2] != '68' and ST_flag:
                rate = 0.05
            return rate

        for stock in stock_list:
            df = history[stock]
            df = df[df['volume'] > 0]
            if len(df.index) < 2:
                continue
            last_close = df['close'].values[:][-2]
            curr_price = df['close'].values[:][-1]
            ST_flag = st_status[stock]
            rate = get_limit_rate(stock, ST_flag, today_date)
            up_limit_price = last_close * (1 + rate)
            up_limit_price = replace(up_limit_price)
            if curr_price >= up_limit_price:
                out_info['up_limit'].append(stock)
            down_limit_price = last_close * (1 - rate)
            down_limit_price = replace(down_limit_price)
            if curr_price <= down_limit_price:
                out_info['down_limit'].append(stock)
        return out_info['up_limit']