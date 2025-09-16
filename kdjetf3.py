#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import akshare as ak, pandas as pd, requests, datetime as dt

# ===== 自己填 =====

loc1={'159583': '通信设备ETF'
,'159613': '信息安全ETF'
,'159640': '碳中和龙头ETF'
,'159663': '机床ETF'
,'159703': '新材料ETF'
,'159707': '地产ETF'
,'159811': '5G50ETF'
,'159855': '影视ETF'
,'159856': '互联网龙头ETF'
,'159869': '游戏ETF'
,'159883': '医疗器械ETF'
,'159890': '云计算ETF'
,'159901': '深证100ETF'
,'159902': '中小100ETF'
,'159915': '创业板ETF'
,'159928': '消费ETF'
,'159940': '金融地产ETF'
,'159941': '能源ETF'
,'159944': '材料ETF'
,'159945': '能源ETF'
,'159949': '信息技术ETF'
,'563010': '电信ETF'
,'515060': '房地产ETF基金'
,'159666': '交通运输ETF'
,'512580': '环保ETF'
,'159820': '农业ETF'
,'512210': '钢铁ETF'
,'512220': '煤炭ETF'
,'159611': '电力ETF'
,'561360': '石油ETF'
,'159870': '化工ETF'
,'516110': '汽车ETF'
,'520600': '港股汽车ETF'
,'159967': '创业板成长ETF'
,'159968': '中证500ETF'
,'159969': '深100ETF'
,'510810': '上海国企ETF'
,'560700': '央企红利ETF'
,'159973': '民企ETF'
,'159974': '央企创新ETF'
,'159975': '深100ETF招商'
,'159976': '湾创ETF'
,'515150': '一带一路ETF'
,'159980': '有色ETF'
,'159981': '能源化工ETF'
,'159985': '豆粕ETF'
,'159992': '创新药ETF'
,'159995': '芯片ETF'
,'159996': '家电ETF'
,'159997': '电子ETF'
,'159998': '计算机ETF'
,'159929': '医药ETF'
,'159837': '生物科技ETF'
,'513280': '恒生生物科技ETF'
,'510050': '上证50ETF'
,'510300': '沪深300ETF'
,'510500': '中证500ETF'
,'512170': '医疗ETF'
,'512290': '生物医药ETF'
,'512400': '有色金属ETF'
,'512660': '军工ETF'
,'512690': '酒ETF'
,'512800': '银行ETF'
,'512880': '证券ETF'
,'512930': 'AI人工智能ETF'
,'512980': '传媒ETF'
,'513030': '德国ETF'
,'513080': '法国CAC40ETF'
,'513090': '香港证券ETF'
,'513100': '纳指100ETF'
,'513360': '教育ETF'
,'513520': '日经225ETF'
,'513600': '恒生指数ETF'
,'159807': '科技ETF'
,'515030': '新能源汽车ETF'
,'515050': '5G通信ETF'
,'515170': '食品饮料ETF'
,'515230': '软件ETF'
,'515260': '电子ETF'
,'515400': '大数据ETF'
,'515650': '消费50ETF'
,'515700': '新能源车ETF'
,'515750': '科技50ETF'
,'515790': '光伏ETF'
,'515980': '人工智能ETF'
,'516000': '数据ETF'
,'516160': '新能源ETF'
,'516320': '高端装备ETF'
,'516520': '智能驾驶ETF'
,'516620': '影视ETF'
,'516950': '基建ETF'
,'516960': '机械ETF'
,'518880': '黄金ETF'
,'588000': '科创50ETF'
,'588080': '科创板50ETF'
,'562030': '信创ETF'
,'588200': '科创芯片ETF'
,'588320': '双创50ETF增强'
, '512700': '银行ETF南方'
, '513400': '道琼斯ETF'
, '159822': '新经济ETF'
 ,'159840': '锂电池ETF'
}

