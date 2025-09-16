import requests
import json
def get_stock_info(codes):
    """
    获取股票基础信息
    :param codes: 股票代码数组（支持沪深A股，示例：["sh600000", "sz000001"]）
    :return: 包含股票信息的字典列表
    """
    result = []
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    for code in codes:
        try:
            # 获取实时行情数据（修正后的请求方式）
            quote_url = f"http://hq.sinajs.cn/list={code.lower()}"  # 转为小写
            response = requests.get(quote_url, headers=headers, timeout=5)

            # 增加响应状态和内容验证
            if response.status_code != 200 or "FAILED" in response.text:
                raise ValueError("接口响应异常")

            raw_data = response.text.split('"')[1]  # 提取有效数据部分
            if not raw_data:
                raise ValueError("空数据返回")

            data = raw_data.split(",")
            if len(data) < 30:  # 验证数据完整性
                raise ValueError("数据字段不足")

            # ... existing code ...

            # 解析基础行情（调整字段索引位置）
            stock_info = {
                "code": code,
                "name": data[0],
                "price": float(data[3]),  # 最新价
                "change_percent": f"{((float(data[3])/float(data[2]))-1)*100:.2f}%",  # 涨跌幅
            }

            # 获取板块信息（更换为更稳定的接口）
            sector_url = f"http://f10.eastmoney.com/CompanySurvey/CompanySurveyAjax?code={code[2:]}"
            sector_res = requests.get(sector_url, headers=headers, timeout=5)
            sector_data = json.loads(sector_res.text)

            # 修改板块信息提取方式
            stock_info["sector"] = sector_data.get("jbzl", {}).get("hyz", "未知板块")

            result.append(stock_info)
        except Exception as e:
            print(f"获取 {code} 数据失败: {str(e)}")
            continue

    return result

# 使用示例
if __name__ == "__main__":
    stocks = get_stock_info(["sh600000", "sz000001"])
    print(json.dumps(stocks, indent=2, ensure_ascii=False))

