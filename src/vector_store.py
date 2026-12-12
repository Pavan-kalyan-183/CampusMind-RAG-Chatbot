"""Build and save a FAISS index for the FAQ embeddings."""

import json
from pathlib import Path

import numpy as np


def load_inputs(embeddings_path, metadata_path):
    """Load the embeddings array and matching metadata file."""
    if not embeddings_path.is_file():
        raise FileNotFoundError(f"Embeddings file not found: {embeddings_path}")
    if not metadata_path.is_file():
        raise FileNotFoundError(f"Metadata file not found: {metadata_path}")

    embeddings = np.load(embeddings_path)
    with metadata_path.open("r", encoding="utf-8") as metadata_file:
        metadata = json.load(metadata_file)

    return embeddings, metadata


def validate_inputs(embeddings, metadata):
    """Check that embeddings and metadata can be used to build an index."""
    if not isinstance(embeddings, np.ndarray) or embeddings.ndim != 2:
        raise ValueError("Embeddings must be a two-dimensional NumPy array.")
    if embeddings.shape[0] == 0 or embeddings.shape[1] == 0:
        raise ValueError("The embeddings array must not be empty.")
    if not isinstance(metadata, list):
        raise ValueError("Metadata must be a JSON list of document records.")
    if len(metadata) != embeddings.shape[0]:
        raise ValueError(
            "Metadata count must match embedding count "
            f"({len(metadata)} metadata records, {embeddings.shape[0]} embeddings)."
        )
    if not np.isfinite(embeddings).all():
        raise ValueError("Embeddings contain NaN or infinite values.")


def main():
    # Build paths relative to the project folder, regardless of the current
    # working directory used to launch this script.
    project_folder = Path(__file__).resolve().parent.parent
    outputs_folder = project_folder / "outputs"
    embeddings_path = outputs_folder / "faq_embeddings.npy"
    metadata_path = outputs_folder / "document_metadata.json"
    index_path = project_folder / "vector_store" / "faq_index.faiss"

    try:
        embeddings, metadata = load_inputs(embeddings_path, metadata_path)
        validate_inputs(embeddings, metadata)

        try:
            import faiss
        except ImportError as error:
            raise ImportError(
                "The faiss package is required to create the vector index. "
                "Install it in your environment, then run this script again."
            ) from error

        embedding_count, embedding_dimension = embeddings.shape

        # FAISS expects contiguous float32 vectors. This converts the storage
        # type if needed but does not normalize or otherwise rescale vectors.
        vectors = np.ascontiguousarray(embeddings, dtype=np.float32)
        if not np.isfinite(vectors).all():
            raise ValueError("Embeddings became non-finite when converted to float32.")

        index = faiss.IndexFlatIP(embedding_dimension)
        index.add(vectors)

        validations = {
            "Embeddings are a 2D NumPy array": (
                isinstance(embeddings, np.ndarray) and embeddings.ndim == 2
            ),
            "Embeddings are not empty": embeddings.size > 0,
            "Metadata count matches embedding count": (
                len(metadata) == embedding_count
            ),
            "All embedding values are finite": bool(np.isfinite(embeddings).all()),
            "FAISS index stores all embeddings": index.ntotal == embedding_count,
        }

        print(f"Embedding count: {embedding_count}")
        print(f"Embedding dimension: {embedding_dimension}")
        print(f"FAISS index type: {type(index).__name__}")
        print(f"Number of vectors stored: {index.ntotal}")
        print("\nValidation results:")
        for validation_name, passed in validations.items():
            print(f"{'PASS' if passed else 'FAIL'}: {validation_name}")

        if not all(validations.values()):
            raise ValueError("Index validation failed; the index was not saved.")

        index_path.parent.mkdir(parents=True, exist_ok=True)
        faiss.write_index(index, str(index_path))
        print(f"\nIndex saved to: {index_path}")

    except (FileNotFoundError, ImportError, ValueError, OSError) as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
