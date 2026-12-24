
from datetime import date, datetime, timedelta


def get_evidence_details(evidence):
    """Extract evidence date and description from a dictionary or ORM object."""

    if isinstance(evidence, dict):
        evidence_date = evidence.get("evidence_date")
        description = evidence.get("description", "")
    else:
        evidence_date = getattr(evidence, "evidence_date", None)
        description = getattr(evidence, "description", "")

    if isinstance(evidence_date, str):
        try:
            evidence_date = date.fromisoformat(evidence_date)
        except ValueError:
            return None, str(description)

    if isinstance(evidence_date, datetime):
        evidence_date = evidence_date.date()

    if not isinstance(evidence_date, date):
        return None, str(description)

    return evidence_date, str(description)


def detect_conflicting_evidence(descriptions):

    positive_terms = [
        "increased", "increase", "improved",
        "growth", "higher", "rose", "risen"
    ]

    negative_terms = [
        "decreased", "decrease", "declined",
        "decline", "reduced", "reduction",
        "dropped", "lower", "fallen"
    ]

    has_positive = any(
        any(term in description.lower() for term in positive_terms)
        for description in descriptions
    )

    has_negative = any(
        any(term in description.lower() for term in negative_terms)
        for description in descriptions
    )

    return has_positive and has_negative


def calculate_confidence(evidence_records):

    today = date.today()
    recent_cutoff = today - timedelta(days=90)

    recent_evidence = []
    historical_evidence = []

    for evidence in evidence_records:

        evidence_date, description = get_evidence_details(evidence)

        if evidence_date is None:
            continue

        if recent_cutoff <= evidence_date <= today:

            recent_evidence.append(description)

        elif evidence_date < recent_cutoff:

            historical_evidence.append(
                (evidence_date, description)
            )

    # NO RECENT EVIDENCE
    if not recent_evidence:

        if historical_evidence:

            latest_historical_date = max(
                item[0] for item in historical_evidence
            )

            return {
                "confidence": "Low",
                "confidence_reason": (
                    f"Historical CRM evidence dated "
                    f"{latest_historical_date.strftime('%d %B %Y')} "
                    f"is available, but it falls outside the 90-day "
                    f"Evidence Recency window. Records dated before "
                    f"{recent_cutoff.strftime('%d %B %Y')} are considered "
                    f"outdated. Therefore, confidence is Low due to "
                    f"the lack of recent supporting evidence."
                )
            }

        return {
            "confidence": "Low",
            "confidence_reason": (
                "No recent supporting CRM evidence is available. "
                "Additional CRM records are needed to assess this alert."
            )
        }

    # CONFLICTING EVIDENCE
    if detect_conflicting_evidence(recent_evidence):

        return {
            "confidence": "Low",
            "confidence_reason": (
                "Recent CRM evidence contains conflicting positive "
                "and negative trend indicators."
            )
        }

    # TWO OR MORE RECENT RECORDS
    if len(recent_evidence) >= 2:

        return {
            "confidence": "High",
            "confidence_reason": (
                "At least two recent CRM evidence records are available "
                "without detected contradictory trend indicators."
            )
        }

    # ONLY ONE RECENT RECORD
    return {
        "confidence": "Medium",
        "confidence_reason": (
            "One recent supporting CRM evidence record is available, "
            "but additional context is needed."
        )
    }
