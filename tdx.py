from pytdx.reader import TdxDailyBarReader, TdxFileNotFoundException
from pytdx.reader import BlockReader

reader = TdxDailyBarReader()
df = reader.get_df("C:\\new_tdx\\vipdoc\\sz\\lday\\sz000001.day")
print(df)


df = BlockReader().get_df("C:\\new_tdx\\T0002\\hq_cache\\block_zs.dat")
print(df)

df = reader.get_df("C:\\new_tdx\\vipdoc\\sh\\lday\\sh601688.day")
print(df)
