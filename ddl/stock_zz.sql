CREATE TABLE `stock_zz` (
  `id` int unsigned NOT NULL AUTO_INCREMENT,
    `name` varchar(200) DEFAULT NULL COMMENT '名称',
  `code` varchar(200) DEFAULT NULL COMMENT '代码',
  `dt` varchar(200) DEFAULT NULL COMMENT '代码',
    `open` double DEFAULT NULL COMMENT '开盘价',
     `trade` double DEFAULT NULL COMMENT '现价',
      `high` double DEFAULT NULL COMMENT '最高价',
       `low` double DEFAULT NULL COMMENT '最低价',
    `volume` bigint DEFAULT NULL COMMENT '成交量',
    `amount` bigint DEFAULT NULL COMMENT '成交额',
  `zhengfu` double DEFAULT NULL COMMENT '振幅',
  `changepercent` double DEFAULT NULL COMMENT '涨跌幅',
  `zhangdieamount` double DEFAULT NULL COMMENT '涨跌额',
  `zuori_shoupan` double DEFAULT NULL COMMENT '昨日收盘价',
  `created` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

  PRIMARY KEY (`id`)
) ENGINE=InnoDB    CHARSET=utf8 COMMENT='stock_zz'
