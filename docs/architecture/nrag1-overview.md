# NRAG1 Architecture

NRAG1 is a modular monolith with one backend, one Celery worker, and one Next.js frontend.
PostgreSQL is authoritative; MinIO stores source objects; Qdrant stores document and memory
vectors in separate collections; Neo4j stores source-supported graph assertions; Redis is
transient state and delivery infrastructure.

Owner scope is mandatory in API, service, repository, PostgreSQL, Qdrant, Neo4j, MinIO,
checkpoint, and frontend session boundaries. Model output produces typed data only and can
never select executable SQL, Cypher, shell, or control-flow nodes.

Document publication is atomic at the PostgreSQL pointer. Graph evidence must resolve to an
active source chunk. Answer citations resolve to selected active chunks. Memory remains
`non_evidence` and cannot enter document fusion or citations.

The configured POC uses local deterministic adapters for tests and hosted/local provider ports
for real experiments. Production HA, autoscaling, Kubernetes, enterprise SSO, and full tenant
administration are intentionally excluded.
