"""Builds the pilot batch (about 100 jobs) from openly licensed manuals, with a reference taken from the manuals' own markup (no AI). License: MIT.
Usage: python make_batch.py [jobs] -> batch/ (one directory per job) and batch.zip"""
import glob, json, os, random, re, shutil, sys
ROOT = r"D:\Nexus\biblioteca"
SETS = {"godot": ("CC BY 3.0", "https://docs.godotengine.org/en/stable/"), "blender": ("CC BY-SA 4.0", "https://docs.blender.org/manual/en/latest/")}
HERE = os.path.dirname(os.path.abspath(__file__))


def reference(t):
    """Names the authors marked as code, classes, methods or members in reStructuredText."""
    code = {x for x in re.findall(r"``([^`\n]{3,40})``", t)}
    refs = re.findall(r":ref:`([\w.() ]{3,50})<(class|method|property)", t.replace("_", "_"))
    methods = sorted({x.strip() for x in code if re.fullmatch(r"[\w.]+\(\)", x)} | {a.strip() for a, k in refs if k == "method"})[:12]
    params = sorted({x for x in code if re.fullmatch(r"[a-z]+(_[a-z0-9]+)+", x)})[:12]
    return {"methods": methods, "parameters": params}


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
                r = {k: [x for x in v if x.lower() in low] for k, v in r.items()}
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
