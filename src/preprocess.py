"""Clean the FAQ question and answer text for the chatbot dataset."""

from pathlib import Path

import pandas as pd


def count_missing_or_empty(series):
    """Count missing values and text values that are empty or whitespace-only."""
    empty_text = series.astype("string").str.strip().eq("").fillna(False)
    return int((series.isna() | empty_text).sum())


def count_duplicate_questions(data):
    """Count repeated non-empty questions, keeping the first occurrence."""
    questions = data["question"].dropna().astype("string").str.strip()
    questions = questions[questions.ne("")]
    return int(questions.duplicated().sum())


def display_dataset_info(title, data):
    """Print a small summary of a dataset before or after cleaning."""
    print(f"\n{title}")
    print(f"Shape (rows, columns): {data.shape}")
    print(f"Columns: {data.columns.tolist()}")
    print("Data types:")
    print(data.dtypes)
    print("Missing values by column:")
    print(data.isna().sum())


def main():
    # Resolve paths from the project folder, regardless of the current folder.
    project_folder = Path(__file__).resolve().parent.parent
    input_path = project_folder / "data" / "faq_data_cleaned.csv"
    output_path = project_folder / "outputs" / "faq_data_processed.csv"

    if not input_path.is_file():
        print(f"Original dataset not found: {input_path}")
        return

    # Read the original file into memory. This script never writes to it.
    data = pd.read_csv(input_path)
    required_columns = ["question", "answer"]
    missing_columns = [name for name in required_columns if name not in data.columns]
    if missing_columns:
        print(f"The CSV is missing required column(s): {', '.join(missing_columns)}")
        return

    display_dataset_info("Before cleaning:", data)

    print("\nCleaning results before processing:")
    print(f"Missing or empty questions: {count_missing_or_empty(data['question'])}")
    print(f"Missing or empty answers: {count_missing_or_empty(data['answer'])}")
    print(f"Duplicate questions: {count_duplicate_questions(data)}")

    # Strip the ends of each value, then replace runs of whitespace with one
    # space. Missing values remain missing, and rows are not removed.
    for column_name in required_columns:
        data[column_name] = (
            data[column_name]
            .astype("string")
            .str.replace(r"\s+", " ", regex=True)
            .str.strip()
        )

    display_dataset_info("After cleaning:", data)

    print("\nCleaning results after processing:")
    print(f"Missing or empty questions: {count_missing_or_empty(data['question'])}")
    print(f"Missing or empty answers: {count_missing_or_empty(data['answer'])}")
    print(f"Duplicate questions: {count_duplicate_questions(data)}")
    print("Rows were kept, including rows with similar questions.")

    # Create the output folder if needed and save the processed copy there.
    output_path.parent.mkdir(parents=True, exist_ok=True)
    data.to_csv(output_path, index=False)
    print(f"\nProcessed dataset saved to: {output_path}")


if __name__ == "__main__":
    main()
