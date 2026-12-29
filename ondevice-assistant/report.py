"""Build the before/after table:  python report.py before after"""
import csv, json, sys

from evaluate import EVAL

VALID = {"correct", "correct_refusal", "wrong", "wrong_refusal", "made_up"}


def summarise(name):
    with open(EVAL / f"results_{name}.csv", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    meta = json.loads((EVAL / f"results_{name}.json").read_text())
    verdicts, checked = [], 0
    for r in rows:
        human = r["human_verdict"].strip().lower()
        if human and human not in VALID:
            sys.exit(f"Question {r['id']}: human_verdict must be one of {sorted(VALID)}")
        checked += bool(human)
        verdicts.append(human or r["auto_verdict"])
    n = len(rows)
    good = sum(v.startswith("correct") for v in verdicts)

    def by_type(kind):
        group = [v for r, v in zip(rows, verdicts) if r["type"] == kind]
        return f"{sum(v.startswith('correct') for v in group)}/{len(group)}"

    paged = [r for r in rows if r["right_page_found"]]
    return {
        "Model": meta["model"], "Retrieval": meta["retrieval"], "Chunk size (words)": meta["chunk_words"],
        "Accuracy": f"{good}/{n} ({100 * good / n:.0f}%)",
        "Easy correct": by_type("easy"), "Hard correct": by_type("hard"),
        "Unanswerable refused": by_type("unanswerable"),
        "Made something up": f"{verdicts.count('made_up')}/{n}",
        "Refused although answer exists": verdicts.count("wrong_refusal"),
        "Right page retrieved": f"{sum(r['right_page_found'] == 'yes' for r in paged)}/{len(paged)}",
        "Average response time (s)": f"{sum(float(r['seconds']) for r in rows) / n:.2f}",
        "Peak RAM (MB)": meta["peak_ram_mb"],
        "Answers checked by a person": f"{checked}/{n}",
        "Laptop": meta["laptop"], "Run date": meta["date"],
    }


def main():
    names = sys.argv[1:] or ["before", "after"]
    runs = [summarise(n) for n in names]
    lines = ["| Metric | " + " | ".join(names) + " |", "|---" * (len(names) + 1) + "|"]
    lines += [f"| {k} | " + " | ".join(str(r[k]) for r in runs) + " |" for k in runs[0]]
    note = ("\n\nNote: a wrong (not refused) answer is counted as made up only when a person marks it `made_up` "
            "in `human_verdict`; rows left blank use the automatic first-pass score.\n")
    (EVAL / "RESULTS.md").write_text("# Evaluation results\n\n" + "\n".join(lines) + note)
    print("\n".join(lines), "\n\nSaved eval/RESULTS.md")


if __name__ == "__main__":
    main()
