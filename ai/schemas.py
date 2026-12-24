
from typing import List, Literal

from pydantic import BaseModel, Field, field_validator


class SuggestedAction(BaseModel):
    title: str = Field(
        description="Short, professional title for the recommended action."
    )

    description: str = Field(
        description="Clear explanation of what the representative should do."
    )


class AlertAIResponse(BaseModel):

    why_alert_appeared: str = Field(
        description="A one-sentence explanation of why the CRM alert appeared."
    )

    summary: str = Field(
        description="A concise summary based only on available CRM evidence."
    )

    supporting_evidence: List[str] = Field(
        default_factory=list,
        description="CRM evidence records supporting the explanation."
    )

    suggested_actions: List[SuggestedAction] = Field(
        min_length=2,
        max_length=3,
        description="Two or three practical business follow-up actions."
    )

    confidence: Literal["High", "Medium", "Low"] = Field(
        description="Evidence-based confidence level."
    )

    confidence_reason: str = Field(
        description="Explanation of why this confidence level was assigned."
    )

    @field_validator("supporting_evidence", mode="before")
    @classmethod
    def normalize_evidence(cls, value):

        if value is None:
            return []

        if isinstance(value, str):
            return [value] if value.strip() else []

        return value

    @field_validator("suggested_actions", mode="before")
    @classmethod
    def normalize_actions(cls, value):

        if not isinstance(value, list):
            return value

        normalized = []

        for index, action in enumerate(value, start=1):

            if isinstance(action, str):
                normalized.append({
                    "title": f"Recommended Action {index}",
                    "description": action
                })

            else:
                normalized.append(action)

        return normalized

    @field_validator("confidence", mode="before")
    @classmethod
    def normalize_confidence(cls, value):

        if isinstance(value, str):
            return value.strip().capitalize()

        return value
