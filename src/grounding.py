"""Retrieve relevant FAQs and generate answers with a basic grounding check."""

import math
import re


FALLBACK_RESPONSE = "I could not find this information in the provided dataset."

# This lightweight check compares answer words with the retrieved text. It is
# only a basic screening heuristic, not a guarantee that an answer is factual.
MIN_SUPPORTED_WORD_RATIO = 0.60

_STOP_WORDS = {
    "about", "after", "also", "and", "are", "because", "been", "before",
    "being", "between", "can", "could", "does", "from", "have", "into",
    "its", "more", "most", "only", "other", "our", "over", "such", "than",
    "that", "the", "their", "them", "then", "there", "these", "they", "this",
    "those", "through", "under", "was", "were", "what", "when", "where",
    "which", "while", "with", "would", "your", "you", "for", "has", "how",
    "not", "did", "but", "all", "any", "her", "his", "she", "him",
    "who", "why", "will", "its", "some", "may", "might", "should", "must",
    "faq", "answer", "document", "according", "listed", "information",
}


if __package__:
    from .llm import generate_answer
    from .retrieval import search_faq
else:
    from llm import generate_answer
    from retrieval import search_faq


def _validate_inputs(question, top_k, similarity_threshold):
    """Check the question and search settings before retrieval."""
    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question must be a non-empty string.")
    if not isinstance(top_k, int) or isinstance(top_k, bool) or top_k <= 0:
        raise ValueError("top_k must be a positive integer.")
    if isinstance(similarity_threshold, bool) or not isinstance(
        similarity_threshold, (int, float)
    ):
        raise ValueError("similarity_threshold must be a number between -1 and 1.")
    if not math.isfinite(similarity_threshold) or not -1 <= similarity_threshold <= 1:
        raise ValueError("similarity_threshold must be between -1 and 1.")


def _search_faq_safely(question, top_k):
    """Run retrieval and replace low-level errors with a safe message."""
    try:
        results = search_faq(question, top_k=top_k)
    except Exception:
        raise RuntimeError("FAQ retrieval failed; no answer was generated.") from None

    if not isinstance(results, list):
        raise RuntimeError("FAQ retrieval returned an invalid result list.")
    return results


def _get_similarity_score(result):
    """Return a finite numeric score, or None for an invalid result score."""
    if not isinstance(result, dict) or "similarity_score" not in result:
        return None
    try:
        score = float(result["similarity_score"])
    except (TypeError, ValueError):
        return None
    return score if math.isfinite(score) else None


def _filter_relevant_results(results, similarity_threshold):
    """Keep only search results that meet the configured score threshold."""
    relevant_results = []
    for result in results:
        score = _get_similarity_score(result)
        if score is None:
            continue
        if score >= similarity_threshold:
            if not isinstance(result.get("source_id"), (int, str)):
                raise RuntimeError("A retrieved FAQ has an invalid source ID.")
            if (
                not isinstance(result.get("document"), str)
                or not result["document"].strip()
            ):
                raise RuntimeError("A retrieved FAQ has no usable document text.")
            relevant_results.append(result)
    return relevant_results


def _content_words(text):
    """Return lowercase, non-stopword terms for the basic support check."""
    return {
        word
        for word in re.findall(r"[a-z0-9]+", text.lower())
        if (len(word) > 2 and word not in _STOP_WORDS)
    }


def validate_answer_grounding(answer, retrieved_docs):
    """Return (passed, message) after basic answer and source-text checks."""
    if not isinstance(answer, str) or not answer.strip():
        return False, "Generated answer is empty."

    cleaned_answer = answer.strip()
    if cleaned_answer == FALLBACK_RESPONSE:
        return True, "The model returned the required fallback response."

    source_text = " ".join(result["document"] for result in retrieved_docs)
    answer_words = _content_words(cleaned_answer)
    if not answer_words:
        return False, "Generated answer has no checkable content words."

    source_words = _content_words(source_text)
    supported_word_count = len(answer_words & source_words)
    support_ratio = supported_word_count / len(answer_words)
    if support_ratio < MIN_SUPPORTED_WORD_RATIO:
        return (
            False,
            "Too few meaningful answer words appear in the retrieved FAQ text "
            f"({support_ratio:.0%} matched; {MIN_SUPPORTED_WORD_RATIO:.0%} required).",
        )

    return (
        True,
        "Basic word-overlap check passed "
        f"({support_ratio:.0%} of meaningful answer words matched).",
    )


def _answer_from_results(question, results, similarity_threshold):
    """Apply the threshold, generate an answer, and validate its text."""
    relevant_results = _filter_relevant_results(results, similarity_threshold)
    if not relevant_results:
        print(
            "Similarity validation: no retrieved FAQ met the "
            f"{similarity_threshold:.2f} threshold."
        )
        print("Grounding validation: skipped because no relevant FAQ was found.")
        return FALLBACK_RESPONSE

    print(
        f"Similarity validation: {len(relevant_results)} retrieved FAQ(s) met "
        f"the {similarity_threshold:.2f} threshold."
    )

    try:
        answer = generate_answer(question, relevant_results)
    except Exception:
        # The LLM module already avoids exposing key details in its errors.
        raise RuntimeError("Answer generation failed; no answer was returned.") from None

    passed, validation_message = validate_answer_grounding(answer, relevant_results)
    status = "PASS" if passed else "FAIL"
    print(f"Grounding validation: {status} - {validation_message}")
    if not passed:
        return FALLBACK_RESPONSE
    return answer.strip()


def answer_question(question, top_k=3, similarity_threshold=0.50):
    """Search the FAQ data and return a relevant, basically validated answer."""
    _validate_inputs(question, top_k, similarity_threshold)
    results = _search_faq_safely(question.strip(), top_k)
    return _answer_from_results(question.strip(), results, similarity_threshold)


if __name__ == "__main__":
    test_questions = [
        "Where can I find the SMU Academic Calendar?",
        "How can I apply to SMU?",
        "What is the capital of Japan?",
        "Tell me about cricket.",
    ]

    top_k = 3
    similarity_threshold = 0.50

    for question in test_questions:
        print(f"\nUser question: {question}")
        try:
            _validate_inputs(question, top_k, similarity_threshold)
            retrieved_results = _search_faq_safely(question, top_k)
            scores = []
            for result in retrieved_results:
                score = _get_similarity_score(result)
                if score is not None:
                    scores.append(score)
            highest_score = max(scores) if scores else None
            answer = _answer_from_results(
                question, retrieved_results, similarity_threshold
            )
            print(f"Number of retrieved documents: {len(retrieved_results)}")
            if highest_score is None:
                print("Highest similarity score: unavailable")
            else:
                print(f"Highest similarity score: {highest_score:.4f}")
            print(f"Final chatbot answer: {answer}")
            print(f"Fallback response used: {answer == FALLBACK_RESPONSE}")
        except (ValueError, RuntimeError) as error:
            print(f"Retrieval/generation error: {error}")
            print("Number of retrieved documents: unavailable")
            print("Highest similarity score: unavailable")
            print("Final chatbot answer: no answer generated")
            print(f"Fallback response used: False")
