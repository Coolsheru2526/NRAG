from nexus.graph.models import GraphContribution
from nexus.graph.templates import get_template
from nexus.platform.clients import neo4j_driver


def delete_contribution(contribution: GraphContribution) -> bool:
    try:
        with neo4j_driver().session() as session:
            session.run(
                get_template("delete_contribution"),
                owner_id=str(contribution.owner_id),
                contribution_id=str(contribution.id),
            )
        return True
    except Exception:
        return False
