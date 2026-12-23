"""Builds the pilot batch (about 100 jobs) from openly licensed manuals, with a reference taken from the manuals' own markup (no AI). License: MIT.
Usage: python make_batch.py [jobs] -> batch/ (one directory per job) and batch.zip"""
import glob, json, os, random, re, shutil, sys
ROOT = os.environ.get("MANUALS", "manuals")  # folder with godot/ (godot-docs) and blender/ (blender-manual) checkouts
SETS = {"godot": ("CC BY 3.0", "https://docs.godotengine.org/en/stable/"), "blender": ("CC BY-SA 4.0", "https://docs.blender.org/manual/en/latest/")}
HERE = os.path.dirname(os.path.abspath(__file__))


def reference(t):
    """Names the authors themselves marked as code, methods or properties in reStructuredText. No AI and no manual choice."""
    code = set(re.findall(r"``([^`\n]{3,60})``", t)) | set(re.findall(r"\*\*(\w{3,40})\*\*\\ \\\(", t))
    refs = re.findall(r":ref:`[^`<]*<class_\w+?_(method|property)_(\w+)>`", t)
    methods = {re.sub(r"\(.*", "", x) for x in code if re.fullmatch(r"[\w.]+\(.*\)", x)} | {n for k, n in refs if k == "method"}
    params = {x for x in code if re.fullmatch(r"-{0,2}[a-z][a-z0-9]*([_-][a-z0-9]+)+", x)} | {n for k, n in refs if k == "property"}
    return {"methods": sorted(methods), "parameters": sorted(params - methods)}


def plain(t):
    t = re.sub(r":\w+:`([^`<]+?)\s*(?:<[^`]*>)?`", r"\1", t)
    return re.sub(r"\n{3,}", "\n\n", re.sub(r"^\.\. .*$", "", t, flags=re.M)).strip()


def main(jobs=100, per=5):
    docs = []
    for s, (lic, url) in SETS.items():
        for f in glob.glob(os.path.join(ROOT, s, "**", "*.rst"), recursive=True):
            t = open(f, encoding="utf-8", errors="replace").read()
            r, p = reference(t), plain(t)
            if 2500 < len(p) and len(r["methods"]) + len(r["parameters"]) >= 4:
                rel = os.path.relpath(f, os.path.join(ROOT, s)).replace("\\", "/")
                low = p[:9000].lower()
                r = {k: [x for x in v if re.search(r"(?<!\w)" + re.escape(x.lower()) + r"(?!\w)", low)] for k, v in r.items()}
                if len(r["methods"]) + len(r["parameters"]) < 4:
                    continue
                docs.append({"id": s + "/" + rel, "source": url, "license": lic, "text": p[:9000], "reference": r})
    random.Random(7).shuffle(docs)
    b = os.path.join(HERE, "batch")
    shutil.rmtree(b, ignore_errors=True)
    n = min(jobs, len(docs) // per)
    for i in range(n):
        d = os.path.join(b, "job_%03d" % i)
        os.makedirs(d)
        with open(os.path.join(d, "docs.jsonl"), "w", encoding="utf-8", newline="\n") as h:
            for x in docs[i * per:(i + 1) * per]:
                h.write(json.dumps(x, ensure_ascii=False) + "\n")
    shutil.make_archive(b, "zip", b)
    print("%d documents available, %d jobs, zip %.1f MB" % (len(docs), n, os.path.getsize(b + ".zip") / 1e6))


main(int(sys.argv[1]) if len(sys.argv) > 1 else 100)
