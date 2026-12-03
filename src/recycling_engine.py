
import json
from pathlib import Path

RULES_PATH = (
    Path(__file__).resolve().parents[1]
    / "data/recycling_rules/denton.json"
)

with open(RULES_PATH, "r") as file:
    recycling_rules = json.load(file)


def get_disposal_guidance(
    material,
    confidence,
    item_type=None,
    is_clean=None,
    threshold=0.75
):
    material = material.strip().lower()

    if item_type:
        item_type = item_type.strip().lower()

    if confidence < threshold:
        return {
            "status": "Low Confidence",
            "bin": "Undetermined",
            "instruction": "Retake the photo or confirm the material."
        }

    rule = recycling_rules["rules"].get(material)

    if not rule:
        return {
            "status": "Unknown Material",
            "bin": "Undetermined",
            "instruction": "Consult the Denton Waste Wizard."
        }

    if material == "trash":
        return {
            "status": "Verification Required",
            "bin": "Undetermined",
            "instruction": rule["instruction"]
        }

    if not item_type:
        return {
            "status": "Item Confirmation Required",
            "bin": "Undetermined",
            "accepted_items": rule["accepted"],
            "instruction": "Confirm the specific item type."
        }

    if item_type not in rule["accepted"]:
        return {
            "status": "Not Listed",
            "bin": "Undetermined",
            "instruction": "Check the Denton Waste Wizard before disposal."
        }

    if is_clean is None:
        return {
            "status": "Condition Confirmation Required",
            "bin": "Undetermined",
            "instruction": "Is the item empty, clean and dry?"
        }

    if not is_clean:
        return {
            "status": "Cleaning Required",
            "bin": "Undetermined",
            "instruction": "Clean the item before recycling or consult local guidelines."
        }

    return {
        "status": "Recyclable",
        "bin": "Recycling Bin",
        "instruction": rule["instruction"]
    }
