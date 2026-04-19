"""Pharmacy network tools: pharmacy_network_validator and specialty_pharmacy_router."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from tools import tool
import data_loader


@tool
def pharmacy_network_validator(member_id: str, plan_id: str) -> dict:
    """Find in-network pharmacies near a member's location for a given plan.

    Returns pharmacies sorted by distance with network status and fulfillment type.
    """
    member = data_loader.get_member_by_id(member_id)
    if not member:
        return {"member_id": member_id, "plan_id": plan_id, "error": "Member not found"}

    lat = member.location.get("lat", 0)
    lon = member.location.get("lon", 0)
    nearby = data_loader.get_pharmacies_near_location(lat, lon, plan_id, max_results=10)

    pharmacies = []
    for pharmacy, distance in nearby:
        status = pharmacy.network_status.get(plan_id, "out_of_network")
        pharmacies.append({
            "pharmacy_id": pharmacy.pharmacy_id,
            "name": pharmacy.name,
            "address": pharmacy.address,
            "distance_miles": distance,
            "network_status": status,
            "fulfillment_type": pharmacy.fulfillment_type,
            "preferred": plan_id in pharmacy.preferred_plans,
        })

    return {
        "member_id": member_id,
        "plan_id": plan_id,
        "pharmacies": pharmacies,
    }


@tool
def specialty_pharmacy_router(medication_name: str) -> dict:
    """Route a specialty medication to the appropriate specialty pharmacy.

    Returns specialty pharmacy info, shipping options, patient support details,
    and biosimilar alternatives if available.
    """
    medication = data_loader.get_medication_by_name(medication_name)
    if not medication:
        return {"medication_name": medication_name, "error": "Medication not found"}

    if not medication.is_specialty:
        return {
            "medication_name": medication_name,
            "is_specialty": False,
            "specialty_pharmacy": None,
            "shipping_options": [],
            "patient_support": None,
            "biosimilar_alternatives": [],
        }

    # Find a specialty pharmacy
    specialty_pharmacies = data_loader.get_specialty_pharmacies()
    sp = specialty_pharmacies[0] if specialty_pharmacies else None

    # Find biosimilar alternatives
    biosimilar_alts = []
    for med in data_loader.MEDICATIONS:
        if med.is_biosimilar and med.reference_biologic == medication_name:
            biosimilar_alts.append({
                "drug_name": med.drug_name,
                "generic_name": med.generic_name,
                "estimated_savings_pct": 30,  # Synthetic estimate
            })

    return {
        "medication_name": medication_name,
        "is_specialty": True,
        "specialty_pharmacy": {
            "pharmacy_id": sp.pharmacy_id,
            "name": sp.name,
            "address": sp.address,
            "phone": sp.phone,
        } if sp else None,
        "shipping_options": sp.shipping_options or ["standard", "expedited", "cold_chain"] if sp else [],
        "patient_support": {
            "program_available": True,
            "nurse_hotline": True,
            "copay_assistance": True,
        },
        "biosimilar_alternatives": biosimilar_alts,
    }
