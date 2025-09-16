# 导入函数库
import pandas as pd
import numpy as np
import time
from decimal import Decimal
import math


# 初始化
def initialize(context):
    # 策略参数配置（集中管理，方便调优）
    g.params = {
        'benchmark': '000300.XSHG',
        'index_code': '399303.SZ',  # 国证2000，如需中小板综可改为'563300.SS'
        'hold_count': 5,  # 持有股票数量
        'max_float_value': 20e8,  # 最大流通市值（20亿）
        'min_total_value': 5e7,  # 最小总市值（5000万）
        'each_position': 30000,  # 单个股票投入金额
        'exclude_stocks': ['300373.SZ', '301393.SZ', '600508.SS', '600927.SS', '002416.SZ', '601187.SS', '001258.SZ',
                           '002761.SZ'],
        'ma_threshold': 1.03,  # MA10/MA5阈值
        'retry_count': 5,  # 数据获取重试次数
        'retry_interval': 60  # 重试间隔（秒）
    }

    set_benchmark(g.params['benchmark'])
    g.is_trade_flag = is_trade()  # 判断是否实盘

    if not g.is_trade_flag:
        # 设置回测参数
        set_limit_mode('UNLIMITED')
        set_fixed_slippage(fixedslippage=0.01)
        set_commission(commission_ratio=0.0000854, min_commission=0.1)

    # 初始化变量
    g.stock_list = []
    g.qualified_stocks = []  # 符合条件的股票池
    g.target_stocks = []  # 目标持仓股票
    g.handle_data_flag = True


# 盘前处理：构建股票池
def before_trading_start(context, data):
    # 1. 获取指数成分股
    g.stock_list = get_index_stocks(g.params['index_code'])
    log.info("初始指数成分股数量: {}".format(len(g.stock_list)))

    # 2. 过滤ST、停牌、退市股票
    st_status = get_stock_status(g.stock_list, 'ST')
    halt_status = get_stock_status(g.stock_list, 'HALT')
    delisting_status = get_stock_status(g.stock_list, 'DELISTING')

    # 过滤不符合条件的股票
    g.stock_list = [
        stock for stock in g.stock_list
        if not (st_status[stock] or halt_status[stock] or delisting_status[stock])
           and stock not in g.params['exclude_stocks']
    ]
    log.info("过滤后股票数量: {}".format(len(g.stock_list)))

    # 3. 获取财务数据和估值数据
    if not self.get_qualified_stocks(context):
        g.handle_data_flag = False
        log.error("获取合格股票池失败，今日不执行交易")
    else:
        g.handle_data_flag = True


# 获取符合条件的股票（盈利且市值达标）
def get_qualified_stocks(context):
    try:
        yesterday = get_trading_day(-1)
        # 根据当前时间选择合适的财报日期（考虑财报发布周期）
        if yesterday.month <= 4:
            # 1-4月取上一年年报（截止4月30日）
            report_date = yesterday.replace(year=yesterday.year - 1, month=12, day=31)
        elif 5 <= yesterday.month <= 8:
            # 5-8月取当年中报（截止6月30日）
            report_date = yesterday.replace(month=6, day=30)
        else:
            # 9-12月取当年三季报（截止9月30日）
            report_date = yesterday.replace(month=9, day=30)

        report_date_str = report_date.strftime("%Y%m%d")

        # 获取净利润数据（筛选盈利股票）
        income_df = get_fundamentals(
            g.stock_list,
            'income_statement',
            fields=['net_profit'],
            date=report_date_str
        )
        # 过滤净利润>0的股票
        profit_stocks = list(income_df[income_df['net_profit'] > 0].index)

        if len(profit_stocks) < 3000:
            log.warn(f"盈利股票数量不足，尝试上一年年报数据: {len(profit_stocks)}")
            report_date = yesterday.replace(year=yesterday.year - 1, month=12, day=31)
            report_date_str = report_date.strftime("%Y%m%d")
            income_df = get_fundamentals(
                g.stock_list,
                'income_statement',
                fields=['net_profit'],
                date=report_date_str
            )
            profit_stocks = list(income_df[income_df['net_profit'] > 0].index)

            if len(profit_stocks) < 3000:
                log.error(f"盈利股票数量仍然不足: {len(profit_stocks)}")
                return False

        # 获取估值数据（筛选市值达标股票）
        valuation_df = get_fundamentals(
            profit_stocks,
            'valuation',
            fields=['total_value', 'float_value'],
            date=get_trading_day(-1).strftime("%Y%m%d")
        )
        # 过滤总市值>5000万的股票
        qualified_df = valuation_df[valuation_df['total_value'] > g.params['min_total_value']]
        # 按流通市值升序排序
        qualified_df = qualified_df.sort_values(by='float_value')

        g.qualified_stocks = list(qualified_df.index)
        # 取前N只作为目标股票
        g.target_stocks = g.qualified_stocks[:g.params['hold_count']]

        log.info(f"最终筛选出目标股票: {g.target_stocks}, 流通市值由小到大排序")
        return True

    except Exception as e:
        log.error(f"获取合格股票池出错: {str(e)}")
        return False


