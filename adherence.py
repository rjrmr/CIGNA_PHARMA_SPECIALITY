"""Adherence scoring tool wrapper."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools import tool
import data_loader
from recommendation import compute_adherence_score


@tool
def adherence_scorer(member_id: str, plan_id: str) -> dict:
    """Compute a predictive adherence score for a member under a specific plan.

    Returns a 0-100 score with factor breakdowns, color classification,
    and improvement suggestions.
    """
    member = data_loader.get_member_by_id(member_id)
    plan = data_loader.get_plan_by_id(plan_id)

    if not member:
        return {"member_id": member_id, "plan_id": plan_id, "error": "Member not found"}
    if not plan:
        return {"member_id": member_id, "plan_id": plan_id, "error": "Plan not found"}

    result = compute_adherence_score(member, plan)

    return {
        "member_id": member_id,
        "plan_id": plan_id,
        "score": result.score,
        "factors": result.factors,
        "color": result.color,
        "improvement_suggestions": result.improvement_suggestions,
    }
