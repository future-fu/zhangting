import wechatsogou

# 创建WechatSogou对象
ws_api = wechatsogou.WechatSogouAPI()

# 搜索指定公众号
articles = ws_api.get_gzh_article_by_history('北京炒家')

# 遍历文章列表
for article in articles:
    # 打印文章标题和链接
    print(article['title'], article['url'])