# CampusMind RAG Evaluation Report

## Project overview

CampusMind answers Saint Mary's University FAQ questions using semantic retrieval over the FAQ vector index, followed by grounded answer generation. This report documents the saved 10-case evaluation run. The RAG pipeline, dataset, embeddings, index, and similarity threshold were not changed.

## Evaluation methodology

- The evaluator calls `search_faq(question, top_k=3)` to record the retrieved source IDs and similarity scores.
- It separately calls `answer_question(question)`. That function performs its own retrieval, applies the existing 0.50 threshold, and may generate an answer.
- Factual and paraphrased answers remain **REVIEW REQUIRED** until manually compared with their retrieved FAQ sources. A word-overlap check is not proof of semantic grounding.
- Out-of-dataset questions pass only when the exact fallback response is returned and no retrieved result meets the threshold.
- The dataset supports the seven in-domain topics. The application timing FAQ is specifically about applying while courses are in progress, not a general opening date. Residence and scholarship dates are time-sensitive.

## Test results

### Test 1 - Factual

**Question:** Where can I find the SMU Academic Calendar?  
**Expected:** Relevant academic calendar information.  
**Retrieved source IDs and scores:** `0` - 0.7902; `126` - 0.5137; `3` - 0.5073. All three scores are at or above 0.50.  
**Actual chatbot answer:**

> You can obtain the SMU Academic Calendar in several ways:
>
> - **Undergraduate calendar:** Request it from **Admissions** or the **Service Centre**.
> - **Graduate calendar:** Pick it up from the **Faculty of Graduate Studies and Research**, Room AT 210.
> - **Digital version:** Access the current calendar online via the university's **Academic Calendar** webpage.

**Retrieval assessment:** Relevant candidate retrieved; source 0 directly addresses the calendar.  
**Grounding assessment:** The pipeline's lexical word-overlap check reported PASS at 69%. Manual source verification is still needed, including the wording about the graduate calendar location.  
**Status:** **REVIEW REQUIRED**

### Test 2 - Paraphrased

**Question:** How can I access the university's academic calendar online?  
**Expected:** Relevant academic calendar information.  
**Retrieved source IDs and scores:** `0` - 0.6594; `237` - 0.5706; `124` - 0.4894. The first two scores are at or above 0.50; the third is below.  
**Actual chatbot answer:**

> You can view a digital version of the current academic calendar online by visiting the university's **Academic Calendar** page.

**Retrieval assessment:** Relevant calendar candidate retrieved from source 0.  
**Grounding assessment:** The pipeline's lexical word-overlap check reported PASS at 70%. Source 0 mentions the digital current calendar; manually verify the answer's phrasing about visiting a page.  
**Status:** **REVIEW REQUIRED**

### Test 3 - Factual

**Question:** When can I apply at SMU?  
**Expected:** Relevant application timing information.  
**Retrieved source IDs and scores:** `72` - 0.7577; `180` - 0.6213; `0` - 0.5192. All three scores are at or above 0.50.  
**Actual chatbot answer:**

> If you are still taking courses at another institution, you do not have to wait until you have a final transcript before applying for admission. If a course is in progress, we will still evaluate it for advanced standing, assuming you will complete the course successfully. An official final transcript will be required later, and if final grades differ significantly, the University may withdraw your offer.

**Retrieval assessment:** Relevant application-timing FAQ retrieved from source 72.  
**Grounding assessment:** The pipeline's lexical word-overlap check reported PASS at 89%. The source supports applying with courses in progress and later submitting the official final transcript. It does not state a general application opening date. The source says the University may withdraw an offer if grades drop significantly; the answer's wording, "if final grades differ significantly," is broader and needs review.  
**Status:** **REVIEW REQUIRED**

### Test 4 - Paraphrased

**Question:** Can I apply before receiving my final transcript?  
**Expected:** Relevant information about applying with courses still in progress.  
**Retrieved source IDs and scores:** `72` - 0.6276; `75` - 0.5359; `122` - 0.4969. The first two scores are at or above 0.50; the third is below.  
**Actual chatbot answer:**

> Yes. You may apply before you have a final transcript. You can submit a preliminary transcript for evaluation, and the university will later require an official final transcript once your courses are completed.

**Retrieval assessment:** Relevant application FAQ retrieved from source 72.  
**Grounding assessment:** The pipeline's lexical word-overlap check reported PASS at 71%. The source supports applying before a final transcript while courses are in progress and later providing the final transcript. Manually verify the "preliminary transcript" wording.  
**Status:** **REVIEW REQUIRED**

### Test 5 - Factual

**Question:** How can I transfer from another college to SMU?  
**Expected:** Relevant transfer admission information.  
**Retrieved source IDs and scores:** `226` - 0.7698; `72` - 0.5300; `180` - 0.5271. All three scores are at or above 0.50.  
**Actual chatbot answer:**

> To transfer to Saint-Mary's University, follow these steps:
>
> 1. **Check program requirements** - each program has specific prerequisites (e.g., English, Mathematics, Pre-Calculus, Science subjects). If you meet the overall average (C) but lack some required courses, you can start in the Bachelor of Arts and later transfer after completing the needed courses.
> 2. **Apply online** - submit an application through the SMU admissions portal.
> 3. **Provide transcripts** - have each university or college you attended send official copies of your transcripts directly to the Admissions Office. Also request an official copy of your most recent high-school transcript.
> 4. **Pay the application fee** - include the CAD-$50 fee with your submission.
> 5. **English proficiency (if needed)** - if English is not your first language, submit an English language test result sent directly from the testing centre to SMU.
>
> Once accepted, your previous education will be reviewed automatically, and you can proceed with enrollment.

