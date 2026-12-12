"""Search the FAQ FAISS index for documents related to a question."""

import json
from pathlib import Path

import numpy as np


MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Load these resources only when the first search is requested. Keeping them in
# module-level variables lets later searches reuse the loaded model and index.
_model = None
_index = None
_metadata = None


def _load_resources():
    """Load the embedding model, FAISS index, and document metadata once."""
    global _model, _index, _metadata

    if _model is not None and _index is not None and _metadata is not None:
        return

    project_folder = Path(__file__).resolve().parent.parent
    index_path = project_folder / "vector_store" / "faq_index.faiss"
    metadata_path = project_folder / "outputs" / "document_metadata.json"

    if not index_path.is_file():
        raise FileNotFoundError(f"FAISS index not found: {index_path}")
    if not metadata_path.is_file():
        raise FileNotFoundError(f"Document metadata not found: {metadata_path}")

    try:
        import faiss
    except ImportError as error:
        raise ImportError(
            "The faiss package is required to search the vector index."
        ) from error

    try:
        from sentence_transformers import SentenceTransformer
    except ImportError as error:
        raise ImportError(
            "The sentence-transformers package is required to embed search queries."
        ) from error

    with metadata_path.open("r", encoding="utf-8") as metadata_file:
        metadata = json.load(metadata_file)
    if not isinstance(metadata, list):
        raise ValueError("Document metadata must be a JSON list.")

    index = faiss.read_index(str(index_path))
    if index.ntotal != len(metadata):
        raise ValueError(
            "FAISS index vector count does not match metadata count "
            f"({index.ntotal} vectors, {len(metadata)} metadata records)."
        )

    # Store resources only after each one has loaded and passed validation.
    _model = SentenceTransformer(MODEL_NAME)
    _index = index
    _metadata = metadata


def search_faq(query, top_k=3):
    """Return the top matching FAQ documents for a non-empty query string."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string.")
    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0:
        raise ValueError("top_k must be a positive integer.")

    _load_resources()

    if _index.ntotal == 0:
        return []

    # Use the same model and normalized embedding settings as Stage 5.
    query_embedding = _model.encode(
        [query.strip()],
        convert_to_numpy=True,
        normalize_embeddings=True,
    )
    query_embedding = np.asarray(query_embedding, dtype=np.float32)
    if query_embedding.ndim == 1:
        query_embedding = query_embedding.reshape(1, -1)
    if query_embedding.ndim != 2 or query_embedding.shape[0] != 1:
        raise ValueError("The query model did not return one valid embedding.")
    query_embedding = np.ascontiguousarray(query_embedding, dtype=np.float32)

    if query_embedding.shape[1] != _index.d:
        raise ValueError(
            "Query embedding dimension does not match the FAISS index "
            f"({query_embedding.shape[1]} vs {_index.d})."
        )

    # FAISS fills missing results with index -1 when top_k exceeds its size.
    similarity_scores, matching_indices = _index.search(query_embedding, top_k)

    results = []
    for similarity_score, metadata_index in zip(
        similarity_scores[0], matching_indices[0]
    ):
        if metadata_index == -1:
            continue

        # Ignore any unexpected index outside the metadata list as well.
        if metadata_index < 0 or metadata_index >= len(_metadata):
            continue

        metadata_entry = _metadata[metadata_index]
        results.append(
            {
                "source_id": metadata_entry["source_id"],
                "document": metadata_entry["document"],
                "similarity_score": float(similarity_score),
            }
        )

    return results


if __name__ == "__main__":
    # A quick manual check using sample questions from the FAQ domain.
    sample_queries = [
        "How can I apply to SMU?",
        "What scholarships are available for students?",
        "Where can I find the academic calendar?",
    ]

    try:
        for query_text in sample_queries:
            print(f"\nQuery: {query_text}")
            matches = search_faq(query_text)
            if not matches:
                print("No matching documents found.")
                continue

            for result_number, match in enumerate(matches, start=1):
                print(f"\nResult {result_number}")
                print(f"Source ID: {match['source_id']}")
                print(f"Similarity score: {match['similarity_score']:.4f}")
                print(f"Document:\n{match['document']}")
    except (FileNotFoundError, ImportError, ValueError, KeyError, OSError) as error:
        print(f"Error: {error}")
