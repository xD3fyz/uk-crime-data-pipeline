import pandas as pd

# 1. 读取原始 CSV。路径前的 r 让 Windows 路径中的反斜杠按原样读取。
df = pd.read_csv(r'E:\Adminstrator\bin\.Codex_Project\Career-Development\projects\uk-crime-data-pipeline\data\raw\2026-10-city-of-london-street.csv')

# 2. 验收输入。预览字段，核对行列数，再按月份和报送警队统计每组的总行数。
# dropna=False 会让月份或报送警队为空的行也进入分组统计。
print(df.head())
print(df.shape)
print(df.groupby(["Month", "Reported by"], dropna=False).size())

# 3. 做全表缺失检查。isna() 标记缺失单元格，sum() 按列统计缺失数。
missing_col = df.isna().sum()
print(missing_col)

# 4. 追查空 ID。先统计缺 ID 的记录属于哪些类别，再数全表中的反社会行为记录作对照。
missing_id = df['Crime ID'].isna()
print('lack of rows: ', missing_id.sum())
print('category ', df.loc[(df['Crime ID'].isna()), 'Crime type'].value_counts(dropna=False))
print((df["Crime type"] == "Anti-social behaviour").sum())

# 5. 检查全字段重复。keep=False 标记每组相同行里的所有成员，包括第一行。
# loc 把标记为真的行筛出来，供检查使用。
duplicate_row = df.loc[df.duplicated(keep=False)]
print('duplicate rows: ', len(duplicate_row))

# 只预览三个字段的前 10 行。上面的重复判定比较的是全部字段。
print(duplicate_row[["Crime ID", "Crime type", "Location"]].head(10))

# 分别统计这些行里有多少条缺 ID，以及各类别有多少条记录。
# dropna=False 会把类别为空的行也计入类别分布。
print("lack of ID", duplicate_row["Crime ID"].isna().sum())
print(duplicate_row["Crime type"].value_counts(dropna=False))

with_id = df.loc[df['Crime ID'].notna()]
repeat_id = with_id.duplicated(subset=['Crime ID'], keep=False)

columns = ["Crime ID", "Crime type", "Location", "Last outcome category"]
print(with_id.loc[repeat_id, columns].to_string(index=False))

df["duplicate_crime_id"] = False
df.loc[with_id.index[repeat_id], "duplicate_crime_id"] = True

print("total row", len(df))
print("repeat rows", df["duplicate_crime_id"].sum())
