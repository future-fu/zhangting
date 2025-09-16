INSERT INTO stock (
  `index` ,
  `code` ,
  `name`,
  `changepercent` ,
  `trade` ,
  `open` ,
  `high` ,
  `low` ,
  `settlement` ,
  `volume` ,
  `turnoverratio` ,
  `amount` ,
  `per`,
  `pb`,
  `mktcap` ,
  `nmc` )
   SELECT
  `index` ,
  `code` ,
  `name`,
  `changepercent` ,
  `trade` ,
  `open` ,
  `high` ,
  `low` ,
  `settlement` ,
  `volume` ,
  `turnoverratio` ,
  `amount` ,
  `per`,
  `pb`,
  CONVERT(`mktcap`/10000.0,DECIMAL)  ,
  `nmc`
  FROM 20220210_stock
    WHERE high=trade
    AND per>10
    AND per<500
    AND CONVERT(`mktcap`/10000.0,DECIMAL)>50
     AND CONVERT(`mktcap`/10000.0,DECIMAL)<1000
     AND turnoverratio > 2.9
     AND turnoverratio < 25