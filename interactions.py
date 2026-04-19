"""Drug interaction checker tool."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools import tool
import data_loader


@tool
def drug_interaction_checker(medication_names: list[str]) -> dict:
    """Check for drug interactions among a list of medications.

    Returns any identified interactions with severity and recommendations.
    """
    interactions = data_loader.get_interactions_for_medications(medication_names)
    results = [
        {
            "drug_a": i.drug_a,
            "drug_b": i.drug_b,
            "severity": i.severity,
            "description": i.description,
            "recommendation": i.recommendation,
        }
        for i in interactions
    ]
    return {
        "medications_checked": medication_names,
        "interaction_count": len(results),
        "interactions": results,
    }
