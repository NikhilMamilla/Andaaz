"""Andaaz Dictionary: apply a cook's calibrated measures to a recipe at read time. Pure functions, no AWS."""
from fractions import Fraction

UNIT_LABEL = {"piece": "piece", "count": "", "pinch": "pinch"}


def norm(s):
    return " ".join((s or "").split()).casefold()


def cal_id(phrase, ingredient_key):
    return f"{norm(phrase)}|{norm(ingredient_key)}"


def format_amount(value):
    """0.25 -> '1/4', 1.5 -> '1 1/2', 200 -> '200'."""
    f = Fraction(value).limit_denominator(8)
    if f.denominator == 1:
        return str(f.numerator)
    whole, rem = divmod(f.numerator, f.denominator)
    frac = f"{rem}/{f.denominator}"
    return f"{whole} {frac}" if whole else frac


def format_display(value, unit, cook_name=None):
    amount = format_amount(value)
    label = UNIT_LABEL.get(unit, unit)
    text = f"{amount} {label}".strip()
    return f"{text} (calibrated for {cook_name})" if cook_name else text


def apply_calibrations(recipe, calibrations, cook_name=None):
    """Mutates and returns recipe. calibrations: [{phrase, ingredientKey, measured:{value, unit}}]."""
    by_id = {cal_id(c["phrase"], c["ingredientKey"]): c for c in calibrations}
    for ing in recipe.get("ingredients", []):
        if not ing.get("vaguePhrase"):
            continue
        cal = by_id.get(cal_id(ing["vaguePhrase"], ing.get("ingredientKey")))
        if not cal:
            continue
        value, unit = float(cal["measured"]["value"]), cal["measured"]["unit"]
        ing["quantity"] = {
            "low": value,
            "high": value,
            "unit": unit,
            "source": "calibrated",
            "display": format_display(value, unit, cook_name),
        }
        ing["needsCalibration"] = False
        ing["confidence"] = "high"
    return recipe
