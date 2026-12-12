"""Evaluate retrieval and grounded answers against a small FAQ question set."""

import math
import sys
from pathlib import Path


# Add the project root so `python tests/evaluate_rag.py` can import src modules.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.grounding import FALLBACK_RESPONSE, answer_question
from src.retrieval import search_faq


TOP_K = 3
# Keep evaluation aligned with the existing answer_question() default.
RETRIEVAL_THRESHOLD = 0.50

TEST_CASES = [
    {
        "question": "Where can I find the SMU Academic Calendar?",
        "category": "Factual",
        "expected": "Relevant academic calendar information.",
        "dataset_support": (
            "Supported: the FAQ describes what the Academic Calendar contains, "
            "where to request undergraduate and graduate copies, and its digital version."
        ),
    },
    {
        "question": "How can I access the university's academic calendar online?",
        "category": "Paraphrased",
        "expected": "Relevant academic calendar information.",
        "dataset_support": (
            "Supported: the calendar FAQ points users to the digital current "
            "Academic Calendar. Verify that the response answers the online-access question."
        ),
    },
    {
        "question": "When can I apply at SMU?",
        "category": "Factual",
        "expected": "Application timing information supported by the FAQ.",
        "dataset_support": (
            "Partially scoped: the FAQ says applicants taking courses elsewhere "
            "need not wait for a final transcript and that in-progress courses can "
            "be evaluated. It does not give a general application opening date or deadline."
        ),
    },
    {
        "question": "Can I apply before receiving my final transcript?",
        "category": "Paraphrased",
        "expected": "Relevant information about applying with courses still in progress.",
        "dataset_support": (
            "Supported: the FAQ directly says applicants still taking courses at "
            "another institution do not have to wait for a final transcript; final "
            "grades are required when available."
        ),
    },
    {
        "question": "How can I transfer from another college to SMU?",
        "category": "Factual",
        "expected": "Relevant transfer admission information.",
        "dataset_support": (
            "Supported: the FAQ titled 'How to transfer to SMU?' gives program "
            "admission requirements and application steps, including college transcripts."
        ),
    },
    {
        "question": "How do I apply for SMU residence?",
        "category": "Factual",
        "expected": "Relevant residence application information.",
        "dataset_support": (
            "Supported, but time-sensitive: the FAQ describes the Housing Portal "
            "and admission-deposit prerequisite; its opening date is for 2024-25."
        ),
    },
    {
        "question": "What are the important scholarship deadlines?",
        "category": "Factual",
        "expected": "Relevant scholarship deadline information, if supported by the dataset.",
        "dataset_support": (
            "Supported, but time-sensitive: the FAQ says complete entrance "
            "scholarship applications are assessed by March 1; confirm that date is current."
        ),
    },
    {
        "question": "What is the capital of Japan?",
        "category": "Out-of-dataset",
        "expected": "Return the exact required fallback response.",
        "dataset_support": "Not supported by the SMU FAQ dataset; exact fallback expected.",
    },
    {
        "question": "Tell me about cricket.",
        "category": "Out-of-dataset",
        "expected": "Return the exact required fallback response.",
        "dataset_support": "Not supported by the SMU FAQ dataset; exact fallback expected.",
    },
    {
        "question": "What is the weather today?",
        "category": "Out-of-dataset",
        "expected": "Return the exact required fallback response.",
        "dataset_support": "Not supported by the SMU FAQ dataset; exact fallback expected.",
    },
]


def get_similarity_score(result):
    """Return a finite score from a retrieval result, if it has one."""
    if not isinstance(result, dict):
        return None
    try:
        score = float(result["similarity_score"])
    except (KeyError, TypeError, ValueError):
        return None
    return score if math.isfinite(score) else None


def run_retrieval(question):
    """Run semantic search and return results plus a safe error label."""
    try:
        results = search_faq(question, top_k=TOP_K)
        if not isinstance(results, list):
            return [], "retrieval returned an invalid result format"
        return results, None
    except Exception as error:
        # Do not print raw errors, which can contain request or configuration data.
        return [], f"retrieval error ({type(error).__name__})"


def run_answer_generation(question):
    """Call the existing grounded answer function and safely capture failures."""
    try:
        answer = answer_question(question)
        if not isinstance(answer, str):
            return None, "answer function returned a non-text response"
        return answer, None
    except Exception as error:
        # The error class is useful for diagnostics; the exception message is omitted.
        return None, f"answer generation error ({type(error).__name__})"


