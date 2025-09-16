CREATE TABLE `stock_tj` (
  `id` int unsigned NOT NULL AUTO_INCREMENT,
  `code` varchar(200) DEFAULT NULL COMMENT '代码',
  `dt` varchar(200) DEFAULT NULL COMMENT '名称',
  `created` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=46 DEFAULT CHARSET=utf8mb3 COMMENT='stock_tj'


CREATE TABLE `stock_tj_rs` (
  `id` int unsigned NOT NULL AUTO_INCREMENT,
  `dt` varchar(200) DEFAULT NULL COMMENT '日期',
  `code` varchar(200) DEFAULT NULL COMMENT '代码',
  `name` varchar(200) DEFAULT NULL COMMENT '名称',
  `open` double DEFAULT NULL COMMENT '开盘价',
  `close` double DEFAULT NULL COMMENT '收盘价',
  `high` double DEFAULT NULL COMMENT '最高价',
  `low` double DEFAULT NULL COMMENT '最低价',
  `changepercent` double DEFAULT NULL COMMENT '涨跌幅',
  `turnoverratio` double DEFAULT NULL COMMENT '换手率',
  `liangbi` double DEFAULT NULL COMMENT '量比',
  `zuli_jin_liuru` double DEFAULT NULL COMMENT '主力净流入',
  `zuli_jin_liuru_zhanbi` double DEFAULT NULL COMMENT '主力净流入占比',
  `amount` bigint DEFAULT NULL COMMENT '成交额',
  `per` double DEFAULT NULL COMMENT '市盈率',
  `pb` double DEFAULT NULL COMMENT '市净率',
  `mktcap` double DEFAULT NULL COMMENT '总市值',
  `nmc` double DEFAULT NULL COMMENT '流通市值',
  `created` datetime DEFAULT CURRENT_TIMESTAMP,
  `modified` datetime DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=46 DEFAULT CHARSET=utf8mb3 COMMENT='stock'