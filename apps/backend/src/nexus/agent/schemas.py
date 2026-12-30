from typing import Literal

from pydantic import BaseModel, Field


class QueryGrade(BaseModel):
    query_type: Literal["direct_lookup", "exploratory", "multi_hop", "ambiguous"]


class RelevanceGrade(BaseModel):
    state: Literal["sufficient", "insufficient"]
    reason: str
    score: float = Field(ge=0, le=1)


class GroundednessGrade(BaseModel):
    state: Literal["grounded", "partial", "unsupported"]
    score: float = Field(ge=0, le=1)
    unsupported_claim_ids: list[str] = Field(default_factory=list)


class CitationGrade(BaseModel):
    valid: bool
    invalid_references: list[str] = Field(default_factory=list)
