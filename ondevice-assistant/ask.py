"""Ask one question in the terminal:  python ask.py "How many credits is the programme?" """
import argparse

import rag

parser = argparse.ArgumentParser()
parser.add_argument("question")
rag.add_common_args(parser)
args = parser.parse_args()
result = rag.from_args(args).ask(args.question)
print(f"\n{result['answer']}\n\n({result['seconds']:.1f} s)\n\nPassages used:")
for p in result["passages"]:
    print(f"- page {p['page']}: {p['text'][:200]}...")
