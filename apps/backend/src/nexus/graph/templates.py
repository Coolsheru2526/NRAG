"""Fixed Neo4j templates; no model/user input is interpolated into query text."""

TEMPLATES = {
    "seed": """
        MATCH (e:Entity {owner_id: $owner_id, active: true})
        WHERE e.canonical_key IN $entity_keys
        RETURN e LIMIT $limit
    """,
    "traverse": """
        MATCH (e:Entity {owner_id: $owner_id})
        WHERE e.id IN $entity_ids
        MATCH p=(e)-[:RELATED_TO*1..2]-(n:Entity {owner_id: $owner_id})
        WITH p LIMIT $path_limit
        RETURN p
    """,
    "delete_contribution": """
        MATCH (c:Contribution {owner_id: $owner_id, id: $contribution_id})
        DETACH DELETE c
    """,
}


def get_template(name: str) -> str:
    if name not in TEMPLATES:
        raise ValueError("Cypher template is not allow-listed")
    return TEMPLATES[name]
