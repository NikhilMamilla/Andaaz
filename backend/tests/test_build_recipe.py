import os

os.environ.setdefault("AWS_DEFAULT_REGION", "ap-south-1")
os.environ.setdefault("AWS_REGION", "ap-south-1")

from build_recipe import segments_from_transcribe, snap, validate  # noqa: E402


def word(c, s, e):
    return {"type": "pronunciation", "start_time": str(s), "end_time": str(e), "alternatives": [{"content": c}]}


def punct(c):
    return {"type": "punctuation", "alternatives": [{"content": c}]}


def test_segments_split_on_pause():
    doc = {"results": {"items": [word("bellam", 1.0, 1.5), word("veyyali", 1.6, 2.0), punct("."),
                                 word("nuvvulu", 5.0, 5.5), word("guppedu", 5.6, 6.0)]}}
    segs = segments_from_transcribe(doc)
    assert [(s["t"], s["text"]) for s in segs] == [(1.0, "bellam veyyali."), (5.0, "nuvvulu guppedu")]


def test_snap_to_real_timestamps():
    assert snap(33.0, [0.0, 30.5, 45.0]) == 30.5
    assert snap(None, [4.0, 9.0]) == 4.0


def draft(**ing_overrides):
    ing = {"ingredientKey": "Jaggery ", "name": "Jaggery", "localName": "బెల్లం", "vaguePhrase": "ఒక గిన్నె",
           "quantity": {"low": 250, "high": 200, "unit": "g", "source": "stated"}, "confidence": "high",
           "needsCalibration": False, "t": 33}
    ing.update(ing_overrides)
    salt = {"ingredientKey": "salt", "name": "Salt", "localName": "ఉప్పు", "vaguePhrase": None,
            "quantity": {"low": 1, "high": 1, "unit": "tsp", "source": "stated"}, "confidence": "high",
            "needsCalibration": False, "t": 50}
    steps = [{"text": "a", "tStart": 31, "tEnd": 44}, {"text": "b", "tStart": 46, "tEnd": 999}]
    return {"title": "Ariselu", "ingredients": [ing, salt], "steps": steps}


def test_validate_fixes_vague_ingredient():
    out, errors = validate(draft(), [0.0, 30.5, 45.0], 142)
    assert errors == []
    jag = out["ingredients"][0]
    assert jag["ingredientKey"] == "jaggery"
    assert jag["quantity"] == {"low": 200.0, "high": 250.0, "unit": "g", "source": "estimated", "display": "about 200-250 g"}
    assert jag["needsCalibration"] is True and jag["confidence"] == "medium"
    assert jag["t"] == 30.5
    assert out["ingredients"][1]["quantity"]["display"] == "1 tsp"
    assert out["steps"][1]["tEnd"] == 142


def test_validate_reports_bad_unit():
    _, errors = validate(draft(quantity={"low": 1, "high": 2, "unit": "katori", "source": "estimated"}), [0.0], 60)
    assert errors and "unit" in errors[0]
