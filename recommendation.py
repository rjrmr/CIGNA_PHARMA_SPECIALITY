"""Recommendation engine: composite plan scoring and adherence prediction."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import data_loader
from models import AdherenceScore, BenefitPlan, Member, Medication, PlanScore


def compute_plan_score(
    member: Member, plan: BenefitPlan, medications: list[Medication]
) -> PlanScore:
    """Compute a composite plan score for a member's medications under a plan.

    Weights: 40% cost, 20% coverage, 20% network, 20% mail-order savings.
    """
    # --- Cost score (40%) ---
    total_annual_cost = 0.0
    for med in medications:
        entry = data_loader.get_formulary_entry(med.drug_name, plan.plan_id)
        if not entry:
            continue
        tier_key = str(entry.tier)
        copay = plan.tier_copays.get(tier_key, 0)
        coinsurance = plan.coinsurance_rates.get(tier_key, 0)
        monthly = copay + round(copay * coinsurance, 2)
        total_annual_cost += monthly * 12

    total_annual_cost = round(total_annual_cost, 2)
    # Normalize: $0 = 100, $3000+ = 0
    cost_score = max(0, min(100, 100 - (total_annual_cost / 30)))

    # --- Coverage score (20%) — fewer PA/step therapy = better ---
    coverage_penalties = 0
    for med in medications:
        entry = data_loader.get_formulary_entry(med.drug_name, plan.plan_id)
        if not entry:
            coverage_penalties += 50
            continue
        if entry.prior_auth_required:
            coverage_penalties += 30
        if entry.step_therapy_required:
            coverage_penalties += 20
        if not entry.covered:
            coverage_penalties += 50
    coverage_score = max(0, 100 - coverage_penalties)

    # --- Network score (20%) ---
    in_network = data_loader.get_pharmacies_for_plan(plan.plan_id)
    network_score = min(100, len(in_network) * 8)

    # --- Mail-order savings score (20%) ---
    mail_order_savings = 0.0
    for med in medications:
        entry = data_loader.get_formulary_entry(med.drug_name, plan.plan_id)
        if not entry:
            continue
        tier_key = str(entry.tier)
        copay = plan.tier_copays.get(tier_key, 0)
        coinsurance = plan.coinsurance_rates.get(tier_key, 0)
        monthly = copay + round(copay * coinsurance, 2)
        quarterly_retail = monthly * 3
        quarterly_mail = round(quarterly_retail * (1 - plan.mail_order_discount), 2)
        mail_order_savings += (quarterly_retail - quarterly_mail) * 4  # Annual

    mail_order_savings = round(mail_order_savings, 2)
    savings_score = min(100, mail_order_savings * 2)  # $50 annual savings = 100

    composite = round(
        cost_score * 0.40
        + coverage_score * 0.20
        + network_score * 0.20
        + savings_score * 0.20,
        1,
    )

    rationale_parts = []
    if cost_score >= 70:
        rationale_parts.append(f"Low annual cost (${total_annual_cost:.0f})")
    elif cost_score < 40:
        rationale_parts.append(f"Higher annual cost (${total_annual_cost:.0f})")
    if coverage_score >= 80:
        rationale_parts.append("Minimal coverage restrictions")
    elif coverage_score < 50:
        rationale_parts.append("Multiple coverage restrictions (PA/step therapy)")
    if network_score >= 80:
        rationale_parts.append(f"Strong pharmacy network ({len(in_network)} locations)")
    if mail_order_savings > 20:
        rationale_parts.append(f"Mail-order savings of ${mail_order_savings:.0f}/year")

    return PlanScore(
        plan_id=plan.plan_id,
        plan_name=plan.plan_name,
        composite_score=composite,
        total_annual_cost=total_annual_cost,
        coverage_score=coverage_score,
        network_score=network_score,
        mail_order_savings=mail_order_savings,
        rationale="; ".join(rationale_parts) if rationale_parts else "Balanced plan option",
    )


def compute_adherence_score(member: Member, plan: BenefitPlan) -> AdherenceScore:
    """Compute a predictive adherence score (0-100) for a member under a plan.

    Factors (weights):
      - cost_burden (30%): lower out-of-pocket = higher adherence
      - complexity (20%): fewer medications = simpler regimen
      - step_therapy_friction (15%): step therapy requirements reduce adherence
      - mail_order_convenience (15%): mail-order enrollment boosts adherence
      - pharmacy_accessibility (20%): more nearby pharmacies = better access
    """
    medications = member.medications

    # --- Cost burden (30%) ---
    total_monthly = 0.0
    for med_name in medications:
        entry = data_loader.get_formulary_entry(med_name, plan.plan_id)
        if not entry:
            total_monthly += 50  # Penalty for uncovered
            continue
        tier_key = str(entry.tier)
        copay = plan.tier_copays.get(tier_key, 0)
        coinsurance = plan.coinsurance_rates.get(tier_key, 0)
        total_monthly += copay + round(copay * coinsurance, 2)

    # $0/mo = 100, $200+/mo = 0
    cost_burden_score = max(0, min(100, 100 - (total_monthly / 2)))

    # --- Complexity (20%) ---
    med_count = len(medications)
    # 1 med = 100, 5+ meds = 40
    complexity_score = max(40, 100 - (med_count - 1) * 15)

    # --- Step therapy friction (15%) ---
    step_therapy_count = 0
    for med_name in medications:
        entry = data_loader.get_formulary_entry(med_name, plan.plan_id)
        if entry and entry.step_therapy_required:
            step_therapy_count += 1
    # 0 step therapy = 100, each one reduces by 30
    step_therapy_score = max(0, 100 - step_therapy_count * 30)

    # --- Mail-order convenience (15%) ---
    mail_enrolled = member.pharmacy_preferences.get("mail_order_enrolled", False)
    prefers_90day = member.pharmacy_preferences.get("prefers_90_day", False)
    mail_score = 50  # Baseline
    if mail_enrolled:
        mail_score += 30
    if prefers_90day:
        mail_score += 20
    mail_score = min(100, mail_score)

    # --- Pharmacy accessibility (20%) ---
    lat = member.location.get("lat", 0)
    lon = member.location.get("lon", 0)
    nearby = data_loader.get_pharmacies_near_location(lat, lon, plan.plan_id, max_results=5)
    # 5+ nearby = 100, 0 = 20
    pharmacy_score = min(100, 20 + len(nearby) * 16)

    # Weighted composite
    factors = {
        "cost_burden": round(cost_burden_score, 1),
        "complexity": round(complexity_score, 1),
        "step_therapy_friction": round(step_therapy_score, 1),
        "mail_order_convenience": round(mail_score, 1),
        "pharmacy_accessibility": round(pharmacy_score, 1),
    }

    score = round(
        cost_burden_score * 0.30
        + complexity_score * 0.20
        + step_therapy_score * 0.15
        + mail_score * 0.15
        + pharmacy_score * 0.20
    )
    score = max(0, min(100, score))

    # Color classification
    if score > 80:
        color = "green"
    elif score >= 60:
        color = "yellow"
    else:
        color = "red"

    # Improvement suggestions when score < 60
    suggestions = []
    if score < 60:
        if cost_burden_score < 50:
            suggestions.append(
                "Consider switching to lower-tier generic alternatives to reduce cost burden."
            )
        if not mail_enrolled:
            suggestions.append(
                "Enroll in mail-order pharmacy for convenient 90-day supplies and cost savings."
            )
        if step_therapy_count > 0:
            suggestions.append(
                "Request a step therapy exception if you have documented prior medication trials."
            )
        if pharmacy_score < 60:
            suggestions.append(
                "Check if preferred pharmacies are available closer to your location."
            )
        if plan.savings_program_eligible:
            suggestions.append(
                f"Enroll in the {plan.savings_program_details['name'] if plan.savings_program_details else 'savings'} program for additional discounts."
            )

    return AdherenceScore(
        score=score,
        factors=factors,
        color=color,
        improvement_suggestions=suggestions,
    )
