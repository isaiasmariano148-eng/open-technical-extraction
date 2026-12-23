#!/usr/bin/env python3
"""One BOINC job: one open-weight model reads one batch of openly licensed documents and extracts technical facts.
Usage: run.py --model model.gguf --docs docs.jsonl --out result.json [--max-minutes 230]
docs.jsonl: {"id","source","license","text","reference":{"software":[],"versions":[],"parameters":[]}} per line. License: MIT."""
import argparse, json, os, re, resource, time
import checker

PROMPT = """Read the technical text and list only facts written in it. Answer with one JSON object and nothing else:
{"software": ["program or library names"], "versions": ["version numbers with their program"], "methods": ["functions, classes or commands"], "parameters": ["option or property names"]}
At most 12 items per list. Copy each item exactly as written in the text.

TEXT:
%s

JSON:"""


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--model", default="model.gguf"); p.add_argument("--docs", default="docs.jsonl")
    p.add_argument("--out", default="result.json"); p.add_argument("--max-minutes", type=float, default=230)
    p.add_argument("--constrained", action="store_true", help="force the JSON format while generating (second arm of the study)")
    a = p.parse_args()
    from llama_cpp import Llama
    t0 = time.time()
    llm = Llama(model_path=a.model, n_ctx=4096, n_threads=int(os.environ.get("THREADS", "1")), verbose=False, seed=7)
    lst = {"type": "array", "items": {"type": "string"}, "maxItems": 12}
    fmt = {"response_format": {"type": "json_object", "schema": {"type": "object", "properties": {f: lst for f in checker.FIELDS}, "required": list(checker.FIELDS)}}} if a.constrained else {}
    rows, load = [], time.time() - t0
    for line in open(a.docs, encoding="utf-8"):
        if time.time() - t0 > a.max_minutes * 60:
            rows.append({"stopped": "time limit"}); break
        d = json.loads(line)
        t = time.time()
        r = llm.create_chat_completion([{"role": "user", "content": PROMPT % d["text"][:9000]}], max_tokens=700, temperature=0, **fmt)
        raw = r["choices"][0]["message"]["content"]
        rows.append({"id": d["id"], "source": d["source"], "license": d["license"], "seconds": round(time.time() - t, 1), "raw": raw[:4000], "check": checker.check(raw, d["text"][:9000], d.get("reference"))})
        json.dump({"model": os.path.basename(a.model), "constrained": a.constrained, "load_seconds": round(load, 1), "peak_mb": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024, "docs": rows}, open(a.out, "w", encoding="utf-8"), ensure_ascii=False)


main()
