"""Notification service interface for formulary change events.

In production, this would integrate with SNS/SQS for push notifications.
For the demo, it identifies affected members and generates payloads in-memory.
"""

import data_loader


class NotificationService:
    """Identifies affected members and generates notification payloads."""

    def process_formulary_change(
        self,
        medication_name: str,
        change_type: str,
        affected_plans: list[str],
    ) -> list[dict]:
        """Identify affected members and generate notification payloads.

        Args:
            medication_name: The medication whose formulary status changed.
            change_type: Description of the change (e.g. "tier_increase",
                         "removed_from_formulary", "prior_auth_added").
            affected_plans: Plan IDs impacted by the change.

        Returns:
            List of notification payloads, one per affected member.
        """
        affected_members = []
        for member in data_loader.MEMBERS:
            if medication_name not in member.medications:
                continue
            member_affected_plans = [
                p for p in affected_plans if p == member.plan_id
            ]
            if not member_affected_plans:
                continue
            affected_members.append(
                {
                    "member_id": member.member_id,
                    "member_name": member.name,
                    "medication": medication_name,
                    "change_type": change_type,
                    "affected_plans": member_affected_plans,
                    "message": f"Formulary change: {medication_name} — {change_type}",
                }
            )
        return affected_members


notification_service = NotificationService()
