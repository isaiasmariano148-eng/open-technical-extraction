"""Deterministic checker (no AI): valid format, every item present in the source text, precision and recall against the reference. License: MIT."""
import json, re
FIELDS = ("software", "versions", "methods", "parameters")


def norm(s):
    return re.sub(r"\s+", " ", re.sub(r"[`*\"']+", "", str(s))).strip().lower()


def name(s):
    """move_and_slide(), Node.move_and_slide and `move_and_slide` are the same name."""
    return re.sub(r"\(.*$", "", norm(s)).split(".")[-1].strip()


def check(raw, text, reference=None):
    r = {"valid_json": False, "items": 0, "supported": 0, "unsupported": [], "fields": {}}
    try:
        d = json.loads(raw[raw.index("{"):raw.rindex("}") + 1])
    except ValueError:
        return r
    if not isinstance(d, dict):
        return r
    r["valid_json"], t = True, norm(text)
    for f in FIELDS:
        v = d.get(f)
        items = list(dict.fromkeys(norm(x) for x in v if isinstance(x, (str, int, float)) and norm(x)))[:12] if isinstance(v, list) else []
        good = [x for x in items if re.search(r"(?<!\w)" + re.escape(x) + r"(?!\w)", t)]
        r["items"] += len(items); r["supported"] += len(good)
        r["unsupported"] += [x[:80] for x in items if x not in good]
        if reference and reference.get(f):
            ref, its, ok = {name(x) for x in reference[f]}, {name(x) for x in items}, {name(x) for x in good}
            # The answer holds at most 12 items per list, so recall is measured against min(12, reference size).
            r["fields"][f] = {"reference": len(ref), "precision_before_check": round(len(ref & its) / len(its), 3) if its else 0, "precision_after_check": round(len(ref & ok) / len(ok), 3) if ok else 0, "recall_at_12": round(min(1, len(ref & ok) / min(12, len(ref))), 3)}
    return r


if __name__ == "__main__":
    t = "Godot 4.7 uses `move_and_slide()` on CharacterBody2D. Set collision_layer."
    x = check('ok {"software":["Godot","Unity"],"versions":["4.7"],"methods":["move_and_slide()"],"parameters":["collision_layer"]}', t, {"methods": ["CharacterBody2D.move_and_slide"]})
    assert x["valid_json"] and x["items"] == 5 and x["supported"] == 4 and x["unsupported"] == ["unity"], x
    assert x["fields"]["methods"] == {"reference": 1, "precision_before_check": 1.0, "precision_after_check": 1.0, "recall_at_12": 1.0}, x
    assert not check("nothing", t)["valid_json"]
    print("checker OK")
