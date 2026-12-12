"""Load and display basic information about the FAQ dataset."""

from pathlib import Path

import pandas as pd


def main():
    # Build the path from this file so the script works from any folder.
    project_folder = Path(__file__).resolve().parent.parent
    csv_path = project_folder / "data" / "faq_data_cleaned.csv"

    if not csv_path.is_file():
        print(f"Dataset file not found: {csv_path}")
        return

    # read_csv only loads the data; it does not change the original CSV.
    data = pd.read_csv(csv_path)

    print("First five records:")
    print(data.head())

    print("\nDataset shape (rows, columns):")
    print(data.shape)

    print("\nColumn names:")
    print(data.columns.tolist())

    print("\nData types:")
    print(data.dtypes)

    print("\nMissing values by column:")
    print(data.isna().sum())

    print("\nDuplicate rows:")
    print(data.duplicated().sum())

    # Check text columns for blank or whitespace-only values. Pandas reads
    # empty CSV cells as missing values by default, so include those too.
    text_columns = data.select_dtypes(include=["object", "string"]).columns
    empty_text_counts = {}
    for column_name in text_columns:
        column = data[column_name].astype("string")
        empty_text_counts[column_name] = (
            column.str.strip().eq("").sum() + column.isna().sum()
        )

    print("\nEmpty text values by column:")
    if empty_text_counts:
        print(pd.Series(empty_text_counts, name="empty text values"))
    else:
        print("No text columns found.")


if __name__ == "__main__":
    main()
