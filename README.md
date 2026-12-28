# UK Crime Data Pipeline V0.1

## 第一步 · 获取和检查原始数据

2026-12-11 下载了 City of London Police 2026 年 10 月的街头犯罪及反社会行为记录。选择单个警队和单个月份，便于逐项核对。复取时在官方自定义下载页将起止月份都设为 October 2026，选择 City of London Police，仅勾选 Crime，并从 ZIP 提取 `2026-10/2026-10-city-of-london-street.csv`。数据由 data.police.uk 发布，采用 Open Government Licence v3.0。[官方下载](https://data.police.uk/data/) · [字段、匿名化与许可](https://data.police.uk/about/)

原始输入为 [`data/raw/2026-10-city-of-london-street.csv`](data/raw/2026-10-city-of-london-street.csv)，191,187 字节。SHA-256 为 `a3169340572e20ff5765e77d6ce611e74752006ab4c74182b1156c962b75e2a4`。可在 PowerShell 用 `Get-FileHash .\data\raw\2026-10-city-of-london-street.csv` 核对。

### 字段与检查结果

使用 pandas 3.0.1 读取，共 **827 行、12 列**。样本里的月份和报送警队均与下载设置一致。下面的类型是此次读取的推断类型。

| 字段 | 推断类型 | 空值行数 | 含义 |
| --- | --- | ---: | --- |
| `Crime ID` | `str` | 43 | 由事件记录标识哈希生成的公开 ID |
| `Month` | `str` | 0 | 记录月份，格式为 `YYYY-MM` |
| `Reported by`、`Falls within` | `str` | 各 0 | 报送警队和数据中的辖区警队字段 |
| `Longitude`、`Latitude` | `float64` | 各 49 | 经匿名化处理的近似坐标 |
| `Location` | `str` | 0 | 发布的位置描述 |
| `LSOA code`、`LSOA name` | `str` | 各 49 | 匿名化位置对应的小统计区代码和名称 |
| `Crime type` | `str` | 0 | 犯罪或反社会行为类别 |
| `Last outcome category` | `str` | 43 | 最近一次处理结果类别 |
| `Context` | `float64` | 827 | 预留文本字段，本样本整列为空 |

- 49 条记录同时缺少经纬度和两个 LSOA 字段。位置数据适合按其公开精度使用。
- 43 条空 `Crime ID` 的记录全部属于 `Anti-social behaviour`。
- 全字段完全相同的记录形成 14 组，每组保留首行后共余 20 行。这 14 组都属于 `Anti-social behaviour`，且 ID 为空。相同的公开字段可能对应不同事件，清洗前先保留这些原始行。
- 1 个非空 `Crime ID` 对应 2 条记录，经纬度、位置、LSOA 和结果类别不同。V0.1 可先把它标为待核查，避免凭行顺序决定保留哪一条。

### 复跑检查

从本项目目录，在装有 pandas 的 Python 环境中运行以下 PowerShell 命令。检查仅输出统计结果。

```powershell
@'
import pandas as pd

path = "data/raw/2026-10-city-of-london-street.csv"
data = pd.read_csv(path, keep_default_na=False, na_values=[""])
print("Rows and columns:", data.shape)
print(pd.DataFrame({"dtype": data.dtypes, "missing": data.isna().sum()}))

identical = data.duplicated(keep=False)
print("Exact duplicate groups:", len(data.loc[identical].drop_duplicates()))
print("Exact duplicate rows beyond each group's first row:", data.duplicated().sum())

with_id = data.loc[data["Crime ID"].notna()]
repeated = with_id.loc[with_id.duplicated(subset="Crime ID", keep=False)]
print("Repeated non-empty IDs:", repeated["Crime ID"].nunique())
'@ | python -
```

下一步独立复跑字段检查，写下准备保留、标记或转换的字段和理由，再把确认的规则写入清洗脚本并导出结果。

## 运行清洗

从项目根目录运行 `python .\src\clean.py`。结果写入
`data/processed/2026-10-city-of-london-clean.csv`。

固定样本验收：保留 827 行。标记空 ID 43 行、重复非空 ID 2 行、
缺坐标 49 行、整行相同 34 行。14 个类别与分类质量表对账一致。
