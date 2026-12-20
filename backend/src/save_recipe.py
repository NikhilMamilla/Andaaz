"""Step Functions task: store the recipe built by build_recipe in DynamoDB (recipe item + family recipe-book entry)."""
import secrets

from common import dumps, now_iso, table


def save(recipe, family_code, recipe_id=None, created=None):
    recipe_id = recipe_id or "r_" + secrets.token_hex(5)
    created = created or now_iso()
    recipe = {"recipeId": recipe_id, **recipe, "createdAt": created}
    steps = recipe.get("steps") or []
    thumb = next((s["frameKey"] for s in steps[len(steps) // 2:] + steps if s.get("frameKey")), None)
    table.put_item(Item={"pk": f"RECIPE#{recipe_id}", "sk": "META", "recipeId": recipe_id, "body": dumps(recipe)})
    table.put_item(Item={
        "pk": f"FAMILY#{family_code}", "sk": f"RECIPE#{created}#{recipe_id}", "recipeId": recipe_id,
        "title": recipe["title"], "titleLocal": recipe.get("titleLocal"), "cookName": recipe["cook"]["name"],
        "cookId": recipe["cook"]["cookId"], "thumbKey": thumb, "createdAt": created, "season": recipe.get("season"),
    })
    return recipe_id


def handler(event, context):
    return {"recipeId": save(event["recipe"], event["familyCode"])}
