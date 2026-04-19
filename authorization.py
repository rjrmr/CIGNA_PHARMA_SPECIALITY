"""Authorization tools: prior_authorization_checker and step_therapy_checker."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools import tool
import data_loader


@tool
def prior_authorization_checker(medication_name: str, plan_id: str) -> dict:
    """Check if a medication requires prior authorization under a plan.

    Returns authorization requirement status, estimated timeline, and
    required documentation.
    """
    entry = data_loader.get_formulary_entry(medication_name, plan_id)

    if not entry:
        return {
            "medication_name": medication_name,
            "plan_id": plan_id,
            "error": "Formulary entry not found",
        }

    if entry.prior_auth_required:
        return {
            "medication_name": medication_name,
            "plan_id": plan_id,
            "prior_auth_required": True,
            "timeline_days": entry.prior_auth_timeline_days or 5,
            "documentation_required": entry.prior_auth_documentation or [
                "Prescriber letter of medical necessity",
                "Prior medication trial history",
            ],
            "status": "required",
        }

    return {
        "medication_name": medication_name,
        "plan_id": plan_id,
        "prior_auth_required": False,
        "timeline_days": 0,
        "documentation_required": [],
        "status": "not_required",
    }


@tool
def step_therapy_checker(medication_name: str, member_id: str, plan_id: str) -> dict:
    """Check if step therapy applies for a medication and whether the member
    has satisfied the requirement based on medication history.

    Returns step therapy status, alternatives, and next recommended action.
    """
    entry = data_loader.get_formulary_entry(medication_name, plan_id)
    member = data_loader.get_member_by_id(member_id)

    if not entry:
        return {
            "medication_name": medication_name,
            "plan_id": plan_id,
            "error": "Formulary entry not found",
        }
    if not member:
        return {
            "medication_name": medication_name,
            "plan_id": plan_id,
            "error": "Member not found",
        }

    if not entry.step_therapy_required:
        return {
            "medication_name": medication_name,
            "plan_id": plan_id,
            "step_therapy_required": False,
            "alternatives": [],
            "member_has_tried": [],
            "satisfied": True,
            "next_action": "No step therapy required — medication is approved.",
        }

    # Check member's medication history for the required alternatives
    history_drugs = {
        h["drug_name"].lower()
        for h in member.medication_history
    }
    tried = [
        alt for alt in entry.step_therapy_alternatives
        if alt.lower() in history_drugs
    ]
    satisfied = len(tried) > 0

    if satisfied:
        next_action = (
            f"Step therapy satisfied — member previously tried {', '.join(tried)}. "
            f"{medication_name} is approved."
        )
    else:
        next_action = (
            f"Step therapy not satisfied. Member must first try one of: "
            f"{', '.join(entry.step_therapy_alternatives)} before {medication_name} is covered."
        )

    return {
        "medication_name": medication_name,
        "plan_id": plan_id,
        "step_therapy_required": True,
        "alternatives": entry.step_therapy_alternatives,
        "member_has_tried": tried,
        "satisfied": satisfied,
        "next_action": next_action,
    }
