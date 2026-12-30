from pathlib import Path

import pandas as pd


def mark_quality(df):
    result = df.copy()
    # 整行重复只比较原始字段，并标出重复组中的所有行。
    result["exact_duplicate"] = df.duplicated(keep=False)

    crime_id = df["Crime ID"]
    result["duplicate_crime_id"] = crime_id.notna() & crime_id.duplicated(keep=False)
    result["missing_crime_id"] = crime_id.isna()
    result["missing_coordinates"] = df[["Longitude", "Latitude"]].isna().any(axis=1)

    return result


def write_csv(df, output_path):
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)


def main():
    root = Path(__file__).resolve().parents[1]
    source = root / "data" / "raw" / "2026-10-city-of-london-street.csv"
    output = root / "data" / "processed" / "2026-10-city-of-london-clean.csv"

    df = pd.read_csv(source)
    result = mark_quality(df)
    write_csv(result, output)
    print(pd.read_csv(output).shape)


if __name__ == "__main__":
    main()
