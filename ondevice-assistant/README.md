# On-device document assistant

Ask questions about a curriculum PDF. A small open-source model (`qwen2.5:1.5b`, 1.5 billion parameters)
runs on your laptop through Ollama. No API key, no cloud. Every answer shows the page and passage used.

## Run it (about 10 minutes, mostly download time)

Needs: Python 3.10+, 8 GB RAM recommended, about 1.5 GB of downloads.

1. Install Ollama from https://ollama.com/download and start it.
2. Download the models:
   ```
   ollama pull qwen2.5:1.5b
   ollama pull nomic-embed-text
   ```
3. Put the PDF at `data/document.pdf`. Used here: AICTE Model Curriculum, B.Tech CSE (AI & Data Science),
   https://aicte.gov.in/sites/default/files/CS%20(AIDS).pdf
4. In this folder:
   ```
   python -m venv .venv
   .venv\Scripts\activate          # Windows
   source .venv/bin/activate       # macOS / Linux
   pip install -r requirements.txt
   python app.py
   ```
5. Open http://127.0.0.1:8000. Terminal version: `python ask.py "your question"`.

Better search (the "after" setting): `python app.py --retrieval hybrid`

6. Demo and pitch video: https://youtu.be/gExeKzlnrFU

## How it works

PDF → text per page → chunks of 220 words that remember their page → the 4 best chunks are found
(keyword search BM25, or BM25 plus embeddings) → the model answers from those chunks only, or says
`NOT IN DOCUMENT`.

Page numbers are the PDF viewer's page numbers, which can differ from the number printed on the page.

## Measure

```
python evaluate.py --name before
python evaluate.py --name after --retrieval hybrid
# open both eval/results_*.csv, check every answer, fill human_verdict
python report.py before after      # writes eval/RESULTS.md
```

## Limits

- Text PDFs only (no scanned pages). Tables can lose their layout when text is extracted.
- A small model can misread a passage, so check the passage shown under the answer.
- The web page is for one user on one computer.

## Other deliverables

- `universities/university_scores.xlsx` and `universities/METHOD.md`
- `docs/PITCH_SCRIPT.md`, `docs/ONE_PAGE_NOTE.md`
