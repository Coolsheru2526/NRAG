from nexus.agent.schemas import GroundednessGrade


def test_groundedness_schema_blocks_unsupported_claims():
    grade = GroundednessGrade(state="unsupported", score=0, unsupported_claim_ids=["claim-1"])
    assert grade.unsupported_claim_ids == ["claim-1"]