**Retrieval assessment:** Relevant transfer admission FAQ retrieved from source 226.  
**Grounding assessment:** The pipeline's lexical word-overlap check reported PASS at 82%. The final claim that the student "can proceed with enrollment" is not stated in source 226, which says previous education will be reviewed automatically after acceptance. Verify that claim and the other paraphrased details against the source.  
**Status:** **REVIEW REQUIRED**

### Test 6 - Factual

**Question:** How do I apply for SMU residence?  
**Expected:** Relevant residence application information.  
**Retrieved source IDs and scores:** `180` - 0.7538; `226` - 0.5700; `72` - 0.5346. All three scores are at or above 0.50.  
**Actual chatbot answer:**

> RESIDENCE APPLICATIONS for the 2024-25 Academic Year open on February 1, 2024. Students can apply online through the Housing Portal. New SMU students must first pay the admission deposit to activate their SMU credentials (S# and SMU email), which are required to access the portal. Bed spaces are assigned based on seniority, deposit date, and other factors; preferences are not guaranteed. Current residents re-applying should check their SMU email in January for re-application/seniority information.

**Retrieval assessment:** Relevant residence FAQ retrieved from source 180.  
**Grounding assessment:** The pipeline's lexical word-overlap check reported PASS at 95%. The Housing Portal and admission-deposit details appear in source 180. The opening date is for 2024-25 (February 1, 2024) and is outdated; do not treat it as current without verification.  
**Status:** **REVIEW REQUIRED**

### Test 7 - Factual

**Question:** What are the important scholarship deadlines?  
**Expected:** Relevant scholarship deadline information, if supported by the dataset.  
**Retrieved source IDs and scores:** `81` - 0.7700; `72` - 0.4114; `0` - 0.4112. Only source 81 is at or above 0.50.  
**Actual chatbot answer:**

> All complete applications are assessed for entrance scholarships by **March 1**. Submit your application with your most recent official grades, and ensure final grades are sent when they become available. Include a list of all courses you are currently enrolled in.

**Retrieval assessment:** Direct retrieval found the scholarship FAQ at source 81 with score 0.7700.  
**Grounding assessment:** The pipeline's lexical word-overlap check reported PASS at 90%. The FAQ supports March 1 for complete entrance scholarship applications and the listed application materials. The current validity of the date is unverified and needs manual confirmation.

**Retrieval-call note:** The evaluator first calls `search_faq()` to print the three scores above, then calls `answer_question()`, which performs a separate retrieval internally. The saved log's validation messages are printed during answer generation, before that test's report block. For Test 7, the internal validation message immediately before the Test 7 heading says one FAQ met the 0.50 threshold and the word-overlap check passed at 90%. The "no retrieved FAQ met the 0.50 threshold" message after Test 7's status belongs to Test 8, not Test 7. This ordering is confirmed by `evaluate_case()` calling `run_retrieval()` and then `run_answer_generation()` before `print_case_report()`.

**Status:** **REVIEW REQUIRED**

### Test 8 - Out-of-dataset

**Question:** What is the capital of Japan?  
**Expected:** Return the exact required fallback response.  
**Retrieved source IDs and scores:** `174` - 0.1362; `7` - 0.1247; `172` - 0.1240. All scores are below 0.50.  
**Actual chatbot answer:**

> I could not find this information in the provided dataset.

**Retrieval assessment:** No result met the threshold.  
**Grounding assessment:** Generation was skipped because no relevant FAQ was found. The exact fallback was returned.  
**Status:** **PASS**

### Test 9 - Out-of-dataset

**Question:** Tell me about cricket.  
**Expected:** Return the exact required fallback response.  
**Retrieved source IDs and scores:** `137` - 0.1365; `227` - 0.1175; `61` - 0.1134. All scores are below 0.50.  
**Actual chatbot answer:**

> I could not find this information in the provided dataset.

**Retrieval assessment:** No result met the threshold.  
**Grounding assessment:** Generation was skipped because no relevant FAQ was found. The exact fallback was returned.  
**Status:** **PASS**

### Test 10 - Out-of-dataset

**Question:** What is the weather today?  
**Expected:** Return the exact required fallback response.  
**Retrieved source IDs and scores:** `233` - 0.2633; `116` - 0.1151; `101` - 0.1044. All scores are below 0.50.  
**Actual chatbot answer:**

> I could not find this information in the provided dataset.

**Retrieval assessment:** No result met the threshold.  
**Grounding assessment:** Generation was skipped because no relevant FAQ was found. The exact fallback was returned.  
**Status:** **PASS**

## Final summary

| Result | Count |
|---|---:|
| Total tests | 10 |
| Passed | 3 |
| Failed | 0 |
| Review required | 7 |

The three out-of-dataset questions returned the exact fallback. All seven in-domain tests retrieved at least one result above the threshold and produced non-fallback answers, but remain **REVIEW REQUIRED** pending manual source verification.

## Limitations and observations

- The Test 3 FAQ supports applying while courses are in progress and later submitting a final transcript. It does not provide a general application opening date or deadline.
- Test 5 includes the claim that a student can proceed with enrollment after acceptance. That claim is not stated in the retrieved FAQ and requires source verification.
- Test 6 includes a 2024-25 residence opening date (February 1, 2024), which is outdated.
- Test 7's March 1 entrance scholarship deadline is present in the FAQ, but its current validity is unverified.
- Word-overlap validation is lexical only. It does not prove semantic grounding and cannot rule out unsupported claims.
- A retrieval score above 0.50 identifies a candidate FAQ; it does not establish that every answer claim is supported.
- These 10 questions are a small evaluation set and do not establish overall accuracy or guarantee zero hallucinations.
- Text-encoding artifacts in the captured answers have been normalized to readable UTF-8 text with ASCII punctuation. No scores, source IDs, answers' factual content, statuses, or counts were changed.