# 盘中处理：执行交易
def handle_data(context, data):
    if not g.handle_data_flag:
        # 重试获取数据
        if not self.retry_get_data(context):
            log.error("重试获取数据失败，今日不执行交易")
            return

    # 获取当前持仓
    current_holdings = [
        pos.sid for pos in context.portfolio.positions.values()
        if pos.amount > 0 and pos.sid not in g.params['exclude_stocks']
    ]
    # 过滤流通市值超过20亿的持仓
    current_holdings = self.filter_large_cap_holdings(current_holdings)
    log.info(f"当前有效持仓: {current_holdings}")

    # 获取持仓中的涨停股（不换仓）
    hold_up_limit = self.get_limit_stock(current_holdings)
    log.info(f"持仓涨停股（不换仓）: {hold_up_limit}")

    # 确定交易标的
    to_buy, to_sell, to_hold = self.determine_trades(current_holdings, hold_up_limit)

    # 执行卖出
    self.execute_sell(context, data, to_sell)

    # 执行买入
    self.execute_buy(context, data, to_buy)

    # 实盘发送邮件通知
    if g.is_trade_flag:
        self.send_trade_notification(to_buy, to_sell, to_hold)


# 过滤高流通市值持仓
def filter_large_cap_holdings(holdings):
    if not holdings:
        return []
    valuation_df = get_fundamentals(
        holdings,
        'valuation',
        fields=['float_value'],
        date=get_trading_day(-1).strftime("%Y%m%d")
    )
    return list(valuation_df[valuation_df['float_value'] <= g.params['max_float_value']].index)


# 确定交易标的
def determine_trades(current_holdings, hold_up_limit):
    to_buy = []
    to_sell = []
    to_hold = hold_up_limit.copy()

    # 对目标股票进行技术面判断
    for stock in g.target_stocks:
        signal = self.technical_signal(context, data, stock)
        if signal == 1:  # 买入信号
            if stock not in current_holdings:
                to_buy.append(stock)
            else:
                to_hold.append(stock)
        elif signal == 2:  # 卖出信号
            if stock in current_holdings and stock not in hold_up_limit:
                to_sell.append(stock)

    # 不在目标列表且不在持仓涨停的股票需要卖出
    for stock in current_holdings:
        if stock not in to_hold and stock not in to_sell:
            to_sell.append(stock)

    return to_buy, to_sell, to_hold


# 技术面信号（买入/卖出/持有）
def technical_signal(context, data, stock):
    # 获取50日历史数据
    h = get_history(50, '1d', field=['close'], security_list=stock, fq='dypre', include=False)
    close_data = h['close'].values
    current_price = data[stock].close
    close_data = np.concatenate((close_data, [current_price]))

    # 计算均线
    ma5 = np.mean(close_data[-5:])
    ma10 = np.mean(close_data[-10:])

    # 计算MACD
    dif, dea, macd = self.calculate_macd(close_data)

    # 判断信号
    if ma5 < ma10 and dif < dea and ma10 / ma5 > g.params['ma_threshold']:
        return 2  # 卖出信号
    elif ma5 >= ma10 and dif >= dea:
        return 1  # 买入信号
    else:
        return 0  # 持有信号


# 计算MACD指标
def calculate_macd(close, fast_period=12, slow_period=26, signal_period=9):
    # 计算EMA
    ema_fast = self.ema(close, fast_period)
    ema_slow = self.ema(close, slow_period)
    dif = ema_fast - ema_slow
    dea = self.ema(dif, signal_period)
    macd = (dif - dea) * 2
    return dif[-1], dea[-1], macd[-1]


