import copy
import json
from pathlib import Path

from calibration import apply_calibrations, format_amount, format_display

SAMPLE = json.loads((Path(__file__).parents[2] / "contracts" / "sample-recipe.json").read_text(encoding="utf-8"))


def test_format_amount():
    assert format_amount(0.25) == "1/4"
    assert format_amount(1.5) == "1 1/2"
    assert format_amount(200) == "200"
    assert format_amount(0.333) == "1/3"


def test_format_display():
    assert format_display(0.25, "tsp", "Ammamma") == "1/4 tsp (calibrated for Ammamma)"
    assert format_display(2, "count") == "2"


def test_calibration_applies_to_matching_phrase_and_ingredient_only():
    recipe = copy.deepcopy(SAMPLE)
    cals = [
        {"phrase": " ఒక  గిన్నె ", "ingredientKey": "JAGGERY", "measured": {"value": 220, "unit": "g"}},
        {"phrase": "ఒక గిన్నె", "ingredientKey": "rice", "measured": {"value": 1, "unit": "cup"}},  # rice has no vague phrase
    ]
    apply_calibrations(recipe, cals, "Ammamma")
    by_key = {i["ingredientKey"]: i for i in recipe["ingredients"]}
    q = by_key["jaggery"]["quantity"]
    assert q == {"low": 220.0, "high": 220.0, "unit": "g", "source": "calibrated", "display": "220 g (calibrated for Ammamma)"}
    assert by_key["jaggery"]["needsCalibration"] is False
    assert by_key["rice"]["quantity"]["source"] == "stated"  # untouched
    assert by_key["water"]["quantity"]["source"] == "estimated"  # different phrase, untouched


def test_no_calibrations_is_identity():
    recipe = copy.deepcopy(SAMPLE)
    assert apply_calibrations(recipe, []) == SAMPLE
