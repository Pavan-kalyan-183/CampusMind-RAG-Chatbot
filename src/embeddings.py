"""Create normalized Sentence Transformer embeddings for FAQ documents."""

import json
from pathlib import Path

import numpy as np
import pandas as pd


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_documents(csv_path):
    """Load FAQ rows and return matching lists of documents and source IDs."""
    if not csv_path.is_file():
        raise FileNotFoundError(f"Processed dataset not found: {csv_path}")

    data = pd.read_csv(csv_path)
    required_columns = ["question", "answer"]
    missing_columns = [name for name in required_columns if name not in data.columns]
    if missing_columns:
        raise ValueError(
            f"The CSV is missing required column(s): {', '.join(missing_columns)}"
        )

    documents = []
    source_ids = []
    for source_id, row in data.iterrows():
        question = "" if pd.isna(row["question"]) else str(row["question"])
        answer = "" if pd.isna(row["answer"]) else str(row["answer"])
        documents.append(f"Question: {question}\n\nAnswer: {answer}")
        source_ids.append(int(source_id))

    return documents, source_ids


def main():
    # Resolve all paths from the project directory, independent of the
    # directory from which this script is run.
    project_folder = Path(__file__).resolve().parent.parent
    outputs_folder = project_folder / "outputs"
    csv_path = outputs_folder / "faq_data_processed.csv"
    embeddings_path = outputs_folder / "faq_embeddings.npy"
    metadata_path = outputs_folder / "document_metadata.json"

    try:
        documents, source_ids = load_documents(csv_path)

        if not documents:
            raise ValueError("The processed dataset contains no FAQ rows to embed.")

        try:
            from sentence_transformers import SentenceTransformer
        except ImportError as error:
            raise ImportError(
                "The sentence-transformers package is required to generate "
                "embeddings. Install it in your environment, then run this script again."
            ) from error

        print(f"Model name: {MODEL_NAME}")
        model = SentenceTransformer(MODEL_NAME)
        embeddings = model.encode(
            documents,
            convert_to_numpy=True,
            show_progress_bar=True,
            normalize_embeddings=True,
        )
        embeddings = np.asarray(embeddings)

        metadata = [
            {"source_id": source_id, "document": document}
            for source_id, document in zip(source_ids, documents)
        ]

        # Check the output dimensions and values before saving the files.
        expected_dimension = model.get_sentence_embedding_dimension()
        checks = {
            "Document count equals embedding count": (
                len(documents) == len(embeddings)
            ),
            "Embedding array is two-dimensional": embeddings.ndim == 2,
            "Embedding shape matches document count and model dimension": (
                embeddings.ndim == 2
                and embeddings.shape[0] == len(documents)
                and (
                    expected_dimension is None
                    or embeddings.shape[1] == expected_dimension
                )
            ),
            "No NaN or infinite embedding values": bool(np.isfinite(embeddings).all()),
            "Metadata count equals embedding count": (
                len(metadata) == len(embeddings)
            ),
        }

        print(f"Total documents: {len(documents)}")
        print(f"Embedding shape: {embeddings.shape}")
        embedding_dimension = embeddings.shape[1] if embeddings.ndim == 2 else "unavailable"
        print(f"Embedding dimension: {embedding_dimension}")
        print(f"First five values of the first embedding: {embeddings[0][:5]}")
        print("\nValidation results:")
        for check_name, passed in checks.items():
            print(f"{'PASS' if passed else 'FAIL'}: {check_name}")

        if not all(checks.values()):
            raise ValueError("Embedding validation failed; output files were not saved.")

        # Save the vectors and their matching source metadata.
        outputs_folder.mkdir(parents=True, exist_ok=True)
        np.save(embeddings_path, embeddings)
        with metadata_path.open("w", encoding="utf-8") as metadata_file:
            json.dump(metadata, metadata_file, ensure_ascii=False, indent=2)

        print(f"\nEmbeddings saved to: {embeddings_path}")
        print(f"Metadata saved to: {metadata_path}")

    except (FileNotFoundError, ImportError, ValueError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
