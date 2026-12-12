# CampusMind

**Think Smart. Explore Campus.**  
Your AI-powered university knowledge assistant.

CampusMind is a retrieval-augmented generation (RAG) chatbot for questions about Saint Mary's University (SMU). It retrieves relevant FAQ records, checks their similarity against the question, and uses the retrieved content as context for answer generation.

## Project objective

Provide a simple conversational way to find information in the included SMU FAQ dataset. CampusMind is limited to the information in that dataset; it is not a live source for current university policies, dates, or general knowledge.

## Technologies

- Python
- Pandas for loading and preprocessing FAQ data
- Sentence Transformers with `sentence-transformers/all-MiniLM-L6-v2` for normalized text embeddings
- NumPy for embedding arrays
- FAISS CPU with an inner-product index for vector retrieval
- Groq chat completions for answer generation
- python-dotenv for local environment configuration
- Streamlit for the web interface

The Python standard library is also used for file paths, JSON, environment access, and validation.

## Dataset

The project dataset contains **250 SMU FAQ records** with two columns: `question` and `answer`. The original CSV is `data/faq_data_cleaned.csv`. Preprocessing writes a cleaned copy to `outputs/faq_data_processed.csv`; the original CSV is left unchanged.

Some source content is time-sensitive. For example, the residence FAQ contains a 2024-25 opening date and the scholarship FAQ lists March 1 without confirming that it remains current. Check current university sources before relying on dated information.

## RAG architecture and workflow

1. `src/data_loader.py` loads the original CSV and reports basic dataset details.
2. `src/preprocess.py` trims question and answer text, normalizes repeated whitespace, reports missing or duplicate data, and saves the processed CSV.
3. `src/document_preparation.py` formats each FAQ row as one question-and-answer document, associates it with its row index as a source ID, and displays sample documents. It does not save a separate document file.
4. `src/embeddings.py` reads the processed CSV, creates one document and source ID per row, generates normalized embeddings with Sentence Transformers, and saves the vectors and matching document metadata.
5. `src/vector_store.py` validates those files and creates a FAISS `IndexFlatIP` index in `vector_store/faq_index.faiss`.
6. At chat time, `src/retrieval.py` embeds the question and returns the nearest FAQ documents with source IDs and similarity scores.
7. `src/grounding.py` uses the existing 0.50 similarity threshold. If no retrieved FAQ reaches the threshold, it returns the fallback without calling Groq. Otherwise, it passes qualifying FAQ records to `src/llm.py`.
8. The LLM prompt instructs Groq to answer only from the supplied FAQ context. A basic lexical word-overlap check is also applied to generated answers.
9. `app.py` provides the CampusMind Streamlit chat interface and calls the existing grounding function.

The exact fallback response is:

> I could not find this information in the provided dataset.

## Project structure

```text
CampusMind/
|-- .env                         # Local Groq settings; do not commit
|-- .gitignore
|-- .streamlit/
|   `-- config.toml              # Streamlit dark theme
|-- app.py                       # Streamlit interface
|-- data/
|   `-- faq_data_cleaned.csv     # Original 250-row FAQ dataset
|-- outputs/
|   |-- faq_data_processed.csv
|   |-- faq_embeddings.npy
|   |-- document_metadata.json
|   |-- evaluation_run.txt
|   `-- test_report.md
|-- src/
|   |-- data_loader.py
|   |-- preprocess.py
|   |-- document_preparation.py
|   |-- embeddings.py
|   |-- vector_store.py
|   |-- retrieval.py
|   |-- llm.py
|   `-- grounding.py
|-- tests/
|   `-- evaluate_rag.py
|-- vector_store/
|   `-- faq_index.faiss
|-- README.md
`-- requirements.txt
```

The `.venv/` directory is a local Python virtual environment and is not part of the application source.

## Windows setup

Open PowerShell in the project root. Create a virtual environment and install the listed dependencies:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Python 3.11 is used by the current project environment. The commands use the virtual environment's Python directly, so activation is optional.

If the generated data artifacts are absent, run the preparation stages in order:

```powershell
.\.venv\Scripts\python.exe src\data_loader.py
.\.venv\Scripts\python.exe src\preprocess.py
.\.venv\Scripts\python.exe src\document_preparation.py
.\.venv\Scripts\python.exe src\embeddings.py
.\.venv\Scripts\python.exe src\vector_store.py
```

The embedding stage downloads or loads the Sentence Transformer model. The completed chatbot also requires the generated processed CSV, metadata, embeddings, and FAISS index.

## Configure Groq

Create or edit the `.env` file in the project root. Use this format and replace the placeholder locally with your own key:

```dotenv
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai/gpt-oss-120b
```

Do not paste a real key into source code or commit `.env`. The project `.gitignore` includes `.env` and `.venv/`. The LLM module reads these settings with python-dotenv; if `GROQ_MODEL` is missing, it defaults to `openai/gpt-oss-120b`.

## Run CampusMind

From the project root, start Streamlit with:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Streamlit prints a local URL to open in a browser. Ask questions about the SMU FAQ dataset in the chat interface.

## Run the evaluation

Run the 10-case evaluation from the project root:

```powershell
.\.venv\Scripts\python.exe tests\evaluate_rag.py
```

The script reports retrieved source IDs and similarity scores, generated answers, exact-fallback checks, per-case statuses, and a summary. It calls the RAG answer pipeline and therefore requires the local FAISS artifacts and Groq configuration for cases that reach answer generation.

## Grounding and fallback behavior

The existing grounding function retrieves up to three FAQ documents and uses a 0.50 similarity threshold. It returns the exact fallback above when no retrieved result meets that threshold. Otherwise, it sends the retrieved FAQ context to Groq with instructions to avoid outside knowledge and unsupported facts.

Generated answers are subject to a simple word-overlap check against retrieved FAQ text. This is only a lightweight heuristic: matching words do not prove that every claim is supported, and valid paraphrases may not share the same words. Manual source verification remains necessary.

## Evaluation results

The saved 10-test evaluation summary is:

| Status | Count |
|---|---:|
| PASS | 3 |
| FAIL | 0 |
| REVIEW REQUIRED | 7 |
| **Total** | **10** |

The three out-of-dataset questions returned the exact fallback. The seven in-dataset answers retrieved FAQ candidates but require manual verification. The transfer answer includes an enrollment claim that is not explicit in the retrieved source. The residence opening date is for 2024-25, and the current validity of the March 1 scholarship assessment date is unverified. The evaluation is a small sample and does not establish overall accuracy.

## Known limitations

- Answers can only reflect the supplied FAQ data and may not contain current university information.
- Similarity scores indicate retrieval closeness, not factual correctness.
- The word-overlap check does not guarantee semantic grounding or prevent all hallucinations.
- Factual and paraphrased answers need manual review against their source FAQs.
- Some dataset dates may be outdated or their current validity may be unknown.
- Ten test cases are not sufficient to establish general accuracy or guarantee zero hallucinations.
