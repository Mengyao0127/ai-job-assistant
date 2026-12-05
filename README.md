# AI Job Search Assistant

A Python pipeline that reads a job description, pulls out its individual requirements, and checks each one against a list of resume points. For every requirement it reports MATCH or GAP with a short reason. I built it to learn how LLM APIs, text embeddings and retrieval fit together.

## How it works

```
job description (raw text)
        |
        v
1. Gemini extracts the requirements, one short phrase per line
        |
        v
2. sentence-transformers (all-MiniLM-L6-v2) embeds each requirement and each resume point
        |
        v
3. for each requirement, retrieve the resume point with the highest cosine similarity
        |
        v
4. Gemini judges that requirement against the retrieved evidence: MATCH or GAP, with a reason
```

## Why retrieval plus an LLM judge

The first version used embeddings alone: if the best similarity score for a requirement was below 0.4, it was flagged as a gap (see match_detailed.py). Testing it on job description text showed false negatives. "AWS or GCP" scored 0.342 and was marked as a gap even though the resume included AWS work, because the wording was too different for the embedding model.

The current pipeline keeps embeddings for what they do well, which is finding the most relevant piece of evidence, and lets the LLM make the final decision. With this change, "AWS or GCP" and "Python" are now correctly marked as matches.

A second lesson came from the extraction prompt. Vague instructions made the model return markdown with headers and bullets, which broke parsing. The prompt now asks for one plain requirement per line with no extra text.

## Files

| File | Purpose |
| --- | --- |
| pipeline.py | The full pipeline: extract, embed, retrieve, judge |
| extract_jd.py | Requirement extraction on its own, used to tune the prompt |
| match_detailed.py | Earlier version: per-requirement matching with an embedding threshold |
| match_score.py | First experiment: one similarity score for a whole job description against a whole resume section |
| embedding_demo.py | Shows how sentences become vectors and how cosine similarity compares them |
| test_llm.py | Checks that the Gemini API key and SDK work |
| list_models.py | Lists the Gemini models available to the API key |

## Setup

Requires Python 3 and a free Gemini API key from Google AI Studio.

```bash
pip install google-genai sentence-transformers
export GEMINI_API_KEY=your_key_here
python pipeline.py
```

The key is read from the GEMINI_API_KEY environment variable and is never written into the code. The .gitignore excludes .env files and virtual environments.

The first run downloads the all-MiniLM-L6-v2 embedding model.

## Output format

For each extracted requirement, pipeline.py prints the requirement, the retrieved evidence and the verdict:

```
[requirement extracted from the job description]
   evidence: resume point with the highest similarity
   verdict: MATCH - short reason   (or GAP - short reason)
```

## Current limitations

- The job description and the resume points are hardcoded sample data in pipeline.py. The resume points are placeholders for testing, not a real resume.
- The pipeline makes one LLM call per requirement, so a long job description is slow and can hit rate limits or temporary 503 errors.
- Results are printed to the terminal and not stored anywhere.
- There are no automated tests yet.

## Roadmap

- Load a real resume from a file instead of hardcoded points
- Judge all requirements in a single batched LLM call
- Store parsed job descriptions, resumes and results in MongoDB
- Expose the pipeline as an API (FastAPI) and as MCP tools
- Add a small React and TypeScript frontend
