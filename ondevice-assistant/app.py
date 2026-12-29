"""Web page for the assistant: python app.py  ->  http://127.0.0.1:8000"""
import argparse, html
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

import rag

PAGE = """<!doctype html><meta charset="utf-8"><title>On-device document assistant</title>
<style>body{{font:16px system-ui;max-width:760px;margin:40px auto;padding:0 16px}}
input{{width:78%;padding:10px;font:inherit}}button{{padding:10px 18px;font:inherit}}
.a{{background:#eef6ee;padding:14px;border-radius:8px;color:#111}}details{{margin:8px 0}}small{{color:#777}}</style>
<h2>Ask the document</h2><small>{info}. Runs on this computer; nothing is sent to the internet.</small>
<form method="post"><p><input name="q" value="{q}" autofocus required> <button>Ask</button></p></form>{result}"""


def main():
    parser = argparse.ArgumentParser()
    rag.add_common_args(parser)
    args = parser.parse_args()
    bot = rag.from_args(args)
    info = f"{args.model}, {bot.pages}-page document, {args.retrieval} search"

    class Handler(BaseHTTPRequestHandler):
        def send(self, q="", result=""):
            body = PAGE.format(info=html.escape(info), q=html.escape(q), result=result).encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self.send()

        def do_POST(self):
            data = self.rfile.read(int(self.headers["Content-Length"])).decode()
            q = parse_qs(data).get("q", [""])[0]
            try:
                r = bot.ask(q)
            except SystemExit as e:
                return self.send(q, f"<p>{html.escape(str(e))}</p>")
            sources = "".join(
                f"<details{' open' if i == 0 else ''}><summary>Passage from page {p['page']}</summary>"
                f"<p>{html.escape(p['text'])}</p></details>" for i, p in enumerate(r["passages"]))
            self.send(q, f"<div class='a'>{html.escape(r['answer'])}</div><small>{r['seconds']:.1f} s</small>"
                         f"<h3>Passages the answer was based on</h3>{sources}")

    print("Open http://127.0.0.1:8000  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8000), Handler).serve_forever()


if __name__ == "__main__":
    main()
