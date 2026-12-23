"""Deterministic checker (no AI): valid format, every item present in the source text, precision and recall against the reference. License: MIT."""
import json, re
FIELDS = ("software", "versions", "methods", "parameters")


def norm(s):
    return re.sub(r"[\s`*_\"']+", " ", str(s)).strip().lower()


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
            ref = {norm(x) for x in reference[f]}
            hit = len(ref & set(good))
            r["fields"][f] = {"precision_before_check": round(len(ref & set(items)) / len(items), 3) if items else 0, "precision_after_check": round(hit / len(good), 3) if good else 0, "recall": round(hit / len(ref), 3)}
    return r


if __name__ == "__main__":
    t = "Godot 4.7 uses `move_and_slide()` on CharacterBody2D. Set collision_layer."
    x = check('ok {"software":["Godot","Unity"],"versions":["4.7"],"methods":["move_and_slide()"],"parameters":["collision_layer"]}', t, {"software": ["Godot"]})
    assert x["valid_json"] and x["items"] == 5 and x["supported"] == 4 and x["unsupported"] == ["unity"], x
    assert x["fields"]["software"] == {"precision_before_check": 0.5, "precision_after_check": 1.0, "recall": 1.0}
    assert not check("nothing", t)["valid_json"]
    print("checker OK")
