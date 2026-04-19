"""Pharmacy Benefit Selection data models.

All domain models used across the backend: enums for tier/severity/fulfillment
classifications, core entity dataclasses, and output models for cost estimation,
adherence scoring, and plan comparison.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


# --- Enums ---

class Tier(Enum):
    PREFERRED_GENERIC = 1
    GENERIC = 2
    PREFERRED_BRAND = 3
    NON_PREFERRED_BRAND = 4
    SPECIALTY = 5


class Severity(Enum):
    MINOR = "minor"
    MODERATE = "moderate"
    SEVERE = "severe"


class FulfillmentType(Enum):
    RETAIL = "retail"
    MAIL_ORDER = "mail_order"
    SPECIALTY = "specialty"


class NetworkStatus(Enum):
    IN_NETWORK = "in_network"
    PREFERRED = "preferred"
    OUT_OF_NETWORK = "out_of_network"


class ShippingOption(Enum):
    STANDARD = "standard"
    EXPEDITED = "expedited"
    COLD_CHAIN = "cold_chain"


# --- Core Models ---

@dataclass
class Member:
    member_id: str
    name: str
    date_of_birth: str
    plan_id: str
    medications: list[str]
    medication_history: list[dict]
    pharmacy_preferences: dict
    location: dict
    fhir_patient_id: Optional[str] = None


@dataclass
class Medication:
    drug_name: str
    generic_name: str
    drug_class: str
    ndc_code: str
    dosage_forms: list[str]
    is_specialty: bool
    is_biosimilar: bool
    reference_biologic: Optional[str] = None
    fhir_medication_knowledge_id: Optional[str] = None


@dataclass
class BenefitPlan:
    plan_id: str
    plan_name: str
    plan_type: str
    tier_copays: dict
    coinsurance_rates: dict
    deductible: float
    out_of_pocket_max: float
    mail_order_discount: float
    mail_order_supply_days: int
    savings_program_eligible: bool
    savings_program_details: Optional[dict] = None
    fhir_coverage_id: Optional[str] = None


@dataclass
class FormularyEntry:
    medication_name: str
    plan_id: str
    tier: int
    covered: bool
    quantity_limit: Optional[str] = None
    step_therapy_required: bool = False
    step_therapy_alternatives: list[str] = field(default_factory=list)
    prior_auth_required: bool = False
    prior_auth_timeline_days: Optional[int] = None
    prior_auth_documentation: Optional[list[str]] = None


@dataclass
class Pharmacy:
    pharmacy_id: str
    name: str
    address: str
    coordinates: dict
    fulfillment_type: str
    network_status: dict
    preferred_plans: list[str]
    phone: str
    hours: str
    specialty_capabilities: Optional[list[str]] = None
    shipping_options: Optional[list[str]] = None


@dataclass
class DrugInteraction:
    drug_a: str
    drug_b: str
    severity: str
    description: str
    recommendation: str


# --- Output Models ---

@dataclass
class CostEstimation:
    medication_name: str
    plan_id: str
    tier: int
    copay: float
    coinsurance: float
    deductible_applied: float
    total_retail_30day: float
    total_mail_90day: float
    savings_vs_retail: float
    savings_program_eligible: bool


@dataclass
class AdherenceScore:
    score: int
    factors: dict
    color: str
    improvement_suggestions: list[str]


@dataclass
class PlanScore:
    plan_id: str
    plan_name: str
    composite_score: float
    total_annual_cost: float
    coverage_score: float
    network_score: float
    mail_order_savings: float
    adherence_score: Optional[AdherenceScore] = None
    rationale: str = ""
    rank: int = 0