"""Prepare one searchable text document for each FAQ record."""

from pathlib import Path

import pandas as pd


def main():
    # Resolve the input path from the project folder, not the current folder.
    project_folder = Path(__file__).resolve().parent.parent
    csv_path = project_folder / "outputs" / "faq_data_processed.csv"

    if not csv_path.is_file():
        print(f"Processed dataset not found: {csv_path}")
        return

    data = pd.read_csv(csv_path)
    required_columns = ["question", "answer"]
    missing_columns = [name for name in required_columns if name not in data.columns]
    if missing_columns:
        print(f"The CSV is missing required column(s): {', '.join(missing_columns)}")
        return

    # Keep the document text and its source row index in matching list positions.
    documents = []
    source_ids = []

    for source_id, row in data.iterrows():
        # Turn missing values into empty strings so they appear safely in text.
        question = "" if pd.isna(row["question"]) else str(row["question"])
        answer = "" if pd.isna(row["answer"]) else str(row["answer"])

        document = f"Question: {question}\n\n\nAnswer: {answer}"
        documents.append(document)
        source_ids.append(source_id)

    print(f"Total documents created: {len(documents)}")

    print("\nFirst three prepared documents:")
    for source_id, document in list(zip(source_ids, documents))[:3]:
        print(f"\nSource ID: {source_id}")
        print(document)

    # A document is empty if it contains only whitespace or no text at all.
    empty_document_count = sum(not document.strip() for document in documents)
    print(f"\nEmpty documents: {empty_document_count}")
    if empty_document_count == 0:
        print("Check passed: no prepared documents are empty.")
    else:
        print("Check failed: one or more prepared documents are empty.")


if __name__ == "__main__":
    main()
