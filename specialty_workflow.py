"""Specialty pharmacy workflow tools: insurance discovery, benefit pathway,
SOP retrieval, historical case lookup, and assistance eligibility."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import json
from pathlib import Path
from tools import tool

# Load specialty cases data
_DATA_PATH = Path(__file__).parent.parent / "data" / "specialty_cases.json"
with open(_DATA_PATH) as f:
    _SPECIALTY_DATA = json.load(f)

_INSURANCE_RECORDS = {r["member_id"]: r for r in _SPECIALTY_DATA["insurance_records"]}
_PATHWAY_RULES = {r["medication"]: r for r in _SPECIALTY_DATA["benefit_pathway_rules"]}
_SOPS = _SPECIALTY_DATA["sops"]
_HISTORICAL_CASES = _SPECIALTY_DATA["historical_cases"]
_ASSISTANCE_PROGRAMS = _SPECIALTY_DATA["assistance_programs"]


@tool
def insurance_discovery(member_id: str) -> dict:
    """Discover active insurance coverage, payer hierarchy, and benefit types for a member.

    Returns payer ranking (primary, secondary), benefit type (medical vs pharmacy),
    group numbers, BIN/PCN identifiers.
    """
    record = _INSURANCE_RECORDS.get(member_id)
    if not record:
        return {
            "member_id": member_id,
            "found": False,
            "payers": [],
            "message": "No insurance record found for this member"
        }

    return {
        "member_id": member_id,
        "found": True,
        "payer_count": len(record["payers"]),
        "payers": record["payers"],
        "primary_benefit_type": record["payers"][0]["benefit_type"] if record["payers"] else "unknown",
        "has_secondary": len(record["payers"]) > 1,
    }


@tool
def benefit_pathway_determiner(medication_name: str, member_id: str) -> dict:
    """Determine the correct benefit pathway (medical vs pharmacy) for a medication.

    Uses pathway rules, insurance records, and administration route to recommend
    the appropriate benefit type with reasoning.
    """
    rule = _PATHWAY_RULES.get(medication_name)
    insurance = _INSURANCE_RECORDS.get(member_id, {})
    payers = insurance.get("payers", [])

    if not rule:
        return {
            "medication_name": medication_name,
            "member_id": member_id,
            "recommended_pathway": "pharmacy",
            "confidence": "low",
            "reasoning": f"No specific pathway rule found for {medication_name}. Defaulting to pharmacy benefit.",
            "payer_hierarchy": payers,
        }

    # Determine which payer covers this pathway
    recommended = rule["default_pathway"]
    matching_payers = [p for p in payers if p["benefit_type"] == recommended]

    return {
        "medication_name": medication_name,
        "member_id": member_id,
        "recommended_pathway": recommended,
        "confidence": "high",
        "reasoning": rule["notes"],
        "medical_pathway_criteria": rule["medical_pathway_criteria"],
        "matching_payers": matching_payers,
        "payer_hierarchy": payers,
        "action": f"Route to {recommended} benefit via {matching_payers[0]['payer_name'] if matching_payers else 'primary payer'}"
    }


@tool
def sop_retrieval(medication_name: str, category: str = "") -> dict:
    """Retrieve relevant Standard Operating Procedures for a medication or category.

    Returns applicable SOPs with step-by-step guidance for PAC team decision-making.
    """
    matching_sops = []
    for sop in _SOPS:
        if medication_name in sop["applicable_medications"]:
            matching_sops.append(sop)
        elif category and sop["category"] == category:
            matching_sops.append(sop)

    if not matching_sops:
        return {
            "medication_name": medication_name,
            "category": category,
            "found": False,
            "sops": [],
            "message": f"No SOPs found for {medication_name}"
        }

    return {
        "medication_name": medication_name,
        "category": category,
        "found": True,
        "sop_count": len(matching_sops),
        "sops": [
            {
                "sop_id": s["sop_id"],
                "title": s["title"],
                "category": s["category"],
                "steps": s["steps"],
                "last_updated": s["last_updated"],
            }
            for s in matching_sops
        ]
    }


@tool
def historical_case_lookup(medication_name: str) -> dict:
    """Look up historical cases for a medication to find patterns and precedents.

    Returns similar past cases with outcomes, timelines, and notes to guide
    current decision-making.
    """
    matching_cases = [c for c in _HISTORICAL_CASES if c["medication"] == medication_name]

    if not matching_cases:
        return {
            "medication_name": medication_name,
            "found": False,
            "cases": [],
            "message": f"No historical cases found for {medication_name}"
        }

    # Compute summary stats
    outcomes = [c["outcome"] for c in matching_cases]
    avg_days = sum(c["days_to_approval"] for c in matching_cases) / len(matching_cases)
    approval_rate = sum(1 for o in outcomes if "approved" in o) / len(outcomes) * 100

    return {
        "medication_name": medication_name,
        "found": True,
        "case_count": len(matching_cases),
        "avg_days_to_approval": round(avg_days, 1),
        "approval_rate_pct": round(approval_rate, 1),
        "most_common_pathway": max(set(c["benefit_pathway_selected"] for c in matching_cases), key=lambda x: sum(1 for c in matching_cases if c["benefit_pathway_selected"] == x)),
        "cases": [
            {
                "case_id": c["case_id"],
                "diagnosis": c["diagnosis"],
                "pathway": c["benefit_pathway_selected"],
                "outcome": c["outcome"],
                "days_to_approval": c["days_to_approval"],
                "notes": c["notes"],
            }
            for c in matching_cases
        ]
    }


@tool
def assistance_eligibility(medication_name: str, insurance_type: str = "commercial") -> dict:
    """Check patient assistance program eligibility for a medication.

    Returns available copay cards, manufacturer programs, and foundation assistance
    based on the medication and insurance type.
    """
    matching_programs = [p for p in _ASSISTANCE_PROGRAMS if p["medication"] == medication_name]

    if not matching_programs:
        return {
            "medication_name": medication_name,
            "found": False,
            "programs": [],
            "message": f"No assistance programs found for {medication_name}"
        }

    # Show ALL programs (don't filter) — demo should display full picture
    relevant = matching_programs

    return {
        "medication_name": medication_name,
        "insurance_type": insurance_type,
        "found": True,
        "program_count": len(relevant),
        "programs": [
            {
                "program_id": p["program_id"],
                "program_name": p["program_name"],
                "type": p["type"],
                "max_annual_benefit": p["max_annual_benefit"],
                "eligibility": p["eligibility"],
                "copay_reduction": p["copay_reduction"],
                "enrollment_url": p["enrollment_url"],
            }
            for p in relevant
        ],
        "all_programs_count": len(matching_programs),
    }