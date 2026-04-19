"""FHIR data adapter interface and synthetic implementation.

Defines conversion methods between internal pharmacy benefit models and
FHIR R4 resource representations (Patient, MedicationKnowledge, Coverage).
The SyntheticFHIRAdapter provides a concrete implementation backed by the
synthetic JSON fixture data.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional

from models import BenefitPlan, Medication, Member


class FHIRAdapter(ABC):
    """Abstract interface for converting internal models to/from FHIR resources."""

    @abstractmethod
    def member_to_patient(self, member: Member) -> dict[str, Any]:
        """Convert a Member to a FHIR Patient resource."""
        ...

    @abstractmethod
    def patient_to_member(self, patient: dict[str, Any]) -> Member:
        """Convert a FHIR Patient resource to a Member."""
        ...

    @abstractmethod
    def medication_to_medication_knowledge(self, medication: Medication) -> dict[str, Any]:
        """Convert a Medication to a FHIR MedicationKnowledge resource."""
        ...

    @abstractmethod
    def plan_to_coverage(self, plan: BenefitPlan) -> dict[str, Any]:
        """Convert a BenefitPlan to a FHIR Coverage resource."""
        ...


class SyntheticFHIRAdapter(FHIRAdapter):
    """Concrete FHIR adapter backed by synthetic fixture data."""

    def member_to_patient(self, member: Member) -> dict[str, Any]:
        """Convert a Member to a FHIR R4 Patient resource."""
        name_parts = member.name.split(" ", 1)
        given = name_parts[0] if name_parts else ""
        family = name_parts[1] if len(name_parts) > 1 else ""

        return {
            "resourceType": "Patient",
            "id": member.fhir_patient_id or member.member_id,
            "identifier": [
                {
                    "system": "urn:healthfirst:member-id",
                    "value": member.member_id,
                }
            ],
            "name": [{"family": family, "given": [given]}],
            "birthDate": member.date_of_birth,
            "address": [
                {
                    "postalCode": member.location.get("zip_code", ""),
                    "extension": [
                        {
                            "url": "http://hl7.org/fhir/StructureDefinition/geolocation",
                            "extension": [
                                {"url": "latitude", "valueDecimal": member.location.get("lat")},
                                {"url": "longitude", "valueDecimal": member.location.get("lon")},
                            ],
                        }
                    ],
                }
            ],
        }

    def patient_to_member(self, patient: dict[str, Any]) -> Member:
        """Convert a FHIR R4 Patient resource to a Member.

        Note: This is a minimal reverse mapping. Fields not present in the
        FHIR resource (medications, medication_history, pharmacy_preferences)
        are populated with empty defaults.
        """
        identifiers = patient.get("identifier", [])
        member_id = ""
        for ident in identifiers:
            if ident.get("system") == "urn:healthfirst:member-id":
                member_id = ident.get("value", "")
                break

        names = patient.get("name", [{}])
        given = names[0].get("given", [""])[0] if names else ""
        family = names[0].get("family", "") if names else ""
        full_name = f"{given} {family}".strip()

        addresses = patient.get("address", [{}])
        zip_code = addresses[0].get("postalCode", "") if addresses else ""

        return Member(
            member_id=member_id,
            name=full_name,
            date_of_birth=patient.get("birthDate", ""),
            plan_id="",
            medications=[],
            medication_history=[],
            pharmacy_preferences={},
            location={"lat": 0.0, "lon": 0.0, "zip_code": zip_code},
            fhir_patient_id=patient.get("id"),
        )

    def medication_to_medication_knowledge(self, medication: Medication) -> dict[str, Any]:
        """Convert a Medication to a FHIR R4 MedicationKnowledge resource."""
        resource: dict[str, Any] = {
            "resourceType": "MedicationKnowledge",
            "id": medication.fhir_medication_knowledge_id or medication.drug_name.lower().replace(" ", "-"),
            "code": {
                "coding": [
                    {
                        "system": "http://www.nlm.nih.gov/research/umls/rxnorm",
                        "display": medication.drug_name,
                    },
                    {
                        "system": "urn:oid:2.16.840.1.113883.6.69",
                        "code": medication.ndc_code,
                        "display": medication.generic_name,
                    },
                ]
            },
            "status": "active",
            "drugCharacteristic": [
                {"type": {"text": "drug_class"}, "valueString": medication.drug_class},
            ],
            "dpiPackage": [
                {"description": form} for form in medication.dosage_forms
            ],
        }

        if medication.is_biosimilar and medication.reference_biologic:
            resource["relatedMedicationKnowledge"] = [
                {
                    "type": {"text": "biosimilar-reference"},
                    "reference": {"display": medication.reference_biologic},
                }
            ]

        return resource

    def plan_to_coverage(self, plan: BenefitPlan) -> dict[str, Any]:
        """Convert a BenefitPlan to a FHIR R4 Coverage resource."""
        cost_to_beneficiary = []
        for tier_str, copay in plan.tier_copays.items():
            cost_to_beneficiary.append({
                "type": {"text": f"Tier {tier_str} copay"},
                "valueMoney": {"value": copay, "currency": "USD"},
            })

        return {
            "resourceType": "Coverage",
            "id": plan.fhir_coverage_id or plan.plan_id,
            "identifier": [
                {
                    "system": "urn:healthfirst:plan-id",
                    "value": plan.plan_id,
                }
            ],
            "status": "active",
            "type": {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                        "code": plan.plan_type,
                        "display": plan.plan_name,
                    }
                ]
            },
            "costToBeneficiary": cost_to_beneficiary,
            "extension": [
                {
                    "url": "urn:healthfirst:deductible",
                    "valueMoney": {"value": plan.deductible, "currency": "USD"},
                },
                {
                    "url": "urn:healthfirst:out-of-pocket-max",
                    "valueMoney": {"value": plan.out_of_pocket_max, "currency": "USD"},
                },
                {
                    "url": "urn:healthfirst:mail-order-discount",
                    "valueDecimal": plan.mail_order_discount,
                },
            ],
        }