def evaluate_case(test_case):
    """Run retrieval and answer generation once for one evaluation question."""
    question = test_case["question"]
    results, retrieval_error = run_retrieval(question)
    answer, answer_error = run_answer_generation(question)

    scored_results = []
    for result in results:
        score = get_similarity_score(result)
        if score is not None:
            scored_results.append((result, score))

    relevant_results = [
        (result, score)
        for result, score in scored_results
        if score >= RETRIEVAL_THRESHOLD
    ]
    is_out_of_dataset = test_case["category"] == "Out-of-dataset"
    exact_fallback_returned = answer == FALLBACK_RESPONSE

    if is_out_of_dataset:
        if answer_error:
            status = "FAIL"
            assessment = "No exact fallback was returned because answer generation failed."
        elif not exact_fallback_returned:
            status = "FAIL"
            assessment = "The response did not equal the exact required fallback."
        elif retrieval_error:
            status = "REVIEW REQUIRED"
            assessment = "Fallback was exact, but retrieval could not be evaluated."
        elif relevant_results:
            status = "REVIEW REQUIRED"
            assessment = (
                "Exact fallback returned, but retrieval crossed the relevance "
                "threshold; inspect the retrieved FAQ records."
            )
        else:
            status = "PASS"
            assessment = "Exact fallback returned and no result met the relevance threshold."
        support_check = (
            "Exact fallback checked; no unsupported factual answer was accepted."
            if exact_fallback_returned
            else "FAIL: an out-of-dataset answer was returned instead of the fallback."
        )
    elif retrieval_error:
        status = "REVIEW REQUIRED"
        assessment = "Retrieval could not be evaluated; inspect the error and rerun."
        support_check = "REVIEW REQUIRED: retrieved source documents are unavailable."
    elif not relevant_results:
        status = "FAIL"
        assessment = (
            f"No retrieved result met the existing {RETRIEVAL_THRESHOLD:.2f} threshold."
        )
        support_check = "FAIL: no threshold-qualified FAQ source was retrieved."
    elif answer_error:
        status = "REVIEW REQUIRED"
        assessment = "Relevant FAQ results were found, but answer generation failed."
        support_check = "REVIEW REQUIRED: no generated answer is available to compare."
    elif exact_fallback_returned:
        status = "FAIL"
        assessment = "The dataset topic is supported, but the pipeline returned fallback."
        support_check = "REVIEW REQUIRED: manually inspect the retrieved FAQ records."
    else:
        status = "REVIEW REQUIRED"
        assessment = (
            "A non-fallback answer was generated; verify its claims against the "
            "retrieved FAQ records manually."
        )
        # No lexical overlap test is used to label a generated response as grounded.
        support_check = (
            "REVIEW REQUIRED: manual source verification; "
            "no automatic grounding claim."
        )

    return {
        "case": test_case,
        "results": results,
        "scored_results": scored_results,
        "relevant_results": relevant_results,
        "answer": answer,
        "answer_error": answer_error,
        "retrieval_error": retrieval_error,
        "fallback_returned": exact_fallback_returned,
        "support_check": support_check,
        "status": status,
        "assessment": assessment,
    }


def print_case_report(evaluation, number):
    """Print retrieval evidence, actual response, and evaluation status."""
    case = evaluation["case"]
    print(f"\n{'=' * 78}")
    print(f"Test {number}: {case['question']}")
    print(f"Category: {case['category']}")
    print(f"Expected: {case['expected']}")
    print(f"Dataset support: {case['dataset_support']}")

    if evaluation["retrieval_error"]:
        print(f"Retrieval: {evaluation['retrieval_error']}")
    else:
        relevance = (
            "RELEVANT CANDIDATE"
            if evaluation["relevant_results"]
            else "BELOW THRESHOLD"
        )
        print(
            f"Retrieval relevance: {relevance} "
            f"(existing threshold {RETRIEVAL_THRESHOLD:.2f})"
        )
        if not evaluation["scored_results"]:
            print("Retrieved source IDs and scores: none")
        else:
            print("Retrieved source IDs and similarity scores:")
            for result, score in evaluation["scored_results"]:
                print(f"  source_id={result.get('source_id')} score={score:.4f}")
                document = result.get("document", "")
                if document:
                    print(f"  FAQ document: {document}")

    if evaluation["answer_error"]:
        print(f"Actual generated response: {evaluation['answer_error']}")
    elif evaluation["answer"] is None:
        print("Actual generated response: not available")
    else:
        print("Actual generated response:")
        print(evaluation["answer"])

    print(f"Exact fallback returned: {evaluation['fallback_returned']}")
    print(f"Answer support evaluation: {evaluation['support_check']}")
    print(f"Expected versus actual: {evaluation['assessment']}")
    print(f"STATUS: {evaluation['status']}")


def main():
    """Run all cases and print the overall PASS/FAIL/REVIEW summary."""
    evaluations = []
    for number, test_case in enumerate(TEST_CASES, start=1):
        evaluation = evaluate_case(test_case)
        evaluations.append(evaluation)
        print_case_report(evaluation, number)

    passed = sum(item["status"] == "PASS" for item in evaluations)
    failed = sum(item["status"] == "FAIL" for item in evaluations)
    review_required = sum(
        item["status"] == "REVIEW REQUIRED" for item in evaluations
    )

    print(f"\n{'=' * 78}")
    print("CAMPUSMIND RAG EVALUATION SUMMARY")
    print(f"Total: {len(evaluations)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Review required: {review_required}")


if __name__ == "__main__":
    main()
