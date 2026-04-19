"""Cost calculation tools: copay_calculator and mail_order_comparison."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools import tool
import data_loader


@tool
def copay_calculator(medication_name: str, plan_id: str) -> dict:
    """Calculate estimated out-of-pocket cost for a medication under a plan.

    Returns copay, coinsurance, deductible info, and total cost for both
    retail (30-day) and mail-order (90-day) channels.
    """
    entry = data_loader.get_formulary_entry(medication_name, plan_id)
    plan = data_loader.get_plan_by_id(plan_id)

    if not entry or not plan:
        return {
            "medication_name": medication_name,
            "plan_id": plan_id,
            "error": "Medication or plan not found",
        }

    tier_key = str(entry.tier)
    copay = plan.tier_copays.get(tier_key, 0)
    coinsurance = plan.coinsurance_rates.get(tier_key, 0)

    # Retail 30-day cost: copay + coinsurance portion
    # For demo, coinsurance applies on top of copay as a percentage of copay
    coinsurance_amount = round(copay * coinsurance, 2)
    total_retail_30day = round(copay + coinsurance_amount, 2)

    # Mail-order 90-day: 3x retail minus mail-order discount
    retail_90day = total_retail_30day * 3
    mail_discount = plan.mail_order_discount
    total_mail_90day = round(retail_90day * (1 - mail_discount), 2)

    savings_vs_retail = round(retail_90day - total_mail_90day, 2)

    return {
        "medication_name": medication_name,
        "plan_id": plan_id,
        "tier": entry.tier,
        "copay": copay,
        "coinsurance": coinsurance,
        "coinsurance_amount": coinsurance_amount,
        "deductible_applied": plan.deductible,
        "total_retail_30day": total_retail_30day,
        "total_mail_90day": total_mail_90day,
        "savings_vs_retail": savings_vs_retail,
        "savings_program_eligible": plan.savings_program_eligible,
    }


@tool
def mail_order_comparison(medication_name: str, plan_id: str) -> dict:
    """Compare retail 30-day vs mail-order 90-day costs for a medication.

    Returns side-by-side cost comparison with savings amount and percentage.
    """
    entry = data_loader.get_formulary_entry(medication_name, plan_id)
    plan = data_loader.get_plan_by_id(plan_id)

    if not entry or not plan:
        return {
            "medication_name": medication_name,
            "plan_id": plan_id,
            "error": "Medication or plan not found",
        }

    tier_key = str(entry.tier)
    copay = plan.tier_copays.get(tier_key, 0)
    coinsurance = plan.coinsurance_rates.get(tier_key, 0)
    coinsurance_amount = round(copay * coinsurance, 2)
    retail_30day = round(copay + coinsurance_amount, 2)

    retail_90day_equivalent = retail_30day * 3
    mail_order_90day = round(retail_90day_equivalent * (1 - plan.mail_order_discount), 2)

    savings_amount = round(retail_90day_equivalent - mail_order_90day, 2)
    savings_pct = round((savings_amount / retail_90day_equivalent * 100) if retail_90day_equivalent > 0 else 0, 1)

    per_unit_retail = round(retail_30day / 30, 4) if retail_30day > 0 else 0
    per_unit_mail = round(mail_order_90day / plan.mail_order_supply_days, 4) if mail_order_90day > 0 else 0

    return {
        "medication_name": medication_name,
        "plan_id": plan_id,
        "retail_30day": retail_30day,
        "mail_order_90day": mail_order_90day,
        "per_unit_retail": per_unit_retail,
        "per_unit_mail": per_unit_mail,
        "savings_amount": savings_amount,
        "savings_pct": savings_pct,
        "savings_program_eligible": plan.savings_program_eligible,
    }
