"""Run the 25 test questions and save answers, scores, time and memory.
   python evaluate.py --name before
   python evaluate.py --name after --retrieval hybrid"""
import argparse, csv, json, platform, re, threading, time

import psutil

import rag

EVAL = rag.ROOT / "eval"


class PeakMemory(threading.Thread):
    """Samples RAM of the Ollama processes plus this script, keeps the highest value."""
    def __init__(self):
        super().__init__(daemon=True)
        self.peak, self.running = 0, True

    def sample(self):
        me, total = psutil.Process().pid, 0
        for p in psutil.process_iter(["pid", "name", "memory_info"]):
            name = (p.info["name"] or "").lower()
            if p.info["pid"] == me or "ollama" in name or "llama-server" in name:
                if p.info["memory_info"]:
                    total += p.info["memory_info"].rss
        self.peak = max(self.peak, total)

    def run(self):
        while self.running:
            self.sample()
            time.sleep(0.5)


def auto_verdict(row, answer):
    """First-pass score. A human must confirm it (column human_verdict)."""
    refused = rag.REFUSAL in answer.upper()
    if row["type"] == "unanswerable":
        return "correct_refusal" if refused else "made_up"
    if refused:
        return "wrong_refusal"
    text = re.sub(r"\[p\.[^\]]*\]", " ", answer.lower())      # page tags must not count as answers
    # expected: every ';' group must appear; '|' separates accepted spellings
    ok = all(any(re.search(r"(?<![a-z0-9])" + re.escape(alt.strip().lower()) + r"(?![a-z0-9])", text)
                 for alt in group.split("|")) for group in row["expected"].split(";"))
    return "correct" if ok else "wrong"


def load_questions():
    with open(EVAL / "questions.csv", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    unfinished = [r["id"] for r in rows if not r["question"].strip()
                  or (r["type"] != "unanswerable" and not r["expected"].strip())]
    if unfinished:
        raise SystemExit(f"Fill in question/expected in eval/questions.csv for: {', '.join(unfinished)}")
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True, help="label for this run, e.g. before")
    rag.add_common_args(parser)
    args = parser.parse_args()

    rows = load_questions()
    memory = PeakMemory()
    memory.start()
    bot = rag.from_args(args)
    bot.ask("Warm up.")                       # load the model so timing is fair
    results = []
    for row in rows:
        r = bot.ask(row["question"])
        pages = [p["page"] for p in r["passages"]]
        gold = [int(x) for x in re.findall(r"\d+", row["gold_page"])]
        results.append({**row, "answer": r["answer"], "retrieved_pages": " ".join(map(str, pages)),
                        "right_page_found": ("yes" if set(gold) & set(pages) else "no") if gold else "",
                        "seconds": f"{r['seconds']:.2f}", "auto_verdict": auto_verdict(row, r["answer"]),
                        "human_verdict": ""})
        print(f"{row['id']:>3} {results[-1]['auto_verdict']:<16} {results[-1]['seconds']}s  {row['question'][:60]}")
    memory.sample()
    memory.running = False
    loaded = rag.call_ps()
    with open(EVAL / f"results_{args.name}.csv", "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    meta = {"model": args.model, "retrieval": args.retrieval, "chunk_words": args.chunk,
            "peak_ram_mb": round(memory.peak / 1e6), "model_loaded_mb": loaded,
            "laptop": f"{platform.system()} {platform.machine()}, {psutil.virtual_memory().total / 1e9:.0f} GB RAM",
            "date": time.strftime("%Y-%m-%d %H:%M")}
    (EVAL / f"results_{args.name}.json").write_text(json.dumps(meta, indent=2))
    print(f"\nSaved eval/results_{args.name}.csv. Now check every answer, fill human_verdict, then run report.py")


if __name__ == "__main__":
    main()