new_loc = {
    ('sz' + k if k.startswith('1') else 'sh' + k): v
    for k, v in loc1.items()
}
print (new_loc)
TICKERS = [ lo for lo in new_loc ]
print(TICKERS)
# 生成 dict：代码 -> 名称


# FEISHU_WEBHOOK = 'https://open.feishu.cn/open-apis/bot/v2/hook/xxxxxxxxxx'
FEISHU_WEBHOOK = 'https://open.feishu.cn/open-apis/bot/v2/hook/b563aa8c-8842-4b15-9969-be1bed37de50'

print(ak.fund_etf_hist_sina('sh516800').columns)
# ==================

def kdj_gold(code: str) -> tuple[bool, float]:
    """返回今日是否 KDJ 金叉，兼容字段名大小写/索引问题"""
    df = ak.fund_etf_hist_sina(code)
    # print(df['close'])
    # df = ak.fund_etf_spot_em(code)

    # ---- 关键修复：统一列名 ----
    df = df.reset_index()                      # 防止日期在索引
    df.rename(columns={'Date':'date', 'date':'date'}, inplace=True)

    if 'date' not in df.columns:
        raise RuntimeError('akshare 返回结构变化，请检查字段：'+str(df.columns.tolist()))

    df = df.sort_values('date')
    low9  = df['low'].rolling(9).min()
    high9 = df['high'].rolling(9).max()
    rsv = (df['close'] - low9) / (high9 - low9) * 100
    k = rsv.ewm(alpha=1/3, adjust=False).mean()
    d = k.ewm(alpha=1/3, adjust=False).mean()
    j = 3 * k - 2 * d  # ← 新增
    t = df.assign(K=k, D=d, J=j).tail(2)  # ← 把 J 也放进去
    gold = (t.iloc[0].K < t.iloc[0].D) and (t.iloc[1].K > t.iloc[1].D)
    return gold, t.iloc[-1].J  # ← 返回金叉布尔 + 最新 J 值
def send(msg: str):
    requests.post(FEISHU_WEBHOOK, json={"msg_type": "text", "content": {"text": msg}}, timeout=10)

if __name__ == '__main__':
    print( '=============',dt.datetime.now(), '=============')
    lis=[]
    lis2=[]
    for code in TICKERS:
        is_cross, j_val = kdj_gold(code)
        print(f' {code}  J={j_val:.2f}  金叉={is_cross}')
        if is_cross:
            # send(f'🎯 KDJ 金叉 {code} {loc1[code[2:]]}  J={j_val:.2f} ')
            lis.append(f'🎯 KDJ 金叉 {code} {loc1[code[2:]]}  J={j_val:.2f} ')
        else:
            print(dt.datetime.now(), '无金叉')
        if j_val<0:
            # send(f'📉 j小于0关注 {code} {loc1[code[2:]]}  J={j_val:.2f} ')
            lis2.append(f'📉 j小于0关注 {code} {loc1[code[2:]]}  J={j_val:.2f} ')

    if len(lis) > 0:send('\n'.join(lis))
    else : send('无金叉')
    if len(lis2) > 0: send('\n'.join(lis2))
    else : send('无j小于0关注')
    send(str(dt.datetime.now()))
    send('神级网 http://ddx.gubit.cn/topbk.php')
    send('池子 https://www.iwencai.com/unifiedwap/result?w=%E4%BA%BA%E6%B0%94%E6%8E%92%E8%A1%8C%E6%A6%9C%EF%BC%8C%28%E6%9C%80%E8%BF%9190%E5%A4%A9%E7%9A%84%E6%9C%80%E9%AB%98%E4%BB%B7-%E4%BB%8A%E6%97%A5%E6%94%B6%E7%9B%98%E4%BB%B7%29%2F%E6%9C%80%E8%BF%9190%E5%A4%A9%E6%9C%80%E9%AB%98%E4%BB%B7%3E0.25%EF%BC%8C%E9%9D%9Est&querytype=stock&addSign=1757592330542')
