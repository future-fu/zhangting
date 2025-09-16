
select
name
,sum(case when zuida_zhengfu>=0.5 then 0.5
      when zuida_zhengfu<0.5 and zuida_zhengfu>0 then 0
      when zuida_zhengfu<0  then -0.5
      else 0 end ) as shoupan_mai_tongji
,sum(case when kaipan_zhengfu<0 and zuida_zhengfu>=0.5 then 0.5
      when  kaipan_zhengfu<0 and zuida_zhengfu<0.5 and zuida_zhengfu>0 then 0
      when kaipan_zhengfu<0 and zuida_zhengfu<0  then -0.5
      else 0 end ) as kaipan_mai_tongji

from(
SELECT
dt
,NAME
,ROUND((high - zuori_shoupan) / zuori_shoupan * 100, 2) AS zuida_zhengfu
,ROUND((OPEN - zuori_shoupan) / zuori_shoupan * 100, 2) AS kaipan_zhengfu

FROM stock_zz
)rs

group by name