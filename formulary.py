"""Formulary lookup tool."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools import tool
import data_loader


TIER_NAMES = {
    1: "Preferred Generic",
    2: "Generic",
    3: "Preferred Brand",
    4: "Non-Preferred Brand",
    5: "Specialty",
}


@tool
def formulary_lookup(medication_name: str) -> dict:
    """Look up a medication's formulary status across all benefit plans.

    Returns tier placement, coverage status, quantity limits, and restrictions
    for each available plan.
    """
    entries = data_loader.get_formulary_entries_for_medication(medication_name)
    results = []
    for entry in entries:
        plan = data_loader.get_plan_by_id(entry.plan_id)
        results.append({
            "plan_id": entry.plan_id,
            "plan_name": plan.plan_name if plan else entry.plan_id,
            "tier": entry.tier,
            "tier_name": TIER_NAMES.get(entry.tier, f"Tier {entry.tier}"),
            "covered": entry.covered,
            "quantity_limit": entry.quantity_limit,
            "step_therapy_required": entry.step_therapy_required,
            "step_therapy_alternatives": entry.step_therapy_alternatives,
            "prior_auth_required": entry.prior_auth_required,
        })
    return {
        "medication_name": medication_name,
        "found": len(results) > 0,
        "entries": results,
    }
