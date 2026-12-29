"""On-device question answering over one PDF. Everything stays on this computer."""
import json, math, re, sys, time, urllib.error, urllib.request
from collections import Counter
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
PDF_PATH = ROOT / "data" / "document.pdf"
OLLAMA = "http://127.0.0.1:11434"          # local server only; no cloud calls
DEFAULT_MODEL = "qwen2.5:1.5b"             # 1.5 billion parameters (limit: < 4 billion)
EMBED_MODEL = "nomic-embed-text"           # used only by --retrieval hybrid
REFUSAL = "NOT IN DOCUMENT"

SYSTEM_PROMPT = f"""You answer questions about a university curriculum document.
Use ONLY the passages given. Do not use outside knowledge.
If the passages do not contain the answer, reply with exactly: {REFUSAL}
Otherwise answer in at most 3 sentences and end with the page you used, like [p. 12]."""

STOP = set("a an and are as at be by do does for from how in is it many much of on or that the there "
           "this to what which who with".split())


def call_ollama(path, payload, timeout=600):
    req = urllib.request.Request(OLLAMA + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Ollama error: {e.read().decode(errors='ignore')}\nDid you run `ollama pull {payload.get('model')}`?")
    except urllib.error.URLError:
        sys.exit("Cannot reach Ollama. Install it from https://ollama.com/download and start it.")


def call_ps():
    """Size in MB of the models Ollama currently holds in memory."""
    try:
        with urllib.request.urlopen(OLLAMA + "/api/ps", timeout=10) as r:
            return {m["name"]: round(m["size"] / 1e6) for m in json.load(r).get("models", [])}
    except OSError:
        return {}


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [w[:-1] if len(w) > 3 and w.endswith("s") else w for w in words if w not in STOP]


def load_chunks(pdf_path, size, overlap):
    """Split each page into overlapping word windows, so every chunk has one page number."""
    if not Path(pdf_path).exists():
        sys.exit(f"Missing {pdf_path}. Put your PDF (40+ pages) there; see README step 3.")
    reader = PdfReader(str(pdf_path))
    chunks = []
    for number, page in enumerate(reader.pages, start=1):   # number = page shown by a PDF viewer
        words = (page.extract_text() or "").split()
        for start in range(0, len(words), size - overlap):
            piece = words[start:start + size]
            chunks.append({"page": number, "text": " ".join(piece)})
            if start + size >= len(words):
                break
    if not chunks:
        sys.exit("No text found in the PDF. It may be a scanned image; use a text PDF.")
    return chunks, len(reader.pages)


class BM25:
    """Classic keyword ranking (no model needed)."""
    def __init__(self, texts, k1=1.5, b=0.75):
        self.docs = [Counter(tokenize(t)) for t in texts]
        self.lens = [sum(d.values()) for d in self.docs]
        self.avg = sum(self.lens) / len(self.lens) or 1
        df = Counter(w for d in self.docs for w in d)
        n = len(self.docs)
        self.idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}
        self.k1, self.b = k1, b

    def scores(self, query):
        out = []
        for d, length in zip(self.docs, self.lens):
            s = 0.0
            for w in tokenize(query):
                if w in d:
                    tf = d[w]
                    s += self.idf[w] * tf * (self.k1 + 1) / (tf + self.k1 * (1 - self.b + self.b * length / self.avg))
            out.append(s)
        return out


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)) or 1)


class Assistant:
    def __init__(self, pdf=PDF_PATH, model=DEFAULT_MODEL, retrieval="bm25", chunk=220, overlap=40, top_k=4):
        self.model, self.retrieval, self.top_k = model, retrieval, top_k
        self.chunks, self.pages = load_chunks(pdf, chunk, overlap)
        self.bm25 = BM25([c["text"] for c in self.chunks])
        self.vectors = None
        if retrieval == "hybrid":
            texts = ["search_document: " + c["text"] for c in self.chunks]
            self.vectors = []
            for i in range(0, len(texts), 32):
                self.vectors += call_ollama("/api/embed", {"model": EMBED_MODEL, "input": texts[i:i + 32]})["embeddings"]

    def retrieve(self, question):
        def ranking(scores):
            return sorted(range(len(scores)), key=lambda i: -scores[i])
        order = ranking(self.bm25.scores(question))
        if self.vectors:
            q = call_ollama("/api/embed", {"model": EMBED_MODEL, "input": "search_query: " + question})["embeddings"][0]
            semantic = ranking([cosine(q, v) for v in self.vectors])
            fused = Counter()                      # reciprocal rank fusion of both rankings
            for ranks in (order, semantic):
                for position, idx in enumerate(ranks):
                    fused[idx] += 1 / (60 + position)
            order = [i for i, _ in fused.most_common()]
        return [self.chunks[i] for i in order[:self.top_k]]

    def ask(self, question):
        start = time.perf_counter()
        passages = self.retrieve(question)
        context = "\n\n".join(f"[p. {p['page']}] {p['text']}" for p in passages)
        reply = call_ollama("/api/chat", {
            "model": self.model, "stream": False,
            "options": {"temperature": 0, "seed": 42, "num_ctx": 4096, "num_predict": 200},
            "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                         {"role": "user", "content": f"Passages:\n{context}\n\nQuestion: {question}"}]})
        answer = reply["message"]["content"].strip()
        return {"answer": answer, "passages": passages, "seconds": time.perf_counter() - start}


def add_common_args(parser):
    parser.add_argument("--pdf", default=str(PDF_PATH))
    parser.add_argument("--model", default=DEFAULT_MODEL)
    parser.add_argument("--retrieval", choices=["bm25", "hybrid"], default="bm25")
    parser.add_argument("--chunk", type=int, default=220, help="words per chunk")


def from_args(args):
    return Assistant(args.pdf, args.model, args.retrieval, args.chunk)
