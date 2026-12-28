from pathlib import Path

import pandas as pd

root = Path(__file__).resolve().parents[1]
source = root / "data" / "raw" / "2026-10-city-of-london-street.csv"
df = pd.read_csv(source)
# print(df.shape)
df["exact_duplicate"] = df.duplicated(keep=False)
# print(df["exact_duplicate"].sum())  # 预期 34


crime_id = df["Crime ID"]
df["duplicate_crime_id"] = crime_id.notna() & crime_id.duplicated(keep=False)

# print(len(df), df["duplicate_crime_id"].sum()) #看重复，和总行数

# 看这个重复的两行
# print(df.loc[
#     df["duplicate_crime_id"],
#     ["Location", "Last outcome category"],
# ])

#标记id=na
df['missing_crime_id'] = crime_id.isna()
# print(df["missing_crime_id"].sum())
#标记缺失经纬度
df["missing_coordinates"] = df[["Longitude", "Latitude"]].isna().any(axis=1)
# print(df["missing_coordinates"].sum())

output = root / "data" / "processed" / "2026-10-city-of-london-clean.csv"
output.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output, index=False)

print(pd.read_csv(output).shape)  # 预期 (827, 16)