# 计算指数移动平均线
def ema(data, period):
    ema_vals = []
    for i in range(len(data)):
        if i < period:
            ema_vals.append(np.mean(data[:i + 1]))
        else:
            ema = (data[i] * 2 + ema_vals[-1] * (period - 1)) / (period + 1)
            ema_vals.append(ema)
    return np.array(ema_vals)


# 执行卖出
def execute_sell(context, data, to_sell):
    for stock in to_sell:
        if g.is_trade_flag:
            # 实盘市价卖出
            pos = get_positions(stock)
            amount = pos.get(stock, 0).amount if pos else 0
            if amount > 0:
                order_market(stock, -amount)
                log.info(f"卖出 {stock}, 数量: {amount}")
        else:
            # 回测清仓
            order_target_value(stock, 0)
            log.info(f"回测清仓 {stock}")

    if g.is_trade_flag and to_sell:
        time.sleep(10)  # 实盘卖出后等待


# 执行买入
def execute_buy(context, data, to_buy):
    if not to_buy:
        return

    # 计算每个股票的买入金额
    available_cash = context.portfolio.cash
    buy_count = len(to_buy)
    if buy_count == 0:
        return

    # 单个股票最大买入金额不超过设定值
    each_amount = min(available_cash / buy_count, g.params['each_position'])
    if each_amount < 1000:  # 最小买入金额限制
        log.warn("可用资金不足，无法买入: {}" .format(available_cash))
        return

    for stock in to_buy:
        try:
            current_price = data[stock].price
            # 计算可买股数（100股整数倍）
            shares = int((each_amount / current_price) // 100) * 100
            if shares < 100:
                log.warn("买入金额不足，无法买入 {}: {}元".format(stock, each_amount))
                continue

            if g.is_trade_flag:
                order_market(stock, shares)
            else:
                order_value(stock, shares * current_price)
            log.info("买入 {}, 数量: {}, 金额: {}".format(stock,shares,shares*current_price:.2f))
        except Exception as e:
            log.error("买入 {stock} 失败: {str(e)}".format(stock))


# 获取涨停股票
def get_limit_stock(stock_list):
    if not stock_list:
        return []

    if g.is_trade_flag:
        # 实盘使用API判断涨停
        return [stock for stock in stock_list if check_limit(stock) == 1]
    else:
        # 回测计算涨停价
        today = context.blotter.current_dt.strftime("%Y%m%d")
        st_status = get_stock_status(stock_list, 'ST')
        history = get_history(5, '1d', ['close', 'volume'], stock_list, fq='dypre', include=True)
        history = history.swapaxes("minor_axis", "items")

        up_limit = []
        for stock in stock_list:
            df = history[stock]
            df = df[df['volume'] > 0]  # 过滤无成交的日期
            if len(df) < 2:
                continue

            last_close = df['close'].iloc[-2]
            curr_price = df['close'].iloc[-1]
            # 计算涨跌幅限制
            limit_rate = self.get_limit_rate(stock, st_status[stock], today)
            up_limit_price = round(last_close * (1 + limit_rate), 2)

            if curr_price >= up_limit_price:
                up_limit.append(stock)
        return up_limit


# 获取涨跌幅限制比例
def get_limit_rate(stock, is_st, date):
    if stock.startswith('68'):  # 科创板
        return 0.2
    elif stock.startswith('3') and date >= '20200824':  # 创业板（2020.8.24后）
        return 0.2
    elif is_st:  # ST股票
        return 0.05
    else:  # 其他股票
        return 0.1


# 重试获取数据
def retry_get_data(context):
    for i in range(g.params['retry_count']):
        if self.get_qualified_stocks(context):
            log.info(f"第{i + 1}次重试获取数据成功")
            return True
        time.sleep(g.params['retry_interval'])
    return False


# 发送交易通知
def send_trade_notification(to_buy, to_sell, to_hold):
    content = f"""
    小市值策略交易通知
    日期: {get_trading_day(0).strftime('%Y-%m-%d')}
    买入股票: {to_buy}
    卖出股票: {to_sell}
    持有股票: {to_hold}
    """
    try:
        send_email(
            '344600595@qq.com',
            ['344600595@qq.com', 'future_fcy@163.com'],
            'whcbkuxirlqpbihg',
            info=content,
            subject='小市值策略交易通知'
        )
        log.info("交易通知邮件发送成功")
    except Exception as e:
        log.error(f"发送邮件失败: {str(e)}")
