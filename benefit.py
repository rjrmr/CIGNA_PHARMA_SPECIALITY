"""Benefit tools: realtime_benefit_check and benefit_comparison_engine."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools import tool
import data_loader


@tool
def realtime_benefit_check(medication_name: str, member_id: str) -> dict:
    """Perform a comprehensive real-time benefit check for a medication and member.

    Returns patient-specific cost, formulary status, lower-cost alternatives,
    and coverage requirements.
    """
    member = data_loader.get_member_by_id(member_id)
    if not member:
        return {"medication_name": medication_name, "member_id": member_id, "error": "Member not found"}

    plan_id = member.plan_id
    plan = data_loader.get_plan_by_id(plan_id)
    entry = data_loader.get_formulary_entry(medication_name, plan_id)

    if not plan or not entry:
        return {
            "medication_name": medication_name,
            "member_id": member_id,
            "plan_id": plan_id,
            "error": "Plan or formulary entry not found",
        }

    tier_key = str(entry.tier)
    copay = plan.tier_copays.get(tier_key, 0)
    coinsurance = plan.coinsurance_rates.get(tier_key, 0)
    coinsurance_amount = round(copay * coinsurance, 2)
    out_of_pocket = round(copay + coinsurance_amount, 2)

    # Find lower-cost alternatives (lower tier medications in same drug class)
    medication = data_loader.get_medication_by_name(medication_name)
    lower_cost_alts = []
    if medication:
        for med in data_loader.MEDICATIONS:
            if med.drug_name.lower() == medication_name.lower():
                continue
            if med.drug_class != medication.drug_class:
                continue
            alt_entry = data_loader.get_formulary_entry(med.drug_name, plan_id)
            if alt_entry and alt_entry.tier < entry.tier:
                alt_copay = plan.tier_copays.get(str(alt_entry.tier), 0)
                lower_cost_alts.append({
                    "drug_name": med.drug_name,
                    "tier": alt_entry.tier,
                    "copay": alt_copay,
                })
        # Also add biosimilar alternatives
        for med in data_loader.MEDICATIONS:
            if med.is_biosimilar and med.reference_biologic == medication_name:
                alt_entry = data_loader.get_formulary_entry(med.drug_name, plan_id)
                if alt_entry:
                    alt_copay = plan.tier_copays.get(str(alt_entry.tier), 0)
                    lower_cost_alts.append({
                        "drug_name": med.drug_name,
                        "tier": alt_entry.tier,
                        "copay": alt_copay,
                    })

    formulary_status = "covered" if entry.covered else "not_covered"

    return {
        "medication_name": medication_name,
        "member_id": member_id,
        "plan_id": plan_id,
        "out_of_pocket_cost": out_of_pocket,
        "formulary_status": formulary_status,
        "tier": entry.tier,
        "covered": entry.covered,
        "lower_cost_alternatives": lower_cost_alts,
        "prior_auth_required": entry.prior_auth_required,
        "step_therapy_required": entry.step_therapy_required,
    }


@tool
def benefit_comparison_engine(medication_name: str, member_id: str) -> dict:
    """Compare all available benefit plans for a medication and member.

    Returns plans ranked by composite score including cost, coverage requirements,
    mail-order savings, and in-network pharmacy count.
    """
    member = data_loader.get_member_by_id(member_id)
    if not member:
        return {"medication_name": medication_name, "member_id": member_id, "error": "Member not found"}

    plans_result = []
    for plan in data_loader.PLANS:
        entry = data_loader.get_formulary_entry(medication_name, plan.plan_id)
        if not entry:
            continue

        tier_key = str(entry.tier)
        copay = plan.tier_copays.get(tier_key, 0)
        coinsurance = plan.coinsurance_rates.get(tier_key, 0)
        coinsurance_amount = round(copay * coinsurance, 2)
        total_retail_30day = round(copay + coinsurance_amount, 2)

        retail_90day = total_retail_30day * 3
        total_mail_90day = round(retail_90day * (1 - plan.mail_order_discount), 2)

        # Count in-network pharmacies for this plan
        in_network_pharmacies = data_loader.get_pharmacies_for_plan(plan.plan_id)
        in_network_count = len(in_network_pharmacies)

        # Composite score: lower is better for cost, higher is better overall
        # Normalize: cost penalty, coverage bonus, network bonus, savings bonus
        cost_score = max(0, 100 - total_retail_30day * 2)  # Lower cost = higher score
        coverage_score = 100
        if entry.prior_auth_required:
            coverage_score -= 30
        if entry.step_therapy_required:
            coverage_score -= 20
        network_score = min(100, in_network_count * 8)
        savings_score = round(plan.mail_order_discount * 100, 0)

        composite = round(
            cost_score * 0.40 + coverage_score * 0.20 + network_score * 0.20 + savings_score * 0.20,
            1,
        )

        plans_result.append({
            "plan_id": plan.plan_id,
            "plan_name": plan.plan_name,
            "tier": entry.tier,
            "copay": copay,
            "coinsurance": coinsurance,
            "total_retail_30day": total_retail_30day,
            "total_mail_90day": total_mail_90day,
            "prior_auth_required": entry.prior_auth_required,
            "step_therapy_required": entry.step_therapy_required,
            "in_network_pharmacy_count": in_network_count,
            "savings_program_eligible": plan.savings_program_eligible,
            "composite_score": composite,
            "rank": 0,  # Will be set below
        })

    # Rank by composite score descending (higher = better)
    plans_result.sort(key=lambda p: p["composite_score"], reverse=True)
    for i, p in enumerate(plans_result):
        p["rank"] = i + 1

    return {
        "medication_name": medication_name,
        "member_id": member_id,
        "plans": plans_result,
    }
