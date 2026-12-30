from pydantic import BaseModel, Field

ALLOWED_RELATIONS = {
    "MENTIONS",
    "RELATED_TO",
    "PART_OF",
    "WORKS_ON",
    "AFFILIATED_WITH",
    "LOCATED_IN",
    "CREATED_BY",
}


class EntityMention(BaseModel):
    entity_type: str
    name: str
    normalized_name: str
    aliases: list[str] = Field(default_factory=list)
    chunk_id: str
    confidence: float = 0.6


class RelationCandidate(BaseModel):
    subject: str
    object: str
    relation_type: str
    evidence_span: str
    chunk_id: str
    confidence: float = 0.5


class ExtractionResult(BaseModel):
    entities: list[EntityMention] = Field(default_factory=list)
    relationships: list[RelationCandidate] = Field(default_factory=list)

    @classmethod
    def validate_candidate(cls, relation: str) -> str:
        if relation not in ALLOWED_RELATIONS:
            raise ValueError("relationship is not allow-listed")
        return relation
