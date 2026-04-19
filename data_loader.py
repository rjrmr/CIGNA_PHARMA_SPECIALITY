"""Data loader for synthetic pharmacy benefit JSON fixtures.

Reads all fixture files at module level and provides typed accessor functions
for looking up members, medications, plans, formulary entries, pharmacies,
drug interactions, and OCR medication mappings.
"""

import json
import math
from pathlib import Path
from typing import Optional

from models import (
    BenefitPlan,
    DrugInteraction,
    FormularyEntry,
    Medication,
    Member,
    Pharmacy,
)

DATA_DIR = Path(__file__).parent / "data"


def _load_json(filename: str) -> list | dict:
    with open(DATA_DIR / filename, "r") as f:
        return json.load(f)


# --- Module-level data loading ---

_raw_members: list[dict] = _load_json("members.json")
_raw_medications: list[dict] = _load_json("medications.json")
_raw_plans: list[dict] = _load_json("plans.json")
_raw_formularies: list[dict] = _load_json("formularies.json")
_raw_pharmacies: list[dict] = _load_json("pharmacies.json")
_raw_interactions: list[dict] = _load_json("interactions.json")
_raw_ocr: dict[str, str] = _load_json("ocr-medications.json")

MEMBERS: list[Member] = [Member(**m) for m in _raw_members]
MEDICATIONS: list[Medication] = [Medication(**m) for m in _raw_medications]
PLANS: list[BenefitPlan] = [BenefitPlan(**p) for p in _raw_plans]
FORMULARY: list[FormularyEntry] = [FormularyEntry(**f) for f in _raw_formularies]
PHARMACIES: list[Pharmacy] = [Pharmacy(**p) for p in _raw_pharmacies]
INTERACTIONS: list[DrugInteraction] = [DrugInteraction(**i) for i in _raw_interactions]
OCR_MEDICATIONS: dict[str, str] = _raw_ocr


# --- Lookup indexes for fast access ---

_member_index: dict[str, Member] = {m.member_id: m for m in MEMBERS}
_medication_index: dict[str, Medication] = {m.drug_name.lower(): m for m in MEDICATIONS}
_plan_index: dict[str, BenefitPlan] = {p.plan_id: p for p in PLANS}
_formulary_index: dict[tuple[str, str], FormularyEntry] = {
    (f.medication_name.lower(), f.plan_id): f for f in FORMULARY
}


# --- Accessor functions ---

def get_member_by_id(member_id: str) -> Optional[Member]:
    """Return a Member by their member_id, or None if not found."""
    return _member_index.get(member_id)


def get_medication_by_name(drug_name: str) -> Optional[Medication]:
    """Return a Medication by drug name (case-insensitive), or None if not found."""
    return _medication_index.get(drug_name.lower())


def get_plan_by_id(plan_id: str) -> Optional[BenefitPlan]:
    """Return a BenefitPlan by plan_id, or None if not found."""
    return _plan_index.get(plan_id)


def get_formulary_entry(medication_name: str, plan_id: str) -> Optional[FormularyEntry]:
    """Return a FormularyEntry for a medication + plan combination, or None."""
    return _formulary_index.get((medication_name.lower(), plan_id))


def get_formulary_entries_for_medication(medication_name: str) -> list[FormularyEntry]:
    """Return all FormularyEntry records for a given medication across all plans."""
    key = medication_name.lower()
    return [f for f in FORMULARY if f.medication_name.lower() == key]


def get_formulary_entries_for_plan(plan_id: str) -> list[FormularyEntry]:
    """Return all FormularyEntry records for a given plan."""
    return [f for f in FORMULARY if f.plan_id == plan_id]


def get_interactions_for_medications(medication_names: list[str]) -> list[DrugInteraction]:
    """Return all interactions where both drugs are in the provided medication list."""
    names_lower = {n.lower() for n in medication_names}
    return [
        i for i in INTERACTIONS
        if i.drug_a.lower() in names_lower and i.drug_b.lower() in names_lower
    ]


def get_pharmacies_for_plan(plan_id: str, network_filter: Optional[str] = None) -> list[Pharmacy]:
    """Return pharmacies that are in-network or preferred for a given plan.

    Args:
        plan_id: The plan to filter by.
        network_filter: Optional specific status ('in_network', 'preferred').
                        If None, returns both in_network and preferred.
    """
    results = []
    for p in PHARMACIES:
        status = p.network_status.get(plan_id)
        if status is None:
            continue
        if network_filter:
            if status == network_filter:
                results.append(p)
        else:
            if status in ("in_network", "preferred"):
                results.append(p)
    return results


def get_pharmacies_near_location(
    lat: float, lon: float, plan_id: str, max_results: int = 10
) -> list[tuple[Pharmacy, float]]:
    """Return in-network/preferred pharmacies sorted by distance from a location.

    Returns a list of (Pharmacy, distance_miles) tuples.
    """
    pharmacies = get_pharmacies_for_plan(plan_id)
    with_distance = []
    for p in pharmacies:
        d = _haversine(lat, lon, p.coordinates["lat"], p.coordinates["lon"])
        with_distance.append((p, round(d, 1)))
    with_distance.sort(key=lambda x: x[1])
    return with_distance[:max_results]


def get_specialty_pharmacies() -> list[Pharmacy]:
    """Return all specialty pharmacies."""
    return [p for p in PHARMACIES if p.fulfillment_type == "specialty"]


def get_mail_order_pharmacies() -> list[Pharmacy]:
    """Return all mail-order pharmacies."""
    return [p for p in PHARMACIES if p.fulfillment_type == "mail_order"]


def get_ocr_medication(image_key: str) -> Optional[str]:
    """Look up a medication name from a simulated OCR image key."""
    return OCR_MEDICATIONS.get(image_key)


def _haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate the great-circle distance in miles between two lat/lon points."""
    R = 3958.8  # Earth radius in miles
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))