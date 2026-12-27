from pathlib import Path

import pandas as pd

# 1. 读取原始 CSV。路径前的 r 让 Windows 路径中的反斜杠按原样读取。
df = pd.read_csv(r'E:\Adminstrator\bin\.Codex_Project\Career-Development\projects\uk-crime-data-pipeline\data\raw\2026-10-city-of-london-street.csv')

# 2. size() 数每类的全部记录，count() 只数其中非空的 Crime ID。
counts = df.groupby("Crime type", dropna=False).size()
with_id_counts = df.groupby("Crime type", dropna=False)["Crime ID"].count()

# 两个结果按类别对齐，相减得到缺失数。比例的分母是该类别自己的总行数。
missing_id_counts = counts - with_id_counts
missing_id_rate = missing_id_counts / counts

# 调试时可以逐项查看中间结果。
# print(counts)
# print("总行数", counts.sum())
# print(missing_id_counts)
# print(missing_id_rate)

# 3. 把各项统计合并成一张表。reset_index() 把类别标签转成普通列。
category_quality = pd.DataFrame({
    "total_records": counts,
    "missing_id_count": missing_id_counts,
    "missing_id_rate": missing_id_rate,
}).reset_index()

# 调试时可以预览完整的分类表。
# print(category_quality.to_string(index=False))

# 4. 从 src 向上找到项目根目录。导出时省略 pandas 的数字索引。
output = Path(__file__).resolve().parents[1] / "data" / "processed" / "category_quality.csv"
output.parent.mkdir(parents=True, exist_ok=True)
category_quality.to_csv(output, index=False)

print(f"已导出 {output.name}：{len(category_quality)} 个类别，共 {counts.sum()} 条记录。")
